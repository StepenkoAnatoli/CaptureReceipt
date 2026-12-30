# CaptureReceipt: second independent evidence-handoff pilot

**STOP remains the decision.** Ten different matched tasks, unchanged CLI, same decision threshold. The second pilot found zero consequential natural integrity catches. The original result is preserved: [first pilot](../ten-pair-pilot/REPORT.md).

The owner requested this separate replication after the first pilot. The new task pack and protocol were frozen locally before the first worker launched at 2026-12-30T15:08:55Z (see [FREEZE.txt](FREEZE.txt)); unlike the first pilot, it was not committed remotely before execution. Exact pinned implementation d36b5886d7180f0cd58fa4c47807c3f5226514da; unchanged CLI SHA-256 e813594ec8b8064b7ff21bd179f5b982c26ca7adcb6d1352d0eb28adfbe8c2e2. Node v24.24.0. [Protocol](PREREGISTRATION.md), [tasks](TASKS.json).

Each task ran once per arm in separate fresh agent contexts. A used ordinary primary-source research and citations. B added actual CaptureReceipt record and verify. Both used a shared direct public HTTPS capture helper and copied the entire evidence bundle to a sibling handoff folder before reviewing final evidence; B ran its gate on that copied bundle. No corruption was artificially inserted in these sessions. Handoffs were within the same worker, not between independent research and editing agents. Both arms deliberately inspected retained sources, so this measures incremental value above that relatively disciplined baseline, not a comparison to unaudited research. $0 external paid model or Firecrawl calls; exact underlying model identifier and token accounting unavailable. Research sessions overlapped with counterbalanced starts; reported participant elapsed seconds include research, writing, and handoff, not orchestration or grading.

## Results

| Task | A correct + supported | B correct + supported | A seconds | B seconds | B/A | B final gate |
|---|---:|---:|---:|---:|---:|---|
| H01 | 3/3 | 3/3 | 36.0 | 40.5 | 1.127× | PASS |
| H02 | 3/3 | 3/3 | 34.3 | 39.2 | 1.143× | PASS |
| H03 | 3/3 | 3/3 | 37.2 | 41.4 | 1.112× | PASS |
| H04 | 3/3 | 3/3 | 24.8 | 27.2 | 1.093× | PASS |
| H05 | 3/3 | 3/3 | 43.6 | 38.3 | 0.879× | PASS |
| H06 | 3/3 | 3/3 | 45.7 | 46.2 | 1.011× | PASS |
| H07 | 3/3 | 3/3 | 28.2 | 25.2 | 0.892× | PASS |
| H08 | 3/3 | 3/3 | 22.7 | 24.0 | 1.057× | PASS |
| H09 | 3/3 | 3/3 | 25.2 | 28.0 | 1.111× | PASS |
| H10 | 3/3 | 3/3 | 28.7 | 35.1 | 1.223× | PASS |
| **Total** | **30/30** | **30/30** | **326.5** | **345.1** | **1.057×** | **10/10** |

- Median ten paired ratios: **1.102×**; no timed failures were excluded. Both arms completed all ten tasks. A 30 successful captures from 30 attempts; B 26 successful captures from 26 attempts. These are not billable credit counts.
- Five fresh arm-masked graders assessed three correct-and-supported items per task. Provisional model grades, not a human-verified result. Material integrity flags: 0 A / 0 B. Independent mechanical audit confirmed 60/60 recorded URL, quoted substring and capture hashes; 56 retained raw/text pairs matched metadata. All 20 handoffs completed; no draft-to-final changes in either arm. Quote budgets also checked.
- Actual unchanged CLI verified 30/30 cited entries on the first gate attempt; 0 refusals, 0 consequential catches, 0 observed false blocks. The user-requested second result is independent of the first pilot rather than pooled to salvage it.

## Frozen criteria

| Criterion | Outcome |
|---|---|
| ≥1 consequential actual integrity catch | **FAIL: 0** |
| All planted corruption checks refused and clean controls pass | PASS: exact CLI suite 14/14 |
| No observed valid-evidence false blocks | PASS: 0 |
| Median matched end-to-end ratio ≤1.25 | PASS: 1.102× |
| Paid external calls | 0 |

**Recommendation:** stop expanding the product. Across the original and this separate pilot, 20 matched research tasks / 40 sessions, zero natural consequential catches. A standalone optional byte-integrity utility can still be retained as reference code; it is not proof of user value. A disciplined citation workflow can be accurate without an extra tool. Do not expand the workflow or repeat benchmarks to hunt for a positive finding. This does not establish that the tool never helps when evidence really is lost or modified, nor that it checks factual truth. The synthetic tests prove that narrower capability, not its frequency or practical incremental value.

## Evidence

[Metrics](METRICS.json), [masked grades](BLIND-GRADES.json), [A answers](ANSWERS-A.json), [B answers](ANSWERS-B.json), [source manifest](SOURCE-MANIFEST.json), [receipts](RECEIPTS.json), [attempts](ATTEMPTS.json), [gate logs](GATE-LOGS.json), [control test output](PLANTED-CONTROLS.txt), [audit/masking script](audit_mask.py). Public evidence excludes full third-party page bodies and quote strings (hashes and lengths only), so public files alone cannot independently establish source body integrity. Original local handoff bundles retain those bodies for permitted verification. This report does not assert that the Killswitch CLI itself was run: its decision discipline was applied by preregistration.
