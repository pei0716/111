"""生成个体化麻醉知情谈话提纲及通俗解释。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from risk_agent.llm import LLMClient


SECTION_LABELS = {
    "anesthesia_and_process": "麻醉方式与实施过程",
    "patient_specific_risks": "患者个体化风险",
    "prevention_and_contingency": "风险预防与应对预案",
    "alternatives_and_changes": "备选方案与术中变更",
    "patient_cooperation": "围术期配合事项",
    "postoperative_recovery": "术后镇痛与恢复",
}

SYSTEM_PROMPT = """你是麻醉知情谈话辅助生成智能体。输入包含患者风险画像、麻醉方案辅助推荐和
麻醉方案风险审核结果。请根据实际麻醉方式、患者基础疾病、手术特点和重点风险，生成供麻醉医生
编辑和确认的个体化知情谈话提纲。内容必须准确、克制，不得虚构病史、检查结果、发生概率或已经
执行的处置，不得把模型内容表述为正式知情同意或已完成谈话。资料冲突或缺失时应明确需要医生
复核。每个主题同时给出专业版本和患者容易理解的通俗版本，通俗版本避免无解释的专业术语，
但不得弱化严重风险。应提醒医生给患者或授权代理人提问和表达选择的机会。

只返回合法 JSON，不要返回 Markdown，结构必须严格为：
{
  "summary": "本次个体化谈话的总体重点",
  "opening_statement": "医生开始谈话时可使用的辅助开场",
  "closing_checklist": ["谈话结束前需确认的事项"],
  "sections": {
    "anesthesia_and_process": [谈话项],
    "patient_specific_risks": [谈话项],
    "prevention_and_contingency": [谈话项],
    "alternatives_and_changes": [谈话项],
    "patient_cooperation": [谈话项],
    "postoperative_recovery": [谈话项]
  }
}

每个谈话项必须严格包含：
{
  "topic": "谈话主题",
  "professional_version": "供医生核对的专业表述",
  "plain_language_version": "面向患者的通俗解释",
  "discussion_points": ["需要进一步询问、确认或告知的要点"],
  "source_refs": ["对应的风险维度、方案分区或关键指标ID"]
}

六个分区均至少返回一项。个体化风险优先覆盖高优先级和待确认风险；不要罗列与患者无关的所有
麻醉并发症。只提供谈话辅助内容，不代替医生判断、患者理解确认或法定知情同意文书。
"""


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} 必须是非空字符串")
    return value.strip()


def _text_list(value: Any, field: str, *, allow_empty: bool = False) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{field} 必须是数组")
    result = [_text(item, f"{field}[]") for item in value]
    if not allow_empty and not result:
        raise ValueError(f"{field} 不能为空")
    return result


class AnesthesiaConversationAgent:
    """调用大模型生成谈话提纲并校验结构。"""

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def generate(
        self,
        risk_portrait: dict[str, Any],
        anesthesia_plan: dict[str, Any],
        plan_risk_analysis: dict[str, Any],
    ) -> dict[str, Any]:
        if not isinstance(risk_portrait, dict) or not isinstance(
            risk_portrait.get("patient_overview"), dict
        ):
            raise ValueError("risk_portrait 结构无效")
        if not isinstance(anesthesia_plan, dict) or not isinstance(
            anesthesia_plan.get("sections"), dict
        ):
            raise ValueError("anesthesia_plan 结构无效")
        if not isinstance(plan_risk_analysis, dict) or not isinstance(
            plan_risk_analysis.get("indicators"), list
        ):
            raise ValueError("plan_risk_analysis 结构无效")

        generated = self.llm_client.generate_json(SYSTEM_PROMPT, {
            "risk_portrait": risk_portrait,
            "anesthesia_plan": anesthesia_plan,
            "plan_risk_analysis": plan_risk_analysis,
        })
        raw_sections = generated.get("sections")
        if not isinstance(raw_sections, dict) or set(raw_sections) != set(SECTION_LABELS):
            raise ValueError("sections 必须完整包含六类谈话内容")

        item_index = 0
        sections = []
        for key, label in SECTION_LABELS.items():
            raw_items = raw_sections.get(key)
            if not isinstance(raw_items, list) or not raw_items:
                raise ValueError(f"sections.{key} 至少需要一条谈话内容")
            items = []
            for index, raw in enumerate(raw_items):
                path = f"sections.{key}[{index}]"
                if not isinstance(raw, dict):
                    raise ValueError(f"{path} 必须是对象")
                item_index += 1
                items.append({
                    "id": f"TALK-{item_index:03d}",
                    "topic": _text(raw.get("topic"), f"{path}.topic"),
                    "professional_version": _text(
                        raw.get("professional_version"), f"{path}.professional_version"
                    ),
                    "plain_language_version": _text(
                        raw.get("plain_language_version"), f"{path}.plain_language_version"
                    ),
                    "discussion_points": _text_list(
                        raw.get("discussion_points"), f"{path}.discussion_points"
                    ),
                    "source_refs": _text_list(raw.get("source_refs"), f"{path}.source_refs"),
                })
            sections.append({"key": key, "label": label, "items": items})

        now = datetime.now(timezone.utc).isoformat()
        overview = risk_portrait["patient_overview"]
        return {
            "schema_version": "1.0",
            "module": "麻醉知情谈话辅助生成模块",
            "positioning": "知情谈话辅助",
            "patient_context": {
                "surgery_name": overview.get("surgery_name"),
                "asa_class": overview.get("asa_class"),
                "underlying_diseases": overview.get("underlying_diseases", []),
                "anesthesia_methods": (
                    plan_risk_analysis.get("screening_basis", {}).get("anesthesia_methods", [])
                ),
            },
            "summary": _text(generated.get("summary"), "summary"),
            "opening_statement": _text(
                generated.get("opening_statement"), "opening_statement"
            ),
            "conversation_sections": sections,
            "closing_checklist": _text_list(
                generated.get("closing_checklist"), "closing_checklist"
            ),
            "workflow": {
                "status": "draft",
                "version": 1,
                "edited_at": None,
                "editor_name": None,
                "editor_id": None,
                "confirmed_at": None,
                "confirmed_by": None,
                "confirmer_id": None,
                "confirmation_comments": None,
                "archived_at": None,
                "archived_by": None,
                "archiver_id": None,
            },
            "disclaimer": "本内容仅用于麻醉知情谈话辅助，须由麻醉医生结合完整病历编辑确认，并完成实际沟通和法定知情同意流程。",
            "trace": {
                "mode": "llm_generated",
                "source_risk_generated_at": (risk_portrait.get("trace") or {}).get("generated_at"),
                "source_plan_generated_at": (anesthesia_plan.get("trace") or {}).get("generated_at"),
                "source_review_generated_at": (
                    plan_risk_analysis.get("trace") or {}
                ).get("generated_at"),
                "generated_at": now,
            },
        }
