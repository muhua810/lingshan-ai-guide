@echo off
REM 灵山胜境AI数字人导游 - 环境配置脚本 (Windows)

echo ========================================
echo 灵山胜境AI数字人导游 - 环境配置
echo ========================================

REM 检查Python
echo.
echo [1/5] 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python 3.9+
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do echo %%i

REM 检查Node.js
echo.
echo [2/5] 检查Node.js环境...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Node.js，请先安装Node.js 16+
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do echo %%i

REM 创建Python虚拟环境
echo.
echo [3/5] 创建Python虚拟环境...
cd backend
if not exist "venv" (
    python -m venv venv
    echo 虚拟环境创建成功
) else (
    echo 虚拟环境已存在
)

REM 激活虚拟环境并安装依赖
echo.
echo [4/5] 安装后端依赖...
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
echo 后端依赖安装完成

REM 安装前端依赖
echo.
echo [5/5] 安装前端依赖...
cd ..\admin-frontend
call npm install --silent
echo 前端依赖安装完成

cd ..

echo.
echo ========================================
echo 环境配置完成！
echo ========================================
echo.
echo 启动说明：
echo.
echo 1. 启动后端服务：
echo    cd backend
echo    venv\Scripts\activate
echo    python -m app.main
echo.
echo 2. 启动管理后台：
echo    cd admin-frontend
echo    npm run dev
echo.
echo 3. 小程序开发：
echo    用微信开发者工具打开 miniprogram 目录
echo.
echo 默认账号: admin / admin123
echo ========================================
pause
