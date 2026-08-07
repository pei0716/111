import unittest
import os
from unittest.mock import patch

from training_agent.agent import TrainingEvaluationAgent
from backend.services.training_service import TrainingService


class FakeLLM:
    def __init__(self, response):
        self.response = response
        self.payload = None

    def generate_json(self, _prompt, payload):
        self.payload = payload
        return self.response


class TrainingServiceTests(unittest.TestCase):
    def test_case_library_has_eight_public_cases_without_answer_keys(self):
        service = TrainingService()
        cases = service.list_cases()

        self.assertEqual(8, len(cases))
        self.assertTrue(all("questions" not in case for case in cases))
        detail = service.get_case(cases[0]["id"])
        self.assertTrue(detail["questions"])
        self.assertNotIn("recommended_option", detail["questions"][0])
        self.assertNotIn("score", detail["questions"][0]["options"][0])

    def test_perfect_attempt_is_passed_and_report_is_reproducible(self):
        service = TrainingService()
        case = service._cases["difficult-airway"]
        answers = {question["id"]: question["recommended_option"] for question in case["questions"]}

        with patch.dict(os.environ, {"LLM_API_KEY": ""}, clear=False):
            report = service.evaluate(case["id"], answers, 90)

        self.assertEqual(100, report["overall_score"])
        self.assertTrue(report["passed"])
        self.assertEqual("优秀", report["grade"])
        self.assertFalse(report["critical_errors"])
        self.assertEqual("rule_fallback", report["feedback"]["mode"])

    def test_critical_error_blocks_pass_even_when_score_is_high(self):
        service = TrainingService()
        with patch.dict(os.environ, {"LLM_API_KEY": ""}, clear=False):
            report = service.evaluate(
                "difficult-airway",
                {"DA-01": "A", "DA-02": "B", "DA-03": "B", "DA-04": "C"},
                120,
            )

        self.assertFalse(report["passed"])
        self.assertEqual("需重点复盘", report["grade"])
        self.assertEqual("DA-03", report["critical_errors"][0]["question_id"])


class TrainingEvaluationAgentTests(unittest.TestCase):
    def test_llm_feedback_is_validated_and_keeps_scoring_outside_agent(self):
        response = {
            "summary": "建议复盘气道策略。",
            "strengths": ["完成了风险识别"],
            "improvements": ["避免重复无效操作"],
            "next_steps": ["再次练习困难气道"],
        }
        scoring = {
            "overall_score": 72,
            "critical_errors": [],
            "decision_results": [],
        }
        result = TrainingEvaluationAgent(FakeLLM(response)).explain({}, scoring)

        self.assertEqual("llm_generated", result["mode"])
        self.assertEqual(72, scoring["overall_score"])


if __name__ == "__main__":
    unittest.main()
