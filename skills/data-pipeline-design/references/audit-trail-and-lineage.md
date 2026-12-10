# Audit trail and lineage

In a regulated or high-stakes setting, "what happened to this data" must have
a trustworthy answer. This domain asks whether every step, override and skip
is recorded in an append-only, tamper-evident trail, and whether rows trace
back to their inputs.

## Contents

- [The rule](#the-rule)
- [Why it matters](#why-it-matters)
- [Design guidance](#design-guidance)
- [Audit: evidence to look for](#audit-evidence-to-look-for)
- [Scoring anchors](#scoring-anchors)
- [Common violations](#common-violations)
- [Example](#example)
- [Related domains](#related-domains)

## The rule

- Write an **append-only audit record for each step**: who, what, when,
  inputs, outputs, counts and code version.
- Make it **tamper-evident**: a hash chain over records, so any edit or
  deletion is detectable.
- **Overrides and gate skips are audited** with their reason.
- Keep **row-to-input lineage** so any row traces to its input and part.
- **Verify the chain** routinely, as a scheduled check, not only during an
  investigation.
- Align with data-integrity expectations (attributable, legible,
  contemporaneous, original, accurate) without claiming certification.

## Why it matters

Logs that can be edited, rotated away or that omit overrides are not evidence.
When a number is questioned months later, the only defensible answer is a
record written at the time, that cannot be quietly changed, and that links
the number back to its source.

## Design guidance

Ask what must be provable (which records came from where, who approved an
override) and for how long it must be kept. Record in section 7 of the design
record: the audit table or log, fields, the chaining method, who may write,
retention, the verification schedule and where lineage columns live. State
plainly that the skill suggests alignment with data-integrity principles and
does not certify compliance.

## Audit: evidence to look for

- An audit table or append-only log with `prev_hash`/`hash` columns or
  equivalent; permissions that allow only inserts.
- Audit writes inside the same code path as each step, including skips and
  overrides.
- A verification query or command, and evidence it runs.
- Lineage columns on loaded tables (`input_key`, `part_id`).
- Absence: free-text application logs only is no better than 3.

## Scoring anchors

- **0:** no record beyond application logs.
- **5:** an audit table exists, but is mutable, or skips and overrides are
  not recorded.
- **10:** append-only, hash-chained, complete including overrides and skips,
  verified routinely, with row-level lineage.

## Common violations

- Audit gap: a step, override or skip with no record (Critical).
- Records can be updated or deleted by the pipeline's own role (High).
- No chain or equivalent integrity check (High in regulated settings, else
  Medium).
- Chain never verified (Medium).
- No row-to-input lineage (High where traceability is required).

## Example

```sql
CREATE TABLE audit.audit_chain (
    seq        bigserial PRIMARY KEY,
    at         timestamptz NOT NULL DEFAULT now(),
    actor      text NOT NULL,
    step       text NOT NULL,
    detail     jsonb NOT NULL,
    prev_hash  text NOT NULL,
    hash       text NOT NULL
);

-- verification: every record's hash matches its content and its predecessor
SELECT a.seq
FROM audit.audit_chain a
LEFT JOIN audit.audit_chain p ON p.seq = a.seq - 1
WHERE a.hash <> encode(
        sha256((coalesce(p.hash, '') || a.actor || a.step || a.detail::text || a.at::text)::bytea),
        'hex')
   OR (p.seq IS NOT NULL AND a.prev_hash <> p.hash);
```

The query returns the first broken link, if any. An empty result means the
chain verifies.

## Related domains

- [Sample gate and data quality](sample-gate-and-data-quality.md)
- [Identity and idempotency](identity-and-idempotency.md)
- [Licensing and provenance](licensing-and-provenance.md)
