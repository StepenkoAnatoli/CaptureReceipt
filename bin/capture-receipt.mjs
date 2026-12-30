#!/usr/bin/env node
import { createHash } from 'node:crypto';
import { constants } from 'node:fs';
import { open, realpath, writeFile } from 'node:fs/promises';
import { dirname, isAbsolute, relative, resolve, sep } from 'node:path';
import { parseArgs } from 'node:util';

const MAX_CAPTURE = 32 * 1024 * 1024;
const MAX_RECEIPT = 64 * 1024;
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const digestPattern = /^[a-f0-9]{64}$/;
const HELP = `CaptureReceipt — offline evidence identity, not factual verification

  capture-receipt record <capture> --url URL --retrieved-at UTC --out RECEIPT
  capture-receipt verify <receipt> [--url URL] [--quote TEXT] [--receipt-sha256 HASH]

Exit: 0 success; 1 record/verification failed; 2 invalid usage.
`;

function requireText(value, name) {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`Missing ${name}`);
  return value;
}

function validUrl(value) {
  if (typeof value !== 'string' || value !== value.trim() || /[\u0000-\u0020\u007f]/u.test(value)) return false;
  try {
    const u = new URL(value);
    return /^https?:\/\//i.test(value) && ['http:', 'https:'].includes(u.protocol) && !!u.hostname && !u.username && !u.password;
  } catch {
    return false;
  }
}

function validTime(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/.test(value)) return false;
  const d = new Date(value);
  return Number.isFinite(d.getTime()) && d.toISOString() === (value.includes('.') ? value : value.replace('Z', '.000Z'));
}

function validPath(value) {
  return typeof value === 'string' && value.length > 0 &&
    !/[\\:\u0000-\u001f\u007f]/u.test(value) &&
    value.split('/').every(part => part && part !== '.' && part !== '..');
}

function validateReceipt(r) {
  const keys = ['version', 'url', 'retrievedAt', 'capture', 'bytes', 'sha256'];
  if (!r || typeof r !== 'object' || Array.isArray(r) ||
      Object.keys(r).length !== keys.length || !keys.every(k => Object.hasOwn(r, k)) ||
      r.version !== 1 || !validUrl(r.url) || !validTime(r.retrievedAt) ||
      !validPath(r.capture) || !Number.isSafeInteger(r.bytes) || r.bytes <= 0 || r.bytes > MAX_CAPTURE ||
      typeof r.sha256 !== 'string' || !digestPattern.test(r.sha256)) {
    throw new Error('Invalid receipt (expected version 1, URL, UTC time, relative capture, byte count and SHA-256)');
  }
}

function contained(root, file) {
  const rel = relative(root, file);
  if (!rel || isAbsolute(rel) || rel === '..' || rel.startsWith('..' + sep)) {
    throw new Error('Capture must be inside the receipt directory');
  }
  return rel.split(sep).join('/');
}

async function readBounded(path, limit) {
  // A descriptor check also refuses directories, devices and FIFOs.
  const h = await open(path, constants.O_RDONLY | (constants.O_NONBLOCK ?? 0));
  try {
    const before = await h.stat();
    if (!before.isFile() || before.size > limit) throw new Error('Expected a regular file within the size limit');
    const chunks = [];
    let size = 0;
    while (true) {
      const buffer = Buffer.allocUnsafe(Math.min(64 * 1024, limit - size + 1));
      const { bytesRead } = await h.read(buffer, 0, buffer.length, null);
      if (!bytesRead) break;
      size += bytesRead;
      if (size > limit) throw new Error('File exceeds size limit');
      chunks.push(buffer.subarray(0, bytesRead));
    }
    const after = await h.stat();
    if (before.size !== size || after.size !== size || before.mtimeMs !== after.mtimeMs || before.ctimeMs !== after.ctimeMs) {
      throw new Error('File changed while being read');
    }
    return Buffer.concat(chunks, size);
  } finally {
    await h.close();
  }
}

