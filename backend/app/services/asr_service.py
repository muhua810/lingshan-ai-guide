"""
语音识别服务（ASR）
"""
import whisper
import tempfile
import os
from typing import Dict

from app.core.config import settings


class ASRService:
    """语音识别服务"""

    def __init__(self):
        self.model = None
        self.model_name = settings.WHISPER_MODEL
        self.device = settings.WHISPER_DEVICE

    def _load_model(self):
        """加载Whisper模型"""
        if self.model is None:
            print(f"加载Whisper模型: {self.model_name}")
            self.model = whisper.load_model(self.model_name, device=self.device)
            print("Whisper模型加载完成")

    async def recognize(self, audio_data: bytes) -> Dict:
        """识别语音"""
        try:
            # 加载模型
            self._load_model()

            # 保存音频到临时文件
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_path = temp_file.name

            try:
                # 识别
                result = self.model.transcribe(
                    temp_path,
                    language="zh",
                    task="transcribe"
                )

                return {
                    "text": result["text"].strip(),
                    "confidence": result.get("confidence", 0.9),
                    "language": result.get("language", "zh")
                }

            finally:
                # 清理临时文件
                if os.path.exists(temp_path):
                    os.unlink(temp_path)

        except Exception as e:
            print(f"语音识别失败: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "language": "zh"
            }

    async def recognize_stream(self, audio_chunks: list) -> Dict:
        """流式语音识别"""
        # TODO: 实现流式识别
        return {"text": "", "confidence": 0.0}
