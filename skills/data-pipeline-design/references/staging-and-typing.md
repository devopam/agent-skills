# Staging and typing

Raw data is messier than any sample suggests. This domain asks whether staging
keeps raw values in generous types and whether types tighten only in curated
layers, from the analysis.

## The rule

- Staging keeps **raw values** in generous types: unbounded text, wide
  numerics, timestamps with zone, and a raw JSON column when the shape varies.
- **Never size a column from sample maxima.**
- Tighten types, add constraints and enumerations **only in curated layers**,
  and cite the source analysis for each.
- Record **parse failures as data** (a row with the raw value and the reason),
  not as crashes.
- Keep lineage columns (input key, part id) in staging.

## Why it matters

A `VARCHAR(64)` sized from a sample fails on the first longer value, halfway
through a full load. A strict type in staging turns a single bad value into a
failed part. Loading loosely and tightening later keeps the raw record for
debugging and moves the failure to a step where it is cheap to fix.

## Design guidance

Ask which fields are unreliable (free text, vendor codes, dates in mixed
formats). Record in section 4 of the design record: staging DDL principles,
the raw JSON strategy, the curated type for each column with the analysis
evidence behind it, constraints and where parse failures go. Constraints that
depend on a closed set (an enumeration) need evidence that the set is closed
in the full data, not only the sample.

## Audit: evidence to look for

- DDL with `VARCHAR(n)`/`CHAR(n)`/`NUMERIC(p,s)` in staging or raw schemas;
  compare `n` against sample statistics.
- `NOT NULL`, `CHECK` or foreign keys in staging.
- A parse-failures table or file and code that writes to it.
- Curated DDL with comments citing the analysis.
- Loaders that cast on insert with no failure handling.

## Scoring anchors

- **0:** strict, sample-sized types in the first table; any bad value aborts.
- **5:** generous staging types, but no parse-failure handling, or curated
  types not tied to the analysis.
- **10:** generous staging; curated tightening cites the analysis; parse
  failures recorded as data; lineage columns present.

## Common violations

- Column width sized from a sample maximum (High).
- Constraints in staging that reject bad rows at load time (Medium).
- Lossy cast in staging (for example, timestamp without zone) (High if
  information is lost).
- No raw column for variable shapes (Medium).
- Parse failures abort a whole part (Medium).

## Example

```sql
-- staging: generous, raw
CREATE TABLE staging.events (
    input_key  text        NOT NULL,
    part_id    text        NOT NULL,
    event_id   text,
    event_time text,                 -- raw string; parsed downstream
    tenant_id  text,
    amount     numeric,              -- unconstrained precision
    payload    jsonb                 -- the whole record when the shape varies
);

CREATE TABLE ops.parse_failures (
    input_key text, part_id text, column_name text, raw_value text, reason text
);

-- curated: tightened, from the analysis
CREATE TABLE curated.events (
    event_id   text        PRIMARY KEY,
    event_time timestamptz NOT NULL,
    tenant_id  text        NOT NULL,
    amount     numeric(12, 2)
);
```

## Related domains

- [Source analysis and sampling](source-analysis-and-sampling.md)
- [Partitioning](partitioning.md)
- [Sample gate and data quality](sample-gate-and-data-quality.md)