async function record(file, opts) {
  const url = requireText(opts.url, '--url');
  const retrievedAt = requireText(opts['retrieved-at'], '--retrieved-at');
  const out = resolve(requireText(opts.out, '--out'));
  if (!validUrl(url)) throw new Error('URL must be HTTP(S), without embedded credentials');
  if (!validTime(retrievedAt)) throw new Error('Retrieval time must be a real ISO UTC timestamp');
  const root = await realpath(dirname(out));
  const target = await realpath(resolve(file));
  const capture = contained(root, target);
  const bytes = await readBounded(target, MAX_CAPTURE);
  const receipt = { version: 1, url, retrievedAt, capture, bytes: bytes.length, sha256: sha256(bytes) };
  validateReceipt(receipt);
  const encoded = Buffer.from(JSON.stringify(receipt, null, 2) + '\n');
  if (encoded.length > MAX_RECEIPT) throw new Error('Receipt exceeds size limit');
  await writeFile(out, encoded, { flag: 'wx' }); // Never silently replace existing evidence.
  console.log(`RECORDED receipt SHA-256 ${sha256(encoded)}`);
}

async function verify(file, opts) {
  const receiptPath = resolve(file);
  const root = await realpath(dirname(receiptPath));
  const encoded = await readBounded(receiptPath, MAX_RECEIPT);
  if (opts['receipt-sha256'] !== undefined &&
      (!digestPattern.test(opts['receipt-sha256']) || sha256(encoded) !== opts['receipt-sha256'])) {
    throw new Error('Receipt SHA-256 mismatch');
  }
  const receipt = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(encoded));
  validateReceipt(receipt);
  if (opts.url !== undefined && opts.url !== receipt.url) throw new Error('Source URL mismatch');
  const filePath = await realpath(resolve(root, receipt.capture));
  contained(root, filePath);
  const bytes = await readBounded(filePath, MAX_CAPTURE);
  if (bytes.length !== receipt.bytes || sha256(bytes) !== receipt.sha256) throw new Error('Capture bytes or SHA-256 mismatch');
  if (opts.quote !== undefined) {
    const quote = requireText(opts.quote, '--quote');
    let body;
    try {
      body = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
    } catch {
      throw new Error('Quote check requires UTF-8 capture text');
    }
    if (!body.includes(quote)) throw new Error('Exact quote not found');
  }
  console.log('PASS: capture identity verified');
}

async function main(argv) {
  if (argv.length === 0 || (argv.length === 1 && ['help', '--help', '-h'].includes(argv[0]))) {
    console.log(HELP.trimEnd());
    return 0;
  }
  const [cmd, ...args] = argv;
  if (cmd !== 'record' && cmd !== 'verify') {
    console.error(HELP.trimEnd());
    return 2;
  }
  const names = cmd === 'record' ? ['url', 'retrieved-at', 'out'] : ['url', 'quote', 'receipt-sha256'];
  let parsed;
  try {
    parsed = parseArgs({ args, options: Object.fromEntries(names.map(n => [n, { type: 'string' }])), allowPositionals: true, strict: true, tokens: true });
    const seen = new Set();
    for (const t of parsed.tokens) {
      if (t.kind === 'option') {
        if (seen.has(t.name)) throw new Error(`Duplicate option --${t.name}`);
        seen.add(t.name);
        requireText(t.value, '--' + t.name);
      }
    }
    if (parsed.positionals.length !== 1) throw new Error('Expected exactly one file');
    if (cmd === 'record') for (const n of names) requireText(parsed.values[n], '--' + n);
  } catch (e) {
    console.error(`Usage error: ${e.message}`);
    return 2;
  }
  try {
    await (cmd === 'record' ? record : verify)(parsed.positionals[0], parsed.values);
    return 0;
  } catch (e) {
    console.error(`FAIL: ${e.message}`);
    return 1;
  }
}

process.exitCode = await main(process.argv.slice(2));
