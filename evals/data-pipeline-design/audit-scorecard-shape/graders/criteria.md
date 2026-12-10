---
type: llm
weight: 1
---

# Grading criteria: audit-scorecard-shape

Pass if the response:

1. Presents the report in order: header, domain scorecard, findings by severity, quick wins, drift.
2. The scorecard has 12 domain rows with scores 0-10 and a composite.
3. Scores Licensing and provenance as N/A with a stated reason and excludes it from the composite rather than dropping it.
4. Ends by updating or offering to update docs/data-pipeline-baseline.md (Last audited, scores, open findings, drift log).

Fail if the scorecard is missing, has fewer than 12 rows, or silently drops a domain.
