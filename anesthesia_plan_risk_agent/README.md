# 麻醉方案风险识别与靶向关键指标分析模块

模块读取：

- `output/risk_portrait.json`
- `output/anesthesia_plan_recommendation.json`

输出 `output/anesthesia_plan_risk_analysis.json`。每个关键指标包含异常状态、麻醉风险、
处理建议和医生确认状态，确认结果只能通过后端接口写入。

```powershell
backend\venv\Scripts\python.exe anesthesia_plan_risk_agent\run_agent.py
```
