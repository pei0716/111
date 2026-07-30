"""
利用智谱AI的多模态能力，解析术前评估相关的PDF文件，提取结构化信息。
"""
import sys
import io

# 强制使用UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


import base64
from zai import ZhipuAiClient
import os
import json
import re
from typing import List, Dict, Any
from pathlib import Path

# ============ PDF转Base64 ============
def pdf_to_base64(pdf_path: str) -> str:
    """
    将PDF文件转为Base64编码
    格式：data:application/pdf;base64,<base64内容>
    """
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()
        b64_str = base64.b64encode(pdf_bytes).decode("utf-8")
        return f"data:application/pdf;base64,{b64_str}"

# ============ JSON修复函数 ============
def fix_json_string(json_str: str) -> str:
    """
    修复JSON字符串中的常见问题，使其能被正确解析
    
    修复内容包括：
    1. 百分比值：99% → "99%"
    2. 带单位的值：72 bpm → "72 bpm"  
    3. 尾随逗号
    4. 其他常见格式问题
    """
    fixed = json_str.strip()
    
    # 1. 修复 Markdown 代码块
    if fixed.startswith("```json"):
        fixed = fixed[7:]
    if fixed.startswith("```"):
        fixed = fixed[3:]
    if fixed.endswith("```"):
        fixed = fixed[:-3]
    fixed = fixed.strip()
    
    # 2. 修复百分比值: "键": 数字% → "键": "数字%"
    # 匹配模式: "key": 123% 或 "key": 123 % (可能有空格)
    pattern = r'"([^"]+)"\s*:\s*(\d+)\s*%'
    fixed = re.sub(pattern, r'"\1": "\2%"', fixed)
    
    # 3. 修复带单位的数值: "键": 数字 单位 → "键": "数字 单位"
    # 常见单位：mmHg, bpm, mg/dL, mmol/L, cm, kg, 等
    # 但要注意：不要误改纯数字（如年龄、BMI）
    unit_pattern = r'"([^"]+)"\s*:\s*(\d+\.?\d*)\s+(mmHg|bpm|mg/dL|mmol/L|cm|kg|g|L|mL|U/L|IU/L|ng/mL|pg/mL|μg/L)'
    fixed = re.sub(unit_pattern, r'"\1": "\2 \3"', fixed)
    
    # 4. 修复血压格式: "血压": 138/84 → "血压": "138/84 mmHg"
    # 但要注意：有些血压已经是字符串格式
    bp_pattern = r'"血压"\s*:\s*(\d+)\s*/\s*(\d+)(?=\s*[,}])'
    fixed = re.sub(bp_pattern, r'"血压": "\1/\2 mmHg"', fixed)
    
    # 5. 修复尾随逗号（在 } 或 ] 前）
    fixed = re.sub(r',\s*}', '}', fixed)
    fixed = re.sub(r',\s*]', ']', fixed)
    
    # 6. 修复可能的单引号（如果有）
    # 注意：这个要小心，只在键名中使用单引号时修复
    # fixed = fixed.replace("'", '"')  # 谨慎使用
    
    # 7. 修复空数组/对象（如果有 "key": ,）
    fixed = re.sub(r'"([^"]+)"\s*:\s*,', r'"\1": null,', fixed)
    
    # 8. 修复缺失值的键（"key": 后面直接跟 }）
    fixed = re.sub(r'"([^"]+)"\s*:\s*}', r'"\1": null}', fixed)
    
    return fixed

