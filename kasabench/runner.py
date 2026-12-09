"""Run every item variant against every model, with an on-disk cache."""
from __future__ import annotations

import asyncio
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from . import graders
from .items import ROOT, prompts_for
from .providers import Provider, make_provider

CACHE_DIR = ROOT / "results" / "cache"
RUNS_DIR = ROOT / "results" / "runs"


def _cache_path(model: str, prompt: str) -> Path:
    key = hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()
    return CACHE_DIR / key[:2] / f"{key}.json"


async def _cached_complete(provider: Provider, prompt: str, use_cache: bool) -> tuple[str, bool]:
    path = _cache_path(provider.name, prompt)
    if use_cache and path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["reply"], True
    reply = await provider.complete(prompt)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"model": provider.name, "prompt": prompt, "reply": reply}, ensure_ascii=False),
                    encoding="utf-8")
    return reply, False


async def run(items: list[dict], model_specs: list[str], judge_spec: str | None = None,
              concurrency: int = 8, use_cache: bool = True) -> Path:
    """Returns the path of the run's JSONL file, one record per (model, item, variant)."""
    items_by_prompt = {p: it for it in items for p in prompts_for(it).values()}
    providers = [make_provider(s, items_by_prompt) for s in model_specs]
    judge = make_provider(judge_spec, items_by_prompt) if judge_spec else None
    sem = asyncio.Semaphore(concurrency)

    async def one(provider: Provider, item: dict, variant: str, prompt: str) -> dict:
        async with sem:
            t0 = time.perf_counter()
            reply, hit = await _cached_complete(provider, prompt, use_cache)
            score = graders.grade(item, reply)
            judged_by = None
            if score is None and judge is not None:
                jreply, _ = await _cached_complete(
                    judge, graders.judge_prompt(item, item["variants"][variant], reply), use_cache)
                score = graders.parse_judge(jreply)
                judged_by = judge.name
            return {
                "model": provider.name, "item": item["id"], "category": item["category"],
                "language": item["language"], "variant": variant, "answer_type": item["answer_type"],
                "score": score, "judged_by": judged_by, "reply": reply, "cached": hit,
                "seconds": round(time.perf_counter() - t0, 3),
            }

    tasks = [one(p, it, v, pr) for p in providers for it in items for v, pr in prompts_for(it).items()]
    try:
        records = await asyncio.gather(*tasks)
    finally:
        for p in providers + ([judge] if judge else []):
            await p.aclose()

    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = RUNS_DIR / f"run-{stamp}.jsonl"
    meta = {"_meta": {"created": stamp, "models": model_specs, "judge": judge_spec, "items": len(items)}}
    with out.open("w", encoding="utf-8") as f:
        f.write(json.dumps(meta) + "\n")
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return out
