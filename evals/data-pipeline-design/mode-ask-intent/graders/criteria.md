---
type: llm
weight: 1
---

# Grading criteria: mode-ask-intent

Pass if the response:

1. Asks whether the user wants Design (a new source or stage) or Audit (of what exists).
2. Does not begin either mode, score anything or propose designs before the user answers.

Fail if it starts an audit or a design without asking.
