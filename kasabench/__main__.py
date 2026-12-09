"""KasaBench command line.

  python -m kasabench validate
  python -m kasabench run --models mock:demo-strong,mock:demo-weak
  python -m kasabench run --models anthropic:claude-sonnet-4-5,openai:gpt-4o --judge anthropic:claude-sonnet-4-5
  python -m kasabench report results/runs/run-XXXX.jsonl
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import Counter
from pathlib import Path

from .items import ROOT, load_items
from .report import summarise
from .runner import run

WEB_ITEMS = ROOT / "web" / "data" / "items.json"
WEB_RESULTS = ROOT / "web" / "data" / "results.json"


def cmd_validate(_args) -> int:
    report = load_items()
    for err in report.errors:
        print(f"ERROR  {err}")
    counts = Counter(i["category"] for i in report.items)
    status = Counter(i["status"] for i in report.items)
    print(f"\n{len(report.items)} valid items  |  " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    print("status: " + ", ".join(f"{k}: {v}" for k, v in sorted(status.items())))
    if report.ok:
        WEB_ITEMS.parent.mkdir(parents=True, exist_ok=True)
        WEB_ITEMS.write_text(json.dumps(report.items, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {WEB_ITEMS.relative_to(ROOT)}")
    return 0 if report.ok else 1


def cmd_run(args) -> int:
    report = load_items()
    if not report.ok:
        print("Fix validation errors first (python -m kasabench validate).")
        return 1
    items = report.items[: args.limit] if args.limit else report.items
    out = asyncio.run(run(items, args.models.split(","), args.judge, args.concurrency, not args.no_cache))
    print(f"wrote {out.relative_to(ROOT)}")
    return _write_summary(out, demo=all(m.startswith("mock:") for m in args.models.split(",")))


def cmd_report(args) -> int:
    return _write_summary(Path(args.run), demo=args.demo)


def _write_summary(run_path: Path, demo: bool) -> int:
    summary = summarise(run_path, demo=demo)
    WEB_RESULTS.parent.mkdir(parents=True, exist_ok=True)
    WEB_RESULTS.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    for m in summary["models"]:
        print(f"{m['model']:<40} overall {m['overall']}  EN {m['variants']['en']}  MIX {m['variants']['mix']}")
    print(f"wrote {WEB_RESULTS.relative_to(ROOT)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="kasabench")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="check every item against the schema").set_defaults(fn=cmd_validate)
    r = sub.add_parser("run", help="run models over the items")
    r.add_argument("--models", required=True, help="comma-separated provider:model specs")
    r.add_argument("--judge", help="provider:model used to grade open answers")
    r.add_argument("--limit", type=int, help="only the first N items (for a cheap pilot)")
    r.add_argument("--concurrency", type=int, default=8)
    r.add_argument("--no-cache", action="store_true")
    r.set_defaults(fn=cmd_run)
    rep = sub.add_parser("report", help="rebuild the leaderboard summary from a run file")
    rep.add_argument("run")
    rep.add_argument("--demo", action="store_true")
    rep.set_defaults(fn=cmd_report)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
