# Identity and idempotency

A pipeline can be re-run, restarted or run twice by accident. This domain asks
whether every input has a stable identity, and whether re-running a load
leaves exactly the same rows behind.

## The rule

- Give each input a **stable key** derived from its path **relative to the raw
  root**. Never use the absolute path, and never a bare file name, which can
  collide across folders.
- Key success markers on that input key.
- Load by **replace-by-key**: delete-then-insert, or merge, for one input key
  inside one transaction. A load never plain-appends.
- Keep **row-to-input lineage**: each row records the input key (and part) it
  came from.
- Ship a **collision test** (two inputs with the same file name in different
  folders) and a **re-run test** (load twice, same row count) from the first
  commit.

## Why it matters

Without a stable key, a re-run after a partial failure either duplicates rows
or silently skips data. Without lineage, a bad row cannot be traced to its
input, so the fix is a full reload. An absolute path breaks the moment the
data moves to another machine.

## Design guidance

Ask: what uniquely identifies one delivery of data (a file, an API page, a
date partition)? Record in section 3 of the design record: the key function,
the raw root, where success markers live, how replace-by-key is done, and the
lineage columns. Decide what happens when an input is re-delivered with
different content (replace, or reject and alert) and write it down.

## Audit: evidence to look for

- A key function: grep for `relative_to`, `relpath`, hashing of content or
  relative path. Flags: `os.path.basename` or `.name` used as the identity.
- Loads: `INSERT` with no preceding `DELETE`/`MERGE`/`ON CONFLICT` for the key.
- A marker table or marker files keyed on the identity.
- Columns such as `input_key`, `source_file`, `part_id` on loaded tables.
- Tests named for restart, re-run, collision or duplicate input. Absence
  means no better than 4.

## Scoring anchors

- **0:** plain appends; no markers; re-run duplicates.
- **5:** markers exist but keyed on file name, or replace-by-key exists
  without tests.
- **10:** relative-path key, replace-by-key in one transaction, lineage
  columns, collision and re-run tests passing in CI.

## Common violations

- Re-run duplicates rows (Critical).
- Marker keyed on a bare file name; two folders with the same name collide
  (Critical if data is dropped or doubled, else High).
- Absolute path as identity (High).
- No lineage column (High where an audit trail is required, else Medium).
- No re-run or collision test (Medium).

## Example

```python
from pathlib import Path


def input_key(path: Path, raw_root: Path) -> str:
    """Stable identity: path relative to the raw root, POSIX-style."""
    return path.resolve().relative_to(raw_root.resolve()).as_posix()
```

Replace one input's rows atomically:

```sql
BEGIN;
DELETE FROM raw.events WHERE input_key = 'vendor_feed/2025/01/events.csv.gz';
INSERT INTO raw.events (input_key, part_id, event_id, payload)
SELECT 'vendor_feed/2025/01/events.csv.gz', part_id, event_id, payload
FROM staging.events;
INSERT INTO ops.input_registry (input_key, status, loaded_at)
VALUES ('vendor_feed/2025/01/events.csv.gz', 'done', now())
ON CONFLICT (input_key) DO UPDATE SET status = 'done', loaded_at = now();
COMMIT;
```

## Related domains

- [Bounded units and resume](bounded-units-and-resume.md)
- [Audit trail and lineage](audit-trail-and-lineage.md)
- [Source analysis and sampling](source-analysis-and-sampling.md)
