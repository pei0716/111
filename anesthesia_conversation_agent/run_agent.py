#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""模块五入口：生成麻醉知情谈话辅助内容。"""

import json
import sys
import traceback
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from anesthesia_conversation_agent.agent import AnesthesiaConversationAgent
from risk_agent.llm import OpenAICompatibleClient


def main() -> int:
    output_dir = project_root / "output"
    input_files = {
        "risk_portrait": output_dir / "risk_portrait.json",
        "anesthesia_plan": output_dir / "anesthesia_plan_recommendation.json",
        "plan_risk_analysis": output_dir / "anesthesia_plan_risk_analysis.json",
    }
    missing = [str(path) for path in input_files.values() if not path.is_file()]
    if missing:
        print(f"输入文件不存在: {', '.join(missing)}", file=sys.stderr)
        return 1

    try:
        payloads = {}
        for name, path in input_files.items():
            with path.open("r", encoding="utf-8-sig") as handle:
                payloads[name] = json.load(handle)

        print("初始化麻醉知情谈话辅助生成智能体...")
        agent = AnesthesiaConversationAgent(OpenAICompatibleClient.from_env())
        print("开始生成个体化谈话提纲...")
        conversation = agent.generate(
            payloads["risk_portrait"],
            payloads["anesthesia_plan"],
            payloads["plan_risk_analysis"],
        )

        output_file = output_dir / "anesthesia_consent_conversation.json"
        with output_file.open("w", encoding="utf-8") as handle:
            json.dump(conversation, handle, ensure_ascii=False, indent=2)
        print(f"谈话辅助内容已保存到: {output_file}")
        return 0
    except Exception as exc:
        print(f"模块五执行失败: {exc}", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
