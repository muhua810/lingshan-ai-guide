"""
推荐引擎服务
"""
import random
from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.models import Attraction, UserProfile


class RecommendationEngine:
    """推荐引擎：个性化路线和景点推荐"""

    def __init__(self):
        # 预设路线
        self.predefined_routes = [
            {
                "id": 1,
                "name": "历史文化爱好者路线",
                "description": "深度体验灵山胜境的佛教文化与历史底蕴",
                "duration": 6.0,
                "attractions": ["灵山大照壁", "祥符禅寺", "灵山大佛", "灵山梵宫", "五印坛城"],
                "tags": ["历史", "文化", "佛教"],
                "difficulty": "medium"
            },
            {
                "id": 2,
                "name": "自然风光爱好者路线",
                "description": "欣赏灵山胜境的自然美景与禅意园林",
                "duration": 5.0,
                "attractions": ["佛足坛", "九龙灌浴", "菩提大道", "灵山大佛", "曼飞龙塔"],
                "tags": ["自然", "风光", "摄影"],
                "difficulty": "easy"
            },
            {
                "id": 3,
                "name": "亲子家庭路线",
                "description": "轻松愉快的家庭游览路线",
                "duration": 4.0,
                "attractions": ["九龙灌浴", "佛手广场", "百子戏弥勒", "灵山梵宫", "五印坛城"],
                "tags": ["亲子", "互动", "趣味"],
                "difficulty": "easy"
            },
            {
                "id": 4,
                "name": "祈福体验路线",
                "description": "体验灵山胜境的祈福文化",
                "duration": 3.5,
                "attractions": ["佛手广场", "祥符禅寺", "灵山大佛", "五印坛城"],
                "tags": ["祈福", "体验", "文化"],
                "difficulty": "easy"
            }
        ]

    async def get_user_profile(self, db: AsyncSession, user_id: int) -> Dict:
        """获取用户画像"""
        try:
            result = await db.execute(
                select(UserProfile).where(UserProfile.user_id == user_id)
            )
            profile = result.scalar_one_or_none()

            if profile:
                return {
                    "user_id": user_id,
                    "interests": profile.interests or [],
                    "personality_preference": profile.personality_preference,
                    "total_visits": profile.total_visits or 0
                }
            return {"user_id": user_id, "interests": [], "total_visits": 0}

        except Exception as e:
            print(f"获取用户画像失败: {e}")
            return {"user_id": user_id, "interests": [], "total_visits": 0}

    async def generate_route(
        self,
        user_profile: Dict,
        available_hours: float,
        interests: Optional[List[str]] = None,
        group_size: int = 1,
        start_location: Optional[str] = None,
        energy_level: str = "normal"
    ) -> Dict:
        """生成个性化路线"""
        try:
            # 获取所有景点
            # 这里简化处理，实际应该从数据库查询
            all_attractions = await self._get_attractions()

            # 根据用户画像筛选景点
            filtered_attractions = self._filter_attractions(
                all_attractions,
                interests or user_profile.get("interests", []),
                energy_level
            )

            # 根据时间约束规划路线
            route_attractions = self._plan_route(
                filtered_attractions,
                available_hours,
                start_location
            )

            # 生成路线详情
            route = self._generate_route_details(route_attractions, user_profile)

            return route

        except Exception as e:
            print(f"生成路线失败: {e}")
            # 返回默认路线
            return self._get_default_route(available_hours)

    async def _get_attractions(self) -> List[Dict]:
        """获取所有景点"""
        # 简化版本，实际应该从数据库查询
        return [
            {
                "id": 1,
                "name": "灵山大佛",
                "category": "佛教文化",
                "visit_duration": 1.5,
                "highlights": ["世界最高露天青铜立像", "五方五佛理念"],
                "tags": ["历史", "文化", "佛教", "祈福"]
            },
            {
                "id": 2,
                "name": "灵山梵宫",
                "category": "艺术建筑",
                "visit_duration": 2.0,
                "highlights": ["佛教艺术的卢浮宫", "穹顶天象图"],
                "tags": ["艺术", "建筑", "文化"]
            },
            {
                "id": 3,
                "name": "九龙灌浴",
                "category": "动态景观",
                "visit_duration": 0.5,
                "highlights": ["佛陀诞生场景", "九龙吐水表演"],
                "tags": ["表演", "亲子", "趣味"]
            },
            {
                "id": 4,
                "name": "五印坛城",
                "category": "藏传佛教",
                "visit_duration": 1.0,
                "highlights": ["藏传佛教文化", "转经筒祈福"],
                "tags": ["文化", "祈福", "体验"]
            },
            {
                "id": 5,
                "name": "祥符禅寺",
                "category": "古刹",
                "visit_duration": 1.0,
                "highlights": ["千年古刹", "玄奘法师渊源"],
                "tags": ["历史", "佛教", "文化"]
            },
            {
                "id": 6,
                "name": "百子戏弥勒",
                "category": "雕塑",
                "visit_duration": 0.5,
                "highlights": ["大型青铜雕塑", "皆大欢喜理念"],
                "tags": ["亲子", "趣味", "拍照"]
            },
            {
                "id": 7,
                "name": "佛手广场",
                "category": "祈福",
                "visit_duration": 0.5,
                "highlights": ["天下第一掌", "摸佛祈福"],
                "tags": ["祈福", "体验", "拍照"]
            }
        ]

    def _filter_attractions(
        self,
        attractions: List[Dict],
        interests: List[str],
        energy_level: str
    ) -> List[Dict]:
        """根据兴趣和体力筛选景点"""
        if not interests:
            return attractions

        # 计算每个景点的兴趣匹配度
        scored_attractions = []
        for attraction in attractions:
            tags = attraction.get("tags", [])
            score = sum(1 for interest in interests if interest in tags)
            scored_attractions.append((score, attraction))

        # 按匹配度排序
        scored_attractions.sort(reverse=True, key=lambda x: x[0])

        # 根据体力筛选
        if energy_level == "low":
            # 体力低时，只选择轻松景点
            return [a for s, a in scored_attractions if a.get("visit_duration", 1) <= 1.0]
        elif energy_level == "high":
            # 体力高时，选择所有景点
            return [a for s, a in scored_attractions]
        else:
            # 普通体力，选择匹配度高的景点
            return [a for s, a in scored_attractions if s > 0] or [a for s, a in scored_attractions]

    def _plan_route(
        self,
        attractions: List[Dict],
        available_hours: float,
        start_location: Optional[str]
    ) -> List[Dict]:
        """根据时间规划路线"""
        route = []
        total_duration = 0

        for attraction in attractions:
            duration = attraction.get("visit_duration", 1.0)
            if total_duration + duration <= available_hours:
                route.append(attraction)
                total_duration += duration

        return route

    def _generate_route_details(
        self,
        attractions: List[Dict],
        user_profile: Dict
    ) -> Dict:
        """生成路线详情"""
        total_duration = sum(a.get("visit_duration", 1.0) for a in attractions)

        # 生成建议
        tips = []
        if user_profile.get("total_visits", 0) <= 1:
            tips.append("建议您下载景区地图，方便导航")
        if any(a.get("category") == "佛教文化" for a in attractions):
            tips.append("参观佛教景点时请保持安静，尊重宗教信仰")

        # 生成故事亮点
        story_highlights = []
        for attraction in attractions:
            if attraction.get("name") in ["灵山大佛", "灵山梵宫", "祥符禅寺"]:
                story_highlights.append(f"{attraction['name']}的历史故事")

        return {
            "name": "个性化推荐路线",
            "total_duration": total_duration,
            "total_distance": len(attractions) * 0.5,  # 简化计算
            "attractions": [
                {
                    "id": a.get("id"),
                    "name": a.get("name"),
                    "category": a.get("category"),
                    "visit_duration": a.get("visit_duration"),
                    "highlights": a.get("highlights", [])
                }
                for a in attractions
            ],
            "tips": tips,
            "story_highlights": story_highlights
        }

    def _get_default_route(self, available_hours: float) -> Dict:
        """获取默认路线"""
        if available_hours >= 6:
            route = self.predefined_routes[0]  # 历史文化路线
        elif available_hours >= 4:
            route = self.predefined_routes[2]  # 亲子路线
        else:
            route = self.predefined_routes[3]  # 祈福路线

        return {
            "name": route["name"],
            "total_duration": route["duration"],
            "total_distance": len(route["attractions"]) * 0.5,
            "attractions": [
                {"name": name, "visit_duration": 1.0}
                for name in route["attractions"]
            ],
            "tips": ["建议您根据体力情况适当调整行程"],
            "story_highlights": []
        }

    async def get_predefined_routes(self, db: AsyncSession) -> List[Dict]:
        """获取预设路线列表"""
        return self.predefined_routes

    async def get_predefined_route(
        self,
        db: AsyncSession,
        route_id: int
    ) -> Optional[Dict]:
        """获取预设路线详情"""
        for route in self.predefined_routes:
            if route["id"] == route_id:
                return route
        return None

    async def get_popular_routes(
        self,
        db: AsyncSession,
        limit: int = 10
    ) -> List[Dict]:
        """获取热门路线"""
        # 简化版本，返回预设路线
        return self.predefined_routes[:limit]

    async def create_custom_route(
        self,
        db: AsyncSession,
        user_id: int,
        attraction_ids: List[int]
    ) -> Dict:
        """创建自定义路线"""
        # TODO: 从数据库查询景点信息
        return {
            "name": "自定义路线",
            "attractions": attraction_ids,
            "total_duration": len(attraction_ids) * 1.0,
            "total_distance": len(attraction_ids) * 0.5
        }
