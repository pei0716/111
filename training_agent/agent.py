"""将结构化训练评分转换为可读的解析反馈。"""

from __future__ import annotations

from typing import Any

from risk_agent.llm import LLMClient


SYSTEM_PROMPT = """你是麻醉岗位培训反馈助手。输入包含一个经过专家预设的病例、学员每个决策点的选择、
规则评分结果和标准解析。请生成培训复盘反馈，不得修改分数，不得虚构病例资料，不得给出脱离
输入的精确处方或剂量。反馈应指出学员做得好的地方、最需要改进的风险识别或处置、遗漏的关键点，
并用简洁、可学习的语言解释原因。内容定位为培训反馈，不是临床医嘱。

只返回合法 JSON：
{
  "summary": "不超过150字的总体评价",
  "strengths": ["表现较好的决策"],
  "improvements": ["最需要改进的决策"],
  "next_steps": ["建议复习或再次练习的方向"]
}
"""


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} 必须是非空字符串")
    return value.strip()


def _list(value: Any, field: str) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{field} 必须是数组")
    return [_text(item, f"{field}[]") for item in value]


class TrainingEvaluationAgent:
    """仅生成文字反馈，分数和关键错误由规则引擎控制。"""

    def __init__(self, llm_client: LLMClient | None = None):
        self.llm_client = llm_client

    def explain(self, case: dict[str, Any], scoring: dict[str, Any]) -> dict[str, Any]:
        fallback = self._fallback(scoring)
        if self.llm_client is None:
            return fallback
        try:
            generated = self.llm_client.generate_json(SYSTEM_PROMPT, {
                "case": case,
                "scoring": scoring,
            })
            return {
                "summary": _text(generated.get("summary"), "summary"),
                "strengths": _list(generated.get("strengths"), "strengths"),
                "improvements": _list(generated.get("improvements"), "improvements"),
                "next_steps": _list(generated.get("next_steps"), "next_steps"),
                "mode": "llm_generated",
            }
        except Exception as exc:
            fallback["mode"] = "rule_fallback"
            fallback["llm_error"] = str(exc)
            return fallback

    @staticmethod
    def _fallback(scoring: dict[str, Any]) -> dict[str, Any]:
        score = scoring["overall_score"]
        critical = scoring.get("critical_errors", [])
        missed = [item for item in scoring["decision_results"] if item["score"] < item["max_score"]]
        strengths = [
            item["question"] for item in scoring["decision_results"]
            if item["score"] == item["max_score"]
        ] or ["完成了全部决策点"]
        improvements = [
            item["feedback"] for item in missed[:3]
        ] or ["继续保持结构化评估和团队沟通"]
        if critical:
            summary = f"本次训练得分 {score} 分，存在 {len(critical)} 项需要优先复盘的严重错误。"
        elif score >= 80:
            summary = f"本次训练得分 {score} 分，整体决策路径较完整，建议继续巩固关键风险处置。"
        else:
            summary = f"本次训练得分 {score} 分，建议重点复习风险识别和关键处置节点。"
        return {
            "summary": summary,
            "strengths": strengths,
            "improvements": improvements,
            "next_steps": [
                f"重新练习本病例的 {len(missed)} 个非满分决策点",
                "结合病例参考解析复盘患者安全优先级",
            ],
            "mode": "rule_fallback",
        }
