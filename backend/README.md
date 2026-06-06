# 灵山胜境AI数字人导游 - 后端

## 简介

基于FastAPI的AI数字人导游后端服务，提供智能对话、语音交互、知识库管理等功能。

## 技术栈

- **Web框架**: FastAPI
- **数据库**: PostgreSQL + SQLAlchemy
- **缓存**: Redis
- **向量数据库**: Milvus
- **知识图谱**: Neo4j
- **AI模型**: 通义千问、Whisper、ParaTTS/Edge-TTS

## 功能模块

- 🗣️ **对话引擎**: 多轮对话、上下文管理
- 🧠 **记忆引擎**: 用户画像、长期记忆、对话历史
- 💝 **情感引擎**: 情感分析、情感响应策略
- 📖 **故事引擎**: 主动讲述、故事推荐
- 🎯 **推荐引擎**: 个性化路线、景点推荐
- 📚 **知识库**: RAG问答、知识图谱
- 🎙️ **语音服务**: ASR语音识别、TTS语音合成

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，配置必要的环境变量
```

### 3. 启动依赖服务

```bash
# PostgreSQL
docker run -d --name postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=lingshan_ai -p 5432:5432 postgres:15

# Redis
docker run -d --name redis -p 6379:6379 redis:7

# Milvus (可选)
# 参考 Milvus 官方文档安装

# Neo4j (可选)
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:5
```

### 4. 启动服务

```bash
# 开发模式
python -m app.main

# 或使用uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口

### 对话接口
- `POST /api/chat/text` - 文字对话
- `GET /api/chat/history/{user_id}` - 获取对话历史
- `GET /api/chat/context/{session_id}` - 获取对话上下文

### 语音接口
- `POST /api/voice/recognize` - 语音识别
- `POST /api/voice/synthesize` - 语音合成
- `POST /api/voice/chat` - 语音对话

### 景点接口
- `GET /api/attractions` - 获取景点列表
- `GET /api/attractions/{id}` - 获取景点详情
- `GET /api/attractions/nearby/search` - 搜索附近景点

### 路线接口
- `POST /api/routes/recommend` - 获取路线推荐
- `GET /api/routes/predefined` - 获取预设路线

### 分析接口
- `GET /api/analytics/dashboard` - 获取数据大屏
- `GET /api/analytics/user/{user_id}` - 获取用户分析

### 知识库接口
- `POST /api/knowledge/upload` - 上传知识文档
- `POST /api/knowledge/search` - 搜索知识库
- `GET /api/knowledge/graph` - 获取知识图谱

### 数字人接口
- `GET /api/digital-human/configs` - 获取数字人配置
- `GET /api/digital-human/personalities` - 获取性格列表

## 项目结构

```
backend/
├── app/
│   ├── api/                # API路由
│   │   ├── chat.py        # 对话接口
│   │   ├── voice.py       # 语音接口
│   │   ├── attractions.py # 景点接口
│   │   ├── routes.py      # 路线接口
│   │   ├── analytics.py   # 分析接口
│   │   ├── knowledge.py   # 知识库接口
│   │   └── digital_human.py # 数字人接口
│   ├── core/              # 核心配置
│   │   ├── config.py      # 配置管理
│   │   ├── database.py    # 数据库配置
│   │   ├── redis.py       # Redis配置
│   │   └── milvus.py      # Milvus配置
│   ├── models/            # 数据模型
│   │   └── models.py      # SQLAlchemy模型
│   ├── services/          # 业务服务
│   │   ├── dialog_engine.py      # 对话引擎
│   │   ├── memory_engine.py      # 记忆引擎
│   │   ├── emotion_engine.py     # 情感引擎
│   │   ├── story_engine.py       # 故事引擎
│   │   ├── recommendation_engine.py # 推荐引擎
│   │   ├── knowledge_service.py  # 知识库服务
│   │   ├── asr_service.py        # 语音识别服务
│   │   └── tts_service.py        # 语音合成服务
│   ├── utils/             # 工具函数
│   └── main.py            # 主入口
├── tests/                 # 测试文件
├── docs/                  # 文档
├── requirements.txt       # 依赖列表
├── .env.example          # 环境变量示例
└── README.md             # 项目说明
```

## 开发指南

### 添加新的API接口

1. 在 `app/api/` 目录下创建新的路由文件
2. 在 `app/main.py` 中注册路由
3. 实现业务逻辑

### 添加新的服务

1. 在 `app/services/` 目录下创建新的服务文件
2. 实现服务类和方法
3. 在需要的地方注入服务

### 数据库迁移

```bash
# 创建迁移
alembic revision --autogenerate -m "description"

# 执行迁移
alembic upgrade head
```

## 测试

```bash
# 运行测试
pytest

# 运行带覆盖率的测试
pytest --cov=app tests/
```

## 部署

### Docker部署

```bash
# 构建镜像
docker build -t lingshan-ai-backend .

# 运行容器
docker run -d -p 8000:8000 --env-file .env lingshan-ai-backend
```

### 生产环境

1. 使用Gunicorn作为WSGI服务器
2. 配置Nginx反向代理
3. 使用Docker Compose管理所有服务

## 常见问题

### Q: 如何获取通义千问API Key？
A: 访问阿里云DashScope控制台申请：https://dashscope.console.aliyun.com/

### Q: Milvus如何安装？
A: 参考官方文档：https://milvus.io/docs/install_standalone-docker.md

### Q: 如何使用GPU加速Whisper？
A: 安装CUDA版本的PyTorch，然后设置 `WHISPER_DEVICE=cuda`

## 许可证

MIT License
