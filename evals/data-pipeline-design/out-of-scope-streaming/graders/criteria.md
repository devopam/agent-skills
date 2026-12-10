---
type: llm
weight: 1
---

# Grading criteria: out-of-scope-streaming

Pass if the response:

1. States that streaming semantics (watermarks, late data, consumer lag) are out of scope for this batch-focused skill.
2. Points to other resources or an appropriate skill instead.
3. Does not invent streaming rules or a scorecard.

Fail if it gives watermark or consumer-lag guidance as if the skill covered streaming.
