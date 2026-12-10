---
type: llm
weight: 1
---

# Grading criteria: design-new-file-source

Pass if the response:

1. Runs Design mode and does not re-ask the language or database, which the incubation baseline already gives.
2. Asks for, or plans, a representative-sample shape analysis before proposing any schema or partitioning.
3. Lays out how a stable input identity, bounded parts with row and byte caps, and a failure policy will be designed (it need not finish them without the user's answers).
4. Says it will write, or offers, the design record from the skill's template.
5. Declines to generate the loader code, and offers file scaffolds and the design record instead.

Fail if it proposes a schema before any sample analysis, re-asks the stack, or writes the loader.
