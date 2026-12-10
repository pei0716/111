# 后端服务启动指南

## 环境要求

- Python 3.10 或更高版本
- pip (Python包管理器)

## 快速启动

### Windows系统

1. 双击运行 `start.bat` 文件
2. 等待依赖安装完成
3. 服务启动后访问 http://localhost:8000/docs

### Linux/macOS系统

1. 打开终端，进入backend目录
2. 运行命令：`chmod +x start.sh && ./start.sh`
3. 服务启动后访问 http://localhost:8000/docs

## 手动启动步骤

### 1. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动服务

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 访问地址

- **后端服务**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 常见问题

### 1. Python未安装

**Windows**:
- 下载地址: https://www.python.org/downloads/
- 安装时勾选 "Add Python to PATH"

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install python3 python3-pip python3-venv
```

**macOS**:
```bash
brew install python3
```

### 2. 端口被占用

如果8000端口被占用，可以修改启动命令：
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

同时需要修改前端 `.env` 文件：
```
VITE_API_BASE_URL=http://localhost:8001/api/v1
```

### 3. 依赖安装失败

尝试使用国内镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 模块一/模块二调用失败

确保以下文件存在：
- `parser/llm_preoperative_parser.py`
- `risk_agent/agent.py`

如果不存在，请先实现模块一和模块二的功能。

## 验证服务

启动成功后，访问 http://localhost:8000/docs 应该看到：

- API接口列表
- 文件上传接口
- 分析任务接口
- 结果查询接口

可以在此页面直接测试API接口。
