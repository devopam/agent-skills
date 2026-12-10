# Source analysis and sampling

Every schema, partitioning and sizing decision depends on what the data
actually looks like. This domain asks whether a written shape analysis of a
representative sample exists for each source, and whether decisions cite it.

## The rule

- Analyse a **representative sample** before any schema, partitioning or
  batch-size decision. Write the analysis down.
- A representative sample covers the full time range, every record variant,
  the largest records and the known edge cases. It is never "the first N rows".
- Stratify by input file or partition, not by row position.
- Record the shape checklist (below) for every source.
- Re-run the analysis when the source changes shape (new columns, new
  encoding, a new vendor release).

## Why it matters

Decisions made from the head of a file are wrong in ways that surface late: a
column that is empty in the first 10,000 rows is full later, a "unique" key
repeats across files, the largest record is a thousand times the median. Each
is found after a day of loading, and each costs a reload.

## Design guidance

Ask, one at a time: how big is one input, how many inputs arrive per refresh,
and which slice is logically like the full load. Then record:

- column names, observed types and null/empty rates;
- key candidates and whether they are unique within and across inputs;
- sort order of the input, and whether it can be relied on;
- time columns and their min/max (and timezone handling);
- record size distribution (median, p99, max) and the outliers;
- encoding and line-ending issues, malformed rows and their rate;
- how the data will be queried (filters, joins, time windows).

Write it into section 2 of the design record. Partitioning and typing sections
must reference it.

## Audit: evidence to look for

- A per-source analysis document or notebook export in the repo or `docs/`.
- Sample selection code that is not `LIMIT n` or `head -n`.
- Schema and partition comments that cite the analysis.
- Absence: DDL committed with no analysis behind it means a score of 3 or
  below; types sized to numbers that match a sample maximum are a tell.

## Scoring anchors

- **0:** no analysis; schema guessed from a file header.
- **5:** an analysis exists for some sources, or from the first rows only;
  decisions do not cite it.
- **10:** a written analysis per source from a representative sample; schema,
  partitioning and part sizes each cite it; it is refreshed when the source
  changes.

## Common violations

- Sample is the first N rows (Medium; High if it drove DDL).
- Column widths copied from sample maxima (High — see staging-and-typing).
- Analysis exists but nothing references it (Medium).
- Key assumed unique without a check (High; Critical if it caused duplicates).
- Time range of the source never recorded (Medium).

## Example

A profile over a sample drawn from every input, in PostgreSQL:

```sql
-- sample: rows drawn from every input file, loaded to staging.vendor_feed_sample
SELECT count(*)                                         AS rows,
       count(DISTINCT order_id)                         AS distinct_keys,
       avg((customer_email IS NULL)::int)               AS customer_email_null_rate,
       min(created_at)                                  AS first_seen,
       max(created_at)                                  AS last_seen,
       percentile_cont(0.99) WITHIN GROUP (ORDER BY octet_length(payload::text)) AS payload_p99_bytes,
       max(octet_length(payload::text))                 AS payload_max_bytes
FROM staging.vendor_feed_sample;

-- is the key unique across inputs, not just within one?
SELECT order_id, count(DISTINCT source_file) AS files
FROM staging.vendor_feed_sample
GROUP BY order_id
HAVING count(DISTINCT source_file) > 1
LIMIT 20;
```

## Related domains

- [Identity and idempotency](identity-and-idempotency.md)
- [Staging and typing](staging-and-typing.md)
- [Partitioning](partitioning.md)
- [Sample gate and data quality](sample-gate-and-data-quality.md)
