import asyncio
import os
import json
import subprocess
import sys
from typing import List, Dict
from config import settings


def _process_error(module_name: str, result: subprocess.CompletedProcess) -> Exception:
    stdout = (result.stdout or '').strip()
    stderr = (result.stderr or '').strip()
    details = '\n'.join(part for part in (stderr, stdout) if part)
    if not details:
        details = f"子进程退出码: {result.returncode}"
    return RuntimeError(f"{module_name}执行失败: {details}")


async def _run_script(cmd: List[str], timeout: int, cwd: str) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    env['PYTHONUTF8'] = '1'
    return await asyncio.to_thread(
        subprocess.run,
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=cwd,
        encoding='utf-8',
        errors='replace',
        env=env
    )

class ModuleOneService:
    @staticmethod
    async def parse_files(file_paths: List[str]) -> Dict:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        parser_script = os.path.join(project_root, 'parser', 'run_parser.py')
        
        if not os.path.exists(parser_script):
            raise FileNotFoundError(f"模块一脚本不存在: {parser_script}")

        normalized_paths = []
        for file_path in file_paths:
            if os.path.isabs(file_path):
                normalized_paths.append(os.path.abspath(file_path))
            else:
                normalized_paths.append(os.path.abspath(os.path.join(backend_dir, file_path)))

        missing_paths = [path for path in normalized_paths if not os.path.isfile(path)]
        if missing_paths:
            raise FileNotFoundError(f"模块一输入文件不存在: {', '.join(missing_paths)}")
        
        try:
            cmd = [sys.executable, parser_script] + normalized_paths
            result = await _run_script(cmd, settings.module1_timeout, project_root)
            
            if result.returncode != 0:
                raise _process_error("模块一", result)
            
            output_file = os.path.join(project_root, 'output', 'preoperative_assessment.json')
            
            if not os.path.exists(output_file):
                raise FileNotFoundError(f"模块一输出文件不存在: {output_file}")
            
            with open(output_file, 'r', encoding='utf-8') as f:
                preoperative_assessment = json.load(f)
            
            return preoperative_assessment
            
        except subprocess.TimeoutExpired:
            raise Exception("模块一执行超时")
        except json.JSONDecodeError as e:
            raise Exception(f"模块一输出JSON解析失败: {str(e)}")

class ModuleTwoService:
    @staticmethod
    async def analyze_risk(preoperative_assessment: Dict) -> Dict:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        risk_agent_script = os.path.join(project_root, 'risk_agent', 'run_agent.py')
        
        if not os.path.exists(risk_agent_script):
            raise FileNotFoundError(f"模块二脚本不存在: {risk_agent_script}")
        
        try:
            input_file = os.path.join(project_root, 'output', 'preoperative_assessment.json')
            with open(input_file, 'w', encoding='utf-8') as f:
                json.dump(preoperative_assessment, f, ensure_ascii=False, indent=2)
            
            cmd = [sys.executable, risk_agent_script]
            result = await _run_script(cmd, settings.module2_timeout, project_root)
            
            if result.returncode != 0:
                raise _process_error("模块二", result)
            
            output_file = os.path.join(project_root, 'output', 'risk_portrait.json')
            
            if not os.path.exists(output_file):
                raise FileNotFoundError(f"模块二输出文件不存在: {output_file}")
            
            with open(output_file, 'r', encoding='utf-8') as f:
                risk_portrait = json.load(f)
            
            return risk_portrait
            
        except subprocess.TimeoutExpired:
            raise Exception("模块二执行超时")
        except json.JSONDecodeError as e:
            raise Exception(f"模块二输出JSON解析失败: {str(e)}")


