"""基于风险画像生成结构化麻醉方案辅助推荐。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from risk_agent.llm import LLMClient


SECTION_LABELS = {
    "anesthesia_method": "麻醉方式",
    "monitoring": "监测项目",
    "preoperative_preparation": "术前准备",
    "medication_considerations": "围术期用药注意事项",
    "postoperative_analgesia": "术后镇痛建议",
}
PRIORITIES = {"高", "中", "低"}

SYSTEM_PROMPT = """你是个体化麻醉方案辅助推荐智能体。输入是已经脱敏的患者围术期风险画像，
包含患者概览、手术类型、风险等级、七维风险证据、资料完整度和缺失信息。请生成供麻醉医生
审核的辅助推荐，不得把内容表述为已确定医嘱，不得声称方案已获医生审核，不得补造输入中
不存在的病史或检查结果。资料不足时必须在建议或注意事项中明确指出需要补充评估。

输出必须是合法 JSON 对象，且只包含以下结构：
{
  "summary": "总体方案思路，明确这是辅助推荐",
  "review_focus": ["医生审核时应重点确认的事项"],
  "sections": {
    "anesthesia_method": [推荐项],
    "monitoring": [推荐项],
    "preoperative_preparation": [推荐项],
    "medication_considerations": [推荐项],
    "postoperative_analgesia": [推荐项]
  }
}

每个推荐项必须严格包含：
{
  "title": "简短标题",
  "recommendation": "具体但非强制性的辅助建议",
  "rationale": "与患者资料、手术类型或风险画像对应的依据",
  "cautions": ["需要医生复核或需要避免的事项"],
  "related_risks": ["关联的风险维度或患者因素"],
  "priority": "高|中|低"
}

五个分区都必须至少有一条建议。围术期用药部分重点给出药物类别、选择原则、相互作用、
器官功能和过敏风险等注意事项；除非输入中存在可靠的必要参数，不要给出个体化精确剂量。
术后镇痛需体现多模式镇痛、风险适配、监测和补救策略。只返回 JSON，不要返回 Markdown。
"""


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} 必须是非空字符串")
    return value.strip()


def _text_list(value: Any, field: str, *, allow_empty: bool = False) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{field} 必须是数组")
    result = [_required_text(item, f"{field}[]") for item in value]
    if not allow_empty and not result:
        raise ValueError(f"{field} 不能为空")
    return result


def _validate_item(item: Any, section: str, index: int) -> dict[str, Any]:
    path = f"sections.{section}[{index}]"
    if not isinstance(item, dict):
        raise ValueError(f"{path} 必须是对象")
    priority = _required_text(item.get("priority"), f"{path}.priority")
    if priority not in PRIORITIES:
        raise ValueError(f"{path}.priority 必须是高、中或低")
    return {
        "title": _required_text(item.get("title"), f"{path}.title"),
        "recommendation": _required_text(item.get("recommendation"), f"{path}.recommendation"),
        "rationale": _required_text(item.get("rationale"), f"{path}.rationale"),
        "cautions": _text_list(item.get("cautions"), f"{path}.cautions", allow_empty=True),
        "related_risks": _text_list(item.get("related_risks"), f"{path}.related_risks", allow_empty=True),
        "priority": priority,
    }


class AnesthesiaPlanAgent:
    """调用大模型并校验麻醉方案辅助推荐的输出契约。"""

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def recommend(self, risk_portrait: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(risk_portrait, dict):
            raise ValueError("risk_portrait 必须是 JSON 对象")
        if not isinstance(risk_portrait.get("patient_overview"), dict):
            raise ValueError("risk_portrait 缺少 patient_overview")
        if not isinstance(risk_portrait.get("risk_dimensions"), list):
            raise ValueError("risk_portrait 缺少 risk_dimensions")

        generated = self.llm_client.generate_json(SYSTEM_PROMPT, risk_portrait)
        summary = _required_text(generated.get("summary"), "summary")
        review_focus = _text_list(generated.get("review_focus"), "review_focus")
        raw_sections = generated.get("sections")
        if not isinstance(raw_sections, dict):
            raise ValueError("sections 必须是对象")
        if set(raw_sections) != set(SECTION_LABELS):
            raise ValueError("sections 必须完整包含五类辅助推荐")

        sections = {}
        for key, label in SECTION_LABELS.items():
            raw_items = raw_sections.get(key)
            if not isinstance(raw_items, list) or not raw_items:
                raise ValueError(f"sections.{key} 至少需要一条建议")
            sections[key] = {
                "label": label,
                "items": [_validate_item(item, key, index) for index, item in enumerate(raw_items)],
            }

        now = datetime.now(timezone.utc).isoformat()
        source_trace = risk_portrait.get("trace") if isinstance(risk_portrait.get("trace"), dict) else {}
        return {
            "schema_version": "1.0",
            "module": "个体化麻醉方案辅助推荐模块",
            "positioning": "辅助推荐",
            "summary": summary,
            "patient_context": {
                "surgery_name": risk_portrait["patient_overview"].get("surgery_name"),
                "asa_class": risk_portrait["patient_overview"].get("asa_class"),
                "overall_risk_level": risk_portrait.get("overall_risk_level"),
                "data_completeness": risk_portrait.get("data_completeness"),
                "missing_information": risk_portrait.get("missing_information", []),
            },
            "review_focus": review_focus,
            "sections": sections,
            "review": {
                "status": "pending",
                "decision": None,
                "reviewer_name": None,
                "reviewer_id": None,
                "comments": None,
                "reviewed_at": None,
            },
            "disclaimer": "本结果仅为个体化麻醉方案辅助推荐，必须由麻醉医生结合完整病历和现场评估审核后使用，不构成医嘱。",
            "trace": {
                "mode": "llm_generated",
                "source_risk_generated_at": source_trace.get("generated_at"),
                "source_matched_rule_ids": source_trace.get("matched_rule_ids", []),
                "generated_at": now,
            },
        }
