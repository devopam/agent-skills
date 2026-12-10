# Failure policy

Different stages fail differently, and each deserves a deliberate policy. This
domain asks whether processing fails fast, whether downloads record and carry
on, and whether nothing is ever silently skipped.

## The rule

- **Processing stages** (extract, transform, load) **fail fast**: bounded
  retries with backoff for transient errors only, then stop with a clear
  message naming the unit. A re-run resumes at the failed part.
- **Downloads** record the failed file in a failures list, continue, and retry
  later.
- Never "log and continue" in processing.
- Stopping means cancelling the server-side statement too, not just exiting
  the client.
- Exit codes distinguish **failed**, **nothing to do** and **done**.

## Why it matters

A loader that logs an error and moves on produces a table that is missing
data and a run that looks green. The gap is found weeks later by someone
querying the result. Fail-fast turns a silent data hole into a loud, cheap
restart. Downloads are different: one flaky file should not block a thousand
healthy ones, and the list of failures is the retry queue.

## Design guidance

Ask which errors are transient (connection reset, lock timeout, rate limit)
and which are permanent (parse error, constraint violation). Record in
section 6 of the design record: the transient list, the retry count and
backoff, what a stop looks like in the logs, exit codes, the download failure
list location and its retry rule.

## Audit: evidence to look for

- `except Exception:` followed by a log call and no re-raise inside a loader.
- Retry decorators that retry everything, or retry without a bound.
- A failures list or table for downloads, and a retry command.
- Exit-code handling in wrapper scripts; `|| true` after a pipeline step.
- Cancellation on stop: signal handlers, statement timeouts, a cancel call
  against the database backend.

## Scoring anchors

- **0:** errors swallowed everywhere; success reported regardless.
- **5:** fail-fast in the loader but retries are unbounded or indiscriminate;
  downloads fail the whole run.
- **10:** bounded retries for named transient errors only; clear stop
  messages; downloads record and retry; distinct exit codes; server-side
  cancellation on stop.

## Common violations

- Log-and-continue in a loader (High; Critical if data is lost without a
  record).
- Retry on every exception (Medium; High if it re-runs a non-idempotent
  step).
- Download failure aborts the entire download run (Medium).
- Exit code 0 on failure, or `|| true` on a load step (High).
- Client exits but the server statement keeps running (Medium).

## Example

```python
import time

TRANSIENT = (ConnectionResetError, TimeoutError)
BACKOFF_SECONDS = (30, 60, 120)


def with_retries(fn, unit: str):
    """Retry only named transient errors, 3 attempts; then fail loudly."""
    for attempt, delay in enumerate(BACKOFF_SECONDS, start=1):
        try:
            return fn()
        except TRANSIENT as exc:
            if attempt == len(BACKOFF_SECONDS):
                raise RuntimeError(f"unit {unit}: gave up after {attempt} attempts: {exc}") from exc
            time.sleep(delay)
```

Anything not in `TRANSIENT` propagates on the first failure.

## Related domains

- [Bounded units and resume](bounded-units-and-resume.md)
- [Observability and run status](observability-and-run-status.md)
- [Audit trail and lineage](audit-trail-and-lineage.md)
