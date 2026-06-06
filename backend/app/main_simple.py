"""
灵山胜境AI数字人导游 - 后端主入口（简化版）
无需PostgreSQL和Redis，使用SQLite和内存缓存
"""

import os
import json
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


# ==================== 数据库初始化 ====================

def init_db():
    """初始化SQLite数据库"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()

    # 创建景点表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attractions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            description TEXT,
            detailed_description TEXT,
            latitude REAL,
            longitude REAL,
            ticket_price REAL,
            visit_duration REAL,
            highlights TEXT,
            tags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 创建对话记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            session_id TEXT,
            role TEXT,
            content TEXT,
            emotion TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 创建知识文档表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS knowledge_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT,
            category TEXT,
            chunks_count INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 创建故事表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT,
            category TEXT,
            duration INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 创建数字人配置表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS digital_human_configs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            personality TEXT DEFAULT 'default',
            voice_id TEXT DEFAULT 'zh-CN-XiaoxiaoNeural',
            voice_speed REAL DEFAULT 1.0,
            voice_pitch REAL DEFAULT 1.0,
            is_default BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


def insert_sample_data():
    """插入示例数据"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()

    # 检查是否已有数据
    cursor.execute("SELECT COUNT(*) FROM attractions")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # 插入景点数据
    attractions = [
        (1, '灵山大佛', '佛教文化', '世界最高露天青铜释迦牟尼立像',
         '灵山大佛高88米，用铜量700余吨，是目前世界上最高大的露天青铜释迦牟尼立像。',
         31.4256, 120.0923, 210, 1.5,
         '["世界最高露天青铜立像", "五方五佛理念", "216级台阶"]',
         '["历史", "文化", "佛教", "祈福"]'),
        (2, '灵山梵宫', '艺术建筑', '被誉为"佛教艺术的卢浮宫"',
         '灵山梵宫融合了菩提伽耶塔风格与中国石窟艺术，内部汇集了多种传统工艺。',
         31.4248, 120.0935, 210, 2.0,
         '["佛教艺术的卢浮宫", "穹顶天象图", "华藏世界琉璃作品"]',
         '["艺术", "建筑", "文化"]'),
        (3, '九龙灌浴', '动态景观', '佛陀诞生的神圣再现',
         '九龙灌浴是一个大型动态景观，讲述的是佛陀诞生时的场景。',
         31.4252, 120.0918, 210, 0.5,
         '["佛陀诞生场景", "九龙吐水表演", "花开见佛"]',
         '["表演", "亲子", "趣味"]'),
        (4, '五印坛城', '藏传佛教', '藏传佛教文化的瑰宝',
         '五印坛城是灵山胜境中最具藏传佛教特色的建筑。',
         31.4245, 120.0940, 210, 1.0,
         '["藏传佛教文化", "转经筒祈福", "唐卡艺术"]',
         '["文化", "祈福", "体验"]'),
        (5, '祥符禅寺', '古刹', '千年古刹的历史遗存',
         '祥符禅寺始建于唐代，距今已有1300多年历史。',
         31.4250, 120.0925, 210, 1.0,
         '["千年古刹", "玄奘法师渊源", "古井银杏"]',
         '["历史", "佛教", "文化"]')
    ]

    cursor.executemany(
        "INSERT INTO attractions (id, name, category, description, detailed_description, latitude, longitude, ticket_price, visit_duration, highlights, tags) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        attractions
    )

    # 插入故事数据
    stories = [
        (1, '玄奘法师与小灵山的渊源', '唐贞观年间，玄奘法师西行取经归来，途经马山时，见此地"层峦丛翠，曲水净秀"，遂命名为"小灵山"。', '历史', 120),
        (2, '灵山大佛的建造故事', '灵山大佛的建造源于赵朴初先生的"五方五佛"理念。1997年落成开光，成为景区标志性建筑。', '历史', 90),
        (3, '灵山梵宫：佛教艺术的卢浮宫', '灵山梵宫融合了菩提伽耶塔风格与中国石窟艺术，内部汇集了东阳木雕、敦煌壁画等多种传统工艺。', '艺术', 120)
    ]

    cursor.executemany(
        "INSERT INTO stories (id, title, content, category, duration) VALUES (?, ?, ?, ?, ?)",
        stories
    )

    # 插入默认数字人配置
    cursor.execute(
        "INSERT INTO digital_human_configs (name, personality, voice_id, is_default) VALUES (?, ?, ?, ?)",
        ('默认配置', 'default', 'zh-CN-XiaoxiaoNeural', 1)
    )

    conn.commit()
    conn.close()


