from __future__ import annotations

import json
import unittest
from pathlib import Path

from risk_agent import PerioperativeRiskAgent
from risk_agent.llm import OpenAICompatibleClient, _parse_json_object


ROOT = Path(__file__).resolve().parents[1]


class FailingLLM:
    def generate_json(self, system_prompt, user_payload):
        raise RuntimeError("service unavailable")


class SuccessfulLLM:
    def generate_json(self, system_prompt, user_payload):
        self.system_prompt = system_prompt
        self.user_payload = user_payload
        return {
            "summary": "模型归纳摘要",
            "dimension_overviews": {
                name: f"{name}模型概述"
                for name in ("气道", "循环", "呼吸", "凝血", "代谢", "肝肾功能", "术后恢复")
            },
        }


class FakeCompletions:
    def __init__(self, content):
        self.content = content
        self.request = None

    def create(self, **request):
        self.request = request
        message = type("Message", (), {"content": self.content})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


class FakeSDKClient:
    def __init__(self, content):
        self.completions = FakeCompletions(content)
        self.chat = type("Chat", (), {"completions": self.completions})()


class PerioperativeRiskAgentTests(unittest.TestCase):
    def test_sparse_module_one_output_is_not_mislabelled_low_risk(self):
        payload = json.loads((ROOT / "output" / "preoperative_assessment.json").read_text(encoding="utf-8"))
        result = PerioperativeRiskAgent.default().analyze(payload)

        self.assertEqual(result["overall_risk_level"], "信息不足")
        self.assertIn("ASA分级", result["missing_information"])
        serialized = json.dumps(result, ensure_ascii=False)
        self.assertNotIn(payload["姓名"], serialized)
        self.assertNotIn(payload["住院号"], serialized)

    def test_nested_complete_high_risk_case_covers_all_dimensions(self):
        payload = {
            "患者基本信息": {"年龄": 72, "体重_公斤": 100, "身高_厘米": 165, "性别": "男"},
            "ASA分级": "III级",
            "手术信息": {"手术名称": "开腹胃切除术", "手术紧急程度": "择期"},
            "病史": {"合并症": ["冠心病", "COPD"], "过敏史": "青霉素过敏", "当前用药": "阿司匹林"},
            "气道评估": {"Mallampati分级": "III", "张口度": "<4cm", "颈部活动度": "受限"},
            "心血管系统": {"血压": "170/105 mmHg", "心电图结论": "ST-T改变"},
            "呼吸系统": {"呼吸频率": "22次/分", "血氧饱和度": "92%"},
            "检验结果": {
                "血常规": {"PLT": 40},
                "凝血功能": {"INR": 1.7},
                "代谢": {"空腹血糖": "8.2 mmol/L", "钾": 3.0},
                "肝功能": {"ALT": 90, "AST": 85},
                "肾功能": {"肌酐": 120},
            },
            "既往麻醉史": {"有无既往麻醉": "是", "既往麻醉并发症": "术后恶心呕吐"},
        }
        result = PerioperativeRiskAgent.default().analyze(payload)

        self.assertEqual(result["patient_overview"]["bmi"], 36.7)
        self.assertEqual(result["patient_overview"]["bmi_source"], "由身高体重计算")
        self.assertEqual(result["patient_overview"]["underlying_diseases"], ["冠心病", "COPD"])
        self.assertEqual(result["patient_overview"]["allergy_history"], ["青霉素过敏"])
        self.assertEqual(result["patient_overview"]["medication_history"], ["阿司匹林"])
        self.assertEqual(result["overall_risk_level"], "高")
        self.assertEqual(result["data_completeness"]["assessed_dimensions"], 7)
        self.assertTrue(all(card["risk_level"] == "高" for card in result["risk_dimensions"]))
        self.assertTrue(all(card["findings"] for card in result["risk_dimensions"]))

    def test_llm_failure_falls_back_to_rules(self):
        result = PerioperativeRiskAgent.default(FailingLLM()).analyze({
            "手术名称": "腹腔镜胆囊切除术",
            "呼吸频率": 18,
        })
        self.assertEqual(result["trace"]["mode"], "rules_only")
        self.assertEqual(result["trace"]["llm_error"], "service unavailable")

    def test_openai_sdk_call_matches_demo_parameters(self):
        sdk = FakeSDKClient('```json\n{"summary": "ok"}\n```')
        client = OpenAICompatibleClient(
            api_key="test-key", model="test-model", base_url="https://example.test/v1", client=sdk
        )
        result = client.generate_json("system prompt", {"患者": "已脱敏"})

        self.assertEqual(result, {"summary": "ok"})
        request = sdk.completions.request
        self.assertEqual(request["model"], "test-model")
        self.assertFalse(request["stream"])
        self.assertEqual(request["reasoning_effort"], "high")
        self.assertEqual(request["extra_body"], {"thinking": {"type": "enabled"}})
        self.assertEqual(json.loads(request["messages"][1]["content"]), {"患者": "已脱敏"})

    def test_successful_llm_only_rewrites_summary_and_overviews(self):
        llm = SuccessfulLLM()
        agent = PerioperativeRiskAgent.default(llm)
        payload = {"手术名称": "腹腔镜胆囊切除术", "呼吸频率": 18}
        rules_result = PerioperativeRiskAgent.default().analyze(payload)
        result = agent.analyze(payload)

        self.assertEqual(result["trace"]["mode"], "llm_augmented")
        self.assertEqual(result["summary"], "模型归纳摘要")
        self.assertEqual(result["overall_risk_level"], rules_result["overall_risk_level"])
        self.assertEqual(result["missing_information"], rules_result["missing_information"])
        for actual, expected in zip(result["risk_dimensions"], rules_result["risk_dimensions"]):
            self.assertEqual(actual["risk_level"], expected["risk_level"])
            self.assertEqual(actual["findings"], expected["findings"])
        deterministic = llm.user_payload["deterministic_assessment"]
        self.assertEqual(deterministic["overall_risk_level"], "信息不足")
        self.assertIn("ASA分级", deterministic["missing_information"])

    def test_llm_json_parser_rejects_non_object(self):
        with self.assertRaisesRegex(RuntimeError, "顶层必须是对象"):
            _parse_json_object("[]")


if __name__ == "__main__":
    unittest.main()
