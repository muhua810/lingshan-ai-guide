"""
数据分析API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from datetime import datetime, timedelta
from typing import Optional

from app.core.database import get_db
from app.models.models import Conversation, User, UserProfile, Attraction, AnalyticsRecord

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard(db: AsyncSession = Depends(get_db)):
    """获取数据大屏数据"""
    try:
        # 今日日期
        today = datetime.utcnow().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        # 今日访问量
        today_visits = await db.scalar(
            select(func.count(func.distinct(Conversation.user_id)))
            .where(func.date(Conversation.created_at) == today)
        )

        # 本周访问量
        week_visits = await db.scalar(
            select(func.count(func.distinct(Conversation.user_id)))
            .where(func.date(Conversation.created_at) >= week_ago)
        )

        # 总用户数
        total_users = await db.scalar(select(func.count(User.id)))

        # 总对话数
        total_conversations = await db.scalar(select(func.count(Conversation.id)))

        # 情感分布
        emotion_distribution = await db.execute(
            select(Conversation.emotion, func.count(Conversation.id))
            .where(Conversation.emotion.isnot(None))
            .group_by(Conversation.emotion)
        )
        emotions = {row[0]: row[1] for row in emotion_distribution.all()}

        # 热门问题TOP10
        hot_questions = await db.execute(
            select(Conversation.content, func.count(Conversation.id))
            .where(Conversation.role == "user")
            .group_by(Conversation.content)
            .order_by(desc(func.count(Conversation.id)))
            .limit(10)
        )
        hot_q = [{"question": row[0], "count": row[1]} for row in hot_questions.all()]

        # 热门景点TOP10
        popular_attractions = await db.execute(
            select(Attraction.name, Attraction.visit_count)
            .order_by(desc(Attraction.visit_count))
            .limit(10)
        )
        popular_a = [{"name": row[0], "count": row[1]} for row in popular_attractions.all()]

        # 最近7天趋势
        daily_trend = []
        for i in range(7):
            date = today - timedelta(days=6-i)
            count = await db.scalar(
                select(func.count(Conversation.id))
                .where(func.date(Conversation.created_at) == date)
            )
            daily_trend.append({"date": date.isoformat(), "count": count or 0})

        return {
            "overview": {
                "today_visits": today_visits or 0,
                "week_visits": week_visits or 0,
                "total_users": total_users or 0,
                "total_conversations": total_conversations or 0
            },
            "emotion_distribution": emotions,
            "hot_questions": hot_q,
            "popular_attractions": popular_a,
            "daily_trend": daily_trend
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/user/{user_id}")
async def get_user_analytics(user_id: int, db: AsyncSession = Depends(get_db)):
    """获取用户分析数据"""
    try:
        # 用户画像
        profile = await db.execute(
            select(UserProfile).where(UserProfile.user_id == user_id)
        )
        user_profile = profile.scalar_one_or_none()

        # 对话统计
        conversation_count = await db.scalar(
            select(func.count(Conversation.id))
            .where(Conversation.user_id == user_id)
        )

        # 情感历史
        emotion_history = await db.execute(
            select(Conversation.emotion, Conversation.created_at)
            .where(Conversation.user_id == user_id)
            .where(Conversation.emotion.isnot(None))
            .order_by(Conversation.created_at)
            .limit(100)
        )
        emotions = [{"emotion": row[0], "time": row[1].isoformat()} for row in emotion_history.all()]

        # 最近对话
        recent_conversations = await db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(desc(Conversation.created_at))
            .limit(20)
        )
        recent = [
            {
                "role": c.role,
                "content": c.content,
                "emotion": c.emotion,
                "time": c.created_at.isoformat()
            }
            for c in recent_conversations.scalars().all()
        ]

        return {
            "user_id": user_id,
            "profile": {
                "interests": user_profile.interests if user_profile else [],
                "personality_preference": user_profile.personality_preference if user_profile else None,
                "satisfaction_avg": user_profile.satisfaction_avg if user_profile else None,
                "total_visits": user_profile.total_visits if user_profile else 0
            } if user_profile else None,
            "conversation_count": conversation_count or 0,
            "emotion_history": emotions,
            "recent_conversations": recent
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/satisfaction")
async def get_satisfaction_stats(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db)
):
    """获取满意度统计"""
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        # 平均满意度
        avg_satisfaction = await db.scalar(
            select(func.avg(UserProfile.satisfaction_avg))
            .where(UserProfile.updated_at >= start_date)
        )

        # 满意度分布
        satisfaction_distribution = await db.execute(
            select(
                func.round(UserProfile.satisfaction_avg, 0),
                func.count(UserProfile.id)
            )
            .where(UserProfile.satisfaction_avg.isnot(None))
            .group_by(func.round(UserProfile.satisfaction_avg, 0))
        )
        distribution = {int(row[0]): row[1] for row in satisfaction_distribution.all()}

        return {
            "average": round(avg_satisfaction or 0, 2),
            "distribution": distribution
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export")
async def export_analytics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """导出分析数据"""
    try:
        query = select(AnalyticsRecord)

        if start_date:
            query = query.where(AnalyticsRecord.date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.where(AnalyticsRecord.date <= datetime.fromisoformat(end_date))

        result = await db.execute(query.order_by(desc(AnalyticsRecord.date)))
        records = result.scalars().all()

        return {
            "records": [
                {
                    "date": r.date.isoformat(),
                    "total_visits": r.total_visits,
                    "total_conversations": r.total_conversations,
                    "avg_satisfaction": r.avg_satisfaction,
                    "emotion_distribution": r.emotion_distribution,
                    "hot_questions": r.hot_questions,
                    "popular_attractions": r.popular_attractions
                }
                for r in records
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
