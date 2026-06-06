@echo off
chcp 65001 >nul
echo ========================================
echo 灵山胜境AI数字人导游 - 部署脚本
echo ========================================
echo.

echo [1/3] 构建管理后台前端...
cd admin-frontend
call npm install
call npm run build
if %errorlevel% neq 0 (
    echo 构建失败！
    pause
    exit /b 1
)
echo 前端构建完成！
echo.

echo [2/3] 部署前端到 Cloudflare Pages...
echo 请确保已安装 wrangler: npm install -g wrangler
echo 请确保已登录: wrangler login
echo.
echo 执行部署...
call npx wrangler pages deploy dist --project-name=lingshan-admin
echo.

echo [3/3] 后端部署说明
echo ========================================
echo 请手动完成以下步骤：
echo.
echo 1. 访问 https://zeabur.com 用 GitHub 登录
echo.
echo 2. 创建项目，选择区域：ap-east (香港)
echo.
echo 3. 点击 "Deploy Service" → "GitHub"
echo    选择仓库：lingshan-ai-guide
echo    选择目录：backend
echo.
echo 4. 部署完成后获取地址，格式如：
echo    https://xxx.zeabur.app
echo.
echo 5. 在 Cloudflare Pages 配置环境变量：
echo    VITE_API_BASE_URL = https://xxx.zeabur.app
echo.
echo 6. 修改小程序 app.js 中的 apiBaseUrl
echo ========================================
echo.
pause
