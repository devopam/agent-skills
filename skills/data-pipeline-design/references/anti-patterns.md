# Anti-patterns

Common ways batch pipelines go wrong, with the domain each belongs to and the
usual severity. Use it to recognise a finding quickly, then read the domain
reference for the full scoring guidance.

## Contents

- [One giant transaction per input](#one-giant-transaction-per-input)
- [Log-and-continue in a loader](#log-and-continue-in-a-loader)
- [Hard-coded worker counts and memory caps](#hard-coded-worker-counts-and-memory-caps)
- [Parallel heavy jobs on one rotational disk](#parallel-heavy-jobs-on-one-rotational-disk)
- [Spill on the data disk](#spill-on-the-data-disk)
- [Schema sized from a sample](#schema-sized-from-a-sample)
- [Partitioning chosen before analysis](#partitioning-chosen-before-analysis)
- [Absolute paths or bare file names as identity](#absolute-paths-or-bare-file-names-as-identity)
- [No restart test](#no-restart-test)
- [Status inferred from a process exit code alone](#status-inferred-from-a-process-exit-code-alone)
- [Unaudited overrides](#unaudited-overrides)
- [Licence decided per source but not stored per record](#licence-decided-per-source-but-not-stored-per-record)
- [Plain-append loads](#plain-append-loads)

### One giant transaction per input

**Looks like:** `BEGIN`, loop over every row of a large file, `COMMIT` at the end.
**Why it hurts:** a failure near the end loses the whole run; long transactions hold locks and bloat.
**Domain:** [Bounded units and resume](bounded-units-and-resume.md)
**Usual severity:** High
**Fix:** split into parts capped by rows and bytes; one transaction per part.

### Log-and-continue in a loader

**Looks like:** `except Exception: logger.error(...)` inside the load loop, then the next file.
**Why it hurts:** the table silently misses data and the run looks green.
**Domain:** [Failure policy](failure-policy.md)
**Usual severity:** High (Critical if rows are lost with no record)
**Fix:** bounded retries for named transient errors, then stop naming the unit.

### Hard-coded worker counts and memory caps

**Looks like:** `WORKERS = 4`, `memory_limit = "8GB"` committed in code.
**Why it hurts:** out-of-memory on small machines, idle hardware on big ones.
**Domain:** [Resource profile](resource-profile.md)
**Usual severity:** Medium
**Fix:** detect hardware, compute one budget, keep environment overrides.

### Parallel heavy jobs on one rotational disk

**Looks like:** two loads or index builds started at once against the same storage.
**Why it hurts:** the disk thrashes; both are slower than running in sequence.
**Domain:** [Contention and scheduling](contention-and-scheduling.md)
**Usual severity:** High
**Fix:** a heavy-job lock and queue; one heavy job at a time.

### Spill on the data disk

**Looks like:** temp or sort spill directories on the same volume as table data.
**Why it hurts:** spill competes with the load that produces it.
**Domain:** [Contention and scheduling](contention-and-scheduling.md)
**Usual severity:** Medium
**Fix:** point temp and spill at the fastest local disk.

### Schema sized from a sample

**Looks like:** `VARCHAR(64)` because the longest sample value was 51 characters.
**Why it hurts:** the first longer value fails a part, hours into a full run.
**Domain:** [Staging and typing](staging-and-typing.md)
**Usual severity:** High
**Fix:** unbounded text and wide numerics in staging; tighten in curated from the analysis.

### Partitioning chosen before analysis

**Looks like:** a partition scheme in the first DDL commit, with no analysis document.
**Why it hurts:** the key rarely matches how data is queried; changing it means rewriting the table.
**Domain:** [Partitioning](partitioning.md)
**Usual severity:** High
**Fix:** write the shape analysis first; review the partition design before DDL.

### Absolute paths or bare file names as identity

**Looks like:** markers keyed on `/incoming/file.csv` or on `file.csv` alone.
**Why it hurts:** moving the data breaks identity; same-named files in different folders collide.
**Domain:** [Identity and idempotency](identity-and-idempotency.md)
**Usual severity:** High (Critical if data is dropped or doubled)
**Fix:** key on the path relative to the raw root; add a collision test.

### No restart test

**Looks like:** resume logic that has never been exercised by killing a run.
**Why it hurts:** the first real failure is also the first test of recovery.
**Domain:** [Bounded units and resume](bounded-units-and-resume.md)
**Usual severity:** Medium
**Fix:** a test that interrupts a load mid-way and checks the final rows match an uninterrupted run.

### Status inferred from a process exit code alone

**Looks like:** a wrapper that reports success when no error line was seen or the exit code was 0.
**Why it hurts:** a killed process can look like success.
**Domain:** [Observability and run status](observability-and-run-status.md)
**Usual severity:** High
**Fix:** an explicit done line and a status file; the wrapper requires both.

### Unaudited overrides

**Looks like:** `--skip-gate` or an environment override that changes behaviour and leaves no record.
**Why it hurts:** the audit trail has holes exactly where decisions were made.
**Domain:** [Audit trail and lineage](audit-trail-and-lineage.md)
**Usual severity:** Critical in regulated settings, otherwise High
**Fix:** every override and skip writes a reasoned audit record.

### Licence decided per source but not stored per record

**Looks like:** a document listing licences per vendor, no licence column in the data.
**Why it hurts:** once rows merge, exclusions cannot be enforced or proved.
**Domain:** [Licensing and provenance](licensing-and-provenance.md)
**Usual severity:** High
**Fix:** per-record licence from a controlled vocabulary, with tested exclusion filters.

### Plain-append loads

**Looks like:** `INSERT` of an input's rows with no delete or merge for its key.
**Why it hurts:** every re-run duplicates rows.
**Domain:** [Identity and idempotency](identity-and-idempotency.md)
**Usual severity:** Critical
**Fix:** replace-by-key in one transaction, plus a re-run test.
