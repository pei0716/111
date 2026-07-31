"""审核已有麻醉方案并形成逐指标风险闭环。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from risk_agent.llm import LLMClient


PRIORITIES = {"高", "中", "低"}
ABNORMALITY_TYPES = {"异常", "需关注", "信息缺失", "方案冲突"}
BASIS_KEYS = ("anesthesia_methods", "patient_factors", "surgery_factors")

SYSTEM_PROMPT = """你是麻醉方案风险识别与靶向关键指标分析智能体。输入包含患者风险画像和
已经生成的麻醉方案辅助推荐。你需要按麻醉方式、患者类型和手术风险筛选真正需要麻醉医生
确认的关键指标，形成“异常指标—麻醉风险—处理建议—医生确认问题”的闭环。不得虚构输入中
不存在的检查结果，不得把方案建议当成已经执行的医嘱；如上游风险结论与原始文字证据矛盾，
必须标记为“方案冲突”并要求医生复核。

只返回合法 JSON，不要返回 Markdown。结构必须严格为：
{
  "summary": "风险审核摘要",
  "screening_basis": {
    "anesthesia_methods": ["从方案识别的麻醉方式或技术"],
    "patient_factors": ["与患者类型相关的筛选因素"],
    "surgery_factors": ["与手术风险相关的筛选因素"]
  },
  "indicators": [
    {
      "category": "麻醉方式|患者特征|手术风险|监测与用药|术后恢复",
      "indicator": "需确认的关键指标名称",
      "observed_value": "现有资料中的数值、结论、缺失状态或方案内容",
      "abnormality": "异常|需关注|信息缺失|方案冲突",
      "anesthesia_risk": "该指标对应的具体麻醉风险",
      "recommendation": "医生可执行或复核的处理建议",
      "priority": "高|中|低",
      "source_refs": ["来源维度、规则ID或方案分区"],
      "confirmation_question": "要求麻醉医生明确回答的问题"
    }
  ]
}

至少返回一项关键指标。高优先级仅用于可能改变麻醉方式、监测强度、用药或手术时机的事项。
正常且无需行动的指标不要列入。处理建议定位为审核辅助，最终判断由麻醉医生确认。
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


class AnesthesiaPlanRiskAgent:
    """调用大模型筛选麻醉方案关键风险指标并校验输出。"""

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def analyze(
        self,
        risk_portrait: dict[str, Any],
        anesthesia_plan: dict[str, Any],
    ) -> dict[str, Any]:
        if not isinstance(risk_portrait, dict) or not isinstance(risk_portrait.get("risk_dimensions"), list):
            raise ValueError("risk_portrait 结构无效")
        if not isinstance(anesthesia_plan, dict) or not isinstance(anesthesia_plan.get("sections"), dict):
            raise ValueError("anesthesia_plan 结构无效")

        generated = self.llm_client.generate_json(SYSTEM_PROMPT, {
            "risk_portrait": risk_portrait,
            "anesthesia_plan": anesthesia_plan,
        })
        summary = _text(generated.get("summary"), "summary")

        raw_basis = generated.get("screening_basis")
        if not isinstance(raw_basis, dict) or set(raw_basis) != set(BASIS_KEYS):
            raise ValueError("screening_basis 必须包含麻醉方式、患者因素和手术因素")
        screening_basis = {
            key: _text_list(raw_basis.get(key), f"screening_basis.{key}", allow_empty=True)
            for key in BASIS_KEYS
        }

        raw_indicators = generated.get("indicators")
        if not isinstance(raw_indicators, list) or not raw_indicators:
            raise ValueError("indicators 至少需要一个关键指标")

        indicators = []
        for index, raw in enumerate(raw_indicators, start=1):
            path = f"indicators[{index - 1}]"
            if not isinstance(raw, dict):
                raise ValueError(f"{path} 必须是对象")
            priority = _text(raw.get("priority"), f"{path}.priority")
            if priority not in PRIORITIES:
                raise ValueError(f"{path}.priority 必须是高、中或低")
            abnormality = _text(raw.get("abnormality"), f"{path}.abnormality")
            if abnormality not in ABNORMALITY_TYPES:
                raise ValueError(f"{path}.abnormality 类型无效")
            indicators.append({
                "id": f"IND-{index:03d}",
                "category": _text(raw.get("category"), f"{path}.category"),
                "indicator": _text(raw.get("indicator"), f"{path}.indicator"),
                "observed_value": _text(raw.get("observed_value"), f"{path}.observed_value"),
                "abnormality": abnormality,
                "anesthesia_risk": _text(raw.get("anesthesia_risk"), f"{path}.anesthesia_risk"),
                "recommendation": _text(raw.get("recommendation"), f"{path}.recommendation"),
                "priority": priority,
                "source_refs": _text_list(raw.get("source_refs"), f"{path}.source_refs"),
                "confirmation_question": _text(
                    raw.get("confirmation_question"), f"{path}.confirmation_question"
                ),
                "doctor_confirmation": {
                    "status": "pending",
                    "decision": None,
                    "reviewer_name": None,
                    "reviewer_id": None,
                    "comments": None,
                    "confirmed_at": None,
                },
            })

        now = datetime.now(timezone.utc).isoformat()
        high_priority = sum(item["priority"] == "高" for item in indicators)
        return {
            "schema_version": "1.0",
            "module": "麻醉方案风险识别与靶向关键指标分析模块",
            "positioning": "风险审核辅助",
            "summary": summary,
            "screening_basis": screening_basis,
            "indicators": indicators,
            "statistics": {
                "total": len(indicators),
                "high_priority": high_priority,
                "pending": len(indicators),
                "confirmed": 0,
                "adjustment_required": 0,
                "not_applicable": 0,
            },
            "disclaimer": "本结果用于麻醉方案风险审核辅助，每项指标均须由麻醉医生结合原始资料确认，不构成医嘱。",
            "trace": {
                "mode": "llm_generated",
                "source_risk_generated_at": (risk_portrait.get("trace") or {}).get("generated_at"),
                "source_plan_generated_at": (anesthesia_plan.get("trace") or {}).get("generated_at"),
                "generated_at": now,
            },
        }
