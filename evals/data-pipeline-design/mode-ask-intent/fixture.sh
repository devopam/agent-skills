#!/usr/bin/env bash
set -euo pipefail
mkdir -p 'pipelines'
cat > 'pipelines/load_orders.py' <<'EOF_FIXTURE'
import psycopg

def load(rows, dsn):
    with psycopg.connect(dsn) as conn:
        conn.execute("DELETE FROM raw.orders WHERE input_key = %s", (rows.key,))
        conn.executemany("INSERT INTO raw.orders VALUES (%s, %s)", rows.data)
EOF_FIXTURE
