from __future__ import annotations

import unittest

from anesthesia_plan_agent.agent import AnesthesiaPlanAgent, SECTION_LABELS


def recommendation_item(title: str) -> dict:
    return {
        "title": title,
        "recommendation": f"{title}辅助建议",
        "rationale": "依据患者风险画像和手术类型",
        "cautions": ["由麻醉医生结合现场评估确认"],
        "related_risks": ["循环"],
        "priority": "高",
    }


class FakeLLM:
    def __init__(self, response: dict):
        self.response = response
        self.system_prompt = None
        self.payload = None

    def generate_json(self, system_prompt, payload):
        self.system_prompt = system_prompt
        self.payload = payload
        return self.response


class AnesthesiaPlanAgentTests(unittest.TestCase):
    def setUp(self):
        self.risk_portrait = {
            "patient_overview": {
                "surgery_name": "腹腔镜胆囊切除术",
                "asa_class": "II",
            },
            "overall_risk_level": "中",
            "data_completeness": {"status": "完整"},
            "missing_information": [],
            "risk_dimensions": [{"dimension": "循环", "risk_level": "中"}],
            "trace": {"generated_at": "2026-07-31T00:00:00Z", "matched_rule_ids": ["R1"]},
        }
        self.valid_response = {
            "summary": "以下内容为辅助推荐，需麻醉医生审核。",
            "review_focus": ["确认最终麻醉方式"],
            "sections": {
                key: [recommendation_item(label)] for key, label in SECTION_LABELS.items()
            },
        }

    def test_generates_five_sections_with_pending_review(self):
        llm = FakeLLM(self.valid_response)

        result = AnesthesiaPlanAgent(llm).recommend(self.risk_portrait)

        self.assertEqual("辅助推荐", result["positioning"])
        self.assertEqual(set(SECTION_LABELS), set(result["sections"]))
        self.assertTrue(all(section["items"] for section in result["sections"].values()))
        self.assertEqual("pending", result["review"]["status"])
        self.assertIsNone(result["review"]["reviewer_name"])
        self.assertIn("必须由麻醉医生", result["disclaimer"])
        self.assertIs(llm.payload, self.risk_portrait)

    def test_rejects_missing_recommendation_section(self):
        self.valid_response["sections"].pop("postoperative_analgesia")

        with self.assertRaisesRegex(ValueError, "完整包含五类"):
            AnesthesiaPlanAgent(FakeLLM(self.valid_response)).recommend(self.risk_portrait)


if __name__ == "__main__":
    unittest.main()
