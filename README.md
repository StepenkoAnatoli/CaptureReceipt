# CaptureReceipt

Small, offline evidence integrity checks extracted from the lessons of [Fetchproof](https://github.com/StepenkoAnatoli/Fetchproof). **It checks which bytes you retained, not whether the source or your claim is true.**

Fetchproof's full research workflow did not earn its overhead. Its capture hash, missing-capture, exact URL and exact-quote checks did refuse deliberately corrupted evidence. CaptureReceipt keeps those checks and nothing that makes an agent research in a prescribed way.

## Try it locally

Requires Node.js 20+. No dependencies, API keys, network calls, installation, or paid models. Use any normal research workflow to save an authorized local capture. For this synthetic example:

```sh
mkdir -p raw
printf 'Synthetic demo: blue widgets.\n' > raw/doc.txt
node bin/capture-receipt.mjs record raw/doc.txt \
  --url https://example.invalid/docs/v1 \
  --retrieved-at 2026-12-30T12:00:00Z \
  --out doc.receipt.json

node bin/capture-receipt.mjs verify doc.receipt.json \
  --url https://example.invalid/docs/v1 \
  --quote 'blue widgets'
```

The example is invented; in real use supply the exact source URL and actual retrieval time from your tool's log (UTC, ISO format). They are recorded as supplied, not independently authenticated. Never put secrets in a URL or receipt.

- **record** writes one versioned JSON receipt with URL, retrieval timestamp, portable relative capture path, byte length and SHA-256. It refuses to replace an existing receipt. It prints the SHA-256 of the exact receipt bytes: save that hash separately in your review or commit if you need a stable commitment.
- **verify** checks the receipt structure and hashes the retained bytes. A missing, renamed or modified file fails. Optional `--url` must exactly equal the recorded URL (including version); optional `--quote` must occur verbatim in UTF-8 capture text. Optional `--receipt-sha256 <hash>` checks the receipt itself against the separately retained hash.
- **Exit codes:** 0 recorded/verified, 1 record/verification refused, 2 invalid CLI usage. In automation, require exit 0.

## Limits

Use a trusted local workspace. Keep each receipt alongside or above its capture; the capture path is relative to the receipt directory. Moving the entire bundle is fine. Captures must be regular nonempty files within that directory (32 MiB max); the receipt is limited to 64 KiB. The CLI does not copy source bodies or publish them. A review can store only the receipt, but verification requires access to the original captured bytes.

A SHA-256 proves byte identity **relative to the receipt**; anyone who can edit both files can recompute an unanchored receipt. The CLI checks neither source authenticity nor the accuracy, completeness, freshness, relevance or license of the captured information. An exact quote can still be misleading. URL/quote checks are explicit, not automatic Markdown citation or version analysis; unsupported plain-text claims can still pass. Time and URL are caller assertions, not proof of retrieval. There is no isolation against another process actively modifying the workspace during verification.

No crawler, transport, search, decomposition, plan, evidence template, ledger chain, edit/commit hook, AI or rules engine. Run the verifier when useful; it does not intercept writes.

## Evidence and stop rule

See [Fetchproof's hard-round report](https://github.com/StepenkoAnatoli/Fetchproof/blob/3cd8aeee146e451503da556e9e79da106d223034/benchmarks/2026-12-research-ab/hard-round-v5/REPORT.md#planted-gate-check) and [the decision discussion](https://github.com/StepenkoAnatoli/Fetchproof/pull/457#issuecomment-8209706006). The previous controls demonstrated the *mechanism*, not a real-world accuracy gain. This is a fresh, narrow implementation; no Fetchproof source files or captured pages are copied.

`node --test` runs synthetic offline CLI tests, including clean, altered, missing, renamed, mismatched URL and fabricated quote cases. Product usefulness is still unproven. [Use the frozen validation plan](VALIDATION.md) before expanding this project.
