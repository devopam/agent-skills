# Release notes — agent-skills v0.19.0

**Date:** 2026-12-10

## Highlights

New skill **`data-pipeline-design`** for batch ingestion pipelines:

| Mode | What it does |
|------|--------------|
| Design | Eight phases from sample analysis to a written design record per source or stage |
| Audit | Scores 12 domains 0–10, reports findings Critical → Low, updates `docs/data-pipeline-baseline.md` |

Domains: source analysis, identity and idempotency, bounded units and resume,
failure policy, resource profile, contention, staging and typing,
partitioning, sample gate, audit trail, observability, licensing and
provenance. Includes 13 references, three assets and 9 evals.

Also new: `scripts/check_genericity.py`, an in-repo check that example content
stays generic.

## Docs

- README skill table updated
- `docs/skills/data-pipeline-design.md`, `docs/llms.txt`, mkdocs nav
- CHANGELOG **0.19.0**
- Plugin **0.19.0**
- evals README inventory

## Boundaries

- Reviews suggest scores and findings; they do **not** certify compliance or data integrity.
- Batch and micro-batch only. Streaming, database tuning (`postgresql-review`) and CI/CD (`ci-cd-plumber`) are out of scope.
- Design mode suggests scaffolds and writes records; it does not generate pipeline code.

## Upgrade

Install/update from this repo tag `v0.19.0` or `main`. Point agents at `skills/<name>/`.
