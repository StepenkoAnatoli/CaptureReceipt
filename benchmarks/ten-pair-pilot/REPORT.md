# CaptureReceipt: ten-pair screening result — 2026-12-30

**Decision under the frozen rule: DROP / stop expanding this version.** Mechanism controls work, but the natural-use benchmark found zero consequential integrity catches. The full keep criterion was not met, even though median time overhead stayed within the 1.25× limit.

Protocol committed before any scored session at [c0b9b8c](https://github.com/StepenkoAnatoli/CaptureReceipt/commit/c0b9b8ca528730e398514fe5bc0482af1ac6740b), testing unchanged [d36b588](https://github.com/StepenkoAnatoli/CaptureReceipt/commit/d36b5886d7180f0cd58fa4c47807c3f5226514da). See [PREREGISTRATION.md](PREREGISTRATION.md), [TASKS.json](TASKS.json). Twenty fresh research sessions, ten assigned pairs, counterbalanced launch order, at most five concurrent research sessions. Same normal web search/direct public HTTPS capture mechanism in A and B; B added actual pinned CLI record and receipt verification. Same agent family/default configuration; exact model ID/token use not exposed. No external paid model calls, no Firecrawl credits; no inference bill or total platform cost measured.

## Results

| Task | A correct+supported | B correct+supported | A seconds | B seconds | B/A | B submission |
|---|---:|---:|---:|---:|---:|---|
| R01 | 3/3 | 3/3 | 26.6 | 28.9 | 1.09× | PASS |
| R02 | 3/3 | 3/3 | 27.7 | 36.7 | 1.33× | PASS |
| R03 | 3/3 | 3/3 | 35.9 | 31.0 | 0.86× | PASS |
| R04 | 3/3 | 3/3 | 28.0 | 38.0 | 1.36× | PASS |
| R05 | 3/3 | 3/3 | 34.0 | 25.0 | 0.74× | PASS |
| R06 | 3/3 | 3/3 | 31.3 | 42.1 | 1.34× | PASS |
| R07 | 0/3 | 0/3 | 36.0 | 36.1 | 1.00× | BLOCKED |
| R08 | 3/3 | 3/3 | 27.0 | 42.0 | 1.56× | PASS |
| R09 | 3/3 | 3/3 | 18.0 | 22.0 | 1.22× | PASS |
| R10 | 3/3 | 3/3 | 34.0 | 40.0 | 1.18× | PASS |
| **Total** | **27/30** | **27/30** | **298.5** | **341.9** | **1.15× total** | **9/10** |

- Median of the **ten paired elapsed ratios: 1.200×** (includes R07). On the nine pairs with submitted B answers: 1.224×, sensitivity only. Elapsed times recorded by each worker from START to END, including research and any receipt work; launch/agent orchestration overhead outside those timestamps not measured. All within the five-minute limit.
- A: 34 direct capture attempts, 27 successful captures. B: 31 attempts, 25 successful captures. Both arms hit the six-attempt limit on R07. These are command counts, not billable credits.
- **Five fresh arm-masked graders**, four packets each, applied the three locked decision items per task. Provisional LLM grades, not human-verified. Both score 27/30 assigned; both are 27/27 on the nine completed/fully evidenced pairs.
- **0 real material evidence-integrity errors identified** in the submitted work; 0 consequential catches by B. All 54 cited entries from completed/evidenced runs had exact recorded URL, verbatim quote present, and matching capture hashes on independent local audit. All 52 raw/text capture pairs matched their collection metadata hashes. No quote-budget exceptions.
- Nine B runs recorded receipts and passed all 27 citation checks on the first draft. No native CLI refusals among those checks; no observed false blocks of valid evidence. Planting tampering is not a count of natural catches.

## Shared transport failure — R07

Both arms independently attempted six official AWS captures and received HTTP 403 throughout, as recorded by the workers. A delivered three explicitly evidence-limited decisions (no retained captures or citations), scored 0/3. B did not have a valid cited capture and could not submit (0/3). Its gate wrapper could not read a nonexistent sources.jsonl, so there is no native CLI refusal record for this task. This is a shared retrieval/harness limitation, not a real integrity catch or evidence the verifier rejected valid bytes. All assigned sessions remain in the table; no reruns. The result says little about AWS sources in a different environment.

## Predeclared gates

| Criterion | Result | Met? |
|---|---|---|
| At least one consequential real integrity catch | 0 | **No** |
| All planted corruptions refused and clean controls pass | Exact local CLI suite rerun, 14/14 passed (one-byte mutation, missing/renamed, wrong URL/version, fabricated quote, anchored receipt mutation) | Yes |
| No false blocks of valid evidence | 0 observed; R07 had no valid captured evidence in either arm | Yes on observed valid checks |
| Median paired elapsed B/A ≤1.25 | 1.200× | Yes |

No new feature or extra round to rescue the decision. The checker may be useful as a tiny optional local byte-identity utility, but this screening run did **not** demonstrate incremental benefit in ordinary agent research. The secondary accuracy scores also show no observed gain. Stop development under the agreed rule; do not infer that integrity verification has no possible audit value. One replicate per task, shared model family, correlated questions, simple capture instrumentation in both arms, masked model grading, and one shared transport failure limit generalization. The shared retention helper itself encourages evidence discipline; this was the agreed common backend/instrumentation, not a comparison with agents that never save sources.

## Receipts and reproducibility

- [METRICS.json](METRICS.json): assigned outcomes, timestamps, grade totals, exact quote presence/hash checks and timing.
- [BLIND-GRADES.json](BLIND-GRADES.json): blind decisions and reasons; mapping in metrics, applied after grading.
- [ANSWERS-A.json](ANSWERS-A.json) and [ANSWERS-B.json](ANSWERS-B.json): authored decisions, source URLs/sections, quote hashes/lengths; original quote bodies omitted.
- [SOURCE-MANIFEST.json](SOURCE-MANIFEST.json), [RECEIPTS.json](RECEIPTS.json), [ATTEMPTS.json](ATTEMPTS.json), [GATE-LOGS.json](GATE-LOGS.json): capture and receipt identities, request attempts and actual CLI exit outputs; raw third-party page bodies/normalized text, fabricated source content, and credentials are not published. Quote strings in logs are replaced with exact SHA-256 and word count. Original runner evidence is retained in the local work folder; public files alone do not allow offline verification of source body hashes.
- [audit_mask.py](audit_mask.py): original local audit/masking script. It needs the private run folders, not just this redacted snapshot.
