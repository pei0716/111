"""把模块一的中文结构化字段转换为规则引擎使用的稳定字段。"""

from __future__ import annotations

import re
from typing import Any


SENSITIVE_KEYS = {"姓名", "身份证号", "住院号", "病案号", "门诊号", "床号"}


def _get(payload: dict[str, Any], *paths: str) -> Any:
    for path in paths:
        value: Any = payload
        for part in path.split("."):
            if not isinstance(value, dict) or part not in value:
                value = None
                break
            value = value[part]
        if value not in (None, "", []):
            return value
    return None


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))
    return float(match.group()) if match else None


def _text(value: Any) -> str | None:
    if value in (None, "", []):
        return None
    if isinstance(value, list):
        return "；".join(str(item) for item in value if item not in (None, "")) or None
    return str(value)


def _text_list(value: Any) -> list[str]:
    if value in (None, "", []):
        return []
    values = value if isinstance(value, list) else [value]
    return [str(item).strip() for item in values if str(item).strip()]


def _asa(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).upper().replace("ASA", "").replace("级", "").strip()
    roman = re.search(r"\b(I{1,3}|IV|V)\b", text)
    return roman.group(1) if roman else None


def _mallampati(value: Any) -> str | None:
    level = _asa(value)
    return f"{level}级" if level in {"I", "II", "III", "IV"} else _text(value)


def _bool_history(value: Any, positive_words: tuple[str, ...]) -> bool | None:
    if isinstance(value, bool):
        return value
    if value is None:
        return None
    text = str(value).lower()
    if any(word in text for word in ("不吸烟", "否认吸烟", "无吸烟")):
        return False
    return any(word.lower() in text for word in positive_words)


def _blood_pressure(value: Any) -> tuple[float | None, float | None]:
    match = re.search(r"(\d{2,3})\s*/\s*(\d{2,3})", str(value or ""))
    return (float(match.group(1)), float(match.group(2))) if match else (None, None)


def normalize_assessment(payload: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    """返回 ``(规则字段, 患者摘要, 缺失字段)``，兼容模块一的新旧结构。"""
    if not isinstance(payload, dict):
        raise ValueError("preoperative_assessment 必须是 JSON 对象")
    wrapped = payload.get("parsed_data", payload)
    if not isinstance(wrapped, dict):
        raise ValueError("parsed_data 必须是 JSON 对象")
    p = wrapped

    basic = _get(p, "患者基本信息") or {}
    age = _number(_get(p, "患者基本信息.年龄", "年龄"))
    weight = _number(_get(p, "患者基本信息.体重_公斤", "体重", "体重_公斤"))
    height = _number(_get(p, "患者基本信息.身高_厘米", "身高", "身高_厘米"))
    bmi_source = "原始数据"
    bmi = _number(_get(p, "患者基本信息.BMI", "BMI"))
    if bmi is None and weight and height:
        bmi = round(weight / ((height / 100) ** 2), 1)
        bmi_source = "由身高体重计算"

    physical = _text(_get(p, "体格检查"))
    bp_value = _get(p, "心血管系统.血压", "血压") or physical
    systolic, diastolic = _blood_pressure(bp_value)
    disease_value = _get(p, "病史.合并症", "合并症", "既往史")
    allergy_value = _get(p, "病史.过敏史", "过敏史")
    medication_value = _get(p, "病史.当前用药", "病史.用药列表", "当前用药", "用药史", "既往史")
    history = _text(disease_value)
    personal = _get(p, "病史.吸烟史", "吸烟史", "个人史")
    anesthesia = _get(p, "既往麻醉史") or {}
    if not isinstance(anesthesia, dict):
        anesthesia = {"描述": anesthesia}

    normalized = {
        "age": age,
        "weight": weight,
        "height": height,
        "bmi": bmi,
        "asa": _asa(_get(p, "ASA分级", "ASA")),
        "surgery_name": _text(_get(p, "手术信息.手术名称", "手术名称", "手术诊断")),
        "surgery_urgency": _text(_get(p, "手术信息.手术紧急程度", "手术方式")),
        "underlying_diseases": history,
        "allergy_history": _text(allergy_value),
        "medication_history": _text(medication_value),
        "mallampati": _mallampati(_get(p, "气道评估.Mallampati分级", "Mallampati分级")),
        "mouth_opening_cm": _text(_get(p, "气道评估.张口度", "张口度")),
        "neck_mobility": _text(_get(p, "气道评估.颈部活动度", "颈部活动度")),
        "systolic_bp": systolic,
        "diastolic_bp": diastolic,
        "ecg_abnormal": _text(_get(p, "心血管系统.心电图结论", "心电图结论", "辅助检查")),
        "spo2": _number(_get(p, "呼吸系统.血氧饱和度", "血氧饱和度")),
        "rr": _number(_get(p, "呼吸系统.呼吸频率", "呼吸频率")) or _number(re.search(r"(?:R|呼吸)\s*(\d+)", physical or "").group(1) if re.search(r"(?:R|呼吸)\s*(\d+)", physical or "") else None),
        "smoking_history": _bool_history(personal, ("吸烟", "烟龄")),
        "platelet": _number(_get(p, "检验结果.血常规.PLT", "PLT", "血小板")),
        "inr": _number(_get(p, "检验结果.凝血功能.INR", "INR")),
        "fasting_glucose": _number(_get(p, "检验结果.代谢.空腹血糖", "空腹血糖")),
        "potassium": _number(_get(p, "检验结果.代谢.钾", "钾", "血钾")),
        "alt": _number(_get(p, "检验结果.肝功能.ALT", "ALT")),
        "ast": _number(_get(p, "检验结果.肝功能.AST", "AST")),
        "creatinine": _number(_get(p, "检验结果.肾功能.肌酐", "肌酐")),
        "anesthesia_history": {
            "had_anesthesia": _bool_history(_get(anesthesia, "有无既往麻醉", "描述") or _get(p, "既往史"), ("全身麻醉", "麻醉")),
            "complications": _text(_get(anesthesia, "既往麻醉并发症", "描述")),
            "recovery": _text(_get(anesthesia, "术后恢复质量")),
            "ponv": _text(_get(anesthesia, "术后恶心呕吐史")),
        },
    }
    overview = {
        "age": age, "sex": _text(_get(p, "患者基本信息.性别", "性别")),
        "weight_kg": weight, "height_cm": height, "bmi": bmi,
        "bmi_source": bmi_source if bmi is not None else None, "asa_class": normalized["asa"],
        "surgery_name": normalized["surgery_name"], "surgery_urgency": normalized["surgery_urgency"],
        "underlying_diseases": _text_list(disease_value), "allergy_history": _text_list(allergy_value),
        "medication_history": _text_list(medication_value), "previous_anesthesia": normalized["anesthesia_history"],
    }
    required = {
        "age": "年龄", "weight": "体重", "bmi": "BMI或身高体重", "asa": "ASA分级",
        "surgery_name": "手术名称/类型", "mallampati": "Mallampati分级", "spo2": "血氧饱和度",
        "platelet": "血小板", "inr": "INR", "fasting_glucose": "空腹血糖",
        "potassium": "血钾", "alt": "ALT", "creatinine": "肌酐",
    }
    missing = [label for key, label in required.items() if normalized.get(key) is None]
    return normalized, overview, missing
