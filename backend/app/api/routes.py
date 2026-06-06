"""
路线推荐API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from app.core.database import get_db
from app.services.recommendation_engine import RecommendationEngine

router = APIRouter()

# 初始化推荐引擎
recommendation_engine = RecommendationEngine()


class RouteRequest(BaseModel):
    """路线推荐请求"""
    user_id: int
    available_hours: float = 4.0  # 可用时间（小时）
    interests: Optional[List[str]] = None  # 兴趣标签
    group_size: int = 1  # 团队人数
    start_location: Optional[str] = None  # 起始位置
    energy_level: str = "normal"  # 体力状态：low/normal/high


class RouteResponse(BaseModel):
    """路线推荐响应"""
    route_name: str
    total_duration: float
    total_distance: float
    attractions: list
    tips: list
    story_highlights: list


@router.post("/recommend", response_model=RouteResponse)
async def recommend_route(request: RouteRequest, db: AsyncSession = Depends(get_db)):
    """获取个性化路线推荐"""
    try:
        # 获取用户画像
        user_profile = await recommendation_engine.get_user_profile(db, request.user_id)

        # 生成推荐路线
        route = await recommendation_engine.generate_route(
            user_profile=user_profile,
            available_hours=request.available_hours,
            interests=request.interests,
            group_size=request.group_size,
            start_location=request.start_location,
            energy_level=request.energy_level
        )

        return RouteResponse(
            route_name=route["name"],
            total_duration=route["total_duration"],
            total_distance=route["total_distance"],
            attractions=route["attractions"],
            tips=route["tips"],
            story_highlights=route["story_highlights"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/predefined")
async def list_predefined_routes(db: AsyncSession = Depends(get_db)):
    """获取预设路线列表"""
    try:
        routes = await recommendation_engine.get_predefined_routes(db)
        return {"routes": routes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/predefined/{route_id}")
async def get_predefined_route(route_id: int, db: AsyncSession = Depends(get_db)):
    """获取预设路线详情"""
    try:
        route = await recommendation_engine.get_predefined_route(db, route_id)
        if not route:
            raise HTTPException(status_code=404, detail="路线不存在")
        return route
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/popular")
async def get_popular_routes(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """获取热门路线"""
    try:
        routes = await recommendation_engine.get_popular_routes(db, limit)
        return {"routes": routes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/custom")
async def create_custom_route(
    attraction_ids: List[int],
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """创建自定义路线"""
    try:
        route = await recommendation_engine.create_custom_route(
            db, user_id, attraction_ids
        )
        return route
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
