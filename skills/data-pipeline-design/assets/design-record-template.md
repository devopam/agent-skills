<!--
Template for one design record per source or stage, written during Design mode
of data-pipeline-design. Copy to <repo-root>/docs/pipelines/<source>.md (or
wherever the project keeps design docs) and fill each section as its phase
completes. Replace each <angle-bracket prompt>. Remove this comment when done.
No schema or partitioning decision may be recorded before section 2 is written.
-->

# Design record: <source or stage name>

**Date:** <YYYY-MM-DD>
**Status:** draft | reviewed | built

## 1. Context

- Target store: <store and version>
- Expected volume: <rows and bytes per input; inputs per refresh; total>
- Refresh pattern: <one-off | periodic full | incremental>
- Hardware class: <cores, RAM, disk kinds; does the database share the host?>
- Regulatory or licence constraints: <none, or list>

## 2. Source analysis

- Sample selection method: <how the sample covers time range, variants and largest records>
- Sample size: <rows, inputs>
- Column profile: <table of column, observed type, null rate, notes>
- Key uniqueness: <within an input; across inputs>
- Sort order: <and whether it can be relied on>
- Time columns and ranges: <column, min, max, timezone handling>
- Record size distribution: <median, p99, max; outliers>
- Encoding and malformed rows: <issues and rate>
- Query patterns: <common filters, joins, time windows>

## 3. Identity and units of work

- Input key function: <derivation from the path relative to the raw root>
- Part size caps: <row cap, byte cap, and why>
- Part identity: <naming scheme>
- Success markers: <where, and when written>
- Lineage columns: <names>
- Restart test and collision test: <where they live>

## 4. Staging and curated model

- Staging principles: <generous types, raw JSON strategy>
- Curated types and constraints: <per column, with the analysis evidence>
- Parse failures: <where recorded>

## 5. Partitioning

- Time column and granularity: <evidence from section 2>
- Sub-partition column: <and why>
- Isolated inputs or sources: <which, and why>
- Default partition policy: <and the alert on rows landing there>
- Retention and maintenance per partition: <plan>
- Review: <who reviewed, when; no DDL before this>

## 6. Failure policy and resources

- Transient errors and retries: <named errors, attempts, backoff>
- Stop behaviour: <message, server-side cancellation, exit codes>
- Download failures: <list location, retry rule>
- Resource profile: <detection, budget, overrides, how it is printed>
- Contention: <heavy-job lock, queue, temp location>
- Status and heartbeats: <file, fields, stall thresholds, done line>

## 7. Gates, audit and provenance

- Gate rules file: <path>; sample definition: <same as section 2>
- Pass invalidation: <code and rules hashes>
- Skips: <who may approve, where recorded>
- Audit trail: <table or log, chaining, retention, verification schedule>
- Licence vocabulary and per-record storage: <details>
- Provenance fields: <source, retrieval date, version>
- Exclusion rules and their tests: <list>

## 8. Decisions and open questions

- Decisions: <dated list>
- Open questions: <owner and due date>
