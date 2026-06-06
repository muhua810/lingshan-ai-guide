"""
记忆引擎服务
"""
import json
from typing import Optional, List, Dict
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.models import User, UserProfile, Conversation
from app.core.redis import get_redis


class MemoryEngine:
    """记忆引擎：管理用户长期记忆和对话上下文"""

    def __init__(self):
        self.context_ttl = 3600 * 24  # 上下文缓存24小时

    async def get_user_profile(self, db: AsyncSession, user_id: int) -> Dict:
        """获取用户画像（长期记忆）"""
        try:
            # 从数据库获取
            result = await db.execute(
                select(UserProfile).where(UserProfile.user_id == user_id)
            )
            profile = result.scalar_one_or_none()

            if profile:
                return {
                    "user_id": user_id,
                    "interests": profile.interests or [],
                    "personality_preference": profile.personality_preference,
                    "visit_history": profile.visit_history or [],
                    "emotion_history": profile.emotion_history or [],
                    "satisfaction_avg": profile.satisfaction_avg,
                    "total_visits": profile.total_visits or 0,
                    "last_visit": profile.last_visit.isoformat() if profile.last_visit else None,
                    "notes": profile.notes
                }
            else:
                # 创建默认画像
                return await self._create_default_profile(db, user_id)

        except Exception as e:
            print(f"获取用户画像失败: {e}")
            return self._get_default_profile()

    async def _create_default_profile(self, db: AsyncSession, user_id: int) -> Dict:
        """创建默认用户画像"""
        profile = UserProfile(
            user_id=user_id,
            interests=[],
            personality_preference="default",
            visit_history=[],
            emotion_history=[],
            total_visits=1,
            last_visit=datetime.utcnow()
        )
        db.add(profile)
        await db.commit()

        return {
            "user_id": user_id,
            "interests": [],
            "personality_preference": "default",
            "visit_history": [],
            "emotion_history": [],
            "satisfaction_avg": None,
            "total_visits": 1,
            "last_visit": datetime.utcnow().isoformat(),
            "notes": None
        }

    def _get_default_profile(self) -> Dict:
        """获取默认画像"""
        return {
            "user_id": None,
            "interests": [],
            "personality_preference": "default",
            "visit_history": [],
            "emotion_history": [],
            "satisfaction_avg": None,
            "total_visits": 0,
            "last_visit": None,
            "notes": None
        }

    async def update_user_profile(
        self,
        db: AsyncSession,
        user_id: int,
        new_info: Dict
    ):
        """更新用户画像"""
        try:
            result = await db.execute(
                select(UserProfile).where(UserProfile.user_id == user_id)
            )
            profile = result.scalar_one_or_none()

            if not profile:
                profile = UserProfile(user_id=user_id)
                db.add(profile)

            # 更新字段
            if "interests" in new_info:
                # 合并兴趣标签
                existing = set(profile.interests or [])
                new_interests = set(new_info["interests"])
                profile.interests = list(existing | new_interests)

            if "personality_preference" in new_info:
                profile.personality_preference = new_info["personality_preference"]

            if "last_message" in new_info:
                # 更新访问次数
                profile.total_visits = (profile.total_visits or 0) + 1
                profile.last_visit = datetime.utcnow()

            if "last_emotion" in new_info:
                # 更新情感历史
                emotion_history = profile.emotion_history or []
                emotion_history.append({
                    "emotion": new_info["last_emotion"],
                    "time": datetime.utcnow().isoformat()
                })
                # 保留最近100条
                profile.emotion_history = emotion_history[-100:]

            if "last_location" in new_info:
                # 更新游览历史
                visit_history = profile.visit_history or []
                if new_info["last_location"] not in visit_history:
                    visit_history.append(new_info["last_location"])
                profile.visit_history = visit_history[-50:]  # 保留最近50个

            await db.commit()

        except Exception as e:
            print(f"更新用户画像失败: {e}")

    async def get_conversation_context(
        self,
        db: AsyncSession,
        session_id: str
    ) -> List[Dict]:
        """获取对话上下文（短期记忆）"""
        try:
            redis = await get_redis()
            context_key = f"context:{session_id}"

            # 从Redis获取
            context_data = await redis.get(context_key)
            if context_data:
                return json.loads(context_data)

            # 从数据库获取最近对话
            result = await db.execute(
                select(Conversation)
                .where(Conversation.session_id == session_id)
                .order_by(Conversation.created_at.desc())
                .limit(20)
            )
            conversations = result.scalars().all()

            # 构建上下文
            context = []
            for conv in reversed(conversations):
                context.append({
                    "role": conv.role,
                    "content": conv.content
                })

            # 缓存到Redis
            if context:
                await redis.setex(
                    context_key,
                    self.context_ttl,
                    json.dumps(context)
                )

            return context

        except Exception as e:
            print(f"获取对话上下文失败: {e}")
            return []

    async def save_conversation(
        self,
        db: AsyncSession,
        user_id: int,
        session_id: str,
        user_message: str,
        assistant_reply: str,
        emotion: Dict
    ):
        """保存对话记录"""
        try:
            # 保存用户消息
            user_conv = Conversation(
                user_id=user_id,
                session_id=session_id,
                role="user",
                content=user_message,
                content_type="text",
                emotion=emotion.get("emotion"),
                emotion_score=emotion.get("intensity")
            )
            db.add(user_conv)

            # 保存助手回复
            assistant_conv = Conversation(
                user_id=user_id,
                session_id=session_id,
                role="assistant",
                content=assistant_reply,
                content_type="text"
            )
            db.add(assistant_conv)

            await db.commit()

            # 更新Redis上下文
            redis = await get_redis()
            context_key = f"context:{session_id}"
            context_data = await redis.get(context_key)

            context = json.loads(context_data) if context_data else []
            context.append({"role": "user", "content": user_message})
            context.append({"role": "assistant", "content": assistant_reply})

            # 保留最近20轮
            if len(context) > 40:
                context = context[-40:]

            await redis.setex(
                context_key,
                self.context_ttl,
                json.dumps(context)
            )

        except Exception as e:
            print(f"保存对话记录失败: {e}")

    async def get_conversation_history(
        self,
        db: AsyncSession,
        user_id: int,
        session_id: Optional[str],
        limit: int = 50
    ) -> List[Dict]:
        """获取对话历史"""
        try:
            query = select(Conversation).where(Conversation.user_id == user_id)

            if session_id:
                query = query.where(Conversation.session_id == session_id)

            query = query.order_by(Conversation.created_at.desc()).limit(limit)

            result = await db.execute(query)
            conversations = result.scalars().all()

            return [
                {
                    "id": c.id,
                    "session_id": c.session_id,
                    "role": c.role,
                    "content": c.content,
                    "content_type": c.content_type,
                    "emotion": c.emotion,
                    "emotion_score": c.emotion_score,
                    "created_at": c.created_at.isoformat()
                }
                for c in conversations
            ]

        except Exception as e:
            print(f"获取对话历史失败: {e}")
            return []

    async def clear_conversation_context(
        self,
        db: AsyncSession,
        session_id: str
    ):
        """清空对话上下文"""
        try:
            redis = await get_redis()
            context_key = f"context:{session_id}"
            await redis.delete(context_key)

        except Exception as e:
            print(f"清空对话上下文失败: {e}")

    async def search_similar_conversations(
        self,
        db: AsyncSession,
        user_id: int,
        query: str,
        top_k: int = 3
    ) -> List[Dict]:
        """搜索相似历史对话"""
        # TODO: 使用向量检索相似对话
        return []
