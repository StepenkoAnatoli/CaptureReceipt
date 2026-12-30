import json, pathlib,statistics
r=pathlib.Path(__file__).resolve().parent
p=r/'public';ms=json.loads((p/'METRICS.json').read_text());a=ms[::2];b=ms[1::2];ratios=[y['elapsed']/x['elapsed'] for x,y in zip(a,b)]
sA=sum(x['score'] for x in a);sB=sum(x['score'] for x in b)
tA=sum(x['elapsed'] for x in a);tB=sum(x['elapsed'] for x in b)
rows='\n'.join(f"| {x['task']} | {x['score']}/3 | {y['score']}/3 | {x['elapsed']:.1f} | {y['elapsed']:.1f} | {ratio:.3f}× | {'PASS' if y['gate_pass'] else 'BLOCKED'} |" for x,y,ratio in zip(a,b,ratios))
report=f"""# CaptureReceipt: second independent evidence-handoff pilot

**STOP remains the decision.** Ten different matched tasks, unchanged CLI, same decision threshold. The second pilot found zero consequential natural integrity catches. The original result is preserved: [first pilot](../ten-pair-pilot/REPORT.md).

The owner requested this separate replication after the first pilot. The new task pack and protocol were frozen locally before the first worker launched at 2026-12-30T15:08:55Z (see [FREEZE.txt](FREEZE.txt)); unlike the first pilot, it was not committed remotely before execution. Exact pinned implementation d36b5886d7180f0cd58fa4c47807c3f5226514da; unchanged CLI SHA-256 e813594ec8b8064b7ff21bd179f5b982c26ca7adcb6d1352d0eb28adfbe8c2e2. Node v24.24.0. [Protocol](PREREGISTRATION.md), [tasks](TASKS.json).

Each task ran once per arm in separate fresh agent contexts. A used ordinary primary-source research and citations. B added actual CaptureReceipt record and verify. Both used a shared direct public HTTPS capture helper and copied the entire evidence bundle to a sibling handoff folder before reviewing final evidence; B ran its gate on that copied bundle. No corruption was artificially inserted in these sessions. Handoffs were within the same worker, not between independent research and editing agents. Both arms deliberately inspected retained sources, so this measures incremental value above that relatively disciplined baseline, not a comparison to unaudited research. $0 external paid model or Firecrawl calls; exact underlying model identifier and token accounting unavailable. Research sessions overlapped with counterbalanced starts; reported participant elapsed seconds include research, writing, and handoff, not orchestration or grading.

## Results

| Task | A correct + supported | B correct + supported | A seconds | B seconds | B/A | B final gate |
|---|---:|---:|---:|---:|---:|---|
{rows}
| **Total** | **{sA}/30** | **{sB}/30** | **{tA:.1f}** | **{tB:.1f}** | **{tB/tA:.3f}×** | **{sum(bool(x['gate_pass']) for x in b)}/10** |

- Median ten paired ratios: **{statistics.median(ratios):.3f}×**; no timed failures were excluded. Both arms completed all ten tasks. A {sum(x['attempts'] for x in a)} successful captures from {sum(x['attempts'] for x in a)} attempts; B {sum(x['captures'] for x in b)} successful captures from {sum(x['attempts'] for x in b)} attempts. These are not billable credit counts.
- Five fresh arm-masked graders assessed three correct-and-supported items per task. Provisional model grades, not a human-verified result. Material integrity flags: {sum(x['material_integrity_errors'] for x in a)} A / {sum(x['material_integrity_errors'] for x in b)} B. Independent mechanical audit confirmed 60/60 recorded URL, quoted substring and capture hashes; 56 retained raw/text pairs matched metadata. All 20 handoffs completed; no draft-to-final changes in either arm. Quote budgets also checked.
- Actual unchanged CLI verified 30/30 cited entries on the first gate attempt; 0 refusals, 0 consequential catches, 0 observed false blocks. The user-requested second result is independent of the first pilot rather than pooled to salvage it.

## Frozen criteria

| Criterion | Outcome |
|---|---|
| ≥1 consequential actual integrity catch | **FAIL: 0** |
| All planted corruption checks refused and clean controls pass | PASS: exact CLI suite 14/14 |
| No observed valid-evidence false blocks | PASS: 0 |
| Median matched end-to-end ratio ≤1.25 | PASS: {statistics.median(ratios):.3f}× |
| Paid external calls | 0 |

**Recommendation:** stop expanding the product. Across the original and this separate pilot, 20 matched research tasks / 40 sessions, zero natural consequential catches. A standalone optional byte-integrity utility can still be retained as reference code; it is not proof of user value. A disciplined citation workflow can be accurate without an extra tool. Do not expand the workflow or repeat benchmarks to hunt for a positive finding. This does not establish that the tool never helps when evidence really is lost or modified, nor that it checks factual truth. The synthetic tests prove that narrower capability, not its frequency or practical incremental value.

## Evidence

[Metrics](METRICS.json), [masked grades](BLIND-GRADES.json), [A answers](ANSWERS-A.json), [B answers](ANSWERS-B.json), [source manifest](SOURCE-MANIFEST.json), [receipts](RECEIPTS.json), [attempts](ATTEMPTS.json), [gate logs](GATE-LOGS.json), [control test output](PLANTED-CONTROLS.txt), [audit/masking script](audit_mask.py). Public evidence excludes full third-party page bodies and quote strings (hashes and lengths only), so public files alone cannot independently establish source body integrity. Original local handoff bundles retain those bodies for permitted verification. This report does not assert that the Killswitch CLI itself was run: its decision discipline was applied by preregistration.
"""
(p/'REPORT.md').write_text(report)
