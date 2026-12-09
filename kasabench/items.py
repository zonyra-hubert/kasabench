"""Load and validate KasaBench items."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "data" / "schema.json"
ITEMS_DIR = ROOT / "data" / "items"

PREFIX = {
    "market_maths": "mkt",
    "money_momo": "mon",
    "civic_rules": "civ",
    "local_knowledge": "loc",
    "understanding": "und",
    "generation": "gen",
}
VARIANTS = ("en", "l1", "mix")


@dataclass
class ValidationReport:
    items: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def load_items(paths: list[Path] | None = None) -> ValidationReport:
    """Read every .jsonl file, validate each line, and return items plus errors."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    report = ValidationReport()
    seen: dict[str, str] = {}

    files = paths or sorted(ITEMS_DIR.glob("*.jsonl"))
    for path in files:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            where = f"{path.name}:{lineno}"
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                report.errors.append(f"{where}: invalid JSON ({exc.msg})")
                continue

            schema_errors = sorted(validator.iter_errors(item), key=lambda e: list(e.path))
            for err in schema_errors:
                loc = "/".join(str(p) for p in err.path) or "(root)"
                report.errors.append(f"{where} [{item.get('id', '?')}] {loc}: {err.message}")
            if schema_errors:
                continue

            report.errors.extend(f"{where} [{item['id']}] {msg}" for msg in _semantic_checks(item))
            if item["id"] in seen:
                report.errors.append(f"{where}: duplicate id {item['id']} (first in {seen[item['id']]})")
            seen[item["id"]] = where
            report.items.append(item)
    return report


def _semantic_checks(item: dict) -> list[str]:
    """Rules the JSON schema cannot express."""
    errs = []
    if not item["id"].startswith(PREFIX[item["category"]] + "-"):
        errs.append(f"id prefix should be '{PREFIX[item['category']]}' for {item['category']}")

    kind = item["answer_type"]
    gold = item["gold"]
    if kind == "numeric" and not isinstance(gold, (int, float)):
        errs.append("numeric item needs a numeric gold")
    if kind == "mcq":
        options = item.get("options")
        if not options:
            errs.append("mcq item needs options")
        elif gold not in options:
            errs.append(f"gold '{gold}' is not one of the options {sorted(options)}")
    if kind != "mcq" and "options" in item:
        errs.append("only mcq items take options")
    if kind == "open" and not isinstance(gold, str):
        errs.append("open item needs a reference answer string as gold")

    v = item["variants"]
    if item["status"] in ("localised", "validated") and not (v["l1"] and v["mix"]):
        errs.append(f"status '{item['status']}' needs both l1 and mix variants")
    if item["status"] == "validated" and len(set(item["validated_by"])) < 2:
        errs.append("validated items need two distinct reviewers")
    return errs


def prompts_for(item: dict) -> dict[str, str]:
    """The prompt sent to a model for each variant that exists."""
    out = {}
    for variant in VARIANTS:
        text = item["variants"].get(variant)
        if text:
            out[variant] = build_prompt(item, text)
    return out


def build_prompt(item: dict, question: str) -> str:
    kind = item["answer_type"]
    if kind == "numeric":
        return f"{question}\n\nThink it through, then end your reply with a final line in the form: Answer: <number>"
    if kind == "mcq":
        opts = "\n".join(f"{k}. {v}" for k, v in sorted(item["options"].items()))
        return f"{question}\n\n{opts}\n\nEnd your reply with a final line in the form: Answer: <letter>"
    return question
