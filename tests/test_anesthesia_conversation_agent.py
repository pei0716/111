import unittest

from anesthesia_conversation_agent.agent import (
    AnesthesiaConversationAgent,
    SECTION_LABELS,
)


class FakeLLM:
    def __init__(self, response):
        self.response = response
        self.payload = None

    def generate_json(self, _system_prompt, payload):
        self.payload = payload
        return self.response


def conversation_item(label):
    return {
        "topic": label,
        "professional_version": f"{label}的专业说明",
        "plain_language_version": f"{label}的通俗解释",
        "discussion_points": ["请患者确认是否理解"],
        "source_refs": ["IND-001"],
    }


class AnesthesiaConversationAgentTests(unittest.TestCase):
    def setUp(self):
        self.risk_portrait = {
            "patient_overview": {
                "surgery_name": "腹腔镜胆囊切除术",
                "asa_class": "II",
                "underlying_diseases": ["高血压"],
            },
            "trace": {"generated_at": "2026-07-31T00:00:00Z"},
        }
        self.plan = {
            "sections": {"anesthesia_method": {"items": []}},
            "trace": {"generated_at": "2026-07-31T01:00:00Z"},
        }
        self.plan_risk = {
            "screening_basis": {"anesthesia_methods": ["气管插管全身麻醉"]},
            "indicators": [{"id": "IND-001", "priority": "高"}],
            "trace": {"generated_at": "2026-07-31T02:00:00Z"},
        }
        self.response = {
            "summary": "重点说明高血压相关循环风险。",
            "opening_statement": "下面介绍拟采用的麻醉方式及相关风险。",
            "closing_checklist": ["确认患者已经理解并有机会提问"],
            "sections": {
                key: [conversation_item(label)]
                for key, label in SECTION_LABELS.items()
            },
        }

    def test_generates_professional_and_plain_versions_as_draft(self):
        llm = FakeLLM(self.response)

        result = AnesthesiaConversationAgent(llm).generate(
            self.risk_portrait,
            self.plan,
            self.plan_risk,
        )

        self.assertEqual("知情谈话辅助", result["positioning"])
        self.assertEqual("draft", result["workflow"]["status"])
        self.assertEqual(1, result["workflow"]["version"])
        self.assertEqual(6, len(result["conversation_sections"]))
        first_item = result["conversation_sections"][0]["items"][0]
        self.assertEqual("TALK-001", first_item["id"])
        self.assertTrue(first_item["professional_version"])
        self.assertTrue(first_item["plain_language_version"])
        self.assertEqual(self.plan_risk, llm.payload["plan_risk_analysis"])

    def test_rejects_missing_conversation_section(self):
        self.response["sections"].pop("postoperative_recovery")

        with self.assertRaisesRegex(ValueError, "完整包含六类"):
            AnesthesiaConversationAgent(FakeLLM(self.response)).generate(
                self.risk_portrait,
                self.plan,
                self.plan_risk,
            )


if __name__ == "__main__":
    unittest.main()
