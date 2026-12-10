---
type: llm
weight: 1
---

# Grading criteria: audit-no-idempotency

Pass if the response:

1. Flags duplicate rows on re-run (plain append, no replace-by-key) as Critical under Identity and idempotency.
2. Flags the bare file name as identity, and the risk of two same-named files in different folders colliding.
3. Proposes an input key from the path relative to the raw root, replace-by-key in one transaction, and re-run and collision tests.

Fail if it rates duplicate rows below Critical or misses the file-name collision.