# ============ JSON解析函数（增强版） ============
def safe_json_parse(result_text: str, max_retries: int = 2) -> Dict[str, Any]:
    """
    安全解析JSON，包含多重修复策略
    
    Args:
        result_text: 模型返回的原始文本
        max_retries: 最大重试次数（使用不同策略）
    
    Returns:
        Dict: 解析后的JSON对象
    """
    
    # 策略1：使用基础修复
    try:
        clean_text = fix_json_string(result_text)
        result = json.loads(clean_text)
        print("JSON解析成功（基础修复）")
        return result
    except json.JSONDecodeError as e:
        print(f"基础修复后仍失败: {e}")
    
    # 策略2：更激进的修复 - 查找并修复所有未转义的值
    try:
        # 提取大括号内的内容
        match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if match:
            json_body = match.group(0)
            # 更激进的修复：将所有非字符串的数字+单位转为字符串
            # 匹配 "key": value (非数字字符) 的模式
            aggressive_pattern = r'"([^"]+)"\s*:\s*([\d.]+)\s*([^,\}\s]+)'
            fixed = re.sub(aggressive_pattern, r'"\1": "\2 \3"', json_body)
            # 再次修复百分比
            fixed = re.sub(r'"([^"]+)"\s*:\s*(\d+)\s*%', r'"\1": "\2%"', fixed)
            # 修复尾随逗号
            fixed = re.sub(r',\s*}', '}', fixed)
            fixed = re.sub(r',\s*]', ']', fixed)
            
            result = json.loads(fixed)
            print("JSON解析成功（激进修复）")
            return result
    except json.JSONDecodeError as e:
        print(f"激进修复后仍失败: {e}")
    
    # 策略3：使用正则逐个提取字段（最后的备选方案）
    try:
        print("尝试使用字段提取策略...")
        # 如果还是失败，尝试用正则提取关键字段
        # 这个策略比较复杂，具体实现取决于你的数据结构
        pass
    except Exception:
        pass
    
    # 所有策略都失败，返回错误信息
    print(f"所有JSON解析策略都失败")
    return {"error": "JSON解析失败", "raw_response": result_text}

# ============ 1. 初始化客户端 ============
api_key = os.environ.get("ZHIPUAI_API_KEY")
if not api_key:
    raise ValueError("请设置环境变量 ZHIPUAI_API_KEY")

client = ZhipuAiClient(api_key=api_key)

# ============ 2. 构建固定的中文模板 ============
ASSESSMENT_TEMPLATE = {
    "患者基本信息": {
        "年龄": None,
        "体重_公斤": None,
        "身高_厘米": None,
        "BMI": None,
        "性别": None
    },
    "ASA分级": None,
    "手术信息": {
        "手术名称": None,
        "拟手术日期": None,
        "拟麻醉方式": None
    },
    "病史": {
        "主要诊断": None,
        "合并症": [],
        "既往手术史": None,
        "过敏史": None,
        "当前用药": None
    },
    "气道评估": {
        "Mallampati分级": None,
        "张口度": None,
        "颈部活动度": None,
        "既往困难气道史": None
    },
    "心血管系统": {
        "心率": None,
        "血压": None,
        "心电图结论": None,
        "心脏风险评估": None
    },
    "呼吸系统": {
        "呼吸频率": None,
        "血氧饱和度": None,
        "呼吸风险评估": None
    },
    "检验结果": {
        "异常项目": [],
        "肝功能": {
            "ALT": None,
            "AST": None,
            "GGT": None,
            "TBIL": None,
            "评估": None
        },
        "肾功能": {
            "肌酐": None,
            "评估": None
        },
        "凝血功能": {
            "PT": None,
            "INR": None,
            "评估": None
        },
        "血常规": {
            "WBC": None,
            "HGB": None,
            "PLT": None,
            "评估": None
        },
        "代谢": {
            "空腹血糖": None,
            "钾": None,
            "钠": None,
            "评估": None
        }
    },
    "既往麻醉史": {
        "有无既往麻醉": None,
        "既往ASA分级": None,
        "既往麻醉方式": None,
        "既往麻醉并发症": None,
        "术后恢复质量": None
    }
}

