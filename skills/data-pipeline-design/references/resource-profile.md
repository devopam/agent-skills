# Resource profile

Parallelism, memory and batch sizes should come from the machine the pipeline
runs on, not from constants someone typed once. This domain asks whether
values are detected, budgeted together and overridable.

## Contents

- [The rule](#the-rule)
- [Why it matters](#why-it-matters)
- [Design guidance](#design-guidance)
- [Audit: evidence to look for](#audit-evidence-to-look-for)
- [Scoring anchors](#scoring-anchors)
- [Common violations](#common-violations)
- [Example](#example)
- [Related domains](#related-domains)

## The rule

- **Detect** physical cores, RAM and disk kind. An unknown disk kind is
  treated as rotational.
- Keep **one memory budget** that covers the OS reserve, the database (shared
  buffers, maintenance memory, per-query work memory) and the pipeline. The
  pipeline and the database never each assume they own the machine.
- Derive from it: workers (cores − 1, capped by memory per worker), I/O
  concurrency (low on rotational disks, high on SSD), batch and part sizes.
- Every value has an **environment override**, and the tool can **print each
  value with its source**: `detected`, `rule` or `env`.
- Compute the profile in a **pure function** so it can be unit-tested.

## Why it matters

Hard-coded worker counts and memory caps are right on one machine. On a
smaller one they cause out-of-memory kills; on a larger one they leave most of
the hardware idle. When the pipeline and the database each size themselves as
if alone, the machine swaps and both slow down.

## Design guidance

Ask for the target hardware class (cores, RAM, disk kinds) and whether the
database shares the machine. Record in section 6 of the design record: the
detection method, the budget table, the rule behind each number, the override
variable names and the command that prints the profile. Include the budget
for at least two hardware classes so reviewers can see how it scales.

| Item | 4 cores / 16 GB | 16 cores / 64 GB | Rule |
|---|---|---|---|
| OS reserve | 2 GB | 4 GB | 12.5% of RAM, min 2 GB, max 8 GB |
| Database share | 6 GB | 24 GB | 40% of RAM after reserve |
| Pipeline share | 8 GB | 36 GB | remainder |
| Workers | 3 | 14 | cores − 1, capped by pipeline share / per-worker memory |
| Part size (bytes) | 64 MB | 256 MB | pipeline share / (workers × 8), clamped |
| I/O concurrency (rotational) | 2 | 4 | low for rotational disks |
| I/O concurrency (SSD) | 8 | 32 | 2× cores on SSD |

## Audit: evidence to look for

- Literals such as `WORKERS = 4`, `memory_limit='8GB'`, `pool_size=10` with no
  override; `max_workers=` with an integer constant.
- Use of `os.cpu_count()` or equivalent, and RAM detection (`psutil`,
  `/proc/meminfo`, `sysctl`).
- A command or log line that prints the effective profile and each value's
  source.
- Database settings applied by the pipeline that ignore the budget.

## Scoring anchors

- **0:** constants everywhere; the pipeline and database both assume the
  whole machine.
- **5:** workers detected but memory caps hard-coded, or detection without
  overrides.
- **10:** detected profile in a pure function, one budget, overrides, each
  value printed with its source, tested.

## Common violations

- Hard-coded worker count or memory cap (Medium; High if it has caused
  out-of-memory kills).
- No shared budget between pipeline and database (High on a shared host).
- Disk kind assumed SSD without detection (Medium).
- No override mechanism (Medium).
- Profile not printed, so nobody can see what a run used (Low).

## Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Hardware:
    cores: int
    ram_gb: float
    rotational: bool


def compute_profile(hw: Hardware, overrides: dict[str, int]) -> dict[str, tuple[int, str]]:
    """Return {name: (value, source)}; source is 'rule' or 'env'."""
    reserve = min(max(hw.ram_gb * 0.125, 2), 8)
    db_gb = (hw.ram_gb - reserve) * 0.40
    pipeline_gb = hw.ram_gb - reserve - db_gb
    rules = {
        "workers": max(1, min(hw.cores - 1, int(pipeline_gb / 2))),
        "io_concurrency": 2 if hw.rotational else min(32, hw.cores * 2),
        "database_memory_gb": int(db_gb),
    }
    return {k: (overrides[k], "env") if k in overrides else (v, "rule") for k, v in rules.items()}
```

## Related domains

- [Contention and scheduling](contention-and-scheduling.md)
- [Bounded units and resume](bounded-units-and-resume.md)
- [Observability and run status](observability-and-run-status.md)
