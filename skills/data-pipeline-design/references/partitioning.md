# Partitioning

Partitioning is expensive to change after the data is loaded. This domain asks
whether partitions follow time first, then usage, are justified by the
analysis and were reviewed before any DDL.

## The rule

- Partition by a **time column first**.
- Sub-partition by the **column(s) most used in filters**.
- Give **very large inputs or sources their own partition**, so replace,
  purge and analyse stay local.
- Add a **default partition** as a safety net, and alert when it receives
  rows.
- Justify each choice from the source analysis and the query pattern.
- Plan retention and maintenance per partition.
- Write the design up for review **before any DDL**.

## Why it matters

A partition scheme chosen before the data is understood tends to be wrong on
the dimension that matters, and fixing it means rewriting the table. Without
isolation, replacing one large input touches every partition and blocks other
work. Without a default partition, a row outside the planned ranges fails the
whole load.

## Design guidance

Ask for the dominant filters and time windows, the largest sources, retention
requirements and how often one source is replaced or purged. Record in
section 5 of the design record: time column and granularity (with the
analysis evidence for its range), the sub-partition column and why, which
inputs are isolated, the default-partition policy, retention per partition
and the expected partition count. Reject granularity that produces tens of
thousands of partitions, or partitions far smaller than a part.

## Audit: evidence to look for

- `PARTITION BY RANGE`, `LIST` or `HASH` in DDL; what the key is.
- Whether the partition key appears in the common `WHERE` clauses in the
  repo's queries and views.
- A default partition and a check for rows in it.
- Maintenance code that touches one partition (detach, truncate, analyse) vs
  the whole table.
- A design note or review record that predates the DDL.

## Scoring anchors

- **0:** one large unpartitioned table, or partitioning on a column nobody
  filters by.
- **5:** time partitioning exists but no sub-partitioning, no isolation of
  large inputs, no justification.
- **10:** time then usage partitioning, large inputs isolated, default
  partition monitored, justified by analysis, reviewed before DDL.

## Common violations

- Partition key not used in the common filters (High).
- Partitioning chosen before analysis (High — see source analysis).
- No default partition; an out-of-range row aborts a load (Medium).
- Maintenance operates on the whole table (Medium).
- Over-partitioning, with thousands of tiny partitions (Medium).

## Example

```sql
CREATE TABLE curated.events (
    event_id   text        NOT NULL,
    event_time timestamptz NOT NULL,
    tenant_id  text        NOT NULL,
    payload    jsonb
) PARTITION BY RANGE (event_time);

CREATE TABLE curated.events_2025 PARTITION OF curated.events
    FOR VALUES FROM ('2025-01-01') TO ('2026-01-01')
    PARTITION BY LIST (tenant_id);

-- a very large tenant gets its own partition; the rest share one
CREATE TABLE curated.events_2025_large PARTITION OF curated.events_2025
    FOR VALUES IN ('tenant-large');
CREATE TABLE curated.events_2025_rest PARTITION OF curated.events_2025 DEFAULT;

-- safety net for rows outside the planned time ranges
CREATE TABLE curated.events_default PARTITION OF curated.events DEFAULT;
```

## Related domains

- [Source analysis and sampling](source-analysis-and-sampling.md)
- [Staging and typing](staging-and-typing.md)
- [Contention and scheduling](contention-and-scheduling.md)
