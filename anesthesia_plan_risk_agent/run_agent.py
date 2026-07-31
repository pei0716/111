#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""模块四入口：审核已有麻醉方案并输出关键指标闭环。"""

import json
import sys
import traceback
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from anesthesia_plan_risk_agent.agent import AnesthesiaPlanRiskAgent
from risk_agent.llm import OpenAICompatibleClient


def main() -> int:
    risk_file = project_root / "output" / "risk_portrait.json"
    plan_file = project_root / "output" / "anesthesia_plan_recommendation.json"
    output_file = project_root / "output" / "anesthesia_plan_risk_analysis.json"

    missing = [str(path) for path in (risk_file, plan_file) if not path.is_file()]
    if missing:
        print(f"输入文件不存在: {', '.join(missing)}", file=sys.stderr)
        return 1

    try:
        with risk_file.open("r", encoding="utf-8-sig") as handle:
            risk_portrait = json.load(handle)
        with plan_file.open("r", encoding="utf-8-sig") as handle:
            anesthesia_plan = json.load(handle)

        print("初始化麻醉方案风险审核智能体...")
        agent = AnesthesiaPlanRiskAgent(OpenAICompatibleClient.from_env())
        print("开始筛选靶向关键指标...")
        analysis = agent.analyze(risk_portrait, anesthesia_plan)

        output_file.parent.mkdir(parents=True, exist_ok=True)
        with output_file.open("w", encoding="utf-8") as handle:
            json.dump(analysis, handle, ensure_ascii=False, indent=2)
        print(f"风险审核结果已保存到: {output_file}")
        return 0
    except Exception as exc:
        print(f"模块四执行失败: {exc}", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
