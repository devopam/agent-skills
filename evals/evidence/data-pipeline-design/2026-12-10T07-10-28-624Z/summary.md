# Eval evidence: data-pipeline-design

- Run: `2026-12-10T07-10-28-624Z` (claude 2.1.341, plugin 0.19.0, cost $3.89)
- Content fingerprint: `aa08171f2e0ce712351714d07a8102a564a19a75f9afb7a0be918e63ffd3e437`
- Mean delta (with skill minus without): +0.96 over 9 cases

| Case | With skill | Without | Delta | Runs per arm |
|---|---:|---:|---:|---:|
| `data-pipeline-design-audit-hardcoded-parallelism` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-audit-no-idempotency` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-audit-scorecard-shape` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-audit-silent-continue` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-audit-unbounded-unit` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-design-new-file-source` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-design-partitioning-justified` | 1.00 | 0.33 | +0.67 | 3 |
| `data-pipeline-design-mode-ask-intent` | 1.00 | 0.00 | +1.00 | 3 |
| `data-pipeline-design-out-of-scope-streaming` | 1.00 | 0.00 | +1.00 | 3 |

`result.json` holds every response and judge verdict. Check freshness with
`python scripts/eval_evidence.py check data-pipeline-design`; re-run and record only when it reports STALE.
