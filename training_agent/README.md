# 麻醉岗位培训与考核 Demo

该模块提供八类结构化训练病例。每个病例包含患者资料、四个关键决策点和服务端评分规则。
规则引擎负责分数、能力维度和严重错误判断；`TrainingEvaluationAgent` 只负责生成复盘文字，
模型不可用时自动返回规则解析。

后端接口：

- `GET /api/v1/training/cases`
- `GET /api/v1/training/cases/{case_id}`
- `POST /api/v1/training/attempts/evaluate`
- `GET /api/v1/training/attempts/{attempt_id}`

病例内容为演示数据，正式用于培训前应由麻醉教学专家逐例审核并补充知识来源版本。
