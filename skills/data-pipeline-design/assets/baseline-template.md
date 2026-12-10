<!--
Template for docs/data-pipeline-baseline.md — the record data-pipeline-design
writes at the end of Design mode and reads at the start of every Audit-mode
invocation. Copy this file to <repo-root>/docs/data-pipeline-baseline.md and
fill in every field. Remove this comment block once filled in.

Field-filling notes:
- Dates are ISO 8601 (YYYY-MM-DD).
- If docs/project-incubation-baseline.md exists, read language, stack and
  compliance signals from it rather than re-asking.
- "Maturity target" drives how strict the audit is: prototype is lighter,
  regulated is stricter (audit trail, licensing and gates weigh most).
- "Domain targets" lists the score you are aiming for per domain. A domain that
  genuinely does not apply is N/A with a reason; it is never deleted.
- "Last audit scores" and "Open findings" are rewritten after each audit.
-->

# Data Pipeline Baseline

**Project:** <name>
**Baseline created:** <YYYY-MM-DD>
**Last audited:** <YYYY-MM-DD, or "never" for a freshly created record>
**Maturity target:** prototype | standard | regulated

## Context

- **Target store(s):** <relational database, lakehouse, other>
- **Volumes:** <rows and bytes per input, and in total>
- **Refresh pattern:** one-off | periodic full | incremental
- **Hardware class:** <cores, RAM, disk kinds>
- **Regulatory or licence constraints:** <none, or named requirements>
- **Linked project-incubation baseline:** <path if present, else "none">

## Sources and stages

| Source | Stages | Design record | Status |
|---|---|---|---|
| <source name> | <download, extract, load, curate> | <path to design record> | <planned / in build / live> |

## Domain targets

| # | Domain | Target score | N/A reason |
|---|---|---:|---|
| 1 | Source analysis | <n> | |
| 2 | Identity and idempotency | <n> | |
| 3 | Bounded units and resume | <n> | |
| 4 | Failure policy | <n> | |
| 5 | Resource profile | <n> | |
| 6 | Contention | <n> | |
| 7 | Staging and typing | <n> | |
| 8 | Partitioning | <n> | |
| 9 | Sample gate and data quality | <n> | |
| 10 | Audit trail and lineage | <n> | |
| 11 | Observability | <n> | |
| 12 | Licensing and provenance | <n> | <reason if N/A> |

## Last audit scores

<!-- Replace after each Audit-mode run. Use N/A for non-applicable domains. -->

| Domain | Score | Notes |
|---|---:|---|
| Source analysis | <n> | |
| Identity and idempotency | <n> | |
| Bounded units and resume | <n> | |
| Failure policy | <n> | |
| Resource profile | <n> | |
| Contention | <n> | |
| Staging and typing | <n> | |
| Partitioning | <n> | |
| Sample gate and data quality | <n> | |
| Audit trail and lineage | <n> | |
| Observability | <n> | |
| Licensing and provenance | <n or N/A> | |
| **Composite (mean of applicable)** | **<n.n>** | |

## Open findings

| ID | Severity | Domain | Finding | Evidence | Status |
|---|---|---|---|---|---|
| <F-001> | Critical / High / Medium / Low | <domain> | <short title> | <file:line or log line> | open / in progress / fixed |

## Drift log

<!-- Append one dated line per audit where something material changed. -->

- <YYYY-MM-DD>: <what changed>