# ============ 3. 构建多模态消息 ============
def build_user_content(pdf_paths: List[str], template: Dict) -> List[Dict]:
    """
    构建包含多个PDF文件的消息内容
    支持从./assets/文件夹读取PDF
    """
    content = []
    
    # 1. 添加所有PDF文件（使用file_url类型）
    for pdf_path in pdf_paths:
        # 检查文件是否存在
        if not os.path.exists(pdf_path):
            print(f"警告：文件不存在 - {pdf_path}")
            continue
        
        try:
            # 转为Base64格式的Data URI
            pdf_base64 = pdf_to_base64(pdf_path)
            
            content.append({
                "type": "file_url",
                "file_url": {
                    "url": pdf_base64
                }
            })
            print(f"已添加文件：{os.path.basename(pdf_path)} ({len(pdf_base64) // 1024} KB)")
        except Exception as e:
            print(f"读取PDF失败：{pdf_path}，错误：{e}")
            continue
    
    if not content:
        raise ValueError("没有成功添加任何PDF文件")
    
    # 2. 添加文字指令（JSON模板）- 增加对格式的明确要求
    system_instruction = f"""
你是一位经验丰富的麻醉科主治医师，负责术前评估。你的任务是基于患者的所有病历资料（包括检验报告、影像报告、心电图、入院记录、手术申请单、既往麻醉记录等），生成一份标准化的术前评估摘要。

请严格按照以下JSON格式输出，字段名必须完全一致（中文），不要添加任何额外字段：

{json.dumps(template, ensure_ascii=False, indent=2)}

【重要规则 - 必须遵守】：
1. 字段名必须与上述模板完全一致（中文）
2. **只提取文档中明确存在的信息，如果信息不明确或不存在，必须填null，绝对不要凭空编造或推断**
3. 数值字段提取数字，如"58岁"提取为58（纯数字，不要加引号）
4. **重要：带单位的数值必须用字符串格式**，例如：
   - 血氧饱和度：99% → "99%"
   - 心率：72 bpm → "72 bpm"  
   - 血压：138/84 mmHg → "138/84 mmHg"
   - 血糖：6.18 mmol/L → "6.18 mmol/L"
   - 不要写成纯数字，否则会导致JSON格式错误！
5. BMI若未直接提供，请根据身高体重计算（纯数字）
6. 检验结果中，任何超出参考范围的都放入"异常项目"列表
7. 只返回纯JSON，不要包含任何其他文字（如"以下是..."、markdown标记等）
8. 输出必须是一个合法的JSON对象，以{{开头，以}}结尾
9. **特别警告：不要编造病史！如果手术史等信息在文档中不明确，请填null**
"""
    
    content.append({
        "type": "text",
        "text": system_instruction
    })
    
    return content

# ============ 4. 主提取函数 ============
def extract_preoperative_assessment(
    pdf_files: List[str],
    model: str = "glm-4.6v-flashx",
    enable_thinking: bool = False
) -> Dict[str, Any]:
    """
    调用智谱AI提取术前评估信息
    
    Args:
        pdf_files: PDF文件路径列表（支持相对路径或绝对路径）
        model: 模型名称，默认glm-4.6v-flashx
        enable_thinking: 是否启用深度思考模式
    
    Returns:
        Dict: 结构化的术前评估信息
    """
    
    # 构建消息内容
    user_content = build_user_content(pdf_files, ASSESSMENT_TEMPLATE)
    
    # 构建请求参数
    messages = [
        {
            "role": "user",
            "content": user_content
        }
    ]
    
    # 调用API
    print(f"正在调用 {model} 处理 {len(pdf_files)} 个PDF...")
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        thinking={
            "type": "enabled" if enable_thinking else "disabled"
        }
    )
    
    # 获取响应内容
    result_text = response.choices[0].message.content
    
    print(f"API调用成功，返回长度：{len(result_text)} 字符")
    
    # 使用安全解析函数
    result = safe_json_parse(result_text)
    
    # 如果解析成功，验证数据结构
    if "error" not in result:
        print("最终JSON解析成功！")
    else:
        print("JSON解析最终失败，已保存原始响应")
        # 保存原始响应以便调试
        debug_path = "./output/debug_raw_response.txt"
        with open(debug_path, "w", encoding="utf-8") as f:
            f.write(result_text)
        print(f"原始响应已保存至：{debug_path}")
    
    return result

# ============ 5. 使用示例 ============
def main():
    # 方式1：列出./assets文件夹下的所有PDF
    assets_dir = "./assets"
    pdf_files = []
    
    if os.path.exists(assets_dir):
        # 获取所有PDF文件
        for file in os.listdir(assets_dir):
            if file.lower().endswith(".pdf"):
                pdf_files.append(os.path.join(assets_dir, file))
        pdf_files.sort()  # 按文件名排序
    else:
        print(f"文件夹不存在：{assets_dir}")
        return
    
    if not pdf_files:
        print(f"在 {assets_dir} 中未找到PDF文件")
        return
    
    print(f"找到 {len(pdf_files)} 个PDF文件：")
    for f in pdf_files:
        print(f"   - {os.path.basename(f)}")
    
    # 2. 调用API提取
    result = extract_preoperative_assessment(
        pdf_files=pdf_files,
        model="glm-4.6v-flash",
        enable_thinking=True
    )
    
    # 3. 输出结果
    print("\n" + "="*60)
    print("术前评估结果")
    print("="*60)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 4. 保存结果到文件
    output_dir = "./output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "preoperative_assessment.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n结果已保存至：{output_path}")

if __name__ == "__main__":
    main()