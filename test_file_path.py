#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试脚本：验证文件路径和PDF读取
"""

import sys
import os

# 测试文件路径
test_files = [
    r"D:\CODE\111\backend\storage\files\20260731_033250_01_检验单.pdf",
    r"D:\CODE\111\backend\storage\files\20260731_033252_02_影像报告.pdf",
]

print("="*60)
print("文件路径测试")
print("="*60)

for pdf_path in test_files:
    print(f"\n测试文件: {pdf_path}")
    print(f"  - 文件存在: {os.path.exists(pdf_path)}")
    print(f"  - 是文件: {os.path.isfile(pdf_path)}")
    
    if os.path.exists(pdf_path):
        print(f"  - 文件大小: {os.path.getsize(pdf_path)} bytes")
        
        # 尝试读取文件
        try:
            with open(pdf_path, 'rb') as f:
                content = f.read()
                print(f"  - 读取成功: {len(content)} bytes")
                print(f"  - PDF标识: {content[:8]}")
        except Exception as e:
            print(f"  - 读取失败: {e}")
    else:
        print(f"  - ❌ 文件不存在")

# 测试从命令行参数传递
if len(sys.argv) > 1:
    print("\n" + "="*60)
    print("命令行参数测试")
    print("="*60)
    
    for i, arg in enumerate(sys.argv[1:], 1):
        print(f"\n参数 {i}: {arg}")
        print(f"  - 文件存在: {os.path.exists(arg)}")