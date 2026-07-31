#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""模块三入口：读取风险画像并生成麻醉方案辅助推荐。"""

import json
import sys
import traceback
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from anesthesia_plan_agent.agent import AnesthesiaPlanAgent
from risk_agent.llm import OpenAICompatibleClient


def main() -> int:
    input_file = project_root / "output" / "risk_portrait.json"
    output_file = project_root / "output" / "anesthesia_plan_recommendation.json"

    if not input_file.is_file():
        print(f"输入文件不存在: {input_file}", file=sys.stderr)
        return 1

    try:
        print(f"读取风险画像: {input_file}")
        with input_file.open("r", encoding="utf-8-sig") as handle:
            risk_portrait = json.load(handle)

        print("初始化麻醉方案推荐智能体...")
        llm_client = OpenAICompatibleClient.from_env()
        agent = AnesthesiaPlanAgent(llm_client)

        print("开始生成麻醉方案辅助推荐...")
        recommendation = agent.recommend(risk_portrait)

        output_file.parent.mkdir(parents=True, exist_ok=True)
        with output_file.open("w", encoding="utf-8") as handle:
            json.dump(recommendation, handle, ensure_ascii=False, indent=2)
        print(f"辅助推荐已保存到: {output_file}")
        return 0
    except Exception as exc:
        print(f"模块三执行失败: {exc}", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
