"""Turn a model's reply into a score.

numeric and mcq items are graded by code. open items need a judge model;
without one they are recorded as ungraded (score None), never guessed.
"""
from __future__ import annotations

import re

_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
_ANSWER_LINE = re.compile(r"answer\s*[:\-]\s*(.+)", re.IGNORECASE)


def parse_number(reply: str) -> float | None:
    """Prefer the number on an 'Answer:' line; else the last number in the reply."""
    lines = _ANSWER_LINE.findall(reply)
    search_in = lines[-1] if lines else reply
    nums = _NUM.findall(search_in)
    if not nums:
        return None
    try:
        return float(nums[-1].replace(",", ""))
    except ValueError:
        return None


def parse_letter(reply: str, letters: str = "ABCD") -> str | None:
    lines = _ANSWER_LINE.findall(reply)
    if lines:
        m = re.search(rf"\b([{letters}])\b", lines[-1].upper())
        if m:
            return m.group(1)
    # Fall back to a lone letter such as "B" or "(B)" anywhere, last one wins.
    found = re.findall(rf"(?:^|[\s(])([{letters}])(?:[).:\s]|$)", reply.upper())
    return found[-1] if found else None


def grade(item: dict, reply: str) -> float | None:
    kind = item["answer_type"]
    if kind == "numeric":
        value = parse_number(reply)
        return 1.0 if value is not None and abs(value - float(item["gold"])) <= 0.01 else 0.0
    if kind == "mcq":
        return 1.0 if parse_letter(reply, "".join(sorted(item["options"]))) == item["gold"] else 0.0
    return None  # open: graded later by the judge


JUDGE_TEMPLATE = """You are grading an answer for KasaBench, a benchmark of everyday Ghanaian language use.

Question:
{question}

Reference answer:
{gold}

Rubric:
{rubric}

Answer to grade:
{reply}

Score the answer from 1 (poor) to 5 (excellent) against the rubric. Reply with only a final line: Score: <1-5>"""


def judge_prompt(item: dict, question: str, reply: str) -> str:
    return JUDGE_TEMPLATE.format(
        question=question, gold=item["gold"], rubric=item.get("rubric") or "Correctness and fluency.", reply=reply
    )


def parse_judge(reply: str) -> float | None:
    m = re.search(r"score\s*[:\-]\s*([1-5])", reply, re.IGNORECASE)
    return (int(m.group(1)) - 1) / 4 if m else None  # map 1..5 onto 0..1
