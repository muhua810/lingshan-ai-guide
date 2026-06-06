"""
对话API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List
import uuid

from app.core.database import get_db
from app.services.dialog_engine import DialogEngine
from app.services.memory_engine import MemoryEngine
from app.services.emotion_engine import EmotionEngine
from app.services.story_engine import StoryEngine

router = APIRouter()


class ChatRequest(BaseModel):
    """对话请求"""
    user_id: int
    message: str
    session_id: Optional[str] = None
    content_type: str = "text"  # text 或 voice
    location: Optional[str] = None  # 当前位置


class ChatResponse(BaseModel):
    """对话响应"""
    session_id: str
    reply: str
    emotion: dict
    audio_url: Optional[str] = None
    phoneme_timings: Optional[list] = None
    expression: str = "default"
    personality: str = "default"
    story: Optional[dict] = None
    recommendation: Optional[dict] = None


# 初始化服务
dialog_engine = DialogEngine()
memory_engine = MemoryEngine()
emotion_engine = EmotionEngine()
story_engine = StoryEngine()


@router.post("/text", response_model=ChatResponse)
async def chat_text(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """文字对话"""
    try:
        # 生成会话ID
        session_id = request.session_id or str(uuid.uuid4())

        # 获取用户画像（长期记忆）
        user_profile = await memory_engine.get_user_profile(db, request.user_id)

        # 获取对话上下文（短期记忆）
        context = await memory_engine.get_conversation_context(db, session_id)

        # 分析用户情感
        emotion = await emotion_engine.analyze_emotion(request.message, request.user_id)

        # 获取情感响应策略
        emotion_strategy = emotion_engine.get_emotion_response(request.user_id)

        # 生成对话回复
        reply = await dialog_engine.generate_reply(
            message=request.message,
            context=context,
            user_profile=user_profile,
            emotion=emotion,
            emotion_strategy=emotion_strategy,
            location=request.location
        )

        # 检查是否需要主动讲故事
        story = None
        if story_engine.should_tell_story(request.location, user_profile, emotion):
            story = await story_engine.get_proactive_story(request.location, user_profile)

        # 获取个性化推荐
        recommendation = None
        if dialog_engine.is_recommendation_needed(request.message):
            recommendation = await dialog_engine.get_recommendation(user_profile, request.location)

        # 生成语音（如果需要）
        audio_url = None
        phoneme_timings = None
        if request.content_type == "voice":
            audio_url, phoneme_timings = await dialog_engine.generate_speech(
                reply, emotion_strategy["tone"]
            )

        # 保存对话记录
        await memory_engine.save_conversation(
            db=db,
            user_id=request.user_id,
            session_id=session_id,
            user_message=request.message,
            assistant_reply=reply,
            emotion=emotion
        )

        # 更新用户画像
        await memory_engine.update_user_profile(db, request.user_id, {
            "last_message": request.message,
            "last_emotion": emotion,
            "last_location": request.location
        })

        return ChatResponse(
            session_id=session_id,
            reply=reply,
            emotion=emotion,
            audio_url=audio_url,
            phoneme_timings=phoneme_timings,
            expression=emotion_strategy["expression"],
            personality=user_profile.get("personality_preference", "default"),
            story=story,
            recommendation=recommendation
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{user_id}")
async def get_chat_history(
    user_id: int,
    session_id: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """获取对话历史"""
    try:
        history = await memory_engine.get_conversation_history(
            db, user_id, session_id, limit
        )
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/context/{session_id}")
async def get_context(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取当前对话上下文"""
    try:
        context = await memory_engine.get_conversation_context(db, session_id)
        return {"context": context}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/context/{session_id}")
async def clear_context(session_id: str, db: AsyncSession = Depends(get_db)):
    """清空对话上下文"""
    try:
        await memory_engine.clear_conversation_context(db, session_id)
        return {"message": "上下文已清空"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
