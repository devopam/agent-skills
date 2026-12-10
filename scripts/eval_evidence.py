#!/usr/bin/env python3
"""Record and check eval evidence for a skill, tied to the content it ran against.

Evidence lives in evals/evidence/<skill>/<run-id>/ and holds a trimmed copy of
the eval result plus summary.md. Each record stores a content fingerprint: a
sha256 over every file under skills/<skill>/ and evals/<skill>/ (paths and
bytes, sorted). If the fingerprint of the working tree still matches the
latest record, the evidence is current and evals need not be re-run.

  python scripts/eval_evidence.py check  <skill>
  python scripts/eval_evidence.py record <skill> <aggregate-result.json>

`check` exits 0 when the latest evidence matches the current content, 1 when
it is stale or missing.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fingerprint(skill: str) -> str:
    h = hashlib.sha256()
    for base in (ROOT / "skills" / skill, ROOT / "evals" / skill):
        for f in sorted(p for p in base.rglob("*") if p.is_file()):
            h.update(f.relative_to(ROOT).as_posix().encode())
            h.update(b"\0")
            h.update(f.read_bytes())
            h.update(b"\0")
    return h.hexdigest()


def latest(skill: str) -> Path | None:
    runs = sorted((ROOT / "evals" / "evidence" / skill).glob("*/record.json"))
    return runs[-1] if runs else None


def check(skill: str) -> int:
    rec = latest(skill)
    now = fingerprint(skill)
    if rec is None:
        print(f"no evidence recorded for {skill}")
        return 1
    data = json.loads(rec.read_text())
    if data["fingerprint"] == now:
        print(f"current: {rec.parent.name} (mean delta {data['mean_delta']:+.2f}); no re-run needed")
        return 0
    print(f"STALE: {skill} changed since {rec.parent.name}; re-run evals and record again")
    return 1


def record(skill: str, result_path: str) -> int:
    d = json.loads(Path(result_path).read_text())
    run_id = d["startedAt"].replace(":", "-").replace(".", "-")
    out = ROOT / "evals" / "evidence" / skill / run_id
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in d["cases"]:
        a = c["aggregates"]
        rows.append((c["name"], a["score"], a.get("scoreWithout", 0.0), a.get("delta", 0.0), len(c["arms"].get("with", []))))
        for arm in c["arms"].values():
            for run in arm:
                run.pop("tracePath", None)
    (out / "result.json").write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
    mean_delta = sum(r[3] for r in rows) / len(rows)
    rec = {
        "skill": skill,
        "run_id": run_id,
        "fingerprint": fingerprint(skill),
        "claude_version": d["claudeVersion"],
        "plugin_version": d["suite"]["plugins"][0]["version"],
        "cost_usd": round(d["costUsd"], 2),
        "cases": len(rows),
        "mean_delta": mean_delta,
    }
    (out / "record.json").write_text(json.dumps(rec, indent=1) + "\n")
    lines = [
        f"# Eval evidence: {skill}", "",
        f"- Run: `{run_id}` (claude {rec['claude_version']}, plugin {rec['plugin_version']}, cost ${rec['cost_usd']})",
        f"- Content fingerprint: `{rec['fingerprint']}`",
        f"- Mean delta (with skill minus without): {mean_delta:+.2f} over {len(rows)} cases", "",
        "| Case | With skill | Without | Delta | Runs per arm |", "|---|---:|---:|---:|---:|",
    ]
    lines += [f"| `{n}` | {w:.2f} | {wo:.2f} | {dl:+.2f} | {r} |" for n, w, wo, dl, r in rows]
    lines += ["", "`result.json` holds every response and judge verdict. Check freshness with",
              f"`python scripts/eval_evidence.py check {skill}`; re-run and record only when it reports STALE.", ""]
    (out / "summary.md").write_text("\n".join(lines))
    print(f"recorded {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "check":
        sys.exit(check(sys.argv[2]))
    if len(sys.argv) == 4 and sys.argv[1] == "record":
        sys.exit(record(sys.argv[2], sys.argv[3]))
    print(__doc__)
    sys.exit(2)
