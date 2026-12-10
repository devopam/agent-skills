#!/usr/bin/env bash
set -euo pipefail
mkdir -p 'pipelines'
mkdir -p 'docs'
cat > 'docs/project-incubation-baseline.md' <<'EOF_FIXTURE'
# Project Incubation Baseline

**Project:** fixture-shop
**Language / runtime:** Python 3.12
**Stack category:** data platform
**Primary database:** PostgreSQL 16
**Compliance signals:** none
EOF_FIXTURE
