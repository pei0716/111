#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模块二入口脚本：调用风险画像生成器，生成risk_portrait.json
"""

import sys
import os
import json
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from risk_agent.agent import PerioperativeRiskAgent
from risk_agent.llm import OpenAICompatibleClient

def main():
    """主函数：读取preoperative_assessment.json，生成risk_portrait.json"""
    
    # 1. 读取模块一的输出
    input_file = project_root / "output" / "preoperative_assessment.json"
    
    if not input_file.exists():
        print(f"输入文件不存在: {input_file}")
        sys.exit(1)
    
    print(f"读取输入文件: {input_file}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        preoperative_assessment = json.load(f)
    
    # 2. 初始化风险画像生成器
    print("初始化风险画像生成器...")
    
    try:
        # 尝试初始化LLM客户端（可选）
        llm_client = None
        try:
            llm_client = OpenAICompatibleClient.from_env()
            print("LLM客户端初始化成功")
        except Exception as e:
            print(f"LLM客户端初始化失败，将使用纯规则模式: {e}")
        
        # 初始化风险画像生成器
        agent = PerioperativeRiskAgent.default(llm_client=llm_client)
        
    except Exception as e:
        print(f"风险画像生成器初始化失败: {e}")
        sys.exit(1)
    
    # 3. 生成风险画像
    print("开始生成风险画像...")
    
    try:
        risk_portrait = agent.analyze(preoperative_assessment)
        print("风险画像生成成功")
    except Exception as e:
        print(f"风险画像生成失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # 4. 保存结果
    output_dir = project_root / "output"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "risk_portrait.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(risk_portrait, f, ensure_ascii=False, indent=2)
    
    print(f"结果已保存到: {output_file}")
    print("\n" + "="*60)
    print("风险画像摘要")
    print("="*60)
    print(f"患者: {risk_portrait.get('patient_overview', {}).get('age', '未知')}岁")
    print(f"总体风险等级: {risk_portrait.get('overall_risk_level', '未知')}")
    print(f"评估维度数: {len(risk_portrait.get('risk_dimensions', []))}")
    print(f"数据完整度: {risk_portrait.get('data_completeness', {}).get('status', '未知')}")

if __name__ == "__main__":
    main()
