"""Aggregate a run into the summary the leaderboard reads."""
from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

CATEGORIES = ["market_maths", "money_momo", "civic_rules", "local_knowledge", "understanding", "generation"]


def bootstrap_ci(scores: list[float], n: int = 1000, seed: int = 0) -> tuple[float, float] | None:
    if len(scores) < 2:
        return None
    rng = random.Random(seed)
    means = sorted(mean(rng.choices(scores, k=len(scores))) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def summarise(run_path: Path, demo: bool = False) -> dict:
    lines = run_path.read_text(encoding="utf-8").splitlines()
    meta = json.loads(lines[0])["_meta"]
    records = [json.loads(line) for line in lines[1:] if line.strip()]

    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        if r["score"] is not None:
            by_model[r["model"]].append(r)

    models = []
    for name, rs in by_model.items():
        def avg(sel):
            vals = [r["score"] for r in rs if sel(r)]
            return round(mean(vals) * 100, 1) if vals else None

        overall_scores = [r["score"] for r in rs]
        ci = bootstrap_ci(overall_scores)
        variants = {v: avg(lambda r, v=v: r["variant"] == v) for v in ("en", "l1", "mix")}
        penalty = (round(variants["en"] - variants["mix"], 1)
                   if variants["en"] is not None and variants["mix"] is not None else None)
        models.append({
            "model": name,
            "overall": avg(lambda r: True),
            "ci95": [round(ci[0] * 100, 1), round(ci[1] * 100, 1)] if ci else None,
            "variants": variants,
            "code_switch_penalty": penalty,
            "categories": {c: avg(lambda r, c=c: r["category"] == c) for c in CATEGORIES},
            "graded": len(rs),
        })
    models.sort(key=lambda m: m["overall"] or 0, reverse=True)
    return {
        "demo": demo,
        "run": meta,
        "graded_records": sum(m["graded"] for m in models),
        "ungraded_records": sum(1 for r in records if r["score"] is None),
        "models": models,
    }
