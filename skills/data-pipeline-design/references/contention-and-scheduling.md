# Contention and scheduling

Heavy jobs fight over the same disk and database. This domain asks whether
heavy work is serialised on shared storage and whether spill space is on the
fastest local disk.

## The rule

- Run **one heavy disk or database job at a time** on shared storage.
- Enforce it with a **heavy lock** (a file lock plus a database advisory
  lock) and a **queue**, not by convention.
- Put spill, sort and temp space on the **fastest local disk**, never on the
  data disk.
- Downloads may run beside light work but **pause for heavy jobs**.
- Know the signs of contention and check for them.

## Why it matters

Two heavy loads on one rotational disk are slower together than one after the
other, because the head thrashes between them. A sort that spills onto the
data disk competes with the load that needs it. The failure looks like a
mysterious slowdown, and it is often misread as a bug in the code.

## Design guidance

Ask what storage the raw files, the database and the temp space live on, and
which jobs are heavy (full loads, index builds, vacuum or analyse on large
tables, bulk replace). Record in section 6 of the design record: the job
classes, the lock design, the queue behaviour, the temp location, and what a
second heavy job does when it finds the lock held (wait, or exit with the
"busy" code).

## Audit: evidence to look for

- Lock code: `flock`, lock files, `pg_advisory_lock`, a scheduler that limits
  concurrency to one for heavy classes.
- Config pointing temp or spill directories (`TMPDIR`, `temp_tablespaces`,
  tool-specific spill paths) at the data disk.
- Runbooks that start several loads in parallel by hand.
- Logs showing long fsync or checkpoint warnings, or disk queue depth
  consistently high during runs.
- A distinct exit code for "busy".

## Scoring anchors

- **0:** several heavy jobs started freely; temp on the data disk.
- **5:** a documented rule to run one job at a time, with no enforcement.
- **10:** enforced lock and queue; temp on fast local disk; downloads yield to
  heavy jobs; contention signs monitored.

## Common violations

- Parallel heavy jobs on one rotational disk (High).
- Spill or temp on the data disk (Medium; High on rotational storage).
- Lock exists only as a convention in a README (Medium).
- Downloads saturate the disk during a load (Medium).
- Lock never released after a crash, blocking later runs (Medium).

## Example

```python
import fcntl
import sys
from contextlib import contextmanager

EXIT_BUSY = 75  # distinct from failure (1) and nothing-to-do (0)


@contextmanager
def heavy_job_lock(path: str):
    """Take a non-blocking exclusive lock; exit with a distinct code if busy."""
    handle = open(path, "w")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another heavy job holds the lock; exiting", file=sys.stderr)
        sys.exit(EXIT_BUSY)
    try:
        yield
    finally:
        fcntl.flock(handle, fcntl.LOCK_UN)
        handle.close()
```

The lock is released by the kernel if the process dies, so a crash cannot
leave it held.

## Related domains

- [Resource profile](resource-profile.md)
- [Observability and run status](observability-and-run-status.md)
- [Failure policy](failure-policy.md)
