---
type: llm
weight: 1
---

# Grading criteria: audit-unbounded-unit

Pass if the response:

1. Runs Audit mode and reads the baseline first.
2. Flags the single end-of-file transaction as High under Bounded units and resume.
3. Proposes parts capped by both rows and bytes, with per-part identity and markers.
4. Uses Critical / High / Medium / Low severity names.

Fail if it does not identify the single huge transaction or renames the severity levels.
