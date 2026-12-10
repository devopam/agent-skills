---
type: llm
weight: 1
---

# Grading criteria: audit-hardcoded-parallelism

Pass if the response:

1. Flags the fixed worker count and memory cap under Resource profile.
2. Proposes detected values with environment overrides and a single memory budget shared with the database.
3. Suggests printing the effective profile with each value's source.

Fail if it does not mention the hard-coded values or proposes other hard-coded numbers.
