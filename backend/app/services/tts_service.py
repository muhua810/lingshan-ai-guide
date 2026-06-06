"""
语音合成服务（TTS）
"""
import edge_tts
import asyncio
import tempfile
import os
import json
from typing import Dict, List, Optional

from app.core.config import settings


class TTSService:
    """语音合成服务"""

    def __init__(self):
        self.default_voice = settings.TTS_VOICE
        self.output_dir = "./audio_output"

        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)

        # 情感语音映射
        self.emotion_voices = {
            "cheerful": "zh-CN-XiaoxiaoNeural",
            "patient": "zh-CN-YunxiNeural",
            "caring": "zh-CN-XiaoyiNeural",
            "enthusiastic": "zh-CN-XiaoxiaoNeural",
            "gentle": "zh-CN-XiaoyiNeural",
            "normal": "zh-CN-XiaoxiaoNeural"
        }

        # 情感语速映射
        self.emotion_speeds = {
            "cheerful": "+10%",
            "patient": "-10%",
            "caring": "-15%",
            "enthusiastic": "+15%",
            "gentle": "-10%",
            "normal": "+0%"
        }

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        speed: float = 1.0,
        pitch: float = 1.0,
        emotion: str = "neutral"
    ) -> Dict:
        """合成语音"""
        try:
            # 选择语音
            selected_voice = voice or self.emotion_voices.get(emotion, self.default_voice)

            # 计算语速
            speed_percent = self.emotion_speeds.get(emotion, "+0%")
            if speed != 1.0:
                # 根据speed参数调整
                speed_value = int((speed - 1.0) * 100)
                speed_percent = f"+{speed_value}%" if speed_value >= 0 else f"{speed_value}%"

            # 生成文件名
            import uuid
            filename = f"{uuid.uuid4().hex}.mp3"
            output_path = os.path.join(self.output_dir, filename)

            # 使用edge-tts合成
            communicate = edge_tts.Communicate(
                text=text,
                voice=selected_voice,
                rate=speed_percent,
                pitch=f"+{int((pitch-1.0)*50)}Hz" if pitch >= 1.0 else f"{int((pitch-1.0)*50)}Hz"
            )
            await communicate.save(output_path)

            # 提取音素时间戳（简化版本）
            phoneme_timings = self._generate_phoneme_timings(text)

            # 计算时长（估算）
            duration = len(text) * 0.15  # 简化估算

            return {
                "audio_url": f"/audio/{filename}",
                "phoneme_timings": phoneme_timings,
                "duration": duration
            }

        except Exception as e:
            print(f"语音合成失败: {e}")
            raise

    def _generate_phoneme_timings(self, text: str) -> List[Dict]:
        """生成音素时间戳（简化版本）"""
        timings = []
        current_time = 0.0

        for char in text:
            if char in "，。！？、；：""''（）【】":
                current_time += 0.2
            elif char == " ":
                current_time += 0.05
            else:
                # 中文字符
                phoneme = self._char_to_phoneme(char)
                timings.append({
                    "time": current_time,
                    "phoneme": phoneme,
                    "char": char
                })
                current_time += 0.15

        return timings

    def _char_to_phoneme(self, char: str) -> str:
        """字符到音素映射（简化版本）"""
        # 简化的映射，实际应该使用更精确的音素分析
        vowels = "aeiouüAEIOU"
        if char in vowels:
            return "a"
        elif char in "bpmf":
            return "a"
        elif char in "dtnl":
            return "i"
        elif char in "gkh":
            return "o"
        elif char in "jqx":
            return "i"
        elif char in "zcsr":
            return "i"
        elif char in "zhchsh":
            return "i"
        else:
            return "default"

    async def list_voices(self) -> List[Dict]:
        """获取可用语音列表"""
        voices = [
            {
                "id": "zh-CN-XiaoxiaoNeural",
                "name": "晓晓",
                "gender": "female",
                "description": "活泼、热情",
                "suitable_for": ["lively", "enthusiastic"]
            },
            {
                "id": "zh-CN-XiaoyiNeural",
                "name": "晓伊",
                "gender": "female",
                "description": "温柔、体贴",
                "suitable_for": ["gentle", "caring"]
            },
            {
                "id": "zh-CN-YunxiNeural",
                "name": "云希",
                "gender": "male",
                "description": "沉稳、专业",
                "suitable_for": ["intellectual", "patient"]
            },
            {
                "id": "zh-CN-YunjianNeural",
                "name": "云健",
                "gender": "male",
                "description": "活力、自信",
                "suitable_for": ["humorous", "enthusiastic"]
            }
        ]
        return voices

    async def get_voice_by_personality(self, personality: str) -> str:
        """根据性格获取语音"""
        personality_voice_map = {
            "lively": "zh-CN-XiaoxiaoNeural",
            "intellectual": "zh-CN-YunxiNeural",
            "humorous": "zh-CN-YunjianNeural",
            "gentle": "zh-CN-XiaoyiNeural",
            "default": "zh-CN-XiaoxiaoNeural"
        }
        return personality_voice_map.get(personality, self.default_voice)
