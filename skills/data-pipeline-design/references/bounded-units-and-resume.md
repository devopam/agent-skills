# Bounded units and resume

One failure should cost one small unit of work, not a day. This domain asks
whether every input is split into bounded parts, and whether a restart picks
up at the part that failed.

## The rule

- Cap each unit of work by **rows and bytes**. Whichever limit is hit first
  closes the part.
- Each part carries its own identity: `<input_key>__part00001`.
- One part is one transaction and one unit of restart.
- The parent input's success marker is written **after** its last part.
- On restart, skip parts that have markers and remove stale higher-numbered
  parts left by an earlier, differently sized run.
- Size parts in minutes of work, not hours.

## Why it matters

A single unit that runs for a day and fails near the end loses the whole day.
A row cap alone is not enough: a few very wide records can make a "small"
part huge, so the byte cap matters as much as the row cap.

## Design guidance

From the source analysis (record size distribution), pick a row cap and a byte
cap so a part takes a few minutes. Record in section 3 of the design record:
both caps and why, the part naming scheme, where part markers live, the
restart procedure, and what happens to parts if the cap values change between
runs. Ask how long a part takes on the target hardware before fixing the caps.

## Audit: evidence to look for

- A loader that opens one transaction per input file: `BEGIN` before a loop
  over all rows; `COPY` of an entire file in one statement for large inputs.
- Part-splitting code with both a row and a byte limit; configuration keys
  for them with environment overrides.
- Part markers or a part registry; a restart test that kills a run mid-way.
- Run logs where one input takes hours.

## Scoring anchors

- **0:** whole input in one transaction; a failure restarts everything.
- **5:** parts exist with a row cap only, or markers exist but stale parts are
  not cleaned.
- **10:** row and byte caps, per-part identity and markers, clean restart
  tested, parts take minutes.

## Common violations

- One huge transaction per input (High).
- Row cap only; wide records blow the part up (Medium to High).
- Parent marker written before the last part (High — a crash leaves a "done"
  input with missing rows; Critical if rows are lost silently).
- Stale parts from a prior run remain after a re-split (High).
- No restart test (Medium).

## Example

```python
from collections.abc import Iterable, Iterator


def parts(records: Iterable[bytes], max_rows: int, max_bytes: int) -> Iterator[list[bytes]]:
    """Split a record stream into parts capped by rows AND bytes."""
    part: list[bytes] = []
    size = 0
    for rec in records:
        if part and (len(part) >= max_rows or size + len(rec) > max_bytes):
            yield part
            part, size = [], 0
        part.append(rec)
        size += len(rec)
    if part:
        yield part


def part_id(input_key: str, n: int) -> str:
    return f"{input_key}__part{n:05d}"
```

## Related domains

- [Identity and idempotency](identity-and-idempotency.md)
- [Failure policy](failure-policy.md)
- [Resource profile](resource-profile.md)
