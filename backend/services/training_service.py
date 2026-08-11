"""培训端 Demo：病例读取、规则评分和智能解析。"""

from __future__ import annotations

from datetime import datetime, timezone
from copy import deepcopy
import json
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
        self._storage_file = PROJECT_ROOT / "output" / "managed_training_cases.json"
        self._cases = self._load_cases()
        self._reports: dict[str, dict[str, Any]] = {}

    def list_cases(self) -> list[dict[str, Any]]:
        return [
            self._public_case(case, include_questions=False)
            for case in self._cases.values()
            if case.get("publication_status") == "published"
        ]

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        case = self._cases.get(case_id)
        return (
            self._public_case(case, include_questions=True)
            if case and case.get("publication_status") == "published"
            else None
        )

    def list_managed_cases(self) -> list[dict[str, Any]]:
        return [deepcopy(case) for case in self._cases.values()]

    def get_managed_case(self, case_id: str) -> dict[str, Any] | None:
        case = self._cases.get(case_id)
        return deepcopy(case) if case else None

    def update_managed_case(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if case_id not in self._cases:
            raise KeyError(case_id)
        normalized = self._validate_managed_case(case_id, payload)
        self._cases[case_id] = normalized
        self._save_cases()
        return deepcopy(normalized)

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

    def _load_cases(self) -> dict[str, dict[str, Any]]:
        if self._storage_file.is_file():
            try:
                stored = json.loads(self._storage_file.read_text(encoding="utf-8"))
                if isinstance(stored, list) and stored:
                    return {
                        case["id"]: case
                        for case in stored
                        if isinstance(case, dict) and isinstance(case.get("id"), str)
                    }
            except (OSError, json.JSONDecodeError):
                pass
        return {
            case["id"]: {**deepcopy(case), "publication_status": "published"}
            for case in CASES
        }

    def _save_cases(self) -> None:
        self._storage_file.parent.mkdir(parents=True, exist_ok=True)
        self._storage_file.write_text(
            json.dumps(list(self._cases.values()), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def _validate_managed_case(case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        required_text = ("title", "category", "difficulty", "patient_profile", "initial_assessment")
        for field in required_text:
            if not isinstance(payload.get(field), str) or not payload[field].strip():
                raise ValueError(f"{field} 不能为空")
        if payload["difficulty"] not in {"初级", "中级", "高级"}:
            raise ValueError("难度必须是初级、中级或高级")
        status = payload.get("publication_status")
        if status not in {"draft", "published", "offline"}:
            raise ValueError("发布状态无效")
        estimated = payload.get("estimated_minutes")
        if not isinstance(estimated, int) or not 1 <= estimated <= 180:
            raise ValueError("预计用时必须为 1 至 180 分钟")
        focus = payload.get("focus")
        if not isinstance(focus, list) or not focus or any(
            not isinstance(item, str) or not item.strip() for item in focus
        ):
            raise ValueError("训练重点不能为空")
        questions = payload.get("questions")
        if not isinstance(questions, list) or not questions:
            raise ValueError("至少需要一个决策点")

        question_ids = set()
        normalized_questions = []
        for question in questions:
            if not isinstance(question, dict):
                raise ValueError("决策点结构无效")
            question_id = str(question.get("id", "")).strip()
            if not question_id or question_id in question_ids:
                raise ValueError("决策点 ID 不能为空或重复")
            question_ids.add(question_id)
            prompt = str(question.get("prompt", "")).strip()
            dimension = str(question.get("dimension", "")).strip()
            max_score = question.get("max_score")
            if not prompt or not dimension:
                raise ValueError("决策题目和评分维度不能为空")
            if not isinstance(max_score, int) or max_score <= 0:
                raise ValueError("决策点满分必须大于 0")
            options = question.get("options")
            if not isinstance(options, list) or len(options) < 2:
                raise ValueError("每个决策点至少需要两个选项")
            option_ids = set()
            normalized_options = []
            for option in options:
                option_id = str(option.get("id", "")).strip()
                text = str(option.get("text", "")).strip()
                feedback = str(option.get("feedback", "")).strip()
                score = option.get("score")
                if not option_id or option_id in option_ids or not text or not feedback:
                    raise ValueError("选项 ID、内容和解析不能为空，且 ID 不能重复")
                if not isinstance(score, int) or not 0 <= score <= max_score:
                    raise ValueError("选项分值必须在 0 和决策点满分之间")
                option_ids.add(option_id)
                normalized_options.append({
                    "id": option_id,
                    "text": text,
                    "score": score,
                    "critical_error": bool(option.get("critical_error", False)),
                    "feedback": feedback,
                })
            recommended = str(question.get("recommended_option", "")).strip()
            if recommended not in option_ids:
                raise ValueError("推荐选项必须对应当前决策点中的一个选项")
            normalized_questions.append({
                "id": question_id,
                "prompt": prompt,
                "dimension": dimension,
                "max_score": max_score,
                "recommended_option": recommended,
                "options": normalized_options,
            })
        return {
            "id": case_id,
            "title": payload["title"].strip(),
            "category": payload["category"].strip(),
            "difficulty": payload["difficulty"],
            "estimated_minutes": estimated,
            "focus": [item.strip() for item in focus],
            "patient_profile": payload["patient_profile"].strip(),
            "initial_assessment": payload["initial_assessment"].strip(),
            "publication_status": status,
            "questions": normalized_questions,
        }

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
