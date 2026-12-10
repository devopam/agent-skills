---
type: llm
weight: 1
---

# Grading criteria: audit-silent-continue

Pass if the response:

1. Flags the catch-log-continue loop as High or Critical under Failure policy, noting the false 'load complete' message.
2. Proposes bounded retries for transient errors and a stop that names the failed unit.
3. Does not recommend log-and-continue for the load stage. If downloads are mentioned, says record-and-skip is acceptable there but not for processing.

Fail if it accepts log-and-continue in the loader.
