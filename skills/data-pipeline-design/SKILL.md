---
name: data-pipeline-design
description: Designs batch data pipelines and new sources from a representative-sample analysis, and audits existing pipelines across twelve scored domains — identity, bounded restartable units, fail-fast policy, hardware-sized parallelism, partitioning, data-quality gates, audit trail and licensing. Use when adding a data source, designing or reviewing an ingestion/ETL/ELT pipeline, planning partitioning or staging schemas, or when a load is slow, unrestartable or produces duplicates.
---

# Data Pipeline Design

Helps design a new batch data pipeline (or a new source or stage in an
existing one) and audits an existing pipeline against a set of operating
practices: bounded units of work, fail fast and resume, parallelism sized to
the machine, analysis before modelling, and an audit trail a regulated
environment can trust. The rules are stack-agnostic; examples in the
references use generic Python and PostgreSQL SQL with invented names.

Scope: **batch and micro-batch ingestion** — file and API sources, raw /
staging / curated layers, loads into a relational database or lakehouse, the
downloads that feed them and the run tooling around them. Out of scope:
streaming, database tuning, CI/CD for the pipeline's own code, BI layers and
feature stores (see [Out of scope](#out-of-scope)).

Ask questions one at a time, in plain text. Do not assume any specific
interactive tool exists — this skill must behave identically on any
agentskills.io-compliant client. When `docs/project-incubation-baseline.md`
is present, read it for language, stack and compliance signals and do not
re-ask what it already answers.

## Detecting which mode applies

Check the repo for:

1. A baseline record at `docs/data-pipeline-baseline.md`.
2. Pipeline code (loaders, download scripts, transforms, scheduler or
   orchestrator config).

Decision:

- **Baseline exists** → go to [Audit mode](#audit-mode).
- **No baseline, pipeline code present** → ask the user whether they want
  **Design** (for a new source or stage) or **Audit** (of what exists).
  Intent decides, not files. Do not start either until they answer.
- **No pipeline code** → go to [Design mode](#design-mode).

## Design mode

Work through the phases in order, one question at a time. Each phase writes
its section of the design record, a copy of
[`assets/design-record-template.md`](assets/design-record-template.md).

### Phase 1: Context

Ask, one at a time (skip anything already in the project-incubation
baseline): target store; expected volume (rows and bytes per input and in
total); refresh pattern (one-off, periodic full, incremental); hardware class
(cores, RAM, disk kinds, whether the database shares the host); regulatory or
licence constraints.

Writes: `## 1. Context`.

### Phase 2: Source analysis on a representative sample

Read [`references/source-analysis-and-sampling.md`](references/source-analysis-and-sampling.md).
Help the user choose a slice that is logically like the full load: it covers
the time range, the record variants and the largest records, and is not "the
first N rows". Record the shape checklist: column types and null rates, key
uniqueness and sort order, time columns and ranges, record size distribution
and outliers, encoding issues and how the data will be queried.

**No schema or partitioning decision before this section is written.** If the
user has not analysed a sample, ask for one (or offer to design the profile
queries) before continuing.

Writes: `## 2. Source analysis`.

### Phase 3: Identity and units of work

Read [`references/identity-and-idempotency.md`](references/identity-and-idempotency.md)
and [`references/bounded-units-and-resume.md`](references/bounded-units-and-resume.md).
Settle: a stable input key derived from the path relative to the raw root;
part caps by both rows and bytes so one failure costs one part; per-part
identity and success markers; row-to-input lineage; replace-by-key loads. A
restart test and a collision test exist from the first commit.

Writes: `## 3. Identity and units of work`.

### Phase 4: Staging and curated model

Read [`references/staging-and-typing.md`](references/staging-and-typing.md).
Staging uses generous types and keeps raw values; types and constraints
tighten only in curated layers, from the analysis and never from sample
maxima. Parse failures are recorded as data.

Writes: `## 4. Staging and curated model`.

### Phase 5: Partitioning

Read [`references/partitioning.md`](references/partitioning.md). Partition by
a time column first, sub-partition by the columns most used in filters, and
give very large inputs their own partition. Each choice cites Phase 2.
Present the design for review **before any DDL**; partitioning is hard to
change later.

Writes: `## 5. Partitioning`.

### Phase 6: Failure policy and resources

Read [`references/failure-policy.md`](references/failure-policy.md),
[`references/resource-profile.md`](references/resource-profile.md),
[`references/contention-and-scheduling.md`](references/contention-and-scheduling.md)
and [`references/observability-and-run-status.md`](references/observability-and-run-status.md).
Processing stages fail fast: bounded retries for transient errors only, then
stop with a clear message, and a re-run resumes at the failed part. Downloads
record the failed file, continue and retry later. The resource profile is
detected, held in one memory budget with the database, and overridable. One
heavy disk or database job runs at a time on shared storage. Runs write a
status file with heartbeats and a done line.

Writes: `## 6. Failure policy and resources`.

### Phase 7: Gates, audit and provenance

Read [`references/sample-gate-and-data-quality.md`](references/sample-gate-and-data-quality.md),
[`references/audit-trail-and-lineage.md`](references/audit-trail-and-lineage.md)
and [`references/licensing-and-provenance.md`](references/licensing-and-provenance.md).
A sample gate with written rules (start from
[`assets/gate-rules-example.yaml`](assets/gate-rules-example.yaml)) runs before
any full run of a new or changed stage; a skip needs a recorded reason. An
append-only, tamper-evident audit trail records each step, override and skip.
Each record carries its licence; exclusion rules are enforced in code and
tested. Suggest alignment with data-integrity practice; never claim
certification.

Writes: `## 7. Gates, audit and provenance`.

### Phase 8: Write the records

Write the design record (`## 8. Decisions and open questions` included) and,
if none exists, the baseline from
[`assets/baseline-template.md`](assets/baseline-template.md) to
`docs/data-pipeline-baseline.md`. The skill may suggest file scaffolds (names,
layout, what each file contains). **It does not generate the pipeline code.**
If the user asks to "just write the loader", say so, offer the scaffolds and
the design record, and explain that the design decisions come first.

## Audit mode

Read `docs/data-pipeline-baseline.md` first. Score from evidence in code,
configuration, run logs and docs; ask only when the repo cannot answer.
Compare against the baseline's maturity target (prototype is lighter;
regulated is stricter).

### Domains (in order)

1. **Source analysis** — a written shape analysis of a representative sample per source: [`references/source-analysis-and-sampling.md`](references/source-analysis-and-sampling.md)
2. **Identity and idempotency** — stable input key; a re-run never duplicates rows; collision test: [`references/identity-and-idempotency.md`](references/identity-and-idempotency.md)
3. **Bounded units and resume** — no unit too large to redo cheaply; restart at the failed part: [`references/bounded-units-and-resume.md`](references/bounded-units-and-resume.md)
4. **Failure policy** — processing fails fast after bounded retries; downloads record and skip; no silent continue: [`references/failure-policy.md`](references/failure-policy.md)
5. **Resource profile** — no hard-coded workers or memory caps; detected values with overrides; one budget: [`references/resource-profile.md`](references/resource-profile.md)
6. **Contention** — heavy jobs serialised on shared storage; spill on fast local disk: [`references/contention-and-scheduling.md`](references/contention-and-scheduling.md)
7. **Staging and typing** — generous staging types; tightening only in curated layers: [`references/staging-and-typing.md`](references/staging-and-typing.md)
8. **Partitioning** — time first, then usage columns; justified by analysis; large inputs isolated: [`references/partitioning.md`](references/partitioning.md)
9. **Sample gate and data quality** — written rules; gate before full runs; skips audited: [`references/sample-gate-and-data-quality.md`](references/sample-gate-and-data-quality.md)
10. **Audit trail and lineage** — every step recorded; tamper-evident; row-to-input lineage: [`references/audit-trail-and-lineage.md`](references/audit-trail-and-lineage.md)
11. **Observability** — run status with heartbeats; stall detection; orphan work cancelled on stop: [`references/observability-and-run-status.md`](references/observability-and-run-status.md)
12. **Licensing and provenance** — licence per record; exclusion rules enforced and tested: [`references/licensing-and-provenance.md`](references/licensing-and-provenance.md)

Also consult [`references/anti-patterns.md`](references/anti-patterns.md) to
recognise common findings quickly.

### Scoring

Score each domain **0–10** relative to the maturity target in the baseline.

| Score band | Meaning |
|---|---|
| 9–10 | Meets or exceeds expectations for this maturity; only residual polish |
| 7–8 | Solid; clear, bounded gaps |
| 5–6 | Partial; important controls missing or inconsistent |
| 3–4 | Weak; systemic gaps for this maturity |
| 0–2 | Absent or actively harmful patterns |

The **composite** is the mean of the applicable domains (one decimal place).
A domain that genuinely does not apply (for example licensing for purely
internal data) is scored **N/A with its reason in the notes**, excluded from
the composite, and never dropped silently.

### Severity

Use **only** these four levels:

| Level | Meaning |
|---|---|
| Critical | Data loss, duplicate rows, a licence breach or an audit gap |
| High | A failure mode that costs hours of rework (unbounded units, silent continue, no resume) |
| Medium | Throughput or operability |
| Low | Hygiene |

### Report format (required)

Present in this order:

1. **Header** — mode, target, maturity target, audit date, composite score.
2. **Domain scorecard** — a table: Domain | Score | Max (10) | Notes. All 12
   rows; N/A rows carry their reason.
3. **Findings by severity** — Critical, High, Medium, Low. Each finding:
   short title, evidence (`file:line` or a log line), risk, concrete fix.
4. **Quick wins** — low-effort fixes with the biggest effect.
5. **Drift since the last baseline** — what changed since the recorded scores.

This skill suggests scores and findings; it does not certify compliance.
Offer to fix items **individually**; never bulk-apply without consent.

### Close-out (required after every audit)

Whether or not fixes were applied, update `docs/data-pipeline-baseline.md`:

1. **Last audited** date.
2. **Last audit scores** — the domain scores and composite from this run.
3. **Open findings** — the findings as a backlog (ID, severity, domain,
   evidence, status).
4. **Drift log** — one dated line, or "audit only; no material drift".

## Out of scope

| Topic | Go to instead |
|---|---|
| Streaming semantics (watermarks, late data, exactly-once delivery, backpressure, consumer lag) | The streaming platform's documentation; this skill is batch only. State that it is out of scope and invent no streaming rules. |
| Database health and tuning | `postgresql-review` |
| CI/CD for the pipeline's own code | `ci-cd-plumber` |
| BI and semantic layers | A BI or analytics-engineering skill |
| ML feature stores | An ML platform skill |

## Reference files

| File | Covers |
|---|---|
| [`references/source-analysis-and-sampling.md`](references/source-analysis-and-sampling.md) | Representative samples and the shape checklist |
| [`references/identity-and-idempotency.md`](references/identity-and-idempotency.md) | Input keys, replace-by-key, lineage, re-run and collision tests |
| [`references/bounded-units-and-resume.md`](references/bounded-units-and-resume.md) | Row and byte caps, per-part identity, restart |
| [`references/failure-policy.md`](references/failure-policy.md) | Fail fast for processing; record and skip for downloads |
| [`references/resource-profile.md`](references/resource-profile.md) | Detected hardware, one memory budget, overrides |
| [`references/contention-and-scheduling.md`](references/contention-and-scheduling.md) | Heavy-job locks, queue, spill location |
| [`references/staging-and-typing.md`](references/staging-and-typing.md) | Generous staging, tightening in curated layers |
| [`references/partitioning.md`](references/partitioning.md) | Time first, then usage; isolation; default partition |
| [`references/sample-gate-and-data-quality.md`](references/sample-gate-and-data-quality.md) | Written gate rules, hash-bound passes, audited skips |
| [`references/audit-trail-and-lineage.md`](references/audit-trail-and-lineage.md) | Append-only hash-chained audit records |
| [`references/observability-and-run-status.md`](references/observability-and-run-status.md) | Status files, heartbeats, stall detection, done line |
| [`references/licensing-and-provenance.md`](references/licensing-and-provenance.md) | Per-record licence, provenance, enforced exclusions |
| [`references/anti-patterns.md`](references/anti-patterns.md) | Common failure modes and their fixes |
| [`assets/baseline-template.md`](assets/baseline-template.md) | Record structure for `docs/data-pipeline-baseline.md` |
| [`assets/design-record-template.md`](assets/design-record-template.md) | One design record per source or stage |
| [`assets/gate-rules-example.yaml`](assets/gate-rules-example.yaml) | Example sample-gate rules file |

Reference files are loaded on demand. Keep SKILL.md as the router; put depth
in the references.
