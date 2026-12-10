# 麻醉科围术期智能辅助决策与培训系统

## 1. 安装依赖

### 后端依赖

要求：Python 3.10 及以上，推荐使用 Conda 环境 `anesthesia`。

```bash
cd backend
conda activate anesthesia
pip install -r requirements.txt
```

后端主要依赖：

- `fastapi`
- `uvicorn`
- `python-multipart`
- `aiofiles`
- `pydantic`
- `pydantic-settings`
- `python-dotenv`
- `zai-sdk`
- `openai`

### 前端依赖

要求：Node.js 和 npm。

```bash
cd patient_frontend_ui
npm install
```

## 2. 使用的模型

- 模块一：智谱 AI `glm-4.6v-flashx`
- 模块二、模块三、模块四、模块五及培训端：`deepseek-v4-flash`

## 3. 设置环境变量

请在本地中设置以下环境变量：

```text
LLM_API_KEY=你的DeepSeek_API_KEY
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-v4-flash
ZHIPUAI_API_KEY=你的智谱AI_API_KEY
```

### Windows PowerShell

```powershell
$env:LLM_API_KEY = "你的DeepSeek_API_KEY"
$env:LLM_BASE_URL = "https://api.deepseek.com/v1"
$env:LLM_MODEL = "deepseek-v4-flash"
$env:ZHIPUAI_API_KEY = "你的智谱AI_API_KEY"
```

### Linux/macOS

```bash
export LLM_API_KEY="你的DeepSeek_API_KEY"
export LLM_BASE_URL="https://api.deepseek.com/v1"
export LLM_MODEL="deepseek-v4-flash"
export ZHIPUAI_API_KEY="你的智谱AI_API_KEY"
```

API Key 不要写入代码、前端配置或提交到 Git。

## 4. 运行系统

请打开两个终端窗口。

### 终端一：启动后端

```bash
cd backend
conda activate anesthesia
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

后端地址：<http://localhost:8000>

API 文档：<http://localhost:8000/docs>

### 终端二：启动前端

```bash
cd patient_frontend_ui
npm run dev
```

前端地址：<http://localhost:5173>

## 5. 使用入口

浏览器打开 <http://localhost:5173>，选择：

- 医生端：上传病历并进行风险画像、麻醉方案、风险审核和知情谈话辅助分析
- 培训端：进行病例训练并查看评分解析
- 管理端：维护病例数据和知识库

## 6. 输出文件

示例使用到的虚拟病例文件在项目根目录 `assets` 文件夹中

分析结果保存在项目根目录 `output` 文件夹：

```text
preoperative_assessment.json
risk_portrait.json
anesthesia_plan_recommendation.json
anesthesia_plan_risk_analysis.json
anesthesia_consent_conversation.json
```

系统输出仅作为辅助推荐，必须由麻醉医生审核后使用。

