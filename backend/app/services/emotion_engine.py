"""
情感引擎服务
"""
import httpx
import json
from typing import Dict, Optional
from collections import defaultdict

from app.core.config import settings


class EmotionEngine:
    """情感引擎：感知用户情感并生成响应策略"""

    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.model = settings.QWEN_MODEL
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.emotion_states = {}  # user_id -> emotion_state

    async def analyze_emotion(self, text: str, user_id: int) -> Dict:
        """分析文本情感"""
        try:
            prompt = f"""分析以下文本的情感，返回JSON格式（只返回JSON，不要其他内容）：
{{
    "emotion": "happy/confused/tired/excited/upset/neutral",
    "intensity": 0.0-1.0,
    "keywords": ["触发情感的关键词"]
}}

文本：{text}"""

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "input": {
                    "messages": [
                        {"role": "system", "content": "你是情感分析专家，只返回JSON格式的结果。"},
                        {"role": "user", "content": prompt}
                    ]
                },
                "parameters": {
                    "max_tokens": 100,
                    "temperature": 0.1
                }
            }

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    self.base_url,
                    headers=headers,
                    json=payload
                )

                if response.status_code == 200:
                    result = response.json()
                    content = result["output"]["choices"][0]["message"]["content"]
                    emotion = json.loads(content)

                    # 更新情感状态
                    self.update_emotion_state(user_id, emotion)
                    return emotion
                else:
                    # 默认返回中性情感
                    return {"emotion": "neutral", "intensity": 0.5, "keywords": []}

        except Exception as e:
            print(f"情感分析失败: {e}")
            return {"emotion": "neutral", "intensity": 0.5, "keywords": []}

    def update_emotion_state(self, user_id: int, new_emotion: Dict):
        """更新情感状态（考虑历史情感）"""
        if user_id not in self.emotion_states:
            self.emotion_states[user_id] = {
                "current": new_emotion,
                "history": [],
                "trend": "stable"
            }

        state = self.emotion_states[user_id]
        state["history"].append(new_emotion)
        state["history"] = state["history"][-10:]  # 保留最近10次

        # 计算情感趋势
        state["trend"] = self.calculate_trend(state["history"])
        state["current"] = new_emotion

    def calculate_trend(self, history: list) -> str:
        """计算情感趋势"""
        if len(history) < 3:
            return "stable"

        # 情感分数映射
        emotion_scores = {
            "happy": 1.0,
            "excited": 0.8,
            "neutral": 0.0,
            "confused": -0.3,
            "tired": -0.5,
            "upset": -0.8
        }

        # 计算最近3次的平均分数
        recent = history[-3:]
        avg_score = sum(
            emotion_scores.get(e.get("emotion", "neutral"), 0) * e.get("intensity", 0.5)
            for e in recent
        ) / len(recent)

        # 计算之前的平均分数
        if len(history) > 3:
            previous = history[:-3]
            prev_score = sum(
                emotion_scores.get(e.get("emotion", "neutral"), 0) * e.get("intensity", 0.5)
                for e in previous
            ) / len(previous)

            if avg_score > prev_score + 0.2:
                return "improving"
            elif avg_score < prev_score - 0.2:
                return "declining"

        return "stable"

    def get_emotion_response(self, user_id: int) -> Dict:
        """根据情感状态生成响应策略"""
        state = self.emotion_states.get(user_id, {})
        current = state.get("current", {}).get("emotion", "neutral")
        trend = state.get("trend", "stable")

        strategies = {
            "happy": {
                "tone": "cheerful",
                "action": "continue",
                "expression": "smile",
                "voice_speed": 1.1,
                "voice_pitch": 1.1
            },
            "confused": {
                "tone": "patient",
                "action": "explain_more",
                "expression": "thinking",
                "voice_speed": 0.9,
                "voice_pitch": 0.95
            },
            "tired": {
                "tone": "caring",
                "action": "suggest_rest",
                "expression": "concerned",
                "voice_speed": 0.85,
                "voice_pitch": 0.9
            },
            "excited": {
                "tone": "enthusiastic",
                "action": "share_more",
                "expression": "excited",
                "voice_speed": 1.15,
                "voice_pitch": 1.1
            },
            "upset": {
                "tone": "gentle",
                "action": "comfort",
                "expression": "concerned",
                "voice_speed": 0.85,
                "voice_pitch": 0.9
            },
            "neutral": {
                "tone": "normal",
                "action": "continue",
                "expression": "default",
                "voice_speed": 1.0,
                "voice_pitch": 1.0
            }
        }

        strategy = strategies.get(current, strategies["neutral"])

        # 情感恶化时主动关心
        if trend == "declining" and current in ["tired", "upset", "confused"]:
            strategy["action"] = "proactive_care"

        # 情感改善时给予鼓励
        if trend == "improving" and current in ["happy", "excited"]:
            strategy["action"] = "encourage"

        return strategy

    def get_emotion_state(self, user_id: int) -> Optional[Dict]:
        """获取当前情感状态"""
        return self.emotion_states.get(user_id)

    def get_emotion_history(self, user_id: int) -> list:
        """获取情感历史"""
        state = self.emotion_states.get(user_id, {})
        return state.get("history", [])

    def reset_emotion_state(self, user_id: int):
        """重置情感状态"""
        if user_id in self.emotion_states:
            del self.emotion_states[user_id]