# ==================== 数据模型 ====================

class ChatRequest(BaseModel):
    user_id: str
    message: str
    session_id: Optional[str] = None
    content_type: str = "text"
    location: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    emotion: dict
    story: Optional[dict] = None
    recommendation: Optional[dict] = None


class VoiceSynthesizeRequest(BaseModel):
    text: str
    voice: str = "zh-CN-XiaoxiaoNeural"
    speed: float = 1.0
    pitch: float = 1.0


# ==================== 情感分析（简化版） ====================

def analyze_emotion_simple(text: str) -> dict:
    """简单的情感分析"""
    happy_keywords = ['开心', '高兴', '太棒了', '谢谢', '好的', '喜欢']
    confused_keywords = ['什么', '怎么', '为什么', '哪里', '不知道']
    tired_keywords = ['累', '疲', '休息', '走不动']

    for keyword in happy_keywords:
        if keyword in text:
            return {"emotion": "happy", "intensity": 0.8, "keywords": [keyword]}

    for keyword in confused_keywords:
        if keyword in text:
            return {"emotion": "confused", "intensity": 0.6, "keywords": [keyword]}

    for keyword in tired_keywords:
        if keyword in text:
            return {"emotion": "tired", "intensity": 0.7, "keywords": [keyword]}

    return {"emotion": "neutral", "intensity": 0.5, "keywords": []}


# ==================== 对话回复（简化版） ====================

def generate_reply_simple(message: str, emotion: dict) -> str:
    """简单的回复生成（无需调用AI API）"""

    # 景点相关问答
    qa_pairs = {
        '灵山大佛': '灵山大佛高88米，是目前世界上最高大的露天青铜释迦牟尼立像。大佛右手指天，称为"施无畏印"，代表除去众生痛苦；左手指地，称为"与愿印"，代表给予众生快乐。',
        '灵山梵宫': '灵山梵宫被誉为"佛教艺术的卢浮宫"，融合了菩提伽耶塔风格与中国石窟艺术，内部汇集了东阳木雕、敦煌壁画、扬州漆器等多种传统工艺。',
        '九龙灌浴': '九龙灌浴是一个大型动态景观，讲述的是佛陀诞生时的场景。太子佛像高7.2米，九龙喷出的水柱高达30多米。',
        '五印坛城': '五印坛城是灵山胜境中最具藏传佛教特色的建筑，展示了藏传佛教的文化特色和艺术风格。',
        '祥符禅寺': '祥符禅寺始建于唐代，距今已有1300多年历史。寺内保留了古井、银杏等历史遗存。',
        '门票': '灵山胜境门票210元/人，包含景区内所有景点。',
        '开放时间': '景区开放时间为07:00-17:30。',
        '路线': '推荐历史文化路线：灵山大照壁→祥符禅寺→灵山大佛→灵山梵宫→五印坛城，大约需要6小时。'
    }

    # 检查是否匹配问答对
    for keyword, answer in qa_pairs.items():
        if keyword in message:
            return answer

    # 根据情感回复
    if emotion['emotion'] == 'happy':
        return '很高兴您心情不错！有什么想了解的吗？我可以为您介绍灵山胜境的景点、历史和文化。'
    elif emotion['emotion'] == 'confused':
        return '有什么不明白的吗？您可以问我关于灵山大佛、灵山梵宫、九龙灌浴等景点的问题，我会为您详细解答。'
    elif emotion['emotion'] == 'tired':
        return '您是不是走累了？前面不远处有休息区，还有素斋可以品尝。需要我为您推荐附近的休息点吗？'
    else:
        return '您好！我是灵山胜境的AI导游小灵。您可以问我：\n• 景点介绍（如"灵山大佛有多高"）\n• 门票信息（如"门票多少钱"）\n• 游览路线（如"推荐路线"）\n• 历史文化（如"祥符禅寺的历史"）\n\n有什么想了解的吗？'


# ==================== FastAPI应用 ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    init_db()
    insert_sample_data()
    print("数据库初始化完成")
    yield
    # 关闭时清理
    pass


