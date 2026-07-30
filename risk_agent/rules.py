"""围术期声明式规则执行器。

规则保存在 ``data/rules.json``，支持当前规则库使用的比较、包含、and 和 or。
这里有意不使用 eval，避免规则文件变成任意代码执行入口。
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


_ATOM = re.compile(
    r"^([a-zA-Z_][\w.]*)\s*(contains|==|!=|>=|<=|>|<)\s*(.+?)$",
    flags=re.IGNORECASE,
)


def _field(fields: dict[str, Any], path: str) -> Any:
    value: Any = fields
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def _literal(raw: str) -> Any:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in {"'", '"'}:
        return raw[1:-1]
    lowered = raw.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered in {"null", "none"}:
        return None
    try:
        return float(raw)
    except ValueError:
        return raw


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))
    return float(match.group()) if match else None


def _atom_matches(atom: str, fields: dict[str, Any]) -> tuple[bool, str]:
    match = _ATOM.match(atom.strip())
    if not match:
        raise ValueError(f"不支持的规则条件: {atom}")
    path, operator, raw_expected = match.groups()
    actual, expected = _field(fields, path), _literal(raw_expected)
    if operator.lower() == "contains":
        if isinstance(actual, (list, tuple, set)):
            decision = any(str(expected).lower() in str(item).lower() for item in actual)
        else:
            decision = actual is not None and str(expected).lower() in str(actual).lower()
    elif operator in {"==", "!="}:
        if isinstance(expected, bool):
            decision = actual is expected
        else:
            decision = str(actual).strip().lower() == str(expected).strip().lower()
        if operator == "!=":
            decision = not decision
    else:
        left, right = _number(actual), _number(expected)
        if left is None or right is None:
            decision = False
        else:
            decision = {
                ">": left > right,
                ">=": left >= right,
                "<": left < right,
                "<=": left <= right,
            }[operator]
    return decision, path


def _condition_matches(condition: str, fields: dict[str, Any]) -> tuple[bool, set[str]]:
    """解析无括号的 ``and``/``or`` 表达式，and 的优先级高于 or。"""
    evidence_paths: set[str] = set()
    for or_group in re.split(r"\s+or\s+", condition, flags=re.IGNORECASE):
        group_paths: set[str] = set()
        group_ok = True
        for atom in re.split(r"\s+and\s+", or_group, flags=re.IGNORECASE):
            ok, path = _atom_matches(atom, fields)
            group_ok = group_ok and ok
            if ok:
                group_paths.add(path)
        if group_ok:
            evidence_paths.update(group_paths)
            return True, evidence_paths
    return False, set()


class RuleEngine:
    """执行按风险维度组织的规则，并返回可审计命中结果。"""

    def __init__(self, dimensions: list[dict[str, Any]]):
        self.dimensions = dimensions

    @classmethod
    def from_json(cls, path: str | Path) -> "RuleEngine":
        with Path(path).open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        dimensions = payload.get("dimensions") if isinstance(payload, dict) else None
        if not isinstance(dimensions, list):
            raise ValueError("规则库必须包含 dimensions 数组")
        return cls(dimensions)

    def evaluate(self, fields: dict[str, Any]) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for dimension in self.dimensions:
            for rule in dimension.get("rules", []):
                matched, paths = _condition_matches(rule["condition"], fields)
                if not matched:
                    continue
                matches.append({
                    "rule_id": rule["id"],
                    "dimension": dimension["dimension"],
                    "risk_level": rule["risk_level"],
                    "condition": rule["condition"],
                    "evidence": {path: _field(fields, path) for path in sorted(paths)},
                    "advice": rule.get("advice", ""),
                    "knowledge_ids": rule.get("knowledge_ids", []),
                })
        return matches
