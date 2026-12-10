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
cat > 'pipelines/convert.py' <<'EOF_FIXTURE'
import duckdb
from concurrent.futures import ProcessPoolExecutor

WORKERS = 3
MEMORY_LIMIT = "4GB"

def run(files):
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        list(pool.map(convert, files))

def convert(path):
    con = duckdb.connect()
    con.execute(f"SET memory_limit='{MEMORY_LIMIT}'")
    con.execute(f"COPY (SELECT * FROM read_csv('{path}')) TO '{path}.parquet'")
EOF_FIXTURE
