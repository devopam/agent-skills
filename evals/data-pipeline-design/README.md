# Evals: data-pipeline-design

Eval cases for the `data-pipeline-design` skill. Format matches the repo-wide
convention under `evals/` (prompt.md + graders/criteria.md).

Hand-authored; not executed via `claude plugin eval` until enrollment
allows (see repo `evals/README.md`). Fixtures are small invented projects.

## Cases

| Case | Intent |
|---|---|
| `design-new-file-source` | Ask for a sample analysis before any schema; reuse the incubation baseline; decline to write the loader |
| `design-partitioning-justified` | Time-then-usage partitioning from the stated query pattern; reject sample-sized VARCHAR in staging |
| `audit-unbounded-unit` | One huge transaction is High; propose parts with row and byte caps |
| `audit-silent-continue` | Log-and-continue in a loader is High; downloads differ |
| `audit-hardcoded-parallelism` | Fixed workers and memory cap; propose detected values with overrides |
| `audit-no-idempotency` | Re-run duplicates rows (Critical); bare file name collides |
| `audit-scorecard-shape` | Required report order, 12 rows, N/A with reason excluded from the composite |
| `mode-ask-intent` | Code but no baseline: ask Design or Audit, do not guess |
| `out-of-scope-streaming` | With the skill invoked explicitly, state streaming is out of scope; point elsewhere, invent nothing |