class ModuleThreeService:
    @staticmethod
    async def recommend_plan(risk_portrait: Dict) -> Dict:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        plan_agent_script = os.path.join(project_root, 'anesthesia_plan_agent', 'run_agent.py')

        if not os.path.exists(plan_agent_script):
            raise FileNotFoundError(f"模块三脚本不存在: {plan_agent_script}")

        try:
            input_file = os.path.join(project_root, 'output', 'risk_portrait.json')
            with open(input_file, 'w', encoding='utf-8') as f:
                json.dump(risk_portrait, f, ensure_ascii=False, indent=2)

            cmd = [sys.executable, plan_agent_script]
            result = await _run_script(cmd, settings.module3_timeout, project_root)

            if result.returncode != 0:
                raise _process_error("模块三", result)

            output_file = os.path.join(project_root, 'output', 'anesthesia_plan_recommendation.json')
            if not os.path.exists(output_file):
                raise FileNotFoundError(f"模块三输出文件不存在: {output_file}")

            with open(output_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except subprocess.TimeoutExpired:
            raise Exception("模块三执行超时")
        except json.JSONDecodeError as e:
            raise Exception(f"模块三输出JSON解析失败: {str(e)}")

    @staticmethod
    def save_plan(anesthesia_plan: Dict) -> None:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        output_file = os.path.join(project_root, 'output', 'anesthesia_plan_recommendation.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(anesthesia_plan, f, ensure_ascii=False, indent=2)


class ModuleFourService:
    @staticmethod
    async def analyze_plan_risks(risk_portrait: Dict, anesthesia_plan: Dict) -> Dict:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        agent_script = os.path.join(project_root, 'anesthesia_plan_risk_agent', 'run_agent.py')

        if not os.path.exists(agent_script):
            raise FileNotFoundError(f"模块四脚本不存在: {agent_script}")

        try:
            inputs = {
                'risk_portrait.json': risk_portrait,
                'anesthesia_plan_recommendation.json': anesthesia_plan,
            }
            output_dir = os.path.join(project_root, 'output')
            os.makedirs(output_dir, exist_ok=True)
            for file_name, payload in inputs.items():
                with open(os.path.join(output_dir, file_name), 'w', encoding='utf-8') as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)

            result = await _run_script(
                [sys.executable, agent_script],
                settings.module4_timeout,
                project_root
            )
            if result.returncode != 0:
                raise _process_error("模块四", result)

            output_file = os.path.join(output_dir, 'anesthesia_plan_risk_analysis.json')
            if not os.path.exists(output_file):
                raise FileNotFoundError(f"模块四输出文件不存在: {output_file}")
            with open(output_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except subprocess.TimeoutExpired:
            raise Exception("模块四执行超时")
        except json.JSONDecodeError as e:
            raise Exception(f"模块四输出JSON解析失败: {str(e)}")

    @staticmethod
    def save_analysis(plan_risk_analysis: Dict) -> None:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        output_file = os.path.join(project_root, 'output', 'anesthesia_plan_risk_analysis.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(plan_risk_analysis, f, ensure_ascii=False, indent=2)


class ModuleFiveService:
    @staticmethod
    async def generate_conversation(
        risk_portrait: Dict,
        anesthesia_plan: Dict,
        plan_risk_analysis: Dict,
    ) -> Dict:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        agent_script = os.path.join(
            project_root, 'anesthesia_conversation_agent', 'run_agent.py'
        )
        if not os.path.exists(agent_script):
            raise FileNotFoundError(f"模块五脚本不存在: {agent_script}")

        try:
            output_dir = os.path.join(project_root, 'output')
            os.makedirs(output_dir, exist_ok=True)
            inputs = {
                'risk_portrait.json': risk_portrait,
                'anesthesia_plan_recommendation.json': anesthesia_plan,
                'anesthesia_plan_risk_analysis.json': plan_risk_analysis,
            }
            for file_name, payload in inputs.items():
                with open(os.path.join(output_dir, file_name), 'w', encoding='utf-8') as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)

            result = await _run_script(
                [sys.executable, agent_script],
                settings.module5_timeout,
                project_root,
            )
            if result.returncode != 0:
                raise _process_error("模块五", result)

            output_file = os.path.join(output_dir, 'anesthesia_consent_conversation.json')
            if not os.path.exists(output_file):
                raise FileNotFoundError(f"模块五输出文件不存在: {output_file}")
            with open(output_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except subprocess.TimeoutExpired:
            raise Exception("模块五执行超时")
        except json.JSONDecodeError as e:
            raise Exception(f"模块五输出JSON解析失败: {str(e)}")

    @staticmethod
    def save_conversation(conversation: Dict) -> None:
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        project_root = os.path.dirname(backend_dir)
        output_file = os.path.join(
            project_root, 'output', 'anesthesia_consent_conversation.json'
        )
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(conversation, f, ensure_ascii=False, indent=2)

module_one_service = ModuleOneService()
module_two_service = ModuleTwoService()
module_three_service = ModuleThreeService()
module_four_service = ModuleFourService()
module_five_service = ModuleFiveService()
