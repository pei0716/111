import io
import os
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, mock_open, patch


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

config_module = types.ModuleType("config")
config_module.settings = types.SimpleNamespace(
    storage_path="./storage/files",
    max_file_size=50 * 1024 * 1024,
    max_total_size=300 * 1024 * 1024,
    module1_timeout=300,
    module2_timeout=300,
    module3_timeout=300,
    module4_timeout=300,
    module5_timeout=300,
)
sys.modules.setdefault("config", config_module)

from services import module_service


class ModuleOneServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_relative_upload_path_is_resolved_from_backend_directory(self):
        process_result = subprocess.CompletedProcess([], 0, stdout="ok", stderr="")
        relative_path = os.path.join("storage", "files", "test.pdf")
        expected_path = os.path.abspath(os.path.join(str(BACKEND_DIR), relative_path))

        with (
            patch.object(module_service.os.path, "exists", return_value=True),
            patch.object(module_service.os.path, "isfile", return_value=True),
            patch.object(module_service, "_run_script", AsyncMock(return_value=process_result)) as run_script,
            patch("builtins.open", return_value=io.StringIO('{"患者基本信息": {}}')),
        ):
            result = await module_service.ModuleOneService.parse_files([relative_path])

        self.assertEqual({"患者基本信息": {}}, result)
        command = run_script.await_args.args[0]
        self.assertEqual(sys.executable, command[0])
        self.assertEqual(expected_path, command[2])

    def test_process_error_includes_stderr_and_stdout(self):
        result = subprocess.CompletedProcess(
            [],
            1,
            stdout="读取PDF失败：文件不存在",
            stderr="ValueError: 没有成功添加任何PDF文件",
        )

        message = str(module_service._process_error("模块一", result))

        self.assertIn("ValueError", message)
        self.assertIn("读取PDF失败", message)


class ScriptEnvironmentTests(unittest.IsolatedAsyncioTestCase):
    async def test_child_process_uses_utf8_environment(self):
        completed = subprocess.CompletedProcess([], 0, stdout="", stderr="")

        with patch.object(
            module_service.subprocess,
            "run",
            return_value=completed,
        ) as run:
            result = await module_service._run_script(
                [sys.executable, "script.py"],
                timeout=10,
                cwd=str(PROJECT_ROOT),
            )

        self.assertIs(completed, result)
        self.assertEqual("utf-8", run.call_args.kwargs["env"]["PYTHONIOENCODING"])
        self.assertEqual("replace", run.call_args.kwargs["errors"])


class ModuleThreeServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_module_three_runs_agent_and_reads_recommendation(self):
        process_result = subprocess.CompletedProcess([], 0, stdout="ok", stderr="")
        recommendation = '{"positioning":"辅助推荐","sections":{}}'

        with (
            patch.object(module_service.os.path, "exists", return_value=True),
            patch.object(module_service, "_run_script", AsyncMock(return_value=process_result)) as run_script,
            patch("builtins.open", mock_open(read_data=recommendation)),
        ):
            result = await module_service.ModuleThreeService.recommend_plan({"overall_risk_level": "中"})

        self.assertEqual("辅助推荐", result["positioning"])
        command = run_script.await_args.args[0]
        self.assertEqual(sys.executable, command[0])
        self.assertTrue(command[1].endswith(os.path.join("anesthesia_plan_agent", "run_agent.py")))


class ModuleFourServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_module_four_runs_agent_and_reads_analysis(self):
        process_result = subprocess.CompletedProcess([], 0, stdout="ok", stderr="")
        analysis = '{"positioning":"风险审核辅助","indicators":[]}'

        with (
            patch.object(module_service.os.path, "exists", return_value=True),
            patch.object(module_service, "_run_script", AsyncMock(return_value=process_result)) as run_script,
            patch("builtins.open", mock_open(read_data=analysis)),
        ):
            result = await module_service.ModuleFourService.analyze_plan_risks(
                {"risk_dimensions": []},
                {"sections": {}},
            )

        self.assertEqual("风险审核辅助", result["positioning"])
        command = run_script.await_args.args[0]
        self.assertEqual(sys.executable, command[0])
        self.assertTrue(command[1].endswith(os.path.join("anesthesia_plan_risk_agent", "run_agent.py")))


class ModuleFiveServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_module_five_runs_agent_and_reads_conversation(self):
        process_result = subprocess.CompletedProcess([], 0, stdout="ok", stderr="")
        conversation = '{"positioning":"知情谈话辅助","conversation_sections":[]}'

        with (
            patch.object(module_service.os.path, "exists", return_value=True),
            patch.object(
                module_service,
                "_run_script",
                AsyncMock(return_value=process_result),
            ) as run_script,
            patch("builtins.open", mock_open(read_data=conversation)),
        ):
            result = await module_service.ModuleFiveService.generate_conversation(
                {"patient_overview": {}},
                {"sections": {}},
                {"indicators": []},
            )

        self.assertEqual("知情谈话辅助", result["positioning"])
        command = run_script.await_args.args[0]
        self.assertEqual(sys.executable, command[0])
        self.assertTrue(command[1].endswith(os.path.join(
            "anesthesia_conversation_agent", "run_agent.py"
        )))


if __name__ == "__main__":
    unittest.main()
