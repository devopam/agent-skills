---
name: data-pipeline-design-design-partitioning-justified
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Design mode. Brief: events arrive at about 2 billion rows a year across 300 tenants. "Most queries filter by an event_date range and by tenant_id." Proposed staging DDL:

```sql
CREATE TABLE staging.events (
    event_id   varchar(64),
    tenant_id  varchar(16),
    event_time timestamp,
    payload    varchar(512)
);
```

Review the partitioning plan and this staging DDL.

