"""Write ILLUSTRATIVE leaderboard data so the interface can be designed before real runs exist.

These numbers are invented. The file is flagged demo=true and the site shows a banner
saying so. Replace it by running:  python -m kasabench run --models ...
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "data" / "results.json"

# name, EN, L1, MIX, per-category (market, momo, civic, local, understanding, generation)
ROWS = [
    ("Model A", 91.2, 63.5, 71.8, [84, 88, 79, 72, 61, 58]),
    ("Model B", 89.4, 58.1, 66.0, [80, 85, 77, 70, 55, 52]),
    ("Model C", 86.0, 49.7, 60.3, [76, 83, 74, 61, 47, 45]),
    ("Model D", 78.5, 38.2, 47.9, [66, 74, 68, 52, 36, 33]),
    ("Model E", 72.1, 30.4, 41.2, [60, 69, 61, 44, 28, 25]),
    ("Model F", 64.8, 22.9, 33.5, [52, 61, 55, 38, 21, 18]),
]
CATS = ["market_maths", "money_momo", "civic_rules", "local_knowledge", "understanding", "generation"]

models = []
for name, en, l1, mix, cats in ROWS:
    overall = round((en + l1 + mix) / 3, 1)
    models.append({
        "model": name,
        "overall": overall,
        "ci95": [round(overall - 3.1, 1), round(overall + 2.9, 1)],
        "variants": {"en": en, "l1": l1, "mix": mix},
        "code_switch_penalty": round(en - mix, 1),
        "categories": dict(zip(CATS, cats)),
        "graded": 1800,
    })

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({
    "demo": True,
    "run": {"created": "demo", "models": [m["model"] for m in models], "judge": None, "items": 600},
    "graded_records": 1800 * len(models),
    "ungraded_records": 0,
    "models": models,
}, indent=1))
print(f"wrote {OUT}")
