# 患者围术期信息画像模块

模块读取模块一生成的 `preoperative_assessment.json`，经过字段归一化、七维规则评估、
本地知识关联和可选的大模型归纳，输出可审计的 JSON 风险画像卡片。大模型不可用时
自动回退为纯规则模式，且大模型不能修改风险等级、证据、建议和依据 ID。

## 使用

```powershell
python -m risk_agent output/preoperative_assessment.json -o output/risk_portrait.json
```

需要大模型增强摘要时，先安装依赖，并设置与根目录 `llm_test.py` 相同的环境变量：

```powershell
python -m pip install -r requirements.txt
$env:LLM_API_KEY = "..."
$env:LLM_MODEL = "..."
$env:LLM_BASE_URL = "..."
```

可选配置为 `LLM_REASONING_EFFORT`（默认 `high`）、`LLM_ENABLE_THINKING`（默认
`true`）和 `LLM_TIMEOUT`（默认 60 秒）。调用方式：

```powershell
python -m risk_agent output/preoperative_assessment.json --llm
```

输出包括患者非身份信息摘要、总体风险、数据完整度、气道/循环/呼吸/凝血/代谢/
肝肾功能/术后恢复七维卡片、缺失信息、知识来源、免责声明和审计轨迹。
