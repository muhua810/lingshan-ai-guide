"""
景点API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List

from app.core.database import get_db
from app.models.models import Attraction

router = APIRouter()


@router.get("/")
async def list_attractions(
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取景点列表"""
    try:
        query = select(Attraction)

        # 分类筛选
        if category:
            query = query.where(Attraction.category == category)

        # 关键词搜索
        if keyword:
            query = query.where(
                Attraction.name.contains(keyword) |
                Attraction.description.contains(keyword)
            )

        # 分页
        total = await db.scalar(select(func.count()).select_from(query.subquery()))
        query = query.offset((page - 1) * page_size).limit(page_size)

        result = await db.execute(query)
        attractions = result.scalars().all()

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "attractions": [
                {
                    "id": a.id,
                    "name": a.name,
                    "category": a.category,
                    "description": a.description,
                    "location": a.location,
                    "ticket_price": a.ticket_price,
                    "visit_duration": a.visit_duration,
                    "rating": a.rating,
                    "images": a.images,
                    "tags": a.tags
                }
                for a in attractions
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{attraction_id}")
async def get_attraction(attraction_id: int, db: AsyncSession = Depends(get_db)):
    """获取景点详情"""
    try:
        result = await db.execute(
            select(Attraction).where(Attraction.id == attraction_id)
        )
        attraction = result.scalar_one_or_none()

        if not attraction:
            raise HTTPException(status_code=404, detail="景点不存在")

        # 更新访问次数
        attraction.visit_count += 1
        await db.commit()

        return {
            "id": attraction.id,
            "name": attraction.name,
            "name_en": attraction.name_en,
            "category": attraction.category,
            "location": attraction.location,
            "latitude": attraction.latitude,
            "longitude": attraction.longitude,
            "description": attraction.description,
            "detailed_description": attraction.detailed_description,
            "history": attraction.history,
            "culture": attraction.culture,
            "highlights": attraction.highlights,
            "opening_hours": attraction.opening_hours,
            "ticket_price": attraction.ticket_price,
            "visit_duration": attraction.visit_duration,
            "images": attraction.images,
            "tags": attraction.tags,
            "rating": attraction.rating,
            "visit_count": attraction.visit_count
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories/list")
async def list_categories(db: AsyncSession = Depends(get_db)):
    """获取景点分类列表"""
    try:
        result = await db.execute(
            select(Attraction.category, func.count(Attraction.id))
            .group_by(Attraction.category)
        )
        categories = [{"name": row[0], "count": row[1]} for row in result.all()]
        return {"categories": categories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nearby/search")
async def search_nearby(
    latitude: float = Query(..., description="纬度"),
    longitude: float = Query(..., description="经度"),
    radius: float = Query(1.0, description="搜索半径（公里）"),
    db: AsyncSession = Depends(get_db)
):
    """搜索附近景点"""
    try:
        # 简单的距离计算（实际应使用PostGIS）
        # 这里使用Haversine公式
        import math

        def haversine(lat1, lon1, lat2, lon2):
            R = 6371  # 地球半径（公里）
            dlat = math.radians(lat2 - lat1)
            dlon = math.radians(lon2 - lon1)
            a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
            c = 2 * math.asin(math.sqrt(a))
            return R * c

        # 获取所有景点
        result = await db.execute(select(Attraction))
        attractions = result.scalars().all()

        # 筛选附近景点
        nearby = []
        for a in attractions:
            if a.latitude and a.longitude:
                distance = haversine(latitude, longitude, a.latitude, a.longitude)
                if distance <= radius:
                    nearby.append({
                        "id": a.id,
                        "name": a.name,
                        "category": a.category,
                        "description": a.description,
                        "distance": round(distance, 2),
                        "latitude": a.latitude,
                        "longitude": a.longitude
                    })

        # 按距离排序
        nearby.sort(key=lambda x: x["distance"])

        return {"attractions": nearby}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