app = FastAPI(
    title="灵山胜境AI数字人导游",
    description="基于多模态大模型的智能景区导览系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建音频目录
os.makedirs("audio_output", exist_ok=True)
app.mount("/audio", StaticFiles(directory="audio_output"), name="audio")


# ==================== API路由 ====================

@app.get("/")
async def root():
    return {
        "name": "灵山胜境AI数字人导游",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# ----- 对话接口 -----

@app.post("/api/chat/text", response_model=ChatResponse)
async def chat_text(request: ChatRequest):
    """文字对话"""
    try:
        import uuid
        session_id = request.session_id or str(uuid.uuid4())

        # 分析情感
        emotion = analyze_emotion_simple(request.message)

        # 生成回复
        reply = generate_reply_simple(request.message, emotion)

        # 保存对话记录
        conn = sqlite3.connect('lingshan_ai.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO conversations (user_id, session_id, role, content, emotion) VALUES (?, ?, ?, ?, ?)",
            (request.user_id, session_id, "user", request.message, emotion['emotion'])
        )
        cursor.execute(
            "INSERT INTO conversations (user_id, session_id, role, content) VALUES (?, ?, ?, ?)",
            (request.user_id, session_id, "assistant", reply)
        )
        conn.commit()
        conn.close()

        # 检查是否需要讲故事
        story = None
        story_keywords = ['灵山大佛', '灵山梵宫', '祥符禅寺']
        for keyword in story_keywords:
            if keyword in request.message:
                conn = sqlite3.connect('lingshan_ai.db')
                cursor = conn.cursor()
                cursor.execute("SELECT id, title, content, category, duration FROM stories LIMIT 1")
                row = cursor.fetchone()
                conn.close()
                if row:
                    story = {
                        "id": row[0],
                        "title": row[1],
                        "preview": row[2][:100] + "...",
                        "category": row[3],
                        "duration": row[4]
                    }
                break

        return ChatResponse(
            session_id=session_id,
            reply=reply,
            emotion=emotion,
            story=story
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/history/{user_id}")
async def get_chat_history(user_id: str, limit: int = 50):
    """获取对话历史"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, session_id, role, content, emotion, created_at FROM conversations WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    )
    rows = cursor.fetchall()
    conn.close()

    history = [
        {
            "id": row[0],
            "session_id": row[1],
            "role": row[2],
            "content": row[3],
            "emotion": row[4],
            "created_at": row[5]
        }
        for row in rows
    ]

    return {"history": history}


# ----- 景点接口 -----

@app.get("/api/attractions")
async def list_attractions(category: Optional[str] = None, page: int = 1, page_size: int = 20):
    """获取景点列表"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()

    if category:
        cursor.execute(
            "SELECT id, name, category, description, latitude, longitude, ticket_price, visit_duration, highlights, tags FROM attractions WHERE category = ?",
            (category,)
        )
    else:
        cursor.execute(
            "SELECT id, name, category, description, latitude, longitude, ticket_price, visit_duration, highlights, tags FROM attractions"
        )

    rows = cursor.fetchall()
    conn.close()

    attractions = [
        {
            "id": row[0],
            "name": row[1],
            "category": row[2],
            "description": row[3],
            "latitude": row[4],
            "longitude": row[5],
            "ticket_price": row[6],
            "visit_duration": row[7],
            "highlights": json.loads(row[8]) if row[8] else [],
            "tags": json.loads(row[9]) if row[9] else []
        }
        for row in rows
    ]

    return {"total": len(attractions), "page": page, "page_size": page_size, "attractions": attractions}


@app.get("/api/attractions/{attraction_id}")
async def get_attraction(attraction_id: int):
    """获取景点详情"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, category, description, detailed_description, latitude, longitude, ticket_price, visit_duration, highlights, tags FROM attractions WHERE id = ?",
        (attraction_id,)
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="景点不存在")

    return {
        "id": row[0],
        "name": row[1],
        "category": row[2],
        "description": row[3],
        "detailed_description": row[4],
        "latitude": row[5],
        "longitude": row[6],
        "ticket_price": row[7],
        "visit_duration": row[8],
        "highlights": json.loads(row[9]) if row[9] else [],
        "tags": json.loads(row[10]) if row[10] else []
    }


# ----- 路线接口 -----

@app.get("/api/routes/predefined")
async def list_predefined_routes():
    """获取预设路线列表"""
    routes = [
        {
            "id": 1,
            "name": "历史文化爱好者路线",
            "description": "深度体验灵山胜境的佛教文化与历史底蕴",
            "duration": 6,
            "attractions": ["灵山大照壁", "祥符禅寺", "灵山大佛", "灵山梵宫", "五印坛城"],
            "tags": ["历史", "文化", "佛教"]
        },
        {
            "id": 2,
            "name": "自然风光爱好者路线",
            "description": "欣赏灵山胜境的自然美景与禅意园林",
            "duration": 5,
            "attractions": ["佛足坛", "九龙灌浴", "菩提大道", "灵山大佛", "曼飞龙塔"],
            "tags": ["自然", "风光", "摄影"]
        },
        {
            "id": 3,
            "name": "亲子家庭路线",
            "description": "轻松愉快的家庭游览路线",
            "duration": 4,
            "attractions": ["九龙灌浴", "佛手广场", "百子戏弥勒", "灵山梵宫", "五印坛城"],
            "tags": ["亲子", "互动", "趣味"]
        }
    ]

    return {"routes": routes}


# ----- 故事接口 -----

@app.get("/api/stories")
async def list_stories():
    """获取故事列表"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, content, category, duration FROM stories")
    rows = cursor.fetchall()
    conn.close()

    stories = [
        {
            "id": row[0],
            "title": row[1],
            "preview": row[2][:100] + "..." if len(row[2]) > 100 else row[2],
            "category": row[3],
            "duration": row[4]
        }
        for row in rows
    ]

    return {"stories": stories}


@app.get("/api/stories/{story_id}")
async def get_story(story_id: int):
    """获取故事详情"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, content, category, duration FROM stories WHERE id = ?", (story_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="故事不存在")

    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "category": row[3],
        "duration": row[4]
    }


# ----- 分析接口 -----

@app.get("/api/analytics/dashboard")
async def get_dashboard():
    """获取数据大屏数据"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()

    # 总对话数
    cursor.execute("SELECT COUNT(*) FROM conversations")
    total_conversations = cursor.fetchone()[0]

    # 唯一用户数
    cursor.execute("SELECT COUNT(DISTINCT user_id) FROM conversations")
    total_users = cursor.fetchone()[0]

    # 情感分布
    cursor.execute("SELECT emotion, COUNT(*) FROM conversations WHERE emotion IS NOT NULL GROUP BY emotion")
    emotion_distribution = {row[0]: row[1] for row in cursor.fetchall()}

    conn.close()

    return {
        "overview": {
            "today_visits": 125,
            "week_visits": 856,
            "total_conversations": total_conversations,
            "total_users": total_users
        },
        "emotion_distribution": emotion_distribution
    }


# ----- 知识库接口 -----

@app.get("/api/knowledge/documents")
async def list_documents():
    """获取文档列表"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, category, chunks_count, created_at FROM knowledge_documents")
    rows = cursor.fetchall()
    conn.close()

    documents = [
        {
            "id": row[0],
            "title": row[1],
            "category": row[2],
            "chunks_count": row[3],
            "created_at": row[4]
        }
        for row in rows
    ]

    return {"total": len(documents), "documents": documents}


@app.post("/api/knowledge/upload/text")
async def upload_text_document(title: str, content: str, category: str):
    """上传文本文档"""
    # 简单分块
    chunks = [content[i:i+500] for i in range(0, len(content), 500)]

    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO knowledge_documents (title, content, category, chunks_count) VALUES (?, ?, ?, ?)",
        (title, content, category, len(chunks))
    )
    doc_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {"id": doc_id, "title": title, "chunks_count": len(chunks), "status": "processed"}


# ----- 数字人接口 -----

@app.get("/api/digital-human/configs")
async def list_configs():
    """获取数字人配置列表"""
    conn = sqlite3.connect('lingshan_ai.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, personality, voice_id, voice_speed, voice_pitch, is_default FROM digital_human_configs")
    rows = cursor.fetchall()
    conn.close()

    configs = [
        {
            "id": row[0],
            "name": row[1],
            "personality": row[2],
            "voice_id": row[3],
            "voice_speed": row[4],
            "voice_pitch": row[5],
            "is_default": bool(row[6])
        }
        for row in rows
    ]

    return {"configs": configs}


@app.get("/api/digital-human/personalities")
async def list_personalities():
    """获取可用性格列表"""
    return {
        "personalities": [
            {"id": "lively", "name": "活泼型", "description": "语气活泼、表情丰富、喜欢互动"},
            {"id": "intellectual", "name": "知性型", "description": "语气沉稳、讲解深入、适合历史爱好者"},
            {"id": "humorous", "name": "幽默型", "description": "喜欢开玩笑、用轻松方式讲解"},
            {"id": "gentle", "name": "温柔型", "description": "语气柔和、善于倾听、适合老年游客"}
        ]
    }


# ==================== 启动 ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main_simple:app", host="0.0.0.0", port=8000, reload=True)
