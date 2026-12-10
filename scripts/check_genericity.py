#!/usr/bin/env python3
"""Genericity check for portable skills.

A skill must not leak the project it was distilled from. Rather than keep a
denylist of real names (which would itself name them), this check enforces the
inverse: examples may only use invented names, and nothing may point at a real
machine, host or person.

It flags, in the given files or directories:

  * absolute filesystem paths (/home/..., /mnt/..., /Users/..., C:\\...)
  * e-mail addresses
  * URLs whose host is not in ALLOWED_HOSTS
  * SQL relation names (CREATE TABLE / INSERT INTO / FROM / JOIN / UPDATE /
    DELETE FROM / ALTER TABLE) that are not in ALLOWED_RELATIONS

Usage:  python scripts/check_genericity.py PATH [PATH ...]
Exit 0 when clean, 1 when anything is flagged (one line per finding).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ALLOWED_HOSTS = {
    "agentskills.io",
    "github.com",
    "devopam.github.io",
    "example.com",
    "example.org",
    "owasp.org",
    "www.postgresql.org",
    "postgresql.org",
    "docs.python.org",
    "keepachangelog.com",
    "semver.org",
    "www.fda.gov",
    "www.ecfr.gov",
    "eur-lex.europa.eu",
    "csrc.nist.gov",
}

# Invented relation names usable in examples. Schema qualifiers are checked
# separately against ALLOWED_SCHEMAS.
ALLOWED_RELATIONS = {
    "vendor_feed_sample", "orders", "order_items", "customers", "events", "vendor_feed", "tenants",
    "products", "payments", "sessions", "users",
    "input_registry", "part_registry", "audit_log", "audit_chain",
    "run_status", "load_errors", "gate_reports", "licences", "provenance",
    "orders_default", "events_default", "parse_failures", "dual", "generate_series",
    "unnest", "json_populate_record", "jsonb_each", "pg_stat_activity",
    "pg_locks", "pg_class", "pg_stat_statements", "information_schema",
    "sample", "stage", "prior", "latest", "ranked", "dupes", "profile",
    "counts", "keys", "t", "x", "s", "e", "o", "c",
}
ALLOWED_SCHEMAS = {"raw", "staging", "curated", "audit", "ops", "public", "pg_catalog"}

PATH_RE = re.compile(r"(?<![\w.\-/<])(?:/(?:home|mnt|Users|srv|data|var/lib|opt)/[\w.\-]+|[A-Za-z]:\\[\w.\\\-]+)")
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
URL_RE = re.compile(r"https?://([A-Za-z0-9.-]+)")
REL_RE = re.compile(
    r"\b(?:create\s+(?:unlogged\s+)?table(?:\s+if\s+not\s+exists)?|insert\s+into|"
    r"delete\s+from|update|alter\s+table|join|from)\s+"
    r"(?:only\s+)?([a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)?)",
    re.IGNORECASE,
)
SQL_FENCE_RE = re.compile(r"```sql\n(.*?)```", re.DOTALL | re.IGNORECASE)
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".sh", ".txt", ".py", ".json", ".toml"}


def files(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            out += [f for f in sorted(p.rglob("*")) if f.is_file() and f.suffix in TEXT_SUFFIXES]
        elif p.is_file():
            out.append(p)
    return out


def check_relation(name: str) -> bool:
    parts = name.lower().split(".")
    if len(parts) == 2 and parts[0] not in ALLOWED_SCHEMAS:
        return False
    base = parts[-1]
    # partitions and per-year/part names are derived: orders_2025, events_p01
    stem = re.sub(r"(?:_(?:\d+|p\d+|default|large|rest|part\d+))+$", "", base)
    return base in ALLOWED_RELATIONS or stem in ALLOWED_RELATIONS


def scan(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    found: list[str] = []
    for n, line in enumerate(text.splitlines(), 1):
        if PATH_RE.search(line):
            found.append(f"{path}:{n}: absolute path: {line.strip()[:100]}")
        if EMAIL_RE.search(line):
            found.append(f"{path}:{n}: e-mail address: {line.strip()[:100]}")
        for host in URL_RE.findall(line):
            if host.lower() not in ALLOWED_HOSTS:
                found.append(f"{path}:{n}: unlisted host {host}")
    blocks = SQL_FENCE_RE.findall(text) if path.suffix == ".md" else [text] if path.suffix in {".sql", ".yaml", ".yml"} else []
    for block in blocks:
        stripped = re.sub(r"--[^\n]*", "", block)
        stripped = re.sub(r"do\s+update", "do_update", stripped, flags=re.IGNORECASE)
        for m in REL_RE.finditer(stripped):
            name = m.group(1)
            if not check_relation(name):
                found.append(f"{path}: SQL relation not on the invented-names list: {name}")
    return found


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    problems = [msg for f in files(argv) for msg in scan(f)]
    for msg in problems:
        print(msg)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
