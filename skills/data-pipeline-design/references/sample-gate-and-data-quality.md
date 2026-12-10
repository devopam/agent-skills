# Sample gate and data quality

Find problems on a small sample before spending hours on the full run. This
domain asks whether written quality rules gate every new or changed stage, and
whether a skipped gate is recorded.

## The rule

- Keep **written rules per stage**: row counts against the sample, null and
  empty rates, key uniqueness, referential checks, value distributions and
  size outliers.
- The **gate runs on the sample before any full run** of a new or changed
  stage.
- A pass is tied to the **hashes of the code and rules** it ran with, so any
  change invalidates it.
- A **skip needs a recorded reason** and is written to the audit trail.
- Rules have a severity: `block` stops the run, `warn` reports.

## Why it matters

A transform bug found after a ten-hour run costs ten hours. The same bug
found on a 1% sample costs minutes. A gate that can be skipped silently, or
whose pass outlives the code it tested, gives false assurance.

## Design guidance

Ask which properties of the data a downstream user depends on. Record in
section 7 of the design record: where the rules file lives, the sample
definition (same logic as source analysis), the pass-invalidation rule, who
may approve a skip and where it is recorded. Start from
[`gate-rules-example.yaml`](../assets/gate-rules-example.yaml).

## Audit: evidence to look for

- A rules file per stage in the repo; a gate command or CI step.
- A gate report artifact, with code and rules hashes in it.
- Code that refuses a full run without a matching gate pass.
- Skip flags (`--skip-gate`, `GATE=off`) and whether they demand a reason and
  write to the audit trail.
- Rules that are only row counts (thin).

## Scoring anchors

- **0:** no checks; problems found by users.
- **5:** checks exist but run ad hoc, or after the full load; a skip leaves
  no trace.
- **10:** written rules, gate before every full run of a new or changed
  stage, pass bound to hashes, audited skips.

## Common violations

- No gate before a full run of a changed stage (High).
- Gate pass not tied to code or rules hashes (Medium).
- Skip flag with no recorded reason (High where an audit trail is required).
- Only row counts checked (Medium).
- Rules fitted to the sample so they pass by construction (Medium).

## Example

Rules file (see the asset for a fuller one):

```yaml
stage: orders
sample: { path: "sample/orders/*.csv", rows: 100000 }
rules:
  - { id: orders-rowcount, check: row_count_between, min: 90000, max: 110000, severity: block }
  - { id: orders-key,      check: unique, columns: [order_id], severity: block }
```

Shape of a gate report:

```json
{
  "stage": "orders",
  "code_hash": "sha256:<hex>",
  "rules_hash": "sha256:<hex>",
  "results": [{"id": "orders-key", "status": "pass"}],
  "verdict": "pass",
  "ran_at": "2026-01-05T10:00:00Z"
}
```

## Related domains

- [Source analysis and sampling](source-analysis-and-sampling.md)
- [Audit trail and lineage](audit-trail-and-lineage.md)
- [Staging and typing](staging-and-typing.md)
