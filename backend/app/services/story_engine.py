"""
故事引擎服务
"""
import httpx
import json
from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.models.models import Story, Attraction


class StoryEngine:
    """故事引擎：主动讲述景区故事"""

    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.model = settings.QWEN_MODEL
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

        # 故事触发规则
        self.trigger_rules = {
            "location_based": True,  # 基于位置触发
            "time_based": True,  # 基于时间触发
            "emotion_based": True,  # 基于情感触发
            "conversation_based": True  # 基于对话触发
        }

    def should_tell_story(
        self,
        location: Optional[str],
        user_profile: Dict,
        emotion: Dict
    ) -> bool:
        """判断是否应该讲故事"""
        import random

        # 基础概率
        base_probability = 0.15  # 15%的基础概率

        # 位置触发：在特定景点增加概率
        if location:
            story_locations = [
                "灵山大佛", "灵山梵宫", "九龙灌浴",
                "五印坛城", "祥符禅寺", "百子戏弥勒"
            ]
            if any(loc in location for loc in story_locations):
                base_probability += 0.2

        # 情感触发：用户感兴趣时增加概率
        emotion_name = emotion.get("emotion", "neutral")
        if emotion_name in ["happy", "excited"]:
            base_probability += 0.1
        elif emotion_name == "confused":
            base_probability += 0.15  # 困惑时讲故事帮助理解

        # 用户画像触发：首次访问增加概率
        if user_profile.get("total_visits", 0) <= 1:
            base_probability += 0.1

        # 随机决定
        return random.random() < base_probability

    async def get_proactive_story(
        self,
        location: Optional[str],
        user_profile: Dict
    ) -> Optional[Dict]:
        """获取主动讲述的故事"""
        try:
            # 根据位置选择故事
            story = self._select_story_by_location(location)

            if not story:
                # 如果没有位置相关故事，选择通用故事
                story = self._select_general_story(user_profile)

            if story:
                # 根据用户风格生成讲述内容
                personality = user_profile.get("personality_preference", "default")
                narrative = await self._generate_narrative(story, personality)

                return {
                    "title": story["title"],
                    "content": narrative,
                    "category": story["category"],
                    "duration": story.get("duration", 60)
                }

            return None

        except Exception as e:
            print(f"获取故事失败: {e}")
            return None

    def _select_story_by_location(self, location: Optional[str]) -> Optional[Dict]:
        """根据位置选择故事"""
        if not location:
            return None

        # 位置-故事映射
        location_stories = {
            "灵山大佛": {
                "title": "灵山大佛的建造故事",
                "content": "灵山大佛的建造源于赵朴初先生的'五方五佛'理念...",
                "category": "历史",
                "duration": 90
            },
            "灵山梵宫": {
                "title": "灵山梵宫：佛教艺术的卢浮宫",
                "content": "灵山梵宫被誉为'佛教艺术的卢浮宫'，其建造历时三年...",
                "category": "艺术",
                "duration": 120
            },
            "九龙灌浴": {
                "title": "九龙灌浴的传说",
                "content": "九龙灌浴讲述的是佛陀诞生时的场景...",
                "category": "传说",
                "duration": 60
            },
            "五印坛城": {
                "title": "五印坛城：藏传佛教的瑰宝",
                "content": "五印坛城是灵山胜境中最具藏传佛教特色的建筑...",
                "category": "文化",
                "duration": 90
            },
            "祥符禅寺": {
                "title": "祥符禅寺的千年历史",
                "content": "祥符禅寺始建于唐代，距今已有1300多年历史...",
                "category": "历史",
                "duration": 100
            }
        }

        # 模糊匹配
        for key, story in location_stories.items():
            if key in location:
                return story

        return None

    def _select_general_story(self, user_profile: Dict) -> Optional[Dict]:
        """选择通用故事"""
        import random

        interests = user_profile.get("interests", [])

        # 根据兴趣选择故事
        general_stories = [
            {
                "title": "玄奘法师与小灵山的渊源",
                "content": "唐贞观年间，玄奘法师西行取经归来...",
                "category": "历史",
                "tags": ["历史", "佛教", "玄奘"],
                "duration": 120
            },
            {
                "title": "灵山胜境的风水格局",
                "content": "灵山胜境的选址极具禅意，背靠灵山主峰...",
                "category": "文化",
                "tags": ["风水", "文化", "建筑"],
                "duration": 90
            },
            {
                "title": "灵山大佛的数字秘密",
                "content": "灵山大佛高88米，这个数字并非偶然...",
                "category": "趣闻",
                "tags": ["趣闻", "数字", "佛教"],
                "duration": 60
            },
            {
                "title": "天下第一掌的祈福文化",
                "content": "佛手广场的'天下第一掌'是灵山大佛的右手复制...",
                "category": "文化",
                "tags": ["祈福", "文化", "体验"],
                "duration": 70
            }
        ]

        # 根据兴趣匹配
        if interests:
            for story in general_stories:
                if any(interest in story["tags"] for interest in interests):
                    return story

        # 随机选择
        return random.choice(general_stories) if general_stories else None

    async def _generate_narrative(self, story: Dict, personality: str) -> str:
        """生成故事讲述内容"""
        try:
            # 性格风格映射
            style_map = {
                "lively": "活泼、热情、多用感叹号和表情",
                "intellectual": "沉稳、专业、有深度",
                "humorous": "轻松、幽默、有趣",
                "gentle": "温柔、细腻、有感染力",
                "default": "自然、流畅、引人入胜"
            }
            style = style_map.get(personality, style_map["default"])

            prompt = f"""请以{style}的风格，讲述以下故事。
要求：
1. 开头要有吸引力，能引起听众兴趣
2. 中间要有细节和趣味性
3. 结尾要有启发或互动
4. 时长控制在1-2分钟
5. 适合口头讲述，不要书面语

故事标题：{story['title']}
故事梗概：{story['content']}

请生成完整的讲述内容："""

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "input": {
                    "messages": [
                        {"role": "system", "content": "你是灵山胜境的金牌导游，擅长讲故事。"},
                        {"role": "user", "content": prompt}
                    ]
                },
                "parameters": {
                    "max_tokens": 500,
                    "temperature": 0.8
                }
            }

            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    self.base_url,
                    headers=headers,
                    json=payload
                )

                if response.status_code == 200:
                    result = response.json()
                    return result["output"]["choices"][0]["message"]["content"]
                else:
                    return story["content"]

        except Exception as e:
            print(f"生成故事叙述失败: {e}")
            return story["content"]

    async def get_interactive_story(
        self,
        story_id: int,
        user_choice: Optional[str] = None
    ) -> Dict:
        """获取互动式故事"""
        # TODO: 实现互动式故事
        return {"message": "互动式故事功能开发中"}

    async def get_story_by_topic(self, topic: str) -> Optional[Dict]:
        """根据主题获取故事"""
        topic_stories = {
            "佛教文化": {
                "title": "灵山胜境的佛教文化",
                "content": "灵山胜境以'小灵山'佛教渊源为根基...",
                "category": "文化"
            },
            "建筑艺术": {
                "title": "灵山胜境的建筑艺术",
                "content": "灵山胜境将传统佛教艺术与现代建筑技术完美结合...",
                "category": "艺术"
            },
            "历史传说": {
                "title": "灵山胜境的历史传说",
                "content": "灵山胜境的历史可追溯至1300多年前的唐代...",
                "category": "历史"
            }
        }

        return topic_stories.get(topic)
