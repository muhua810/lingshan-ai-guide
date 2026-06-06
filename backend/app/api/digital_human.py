"""
数字人配置API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from app.core.database import get_db
from app.models.models import DigitalHumanConfig
from sqlalchemy import select

router = APIRouter()


class DigitalHumanConfigCreate(BaseModel):
    """创建数字人配置"""
    name: str
    personality: str
    voice_id: str
    voice_speed: float = 1.0
    voice_pitch: float = 1.0
    appearance: Optional[dict] = None
    is_default: bool = False


class DigitalHumanConfigUpdate(BaseModel):
    """更新数字人配置"""
    name: Optional[str] = None
    personality: Optional[str] = None
    voice_id: Optional[str] = None
    voice_speed: Optional[float] = None
    voice_pitch: Optional[float] = None
    appearance: Optional[dict] = None
    is_default: Optional[bool] = None


class DigitalHumanConfigResponse(BaseModel):
    """数字人配置响应"""
    id: int
    name: str
    personality: str
    voice_id: str
    voice_speed: float
    voice_pitch: float
    appearance: Optional[dict]
    is_default: bool
    created_at: str
    updated_at: str


@router.get("/configs")
async def list_configs(db: AsyncSession = Depends(get_db)):
    """获取所有数字人配置"""
    try:
        result = await db.execute(select(DigitalHumanConfig))
        configs = result.scalars().all()

        return {
            "configs": [
                {
                    "id": c.id,
                    "name": c.name,
                    "personality": c.personality,
                    "voice_id": c.voice_id,
                    "voice_speed": c.voice_speed,
                    "voice_pitch": c.voice_pitch,
                    "appearance": c.appearance,
                    "is_default": c.is_default,
                    "created_at": c.created_at.isoformat(),
                    "updated_at": c.updated_at.isoformat()
                }
                for c in configs
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/configs/{config_id}")
async def get_config(config_id: int, db: AsyncSession = Depends(get_db)):
    """获取数字人配置详情"""
    try:
        result = await db.execute(
            select(DigitalHumanConfig).where(DigitalHumanConfig.id == config_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise HTTPException(status_code=404, detail="配置不存在")

        return {
            "id": config.id,
            "name": config.name,
            "personality": config.personality,
            "voice_id": config.voice_id,
            "voice_speed": config.voice_speed,
            "voice_pitch": config.voice_pitch,
            "appearance": config.appearance,
            "is_default": config.is_default,
            "created_at": config.created_at.isoformat(),
            "updated_at": config.updated_at.isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/configs")
async def create_config(config: DigitalHumanConfigCreate, db: AsyncSession = Depends(get_db)):
    """创建数字人配置"""
    try:
        # 如果设置为默认，取消其他默认配置
        if config.is_default:
            await db.execute(
                select(DigitalHumanConfig).where(DigitalHumanConfig.is_default == True)
            )
            # TODO: 更新其他配置为非默认

        new_config = DigitalHumanConfig(
            name=config.name,
            personality=config.personality,
            voice_id=config.voice_id,
            voice_speed=config.voice_speed,
            voice_pitch=config.voice_pitch,
            appearance=config.appearance,
            is_default=config.is_default
        )

        db.add(new_config)
        await db.commit()
        await db.refresh(new_config)

        return {
            "id": new_config.id,
            "name": new_config.name,
            "personality": new_config.personality,
            "voice_id": new_config.voice_id,
            "voice_speed": new_config.voice_speed,
            "voice_pitch": new_config.voice_pitch,
            "appearance": new_config.appearance,
            "is_default": new_config.is_default,
            "created_at": new_config.created_at.isoformat(),
            "updated_at": new_config.updated_at.isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/configs/{config_id}")
async def update_config(
    config_id: int,
    config_update: DigitalHumanConfigUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新数字人配置"""
    try:
        result = await db.execute(
            select(DigitalHumanConfig).where(DigitalHumanConfig.id == config_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise HTTPException(status_code=404, detail="配置不存在")

        # 更新字段
        if config_update.name is not None:
            config.name = config_update.name
        if config_update.personality is not None:
            config.personality = config_update.personality
        if config_update.voice_id is not None:
            config.voice_id = config_update.voice_id
        if config_update.voice_speed is not None:
            config.voice_speed = config_update.voice_speed
        if config_update.voice_pitch is not None:
            config.voice_pitch = config_update.voice_pitch
        if config_update.appearance is not None:
            config.appearance = config_update.appearance
        if config_update.is_default is not None:
            config.is_default = config_update.is_default

        await db.commit()
        await db.refresh(config)

        return {
            "id": config.id,
            "name": config.name,
            "personality": config.personality,
            "voice_id": config.voice_id,
            "voice_speed": config.voice_speed,
            "voice_pitch": config.voice_pitch,
            "appearance": config.appearance,
            "is_default": config.is_default,
            "created_at": config.created_at.isoformat(),
            "updated_at": config.updated_at.isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/configs/{config_id}")
async def delete_config(config_id: int, db: AsyncSession = Depends(get_db)):
    """删除数字人配置"""
    try:
        result = await db.execute(
            select(DigitalHumanConfig).where(DigitalHumanConfig.id == config_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise HTTPException(status_code=404, detail="配置不存在")

        await db.delete(config)
        await db.commit()

        return {"message": "配置已删除"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/personalities")
async def list_personalities():
    """获取可用性格列表"""
    return {
        "personalities": [
            {
                "id": "lively",
                "name": "活泼型",
                "description": "语气活泼、表情丰富、喜欢互动",
                "voice_speed": 1.1,
                "voice_pitch": 1.1
            },
            {
                "id": "intellectual",
                "name": "知性型",
                "description": "语气沉稳、讲解深入、适合历史爱好者",
                "voice_speed": 0.9,
                "voice_pitch": 0.95
            },
            {
                "id": "humorous",
                "name": "幽默型",
                "description": "喜欢开玩笑、用轻松方式讲解",
                "voice_speed": 1.05,
                "voice_pitch": 1.05
            },
            {
                "id": "gentle",
                "name": "温柔型",
                "description": "语气柔和、善于倾听、适合老年游客",
                "voice_speed": 0.85,
                "voice_pitch": 0.9
            }
        ]
    }
