"""培训端 Demo：病例读取、规则评分和智能解析。"""

from __future__ import annotations

from datetime import datetime, timezone
import uuid
from pathlib import Path
import sys
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training_agent.agent import TrainingEvaluationAgent
from risk_agent.llm import OpenAICompatibleClient
from training_agent.cases import CASES


class TrainingService:
    def __init__(self):
        self._cases = {case["id"]: case for case in CASES}
        self._reports: dict[str, dict[str, Any]] = {}

    def list_cases(self) -> list[dict[str, Any]]:
        return [self._public_case(case, include_questions=False) for case in self._cases.values()]

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        case = self._cases.get(case_id)
        return self._public_case(case, include_questions=True) if case else None

    def evaluate(self, case_id: str, answers: dict[str, str], elapsed_seconds: int) -> dict[str, Any]:
        case = self._cases.get(case_id)
        if case is None:
            raise KeyError(case_id)

        total_score = 0
        total_max = 0
        critical_errors = []
        dimension_totals: dict[str, dict[str, int]] = {}
        decision_results = []

        for question in case["questions"]:
            question_id = question["id"]
            selected_id = answers.get(question_id)
            selected = next(
                (option for option in question["options"] if option["id"] == selected_id),
                None,
            )
            score = int(selected.get("score", 0)) if selected else 0
            feedback = (
                selected.get("feedback", "未选择有效选项，请在复盘时补充该决策。")
                if selected
                else "该决策点未完成。"
            )
            critical = bool(selected and selected.get("critical_error"))
            if critical:
                critical_errors.append({"question_id": question_id, "question": question["prompt"]})

            total_score += score
            total_max += question["max_score"]
            dimension = question["dimension"]
            bucket = dimension_totals.setdefault(dimension, {"score": 0, "max_score": 0})
            bucket["score"] += score
            bucket["max_score"] += question["max_score"]
            decision_results.append({
                "question_id": question_id,
                "question": question["prompt"],
                "selected_option_id": selected_id,
                "selected_option_text": selected.get("text") if selected else "未选择",
                "score": score,
                "max_score": question["max_score"],
                "critical_error": critical,
                "feedback": feedback,
                "recommended_option_id": question["recommended_option"],
            })

        overall_score = round(total_score / total_max * 100) if total_max else 0
        scoring = {
            "overall_score": overall_score,
            "passed": overall_score >= 80 and not critical_errors,
            "dimension_scores": {
                dimension: {
                    **bucket,
                    "percentage": round(bucket["score"] / bucket["max_score"] * 100)
                    if bucket["max_score"] else 0,
                }
                for dimension, bucket in dimension_totals.items()
            },
            "critical_errors": critical_errors,
            "decision_results": decision_results,
        }
        explanation = self._create_agent().explain(case, scoring)
        attempt_id = str(uuid.uuid4())
        report = {
            "attempt_id": attempt_id,
            "case_id": case_id,
            "case_title": case["title"],
            "mode": "practice",
            "elapsed_seconds": max(0, elapsed_seconds),
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "overall_score": overall_score,
            "grade": self._grade(overall_score, critical_errors),
            "passed": scoring["passed"],
            "dimension_scores": scoring["dimension_scores"],
            "critical_errors": critical_errors,
            "decision_results": decision_results,
            "feedback": explanation,
            "disclaimer": "本报告用于培训练习和复盘，不代表临床能力认证或医疗建议。",
        }
        self._reports[attempt_id] = report
        return report

    def get_report(self, attempt_id: str) -> dict[str, Any] | None:
        return self._reports.get(attempt_id)

    def _create_agent(self) -> TrainingEvaluationAgent:
        try:
            return TrainingEvaluationAgent(OpenAICompatibleClient.from_env())
        except Exception:
            return TrainingEvaluationAgent()

    @staticmethod
    def _grade(score: int, critical_errors: list[dict[str, Any]]) -> str:
        if critical_errors:
            return "需重点复盘"
        if score >= 90:
            return "优秀"
        if score >= 80:
            return "良好"
        if score >= 60:
            return "需加强"
        return "未通过"

    @staticmethod
    def _public_case(case: dict[str, Any], include_questions: bool) -> dict[str, Any]:
        result = {
            key: case[key]
            for key in (
                "id", "title", "category", "difficulty", "estimated_minutes",
                "focus", "patient_profile", "initial_assessment",
            )
        }
        if include_questions:
            result["questions"] = [
                {
                    "id": question["id"],
                    "prompt": question["prompt"],
                    "dimension": question["dimension"],
                    "options": [
                        {"id": option["id"], "text": option["text"]}
                        for option in question["options"]
                    ],
                }
                for question in case["questions"]
            ]
        return result


training_service = TrainingService()
