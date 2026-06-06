"""
语音API
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
import uuid

from app.core.database import get_db
from app.services.asr_service import ASRService
from app.services.tts_service import TTSService

router = APIRouter()

# 初始化服务
asr_service = ASRService()
tts_service = TTSService()


class VoiceRecognizeResponse(BaseModel):
    """语音识别响应"""
    text: str
    confidence: float
    language: str


class VoiceSynthesizeRequest(BaseModel):
    """语音合成请求"""
    text: str
    voice: str = "zh-CN-XiaoxiaoNeural"
    speed: float = 1.0
    pitch: float = 1.0
    emotion: str = "neutral"


class VoiceSynthesizeResponse(BaseModel):
    """语音合成响应"""
    audio_url: str
    phoneme_timings: list
    duration: float


@router.post("/recognize", response_model=VoiceRecognizeResponse)
async def recognize_voice(audio: UploadFile = File(...)):
    """语音识别"""
    try:
        # 验证文件类型
        if not audio.content_type.startswith("audio/"):
            raise HTTPException(status_code=400, detail="请上传音频文件")

        # 读取音频数据
        audio_data = await audio.read()

        # 语音识别
        result = await asr_service.recognize(audio_data)

        return VoiceRecognizeResponse(
            text=result["text"],
            confidence=result["confidence"],
            language=result["language"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize", response_model=VoiceSynthesizeResponse)
async def synthesize_voice(request: VoiceSynthesizeRequest):
    """语音合成"""
    try:
        # 语音合成
        result = await tts_service.synthesize(
            text=request.text,
            voice=request.voice,
            speed=request.speed,
            pitch=request.pitch,
            emotion=request.emotion
        )

        return VoiceSynthesizeResponse(
            audio_url=result["audio_url"],
            phoneme_timings=result["phoneme_timings"],
            duration=result["duration"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat")
async def voice_chat(
    audio: UploadFile = File(...),
    user_id: int = None,
    session_id: Optional[str] = None,
    location: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """语音对话（完整流程）"""
    try:
        # 1. 语音识别
        audio_data = await audio.read()
        asr_result = await asr_service.recognize(audio_data)
        text = asr_result["text"]

        # 2. 调用对话接口
        from app.api.chat import chat_text, ChatRequest
        request = ChatRequest(
            user_id=user_id,
            message=text,
            session_id=session_id,
            content_type="voice",
            location=location
        )
        response = await chat_text(request, db)

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/voices")
async def list_voices():
    """获取可用语音列表"""
    voices = await tts_service.list_voices()
    return {"voices": voices}
