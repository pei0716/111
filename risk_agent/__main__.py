"""命令行入口：python -m risk_agent INPUT [-o OUTPUT] [--llm]。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agent import PerioperativeRiskAgent
from .llm import OpenAICompatibleClient


def main() -> int:
    parser = argparse.ArgumentParser(description="从模块一 JSON 生成围术期风险画像卡片")
    parser.add_argument("input", type=Path, help="preoperative_assessment.json 路径")
    parser.add_argument("-o", "--output", type=Path, default=Path("output/risk_portrait.json"))
    parser.add_argument("--llm", action="store_true", help="使用环境变量配置的大模型增强摘要")
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8-sig") as handle:
        payload = json.load(handle)
    llm = OpenAICompatibleClient.from_env() if args.llm else None
    result = PerioperativeRiskAgent.default(llm).analyze(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
    print(f"风险画像已写入: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
