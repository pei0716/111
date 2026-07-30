"""
修复测试，诊断为大模型返回的JSON中包含了百分号（%）导致解析失败的问题。
"""

import json
import re
import os

def fix_and_extract_json(file_path):
    """修复并提取 JSON 数据"""
    
    print(f"📂 正在读取文件: {file_path}")
    print("=" * 80)
    
    # 1. 读取原始文件
    with open(file_path, 'r', encoding='utf-8') as f:
        raw_content = f.read()
    
    # 2. 解析外层 JSON
    outer_result = json.loads(raw_content)
    raw_response = outer_result["raw_response"]
    
    # 3. 提取内层 JSON
    json_match = re.search(r'```json\s*(\{.*\})\s*```', raw_response, re.DOTALL)
    clean_text = json_match.group(1)
    
    # 4. 修复常见问题
    print("🔧 修复 JSON 中的常见问题...")
    
    # 问题1: 修复 "血氧饱和度": 99% → "血氧饱和度": "99%"
    # 匹配模式: "键": 数字%  → 改为 "键": "数字%"
    def fix_percent_values(match):
        key = match.group(1)
        value = match.group(2)
        return f'"{key}": "{value}%"'
    
    # 匹配 "键": 数字%, 注意要处理可能的空格
    pattern = r'"([^"]+)":\s*(\d+)%'
    fixed_text = re.sub(pattern, r'"\1": "\2%"', clean_text)
    
    if fixed_text != clean_text:
        print("   ✅ 修复了百分比值（如 99% → \"99%\"）")
    
    # 问题2: 检查是否有其他异常值
    # 例如: "血压": "138/84 mmHg" 这种已经是字符串，没问题
    
    # 5. 尝试解析修复后的 JSON
    print("\n" + "=" * 80)
    print("🔧 尝试解析修复后的 JSON...")
    
    try:
        result = json.loads(fixed_text)
        print("✅ JSON 解析成功！")
        
        # 验证修复后的数据
        if "呼吸系统" in result:
            spo2 = result["呼吸系统"].get("血氧饱和度", "未找到")
            print(f"\n📊 修复后的血氧饱和度值: {spo2}")
            print(f"   类型: {type(spo2).__name__}")
        
        # 保存修复后的 JSON
        output_path = file_path.replace('.json', '_fixed.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n✅ 已保存修复后的 JSON 到: {output_path}")
        
        # 同时保存为没有错误信息的纯净版本
        clean_output = file_path.replace('.json', '_extracted.json')
        with open(clean_output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"✅ 已提取纯净 JSON 到: {clean_output}")
        
        return result
        
    except json.JSONDecodeError as e:
        print(f"❌ 修复后仍然解析失败: {e}")
        print(f"   错误位置: 第 {e.lineno} 行, 第 {e.colno} 列")
        
        # 显示错误位置
        lines = fixed_text.split('\n')
        if e.lineno <= len(lines):
            error_line = lines[e.lineno - 1]
            print(f"\n📌 第 {e.lineno} 行的内容:")
            print(f"   {error_line}")
            print(f"   {' ' * (e.colno - 1)}^")
        
        return None

# 额外：提供一次性修复所有常见问题的函数
def quick_fix_json_string(json_str):
    """快速修复 JSON 字符串中的常见问题"""
    
    # 1. 修复百分比值: 数字% → "数字%"
    json_str = re.sub(r'"([^"]+)":\s*(\d+)%', r'"\1": "\2%"', json_str)
    
    # 2. 修复可能的尾随逗号（在 } 或 ] 前）
    json_str = re.sub(r',\s*}', '}', json_str)
    json_str = re.sub(r',\s*]', ']', json_str)
    
    # 3. 修复单引号（如果有）
    # 注意：这个要小心，可能误改
    # json_str = json_str.replace("'", '"')
    
    return json_str

# 运行
if __name__ == "__main__":
    file_path = "output/preoperative_assessment.json"
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
    else:
        result = fix_and_extract_json(file_path)
        
        if result:
            print("\n" + "=" * 80)
            print("💡 总结:")
            print("   - 问题原因: JSON 中不能使用 % 符号作为数值的一部分")
            print("   - 解决方案: 将百分比值改为字符串格式 \"99%\"")
            print("   - 已生成修复文件: output/preoperative_assessment_fixed.json")
            print("   - 已提取纯净数据: output/preoperative_assessment_extracted.json")