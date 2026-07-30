import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from risk_agent import run_agent


class FakeAgent:
    def __init__(self):
        self.payload = None

    def analyze(self, payload):
        self.payload = payload
        return {
            "patient_overview": {"age": 58},
            "overall_risk_level": "中",
            "risk_dimensions": [],
            "data_completeness": {"status": "完整"},
        }


class RunAgentTests(unittest.TestCase):
    def test_main_uses_concrete_llm_client_and_analyze_method(self):
        fake_agent = FakeAgent()
        fake_llm = object()

        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            output_dir = project_root / "output"
            output_dir.mkdir()
            input_payload = {"患者基本信息": {"年龄": 58}}
            (output_dir / "preoperative_assessment.json").write_text(
                json.dumps(input_payload, ensure_ascii=False),
                encoding="utf-8",
            )

            with (
                patch.object(run_agent, "project_root", project_root),
                patch.object(
                    run_agent.OpenAICompatibleClient,
                    "from_env",
                    return_value=fake_llm,
                ) as from_env,
                patch.object(
                    run_agent.PerioperativeRiskAgent,
                    "default",
                    return_value=fake_agent,
                ) as default,
            ):
                run_agent.main()

            from_env.assert_called_once_with()
            default.assert_called_once_with(llm_client=fake_llm)
            self.assertEqual(input_payload, fake_agent.payload)
            saved = json.loads((output_dir / "risk_portrait.json").read_text(encoding="utf-8"))
            self.assertEqual("中", saved["overall_risk_level"])


if __name__ == "__main__":
    unittest.main()
