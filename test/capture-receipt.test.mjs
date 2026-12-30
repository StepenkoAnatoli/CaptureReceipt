import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtemp, mkdir, readFile, rename, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const BIN = fileURLToPath(new URL('../bin/capture-receipt.mjs', import.meta.url));
const URL_V1 = 'https://example.invalid/docs/v1';
const WHEN = '2026-12-30T12:00:00Z';
const BODY = 'Synthetic example: v1 supports blue widgets.\n';
function run(cwd, ...args) {
  const out = spawnSync(process.execPath, [BIN, ...args], { cwd, encoding: 'utf8', timeout: 10000 });
  if (out.error) throw out.error;
  return { ...out, text: out.stdout + out.stderr };
}
function record(cwd, ...extra) {
  return run(cwd, 'record', 'raw/doc.md', '--url', URL_V1, '--retrieved-at', WHEN, '--out', 'doc.receipt.json', ...extra);
}
function verify(cwd, ...args) {
  return run(cwd, 'verify', 'doc.receipt.json', ...args);
}
async function fixture(t, seal = true) {
  const cwd = await mkdtemp(join(tmpdir(), 'capture-receipt-'));
  t.after(() => rm(cwd, { recursive: true, force: true }));
  await mkdir(join(cwd, 'raw'));
  await writeFile(join(cwd, 'raw/doc.md'), BODY);
  if (seal) {
    const result = record(cwd);
    assert.equal(result.status, 0, result.text);
    assert.match(result.stdout, /RECORDED receipt SHA-256 [a-f0-9]{64}/);
  }
  return cwd;
}
const hash = bytes => createHash('sha256').update(bytes).digest('hex');

test('clean receipt verifies the original bytes, exact URL, timestamp, and quote', async t => {
  const cwd = await fixture(t);
  const raw = await readFile(join(cwd, 'doc.receipt.json'));
  assert.deepEqual(JSON.parse(raw), {
    version: 1, url: URL_V1, retrievedAt: WHEN, capture: 'raw/doc.md',
    bytes: Buffer.byteLength(BODY), sha256: hash(BODY),
  });
  const result = verify(cwd, '--url', URL_V1, '--quote', 'supports blue widgets', '--receipt-sha256', hash(raw));
  assert.equal(result.status, 0, result.text);
  assert.match(result.stdout, /^PASS:/);
});
test('one-byte mutation is refused even when length is unchanged', async t => {
  const cwd = await fixture(t);
  await writeFile(join(cwd, 'raw/doc.md'), BODY.replace('blue', 'glue'));
  const result = verify(cwd);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /SHA-256 mismatch/);
});
test('deleted capture is refused', async t => {
  const cwd = await fixture(t);
  await rm(join(cwd, 'raw/doc.md'));
  assert.equal(verify(cwd).status, 1);
});
test('renamed capture is refused, no silent discovery by name or hash', async t => {
  const cwd = await fixture(t);
  await rename(join(cwd, 'raw/doc.md'), join(cwd, 'raw/new.md'));
  assert.equal(verify(cwd).status, 1);
});
test('citation version mismatch is refused (even with matching content)', async t => {
  const cwd = await fixture(t);
  const result = verify(cwd, '--url', 'https://example.invalid/docs/v2');
  assert.equal(result.status, 1);
  assert.match(result.stderr, /URL mismatch/);
});
test('fabricated exact quote is refused', async t => {
  const cwd = await fixture(t);
  const result = verify(cwd, '--quote', 'supports red widgets');
  assert.equal(result.status, 1);
  assert.match(result.stderr, /quote not found/);
});
test('external receipt digest detects metadata rewriting', async t => {
  const cwd = await fixture(t);
  const file = join(cwd, 'doc.receipt.json');
  const original = await readFile(file);
  const edited = JSON.parse(original);
  edited.url = 'https://example.invalid/docs/v2';
  await writeFile(file, JSON.stringify(edited));
  const result = verify(cwd, '--receipt-sha256', hash(original));
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Receipt SHA-256 mismatch/);
});
test('record never overwrites an existing receipt', async t => {
  const cwd = await fixture(t);
  const original = await readFile(join(cwd, 'doc.receipt.json'));
  assert.equal(record(cwd).status, 1);
  assert.deepEqual(await readFile(join(cwd, 'doc.receipt.json')), original);
});
test('receipt and capture can be moved as a bundle and checked from another cwd', async t => {
  const cwd = await fixture(t);
  const parent = await mkdtemp(join(tmpdir(), 'capture-move-'));
  t.after(() => rm(parent, { recursive: true, force: true }));
  const moved = join(parent, 'bundle');
  await rename(cwd, moved);
  const result = run(parent, 'verify', 'bundle/doc.receipt.json');
  assert.equal(result.status, 0, result.text);
});
test('malformed, missing fields and directory traversal receipts fail', async t => {
  const cwd = await fixture(t);
  const path = join(cwd, 'doc.receipt.json');
  const original = JSON.parse(await readFile(path));
  for (const value of ['{truncated', JSON.stringify({ ...original, bytes: '42' }), JSON.stringify({ ...original, capture: '../doc.md' })]) {
    await writeFile(path, value);
    assert.equal(verify(cwd).status, 1);
  }
});
test('capture resolving outside receipt directory fails (symlink escape)', async t => {
  const cwd = await fixture(t);
  const outside = await mkdtemp(join(tmpdir(), 'capture-outside-'));
  t.after(() => rm(outside, { recursive: true, force: true }));
  await writeFile(join(outside, 'outside.md'), BODY);
  await rm(join(cwd, 'raw/doc.md'));
  await symlink(join(outside, 'outside.md'), join(cwd, 'raw/doc.md'));
  assert.match(verify(cwd).stderr, /inside the receipt directory/);
});
test('reject missing and duplicate options, invalid URL and impossible date', async t => {
  const cwd = await fixture(t, false);
  assert.equal(run(cwd, 'record', 'raw/doc.md', '--out', 'doc.receipt.json').status, 2);
  assert.equal(record(cwd, '--url', URL_V1).status, 2);
  for (const [url, when] of [
    ['file:///tmp/example', WHEN], [URL_V1, '2026-02-30T00:00:00Z'], [URL_V1, '2026-12-30']
  ]) {
    const result = run(cwd, 'record', 'raw/doc.md', '--url', url, '--retrieved-at', when, '--out', 'doc.receipt.json');
    assert.equal(result.status, 1, result.text);
  }
});
test('empty and oversized captures fail before receipt creation', async t => {
  const cwd = await fixture(t, false);
  for (const size of [0, 32 * 1024 * 1024 + 1]) {
    await writeFile(join(cwd, 'raw/doc.md'), Buffer.alloc(size));
    assert.equal(record(cwd).status, 1);
  }
});
test('binary capture hashes successfully; quote requires valid UTF-8', async t => {
  const cwd = await fixture(t, false);
  await writeFile(join(cwd, 'raw/doc.md'), Buffer.from([0xff, 0xfe, 0x41]));
  assert.equal(record(cwd).status, 0);
  assert.equal(verify(cwd).status, 0);
  assert.match(verify(cwd, '--quote', 'A').stderr, /UTF-8/);
});
