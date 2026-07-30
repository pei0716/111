#!/bin/bash

echo "========================================"
echo "麻醉科围术期智能辅助决策系统 - 后端服务启动"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] Python未安装"
    echo ""
    echo "请先安装Python 3.9或更高版本:"
    echo "Ubuntu/Debian: sudo apt-get install python3 python3-pip python3-venv"
    echo "CentOS/RHEL: sudo yum install python3 python3-pip"
    echo "macOS: brew install python3"
    echo ""
    exit 1
fi

echo "[1/3] 检查Python版本..."
python3 --version
echo ""

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "[2/3] 创建虚拟环境..."
    python3 -m venv venv
    echo "虚拟环境创建成功"
    echo ""
else
    echo "[2/3] 虚拟环境已存在"
    echo ""
fi

# 激活虚拟环境
echo "[3/3] 激活虚拟环境并安装依赖..."
source venv/bin/activate

# 升级pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt

echo ""
echo "========================================"
echo "依赖安装完成，启动服务..."
echo "========================================"
echo ""
echo "后端服务地址: http://localhost:8000"
echo "API文档地址: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000