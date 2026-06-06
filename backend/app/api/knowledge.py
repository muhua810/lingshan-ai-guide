"""
知识库管理API
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from app.core.database import get_db
from app.services.knowledge_service import KnowledgeService

router = APIRouter()

# 初始化知识库服务
knowledge_service = KnowledgeService()


class DocumentUpload(BaseModel):
    """文档上传"""
    title: str
    content: str
    category: str
    source: Optional[str] = None


class DocumentResponse(BaseModel):
    """文档响应"""
    id: int
    title: str
    category: str
    source: Optional[str]
    chunks_count: int
    status: str
    created_at: str


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form(...),
    source: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """上传知识文档"""
    try:
        # 验证文件类型
        allowed_types = [
            "text/plain",
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "text/markdown"
        ]
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="不支持的文件类型")

        # 读取文件内容
        content = await file.read()

        # 处理文档
        result = await knowledge_service.process_document(
            db=db,
            title=title,
            content=content,
            content_type=file.content_type,
            category=category,
            source=source
        )

        return {
            "id": result["id"],
            "title": title,
            "chunks_count": result["chunks_count"],
            "status": "processed"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload/text")
async def upload_text_document(document: DocumentUpload, db: AsyncSession = Depends(get_db)):
    """上传文本文档"""
    try:
        result = await knowledge_service.process_text_document(
            db=db,
            title=document.title,
            content=document.content,
            category=document.category,
            source=document.source
        )

        return {
            "id": result["id"],
            "title": document.title,
            "chunks_count": result["chunks_count"],
            "status": "processed"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents(
    category: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """获取文档列表"""
    try:
        documents = await knowledge_service.list_documents(db, category, page, page_size)
        return documents
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{document_id}")
async def get_document(document_id: int, db: AsyncSession = Depends(get_db)):
    """获取文档详情"""
    try:
        document = await knowledge_service.get_document(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")
        return document
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(document_id: int, db: AsyncSession = Depends(get_db)):
    """删除文档"""
    try:
        await knowledge_service.delete_document(db, document_id)
        return {"message": "文档已删除"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search")
async def search_knowledge(
    query: str,
    top_k: int = 5,
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """搜索知识库"""
    try:
        results = await knowledge_service.search(query, top_k, category)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/qa-pairs")
async def add_qa_pair(
    question: str,
    answer: str,
    category: str,
    db: AsyncSession = Depends(get_db)
):
    """添加问答对"""
    try:
        result = await knowledge_service.add_qa_pair(db, question, answer, category)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/qa-pairs")
async def list_qa_pairs(
    category: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """获取问答对列表"""
    try:
        qa_pairs = await knowledge_service.list_qa_pairs(db, category, page, page_size)
        return qa_pairs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph")
async def get_knowledge_graph(db: AsyncSession = Depends(get_db)):
    """获取知识图谱"""
    try:
        graph = await knowledge_service.get_knowledge_graph(db)
        return graph
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
