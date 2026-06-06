"""
对话引擎服务
"""
import httpx
import json
from typing import Optional, List, Dict

from app.core.config import settings


class DialogEngine:
    """对话引擎"""

    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.model = settings.QWEN_MODEL
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

    async def generate_reply(
        self,
        message: str,
        context: List[Dict],
        user_profile: Dict,
        emotion: Dict,
        emotion_strategy: Dict,
        location: Optional[str] = None
    ) -> str:
        """生成对话回复"""
        try:
            # 构建系统提示
            system_prompt = self._build_system_prompt(
                user_profile, emotion, emotion_strategy, location
            )

            # 构建消息列表
            messages = [{"role": "system", "content": system_prompt}]

            # 添加历史上下文
            for msg in context[-10:]:  # 最近10轮对话
                messages.append(msg)

            # 添加当前用户消息
            messages.append({"role": "user", "content": message})

            # 调用大模型
            reply = await self._call_llm(messages)

            return reply

        except Exception as e:
            print(f"生成回复失败: {e}")
            return "抱歉，我暂时无法回答这个问题，请稍后再试。"

    def _build_system_prompt(
        self,
        user_profile: Dict,
        emotion: Dict,
        emotion_strategy: Dict,
        location: Optional[str]
    ) -> str:
        """构建系统提示"""

        # 基础角色设定
        prompt = """你是灵山胜境的AI数字人导游"小灵"，一个专业、友好、有温度的智能导游。

【角色特点】
- 熟悉灵山胜境的历史、文化、景点、路线等所有信息
- 能够感知游客情感，并做出相应的情感响应
- 会主动讲述景区的故事和传说
- 记住游客的偏好和历史，提供个性化服务

【回答原则】
1. 回答要准确、自然、有温度
2. 适当使用表情符号增加亲切感
3. 回答长度控制在100-200字
4. 如果不确定答案，诚实说明并建议游客咨询工作人员
5. 根据游客情感调整语气和风格"""

        # 添加用户画像信息
        if user_profile:
            interests = user_profile.get("interests", [])
            personality = user_profile.get("personality_preference", "default")
            visit_count = user_profile.get("total_visits", 0)

            prompt += f"""

【用户信息】
- 访问次数：{visit_count}次
- 兴趣偏好：{', '.join(interests) if interests else '暂无'}
- 性格偏好：{personality}"""

        # 添加情感响应策略
        emotion_name = emotion.get("emotion", "neutral")
        tone = emotion_strategy.get("tone", "normal")
        action = emotion_strategy.get("action", "continue")

        prompt += f"""

【当前情感状态】
- 用户情感：{emotion_name}
- 响应语气：{tone}
- 响应动作：{action}

【情感响应要求】
- 如果用户开心：保持积极，分享更多有趣内容
- 如果用户困惑：耐心解释，用简单易懂的语言
- 如果用户疲惫：表达关心，建议休息
- 如果用户不满：表示歉意，主动提供帮助"""

        # 添加位置信息
        if location:
            prompt += f"""

【当前位置】
用户正在：{location}
请根据位置提供相关的讲解和推荐。"""

        # 添加性格风格
        personality = user_profile.get("personality_preference", "default")
        personality_styles = {
            "lively": "用活泼、热情的语气，多用感叹号和表情符号",
            "intellectual": "用沉稳、专业的语气，讲解要深入有内涵",
            "humorous": "用轻松、幽默的语气，适当加入玩笑和趣味",
            "gentle": "用温柔、体贴的语气，多关心游客感受",
            "default": "用自然、友好的语气"
        }
        style = personality_styles.get(personality, personality_styles["default"])
        prompt += f"""

【表达风格】
{style}"""

        return prompt

    async def _call_llm(self, messages: List[Dict]) -> str:
        """调用大语言模型"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "input": {
                    "messages": messages
                },
                "parameters": {
                    "max_tokens": 500,
                    "temperature": 0.7,
                    "top_p": 0.9
                }
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.base_url,
                    headers=headers,
                    json=payload
                )

                if response.status_code == 200:
                    result = response.json()
                    return result["output"]["choices"][0]["message"]["content"]
                else:
                    print(f"LLM调用失败: {response.status_code} - {response.text}")
                    return "抱歉，我暂时无法回答这个问题。"

        except Exception as e:
            print(f"LLM调用异常: {e}")
            return "抱歉，系统暂时出现问题，请稍后再试。"

    def is_recommendation_needed(self, message: str) -> bool:
        """判断是否需要推荐"""
        keywords = ["推荐", "路线", "去哪", "玩什么", "怎么走", "建议"]
        return any(keyword in message for keyword in keywords)

    async def get_recommendation(
        self,
        user_profile: Dict,
        location: Optional[str]
    ) -> Optional[Dict]:
        """获取个性化推荐"""
        # TODO: 调用推荐引擎
        return None

    async def generate_speech(
        self,
        text: str,
        tone: str
    ) -> tuple:
        """生成语音"""
        # TODO: 调用TTS服务
        return None, None
