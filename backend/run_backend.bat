@echo off
echo ========================================
echo 麻醉科围术期智能辅助决策系统 - 后端服务启动
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python未安装或未添加到PATH
    echo.
    echo 请先安装Python 3.9或更高版本:
    echo 下载地址: https://www.python.org/downloads/
    echo.
    echo 安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo [1/3] 检查Python版本...
python --version
echo.

REM 检查虚拟环境是否存在
if not exist "venv" (
    echo [2/3] 创建虚拟环境...
    python -m venv venv
    echo 虚拟环境创建成功
    echo.
) else (
    echo [2/3] 虚拟环境已存在
    echo.
)

REM 激活虚拟环境
echo [3/3] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat

REM 升级pip
python -m pip install --upgrade pip

REM 安装依赖
pip install -r requirements.txt

echo.
echo ========================================
echo 依赖安装完成，启动服务...
echo ========================================
echo.
echo 后端服务地址: http://localhost:8000
echo API文档地址: http://localhost:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo.

REM 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause