#!/usr/bin/env bash
set -euo pipefail
mkdir -p 'docs'
cat > 'docs/data-pipeline-baseline.md' <<'EOF_FIXTURE'
# Data Pipeline Baseline

**Project:** fixture-shop
**Baseline created:** 2026-03-01
**Last audited:** never
**Maturity target:** standard

## Context

- **Target store(s):** PostgreSQL 16
- **Volumes:** about 50 GB per refresh
- **Refresh pattern:** periodic full
- **Hardware class:** 8 cores, 32 GB RAM, one rotational data disk
- **Regulatory or licence constraints:** none (internal data only)
- **Linked project-incubation baseline:** none

## Sources and stages

| Source | Stages | Design record | Status |
|---|---|---|---|
| vendor_feed | download, load | none | live |

## Domain targets

All twelve domains targeted at 7 except Licensing and provenance, N/A: internal data only.
EOF_FIXTURE
mkdir -p 'pipelines'
cat > 'pipelines/load_events.py' <<'EOF_FIXTURE'
import csv, gzip, psycopg

def load_events(path, dsn):
    with psycopg.connect(dsn) as conn, gzip.open(path, "rt") as fh:
        cur = conn.cursor()
        for row in csv.reader(fh):          # ~100M rows in one file
            cur.execute("INSERT INTO raw.events VALUES (%s, %s, %s)", row)
        conn.commit()                        # single commit at the very end
EOF_FIXTURE
