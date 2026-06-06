"""
配置管理
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""

    # 应用配置
    APP_NAME: str = "灵山胜境AI数字人导游"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/lingshan_ai"

    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"

    # Milvus配置
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "lingshan_knowledge"

    # Neo4j配置
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"

    # AI模型配置
    # 通义千问API
    DASHSCOPE_API_KEY: Optional[str] = None
    QWEN_MODEL: str = "qwen-turbo"

    # Whisper配置
    WHISPER_MODEL: str = "medium"
    WHISPER_DEVICE: str = "cpu"

    # TTS配置
    TTS_ENGINE: str = "edge-tts"  # edge-tts 或 paratts
    TTS_VOICE: str = "zh-CN-XiaoxiaoNeural"

    # 向量化模型
    EMBEDDING_MODEL: str = "shibing624/text2vec-base-chinese"

    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # 文件上传配置
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB

    # 语音配置
    AUDIO_SAMPLE_RATE: int = 16000
    AUDIO_FORMAT: str = "pcm"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
