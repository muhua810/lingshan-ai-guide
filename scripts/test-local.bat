@echo off
chcp 65001 >nul
echo ========================================
echo 灵山胜境AI数字人导游 - 本地测试
echo ========================================
echo.

echo [1/3] 启动后端服务...
echo 后端地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo.

cd backend

REM 检查是否安装了依赖
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

echo 激活虚拟环境...
call venv\Scripts\activate.bat

echo 安装依赖...
pip install -r requirements_simple.txt -q

echo.
echo 启动服务...
python -m app.main_simple
