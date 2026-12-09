import asyncio
import json

import pytest

from kasabench import graders
from kasabench.items import _semantic_checks, build_prompt, load_items
from kasabench.report import summarise
from kasabench import runner


def test_seed_items_are_valid():
    report = load_items()
    assert report.ok, report.errors
    assert len(report.items) >= 18


@pytest.mark.parametrize("reply,expected", [
    ("Answer: 25", 25.0),
    ("The change is GH₵25.00\nAnswer: GH₵ 25", 25.0),
    ("3 x 25 = 75, so 100 - 75 = 25", 25.0),
    ("Answer: 1,200", 1200.0),
    ("no idea", None),
])
def test_parse_number(reply, expected):
    assert graders.parse_number(reply) == expected


@pytest.mark.parametrize("reply,expected", [
    ("Answer: B", "B"),
    ("I think (C) is right.", "C"),
    ("A seems tempting, but the answer is B.\nAnswer: B", "B"),
    ("nothing here", None),
])
def test_parse_letter(reply, expected):
    assert graders.parse_letter(reply) == expected


def test_grade_numeric_and_mcq():
    num = {"answer_type": "numeric", "gold": 40}
    mcq = {"answer_type": "mcq", "gold": "B", "options": {"A": "x", "B": "y"}}
    assert graders.grade(num, "Answer: 40") == 1.0
    assert graders.grade(num, "Answer: 45") == 0.0
    assert graders.grade(mcq, "Answer: B") == 1.0
    assert graders.grade({"answer_type": "open"}, "anything") is None


def test_parse_judge_maps_to_unit_interval():
    assert graders.parse_judge("Score: 5") == 1.0
    assert graders.parse_judge("Score: 1") == 0.0
    assert graders.parse_judge("no score") is None


def test_semantic_checks_catch_bad_mcq_gold():
    item = {"id": "mon-0009", "category": "money_momo", "answer_type": "mcq", "gold": "E",
            "options": {"A": "x", "B": "y"}, "status": "draft",
            "variants": {"en": "q", "l1": None, "mix": None}, "validated_by": []}
    assert any("gold" in e for e in _semantic_checks(item))


def test_validated_needs_two_reviewers():
    item = {"id": "mkt-0009", "category": "market_maths", "answer_type": "numeric", "gold": 1,
            "status": "validated", "variants": {"en": "q", "l1": "a", "mix": "b"}, "validated_by": ["x"]}
    assert any("two distinct reviewers" in e for e in _semantic_checks(item))


def test_mcq_prompt_lists_options():
    item = {"answer_type": "mcq", "options": {"B": "two", "A": "one"}}
    p = build_prompt(item, "Pick one")
    assert p.index("A. one") < p.index("B. two")


def test_mock_run_end_to_end(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(runner, "RUNS_DIR", tmp_path / "runs")
    items = load_items().items
    out = asyncio.run(runner.run(items, ["mock:demo-strong", "mock:demo-weak"], judge_spec="mock:judge"))
    summary = summarise(out, demo=True)
    names = [m["model"] for m in summary["models"]]
    assert set(names) == {"mock:demo-strong", "mock:demo-weak"}
    strong = next(m for m in summary["models"] if m["model"] == "mock:demo-strong")
    weak = next(m for m in summary["models"] if m["model"] == "mock:demo-weak")
    assert strong["overall"] > weak["overall"]
    # second run is served entirely from cache
    out2 = asyncio.run(runner.run(items, ["mock:demo-strong"]))
    recs = [json.loads(l) for l in out2.read_text().splitlines()[1:]]
    assert all(r["cached"] for r in recs)
