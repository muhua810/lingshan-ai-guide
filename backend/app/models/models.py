"""
数据库模型
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class User(Base):
    """用户模型"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    openid = Column(String(100), unique=True, index=True, comment="微信openid")
    nickname = Column(String(100), comment="昵称")
    avatar = Column(String(500), comment="头像URL")
    age = Column(Integer, comment="年龄")
    gender = Column(String(10), comment="性别")
    preferences = Column(JSON, comment="偏好设置")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    conversations = relationship("Conversation", back_populates="user")
    profiles = relationship("UserProfile", back_populates="user")


class UserProfile(Base):
    """用户画像（长期记忆）"""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    interests = Column(JSON, comment="兴趣标签")
    personality_preference = Column(String(50), comment="性格偏好")
    visit_history = Column(JSON, comment="游览历史")
    emotion_history = Column(JSON, comment="情感历史")
    satisfaction_avg = Column(Float, comment="平均满意度")
    total_visits = Column(Integer, default=0, comment="访问次数")
    last_visit = Column(DateTime, comment="上次访问时间")
    notes = Column(Text, comment="备注")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="profiles")


class Conversation(Base):
    """对话记录"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    session_id = Column(String(100), index=True, comment="会话ID")
    role = Column(String(20), comment="角色：user/assistant")
    content = Column(Text, comment="消息内容")
    content_type = Column(String(20), default="text", comment="内容类型：text/voice")
    emotion = Column(String(50), comment="情感标签")
    emotion_score = Column(Float, comment="情感分数")
    audio_url = Column(String(500), comment="音频URL")
    phoneme_timings = Column(JSON, comment="音素时间戳")
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="conversations")


class Attraction(Base):
    """景点信息"""
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), comment="景点名称")
    name_en = Column(String(200), comment="英文名称")
    category = Column(String(100), comment="分类")
    location = Column(String(500), comment="位置描述")
    latitude = Column(Float, comment="纬度")
    longitude = Column(Float, comment="经度")
    description = Column(Text, comment="简短描述")
    detailed_description = Column(Text, comment="详细描述")
    history = Column(Text, comment="历史故事")
    culture = Column(Text, comment="文化内涵")
    highlights = Column(JSON, comment="游玩亮点")
    opening_hours = Column(String(200), comment="开放时间")
    ticket_price = Column(Float, comment="门票价格")
    visit_duration = Column(Float, comment="建议游览时长（小时）")
    images = Column(JSON, comment="图片列表")
    tags = Column(JSON, comment="标签")
    rating = Column(Float, comment="评分")
    visit_count = Column(Integer, default=0, comment="访问次数")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Story(Base):
    """故事库"""
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), comment="故事标题")
    content = Column(Text, comment="故事内容")
    category = Column(String(100), comment="故事类型")
    attraction_id = Column(Integer, ForeignKey("attractions.id"), comment="关联景点")
    tags = Column(JSON, comment="标签")
    duration = Column(Integer, comment="讲述时长（秒）")
    popularity = Column(Integer, default=0, comment="受欢迎程度")
    personality_match = Column(JSON, comment="适配性格")
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    attraction = relationship("Attraction")


class KnowledgeDocument(Base):
    """知识文档"""
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), comment="文档标题")
    content = Column(Text, comment="文档内容")
    source = Column(String(500), comment="来源")
    category = Column(String(100), comment="分类")
    chunks_count = Column(Integer, comment="分块数量")
    status = Column(String(50), default="pending", comment="处理状态")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DigitalHumanConfig(Base):
    """数字人配置"""
    __tablename__ = "digital_human_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), comment="配置名称")
    personality = Column(String(50), comment="性格类型")
    voice_id = Column(String(100), comment="语音ID")
    voice_speed = Column(Float, default=1.0, comment="语速")
    voice_pitch = Column(Float, default=1.0, comment="音调")
    appearance = Column(JSON, comment="外观配置")
    is_default = Column(Boolean, default=False, comment="是否默认")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AnalyticsRecord(Base):
    """分析记录"""
    __tablename__ = "analytics_records"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, index=True, comment="日期")
    total_visits = Column(Integer, default=0, comment="总访问量")
    total_conversations = Column(Integer, default=0, comment="总对话数")
    avg_satisfaction = Column(Float, comment="平均满意度")
    emotion_distribution = Column(JSON, comment="情感分布")
    hot_questions = Column(JSON, comment="热门问题")
    popular_attractions = Column(JSON, comment="热门景点")
    created_at = Column(DateTime, default=datetime.utcnow)
