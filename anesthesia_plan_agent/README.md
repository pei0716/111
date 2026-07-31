# 个体化麻醉方案辅助推荐模块

模块读取 `output/risk_portrait.json`，调用与模块二相同的 OpenAI 兼容模型服务，输出
`output/anesthesia_plan_recommendation.json`。

输出固定包含以下五类内容：

- 麻醉方式
- 监测项目
- 术前准备
- 围术期用药注意事项
- 术后镇痛建议

每条建议包含推荐内容、依据、注意事项、关联风险和优先级。输出始终标记为“辅助推荐”，
初始审核状态为 `pending`。审核结论只能通过后端医生审核接口写入，不能由模型生成。

## 运行

使用与模块二相同的 `LLM_API_KEY`、`LLM_MODEL`、`LLM_BASE_URL` 等环境变量：

```powershell
backend\venv\Scripts\python.exe anesthesia_plan_agent\run_agent.py
```
