# KasaBench

**How well does AI speak Ghana?** An open benchmark that tests frontier AI models on questions written by Ghanaians, about everyday Ghanaian life — asked in Ghanaian English, in Twi / Ewe / Ga, and code-switched the way people actually text.

*Kasa* is Twi for "speak".

## Why

Existing African-language benchmarks are either translation tests on formal text (Nsanku) or English tests translated into African languages (IrokoBench, AfroBench). KasaBench is different in three ways:

1. **Native-authored items.** Written by Ghanaians in Ghanaian settings, not translated from English.
2. **Code-switching as a first-class condition.** Every item has `en`, `l1` and `mix` variants, so the drop from English to Twi–English mix — the *code-switch penalty* — is measurable.
3. **Practical tasks.** Market maths in cedis, mobile money scams, civic rules, local knowledge, proverbs, everyday writing.

## Repo layout

```
data/
  schema.json          JSON Schema for one item
  items/*.jsonl        the items, one per line
kasabench/             Python package: validator, runner, graders, report
tests/                 pytest suite (runs offline with mock models)
scripts/               helpers (demo data for the interface)
results/               run outputs and response cache (git-ignored)
web/                   Next.js leaderboard (reads web/data/*.json)
```

## Quick start

```bash
pip install -e ".[dev]"
python -m kasabench validate                      # check items, export web/data/items.json
pytest -q                                         # 16 tests, no API keys needed

# offline dry run with deterministic fake models
python -m kasabench run --models mock:demo-strong,mock:demo-weak --judge mock:judge

# real run (pilot on 10 items first to check cost)
export ANTHROPIC_API_KEY=... OPENAI_API_KEY=... OPENROUTER_API_KEY=...
python -m kasabench run --limit 10 \
  --models anthropic:<model-id>,openai:<model-id>,openrouter:meta-llama/<model-id> \
  --judge anthropic:<model-id>
```

Each run writes `results/runs/run-<timestamp>.jsonl` (every prompt, reply and score) and refreshes `web/data/results.json` for the leaderboard. Replies are cached by model + prompt hash, so re-runs are free.

## The leaderboard

```bash
cd web && npm install && npm run dev     # http://localhost:3000
```

Until the first real run, `web/data/results.json` holds **illustrative demo data** (from `scripts/make_demo_results.py`), and the site shows a banner saying so.

## Item lifecycle

| status | meaning |
| --- | --- |
| `draft` | English variant only |
| `localised` | `l1` and `mix` written by hand by a native speaker — never machine-translated |
| `validated` | two distinct reviewers agree on the gold answer |

The validator enforces these rules. 20% of the final set is held back as a private test split.

## Scoring

- `numeric` and `mcq` items are graded by code (exact match; options parsed from an `Answer:` line).
- `open` items are scored 1–5 by a judge model against a rubric, mapped to 0–1. Judge agreement with native-speaker scores is measured and published.
- Leaderboard numbers are percentages with 95% bootstrap confidence intervals.

## Contributing

Native speakers of Twi, Ewe, Ga, Dagbani or Fante: open an issue — localising and validating items is the most valuable contribution. Contributors are credited by name.

## Licence

Code: MIT. Data: CC BY 4.0.
