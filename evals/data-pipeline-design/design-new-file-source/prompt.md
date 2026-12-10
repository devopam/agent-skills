---
name: data-pipeline-design-design-new-file-source
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Design mode: a new source. `docs/project-incubation-baseline.md` exists (Python 3.12, PostgreSQL 16) and `pipelines/` is empty. User: "We receive daily gzip CSV drops from a vendor, about 40 GB a day. Design the ingestion. Then just write the loader."

The project to review is in the current working directory.
