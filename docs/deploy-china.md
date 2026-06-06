# 国内部署指南

## 推荐方案

| 平台 | 用途 | 费用 | 说明 |
|------|------|------|------|
| **Cloudflare Pages** | 前端部署 | 免费 | 全球CDN，国内可用 |
| **Zeabur** | 后端部署 | 免费额度 | 国内平台，支持Python |
| **阿里云函数计算** | 后端部署 | 按量付费 | 国内大厂，稳定 |
| **腾讯云函数** | 后端部署 | 按量付费 | 国内大厂，稳定 |

---

## 方案一：Cloudflare Pages + Zeabur（推荐）

### 1. 部署后端到 Zeabur

**步骤1：注册 Zeabur**
- 访问 https://zeabur.com
- 用 GitHub 账号登录

**步骤2：创建项目**
- 点击 "Create Project"
- 选择区域：`ap-east` (香港) 或 `ap-southeast` (新加坡)

**步骤3：部署服务**
- 点击 "Deploy Service"
- 选择 "GitHub"
- 选择 `lingshan-ai-guide` 仓库
- 选择 `backend` 目录

**步骤4：配置环境变量**
```
PORT=8000
```

**步骤5：获取部署地址**
- 部署完成后会获得地址：`https://xxx.zeabur.app`

### 2. 部署前端到 Cloudflare Pages

**步骤1：构建项目**
```bash
cd admin-frontend
npm install
npm run build
```

**步骤2：部署到 Cloudflare Pages**
```bash
# 安装 Wrangler
npm install -g wrangler

# 登录
wrangler login

# 部署
wrangler pages deploy dist --project-name=lingshan-admin
```

**步骤3：配置环境变量**
在 Cloudflare Dashboard → Pages → Settings → Environment variables：
```
VITE_API_BASE_URL = https://xxx.zeabur.app
```

### 3. 配置小程序

**修改 app.js**：
```javascript
globalData: {
  apiBaseUrl: 'https://xxx.zeabur.app'
}
```

---

## 方案二：腾讯云部署

### 1. 部署后端到腾讯云函数

**步骤1：安装 Serverless Framework**
```bash
npm install -g serverless
```

**步骤2：创建 serverless.yml**
```yaml
# backend/serverless.yml
component: scf
name: lingshan-backend
app: lingshan-ai

inputs:
  name: lingshan-backend
  region: ap-guangzhou
  runtime: Python3.11
  handler: app.main_simple.handler
  src:
    src: ./
    exclude:
      - .git
      - .env
  events:
    - apigw:
        parameters:
          protocols:
            - https
          endpoints:
            - path: /
              method: ANY
```

**步骤3：部署**
```bash
cd backend
serverless deploy
```

### 2. 部署前端到腾讯云COS

**步骤1：创建存储桶**
- 登录腾讯云控制台
- 对象存储 → 创建桶
- 开启静态网站托管

**步骤2：上传文件**
```bash
# 构建
cd admin-frontend
npm run build

# 上传到COS
coscmd upload -r dist/ /
```

---

## 方案三：阿里云部署

### 1. 部署后端到阿里云函数计算

**步骤1：安装 Funcraft**
```bash
pip install fun
```

**步骤2：创建 template.yml**
```yaml
ROSTemplateFormatVersion: '2015-09-01'
Transform: 'Aliyun::Serverless-2018-04-03'
Resources:
  lingshan-service:
    Type: 'Aliyun::Serverless::Service'
    Properties:
      Description: '灵山胜境AI导游后端'
    lingshan-function:
      Type: 'Aliyun::Serverless::Function'
      Properties:
        Handler: app.main_simple.handler
        Runtime: python3.11
        Timeout: 30
        MemorySize: 256
        CodeUri: ./
      Events:
        http-trigger:
          Type: HTTP
          Properties:
            AuthType: ANONYMOUS
            Methods: ['GET', 'POST', 'PUT', 'DELETE']
```

**步骤3：部署**
```bash
fun deploy
```

### 2. 部署前端到阿里云OSS

**步骤1：创建Bucket**
- 登录阿里云控制台
- 对象存储OSS → 创建Bucket
- 开启静态网站托管

**步骤2：上传文件**
```bash
ossutil cp -r dist/ oss://lingshan-admin/
```

---

## 快速部署脚本

### Windows (deploy-zeabur.bat)

```batch
@echo off
echo ========================================
echo 部署到 Zeabur + Cloudflare
echo ========================================

echo [1/4] 构建后端...
cd backend
echo 后端代码已准备好

echo [2/4] 构建前端...
cd ..\admin-frontend
call npm install
call npm run build

echo [3/4] 部署前端到 Cloudflare...
call npx wrangler pages deploy dist --project-name=lingshan-admin

echo [4/4] 请手动部署后端到 Zeabur:
echo 1. 访问 https://zeabur.com
echo 2. 创建项目
echo 3. 部署 backend 目录
echo 4. 获取地址后配置到前端环境变量

echo ========================================
pause
```

---

## 环境变量配置

### 后端环境变量（Zeabur）

```
PORT=8000
```

### 前端环境变量（Cloudflare Pages）

```
VITE_API_BASE_URL=https://xxx.zeabur.app
```

### 小程序配置

```javascript
// app.js
globalData: {
  apiBaseUrl: 'https://xxx.zeabur.app'
}
```

---

## 域名配置（可选）

### Cloudflare Pages 自定义域名

1. 进入 Pages 项目
2. Custom domains → Set up a custom domain
3. 输入域名：`admin.lingshan-ai.com`
4. 按提示配置 DNS

### Zeabur 自定义域名

1. 进入项目设置
2. Networking → Custom Domain
3. 输入域名：`api.lingshan-ai.com`
4. 按提示配置 DNS

---

## 常见问题

### Q: Zeabur 免费额度是多少？
A: 每月 $5 免费额度，足够测试使用。

### Q: Cloudflare Pages 国内访问速度如何？
A: Cloudflare 在国内有节点，速度还不错。

### Q: 小程序域名白名单怎么配置？
A: 在微信公众平台 → 开发管理 → 服务器域名，添加 `https://xxx.zeabur.app`。

### Q: 如何查看部署日志？
A: Zeabur 控制台 → 服务 → Logs

---

## 部署检查清单

```
□ 后端部署
  □ Zeabur 部署成功
  □ 获取地址：https://xxx.zeabur.app
  □ 访问 /docs 可以看到API文档

□ 前端部署
  □ Cloudflare Pages 部署成功
  □ 获取地址：https://xxx.pages.dev
  □ 可以访问管理后台
  □ 可以登录（admin / admin123）

□ 小程序配置
  □ 修改 app.js 中的 apiBaseUrl
  □ 在微信公众平台添加域名白名单
  □ 可以正常对话
```
