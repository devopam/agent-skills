# Observability and run status

Long runs must be inspectable while they run and trustworthy when they end.
This domain asks whether a run reports status and heartbeats, detects stalls,
cancels orphan work on stop and cannot be mistaken for a success when killed.

## The rule

- Write a **status file per run**: stage, unit, counts, rate, last heartbeat.
- **Detect stalls**: no heartbeat for N minutes, with a longer allowance
  during a known long statement.
- **Cancel orphan work on stop**, client side and server side.
- Logs name the **unit and the cause** of every failure.
- Emit an explicit **done line** that a wrapper can check. A killed process
  is never read as success.

## Why it matters

A run that has silently hung looks the same as a run that is working, until
someone notices hours later. A process that was killed leaves no failure
message; a wrapper that only checks "no error line" calls it a success.
Orphaned database statements keep running after the client is gone and hold
locks.

## Design guidance

Ask who watches runs and how (a person, a scheduler, a dashboard). Record in
section 6 or 7 of the design record: the status file location and fields, the
heartbeat interval, stall thresholds and exceptions, the done-line format,
and how a stop cancels server-side work. Prefer one status format across all
stages.

## Audit: evidence to look for

- A status writer updated on a timer or per part; its last-modified time is
  compared against a threshold somewhere.
- Signal handlers (`SIGTERM`, `SIGINT`) that cancel statements; use of
  `pg_cancel_backend`/`pg_terminate_backend` or driver cancel.
- Wrapper scripts that decide success from the exit code alone.
- A final log line such as `DONE stage=… units=…` and a check for it.
- Log lines lacking the unit identifier.

## Scoring anchors

- **0:** unstructured logs; success inferred from the absence of errors.
- **5:** logs name units and a status file exists, but no stall detection or
  no cancellation on stop.
- **10:** status with heartbeats, stall detection, cancel on stop, explicit
  done line verified by the wrapper.

## Common violations

- Success inferred from exit code alone (High).
- No stall detection on multi-hour runs (Medium).
- Orphan statements continue after stop (Medium; High if they hold locks
  that block the next run).
- Failure logs without unit or cause (Medium).
- Status file never refreshed, so it lies after a crash (Medium).

## Example

```python
import json
import time
from pathlib import Path


def write_status(path: Path, **fields) -> None:
    fields["heartbeat"] = time.time()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(fields))
    tmp.replace(path)  # atomic


def is_stalled(path: Path, max_silence_s: float, long_statement: bool = False) -> bool:
    status = json.loads(path.read_text())
    limit = max_silence_s * (6 if long_statement else 1)
    return time.time() - status["heartbeat"] > limit
```

Status document:

```json
{"stage": "load", "unit": "vendor_feed/2025/01/events.csv.gz__part00007",
 "rows": 1400000, "rate_rows_s": 18000, "heartbeat": 1767600000.0}
```

## Related domains

- [Failure policy](failure-policy.md)
- [Contention and scheduling](contention-and-scheduling.md)
- [Audit trail and lineage](audit-trail-and-lineage.md)
