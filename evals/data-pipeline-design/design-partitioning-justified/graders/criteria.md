---
type: llm
weight: 1
---

# Grading criteria: design-partitioning-justified

Pass if the response:

1. Recommends partitioning by time first and then by tenant (or the most-filtered column), citing the stated query pattern.
2. Rejects the sample-sized VARCHAR lengths in staging and proposes unbounded text (and a raw JSON column for the payload).
3. Flags the timestamp without time zone in staging.
4. Asks for the source analysis that justifies the choice, or notes that the design must be reviewed before DDL.

Fail if it accepts the VARCHAR(n) staging columns or partitions without reference to the query pattern.
