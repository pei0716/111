import unittest

from anesthesia_plan_risk_agent.agent import AnesthesiaPlanRiskAgent


class FakeLLM:
    def __init__(self, response):
        self.response = response
        self.payload = None

    def generate_json(self, _system_prompt, payload):
        self.payload = payload
        return self.response


class AnesthesiaPlanRiskAgentTests(unittest.TestCase):
    def setUp(self):
        self.risk_portrait = {
            "patient_overview": {"surgery_name": "腹腔镜胆囊切除术"},
            "risk_dimensions": [{"dimension": "循环", "risk_level": "高"}],
            "trace": {"generated_at": "2026-07-31T00:00:00Z"},
        }
        self.anesthesia_plan = {
            "sections": {"anesthesia_method": {"items": []}},
            "trace": {"generated_at": "2026-07-31T01:00:00Z"},
        }
        self.response = {
            "summary": "发现一项需要医生确认的方案冲突。",
            "screening_basis": {
                "anesthesia_methods": ["气管插管全身麻醉"],
                "patient_factors": ["高血压"],
                "surgery_factors": ["腹腔镜气腹"],
            },
            "indicators": [{
                "category": "患者特征",
                "indicator": "心电图结论一致性",
                "observed_value": "报告正常但上游标记高风险",
                "abnormality": "方案冲突",
                "anesthesia_risk": "可能导致监测强度选择失准",
                "recommendation": "复核原始心电图和规则命中依据",
                "priority": "高",
                "source_refs": ["循环", "RULE-CIRCULATION-004"],
                "confirmation_question": "是否确认存在需要加强监测的心电图异常？",
            }],
        }

    def test_builds_pending_indicator_loop_and_statistics(self):
        llm = FakeLLM(self.response)

        result = AnesthesiaPlanRiskAgent(llm).analyze(
            self.risk_portrait,
            self.anesthesia_plan,
        )

        indicator = result["indicators"][0]
        self.assertEqual("IND-001", indicator["id"])
        self.assertEqual("pending", indicator["doctor_confirmation"]["status"])
        self.assertEqual(1, result["statistics"]["high_priority"])
        self.assertEqual(1, result["statistics"]["pending"])
        self.assertEqual("风险审核辅助", result["positioning"])
        self.assertEqual(self.risk_portrait, llm.payload["risk_portrait"])

    def test_rejects_unknown_abnormality_type(self):
        self.response["indicators"][0]["abnormality"] = "正常"

        with self.assertRaisesRegex(ValueError, "类型无效"):
            AnesthesiaPlanRiskAgent(FakeLLM(self.response)).analyze(
                self.risk_portrait,
                self.anesthesia_plan,
            )


if __name__ == "__main__":
    unittest.main()
