"""患者围术期信息画像模块的核心编排。"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .knowledge import KnowledgeBase
from .llm import LLMClient
from .normalize import normalize_assessment
from .rules import RuleEngine


DIMENSIONS = ("气道", "循环", "呼吸", "凝血", "代谢", "肝肾功能", "术后恢复")
LEVEL_RANK = {"低": 0, "中": 1, "高": 2, "信息不足": -1}

SYSTEM_PROMPT = """你是围术期风险信息归纳助手。输入包含脱敏患者摘要、确定性总体风险、
数据完整度、缺失信息、七维规则结果和知识片段。你的任务是将已有结果归纳为简洁、客观、
面向临床复核的中文文案。只能生成 summary 和各维度 overview，不得新增、删除或改变任何
规则命中、风险等级、证据、建议、缺失信息或依据 ID。信息不足的维度必须明确说明资料不足，
不得把“未命中规则”表述成“无风险”。不得给出新诊断、治疗处方，也不得声称患者适合或
不适合手术。summary 应概述总体等级、主要关注维度和资料局限；每个 overview 应控制在三句话内。
输出严格 JSON，不得包含 Markdown 或 JSON 之外的解释：
{"summary": "...", "dimension_overviews": {"气道": "...", "循环": "...", "呼吸": "...",
"凝血": "...", "代谢": "...", "肝肾功能": "...", "术后恢复": "..."}}。"""


class PerioperativeRiskAgent:
    """规则引擎为主、知识库解释、可选大模型归纳的风险画像生成器。"""

    def __init__(self, knowledge_base: KnowledgeBase, rule_engine: RuleEngine, llm_client: LLMClient | None = None):
        self.knowledge_base = knowledge_base
        self.rule_engine = rule_engine
        self.llm_client = llm_client

    @classmethod
    def default(cls, llm_client: LLMClient | None = None) -> "PerioperativeRiskAgent":
        data_dir = Path(__file__).with_name("data")
        return cls(
            KnowledgeBase.from_json(data_dir / "knowledge.json"),
            RuleEngine.from_json(data_dir / "rules.json"),
            llm_client,
        )

    def _knowledge(self, matches: list[dict[str, Any]]) -> list[dict[str, Any]]:
        ids = list(dict.fromkeys(doc_id for match in matches for doc_id in match["knowledge_ids"]))
        return [doc for doc_id in ids if (doc := self.knowledge_base.get(doc_id)) is not None]

    @staticmethod
    def _dimension_cards(matches: list[dict[str, Any]]) -> list[dict[str, Any]]:
        cards = []
        for name in DIMENSIONS:
            dimension_matches = [match for match in matches if match["dimension"] == name]
            adverse = [match for match in dimension_matches if match["risk_level"] in {"中", "高"}]
            low = [match for match in dimension_matches if match["risk_level"] == "低"]
            considered = adverse or low
            level = max((item["risk_level"] for item in considered), key=LEVEL_RANK.get, default="信息不足")
            cards.append({
                "dimension": name,
                "risk_level": level,
                "overview": (
                    "；".join(item["advice"] for item in considered)
                    if considered else "现有资料不足，未形成确定性风险判断。"
                ),
                "findings": [
                    {
                        "rule_id": item["rule_id"],
                        "risk_level": item["risk_level"],
                        "evidence": item["evidence"],
                        "advice": item["advice"],
                        "basis_ids": [item["rule_id"], *item["knowledge_ids"]],
                    }
                    for item in considered
                ],
            })
        return cards

    def analyze(self, payload: dict[str, Any]) -> dict[str, Any]:
        normalized, patient_overview, missing = normalize_assessment(payload)
        matches = self.rule_engine.evaluate(normalized)
        cards = self._dimension_cards(matches)
        assessed = [card["risk_level"] for card in cards if card["risk_level"] != "信息不足"]
        elevated_levels = [level for level in assessed if level in {"中", "高"}]
        # 缺少任一维度时不能把少数正常结果外推成“总体低风险”。
        if elevated_levels:
            overall = max(elevated_levels, key=LEVEL_RANK.get)
        elif len(assessed) == len(DIMENSIONS):
            overall = "低"
        else:
            overall = "信息不足"
        elevated = [card["dimension"] for card in cards if card["risk_level"] in {"中", "高"}]
        summary = (
            f"规则评估提示总体{overall}风险，需重点复核：{'、'.join(elevated)}。"
            if elevated else (
                "七个维度的现有指标均命中低风险规则，仍需由临床团队结合完整资料复核。"
                if overall == "低" else "现有资料不足以形成总体风险等级，需补充缺失信息后复核。"
            )
        )
        knowledge = self._knowledge(matches)
        mode, llm_error = "rules_only", None
        if self.llm_client:
            try:
                generated = self.llm_client.generate_json(SYSTEM_PROMPT, {
                    "patient_overview": patient_overview,
                    "deterministic_assessment": {
                        "overall_risk_level": overall,
                        "data_completeness": {
                            "assessed_dimensions": len(assessed),
                            "total_dimensions": len(DIMENSIONS),
                        },
                        "missing_information": missing,
                    },
                    "dimension_cards": cards,
                    "knowledge_context": [
                        {key: doc.get(key) for key in ("id", "title", "content", "source", "version")}
                        for doc in knowledge
                    ],
                })
                overviews = generated.get("dimension_overviews")
                if not isinstance(generated.get("summary"), str) or not generated["summary"].strip() or not isinstance(overviews, dict):
                    raise ValueError("大模型返回结构不符合约定")
                if set(overviews) != set(DIMENSIONS) or not all(
                    isinstance(value, str) and value.strip() for value in overviews.values()
                ):
                    raise ValueError("大模型未返回完整的七维概述")
                summary = generated["summary"].strip()
                for card in cards:
                    card["overview"] = overviews[card["dimension"]].strip()
                mode = "llm_augmented"
            except (RuntimeError, ValueError, KeyError, TypeError) as exc:
                llm_error = str(exc)

        return {
            "schema_version": "1.0",
            "module": "患者围术期信息画像模块",
            "patient_overview": patient_overview,
            "overall_risk_level": overall,
            "data_completeness": {
                "assessed_dimensions": len(assessed),
                "total_dimensions": len(DIMENSIONS),
                "status": "完整" if len(assessed) == len(DIMENSIONS) and not missing else "不完整",
            },
            "summary": summary,
            "risk_dimensions": cards,
            "missing_information": missing,
            "knowledge_sources": [
                {key: doc.get(key) for key in ("id", "title", "source", "version")} for doc in knowledge
            ],
            "disclaimer": "本画像仅用于围术期信息汇总和风险提示，不能替代麻醉医师及临床团队的诊断与决策。",
            "trace": {
                "mode": mode,
                "llm_error": llm_error,
                "matched_rule_ids": [match["rule_id"] for match in matches],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
        }


# 保留旧名称，避免已有调用方在迁移期间立即中断。
PathologyRiskAgent = PerioperativeRiskAgent
