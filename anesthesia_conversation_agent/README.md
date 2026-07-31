# 麻醉知情谈话辅助生成模块

读取 `output/risk_portrait.json`、`output/anesthesia_plan_recommendation.json` 和
`output/anesthesia_plan_risk_analysis.json`，生成专业版与通俗版并列的个体化麻醉知情谈话提纲。

```powershell
backend\venv\Scripts\python.exe anesthesia_conversation_agent\run_agent.py
```

输出文件为 `output/anesthesia_consent_conversation.json`。该内容只用于辅助谈话，必须由麻醉医生
编辑确认并完成实际知情同意流程。
