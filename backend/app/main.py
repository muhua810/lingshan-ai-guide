"""
灵山胜境AI数字人导游 - 后端主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api import chat, voice, attractions, routes, analytics, knowledge, digital_human
from app.core.config import settings
from app.core.database import init_db
from app.core.redis import init_redis
from app.core.milvus import init_milvus


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    await init_db()
    await init_redis()
    await init_milvus()
    yield
    # 关闭时清理
    # TODO: 清理资源


app = FastAPI(
    title="灵山胜境AI数字人导游",
    description="基于多模态大模型的智能景区导览系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chat.router, prefix="/api/chat", tags=["对话"])
app.include_router(voice.router, prefix="/api/voice", tags=["语音"])
app.include_router(attractions.router, prefix="/api/attractions", tags=["景点"])
app.include_router(routes.router, prefix="/api/routes", tags=["路线"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["分析"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["知识库"])
app.include_router(digital_human.router, prefix="/api/digital-human", tags=["数字人"])


@app.get("/")
async def root():
    return {
        "name": "灵山胜境AI数字人导游",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
