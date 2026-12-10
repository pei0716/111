#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模块一入口脚本：解析上传的PDF文件，生成preoperative_assessment.json
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from parser.llm_preoperative_parser import extract_preoperative_assessment
import json

def main():
    """主函数：解析PDF文件，生成preoperative_assessment.json"""
    
    # 1. 获取PDF文件路径
    if len(sys.argv) > 1:
        # 从命令行参数获取
        pdf_files = sys.argv[1:]
        print(f"从命令行参数获取到 {len(pdf_files)} 个PDF文件：")
    else:
        # 从assets目录获取
        assets_dir = os.path.join(project_root, "assets")
        pdf_files = []
        
        if os.path.exists(assets_dir):
            for file in os.listdir(assets_dir):
                if file.lower().endswith(".pdf"):
                    pdf_files.append(os.path.join(assets_dir, file))
            pdf_files.sort()
            print(f"从 {assets_dir} 目录找到 {len(pdf_files)} 个PDF文件：")
        else:
            print(f"assets目录不存在：{assets_dir}")
            print("使用方法：python run_parser.py <pdf_file1> <pdf_file2> ...")
            sys.exit(1)
    
    if not pdf_files:
        print("未找到PDF文件")
        sys.exit(1)
    
    # 验证文件存在
    valid_files = []
    for f in pdf_files:
        print(f"   - {os.path.basename(f)}")
        print(f"     路径: {f}")
        print(f"     存在: {os.path.exists(f)}")
        
        if os.path.exists(f):
            valid_files.append(f)
        else:
            print(f"     文件不存在，跳过")
    
    if not valid_files:
        print("没有有效的PDF文件")
        sys.exit(1)
    
    pdf_files = valid_files
    
    # 2. 调用API提取
    print("\n开始解析PDF文件...")
    
    try:
        result = extract_preoperative_assessment(
            pdf_files=pdf_files,
            model="glm-4.6v-flashx",
            enable_thinking=True
        )
        print("PDF解析成功")
    except Exception as e:
        print(f"PDF解析失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # 3. 输出结果
    print("\n" + "="*60)
    print("术前评估结果")
    print("="*60)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 4. 保存结果
    output_dir = os.path.join(project_root, "output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "preoperative_assessment.json")
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n结果已保存至：{output_path}")

if __name__ == "__main__":
    main()
