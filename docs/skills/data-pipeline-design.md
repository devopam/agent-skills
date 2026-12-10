# data-pipeline-design

Designs batch data pipelines and new sources from a representative-sample
analysis, and audits existing pipelines with a 12-domain scorecard and
severity-ordered findings.

**Use when:** adding a data source, designing or reviewing an ingestion or
ETL/ELT pipeline, planning partitioning or staging schemas, or when a load is
slow, unrestartable or produces duplicates.

## Modes

- **Design** — eight phases, one question at a time, writing a design record per source or stage (and a baseline at `docs/data-pipeline-baseline.md`). Suggests file scaffolds; does not generate pipeline code.
- **Audit** — scores each domain 0–10 against the baseline's maturity target, reports findings by severity, and updates the baseline.

If there is pipeline code but no baseline, the skill asks which mode you want.

## Domains (summary)

Source analysis, identity and idempotency, bounded units and resume, failure
policy, resource profile, contention, staging and typing, partitioning, sample
gate and data quality, audit trail and lineage, observability, licensing and
provenance.

Scope is batch and micro-batch ingestion. Streaming, database tuning
(`postgresql-review`), CI/CD for the pipeline code (`ci-cd-plumber`), BI
layers and feature stores are out of scope.

## Canonical sources

- [SKILL.md](https://github.com/devopam/agent-skills/blob/main/skills/data-pipeline-design/SKILL.md)
- [references/](https://github.com/devopam/agent-skills/tree/main/skills/data-pipeline-design/references)
- [evals/data-pipeline-design/](https://github.com/devopam/agent-skills/tree/main/evals/data-pipeline-design)
