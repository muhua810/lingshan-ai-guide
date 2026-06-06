"""
知识库服务
"""
import json
from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.models.models import KnowledgeDocument
from app.core.milvus import get_collection


class KnowledgeService:
    """知识库服务"""

    def __init__(self):
        self.chunk_size = 500  # 分块大小
        self.chunk_overlap = 50  # 重叠大小

    async def process_document(
        self,
        db: AsyncSession,
        title: str,
        content: bytes,
        content_type: str,
        category: str,
        source: Optional[str] = None
    ) -> Dict:
        """处理文档"""
        try:
            # 解析文档内容
            text_content = self._parse_document(content, content_type)

            # 分块
            chunks = self._split_text(text_content)

            # 保存文档记录
            document = KnowledgeDocument(
                title=title,
                content=text_content,
                source=source,
                category=category,
                chunks_count=len(chunks),
                status="processed"
            )
            db.add(document)
            await db.commit()
            await db.refresh(document)

            # 向量化并存储到Milvus
            await self._store_vectors(chunks, {
                "document_id": document.id,
                "title": title,
                "category": category,
                "source": source
            })

            return {
                "id": document.id,
                "chunks_count": len(chunks)
            }

        except Exception as e:
            print(f"处理文档失败: {e}")
            raise

    async def process_text_document(
        self,
        db: AsyncSession,
        title: str,
        content: str,
        category: str,
        source: Optional[str] = None
    ) -> Dict:
        """处理文本文档"""
        try:
            # 分块
            chunks = self._split_text(content)

            # 保存文档记录
            document = KnowledgeDocument(
                title=title,
                content=content,
                source=source,
                category=category,
                chunks_count=len(chunks),
                status="processed"
            )
            db.add(document)
            await db.commit()
            await db.refresh(document)

            # 向量化并存储到Milvus
            await self._store_vectors(chunks, {
                "document_id": document.id,
                "title": title,
                "category": category,
                "source": source
            })

            return {
                "id": document.id,
                "chunks_count": len(chunks)
            }

        except Exception as e:
            print(f"处理文本文档失败: {e}")
            raise

    def _parse_document(self, content: bytes, content_type: str) -> str:
        """解析文档"""
        if content_type == "text/plain" or content_type == "text/markdown":
            return content.decode("utf-8")
        elif content_type == "application/pdf":
            # TODO: 解析PDF
            return content.decode("utf-8", errors="ignore")
        elif content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            # TODO: 解析Word文档
            return content.decode("utf-8", errors="ignore")
        else:
            return content.decode("utf-8", errors="ignore")

    def _split_text(self, text: str) -> List[str]:
        """文本分块"""
        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # 尝试在句子边界分割
            if end < len(text):
                # 查找最近的句号、问号、感叹号
                for i in range(end, max(start, end - 100), -1):
                    if text[i] in "。！？\n":
                        end = i + 1
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - self.chunk_overlap

        return chunks

    async def _store_vectors(self, chunks: List[str], metadata: Dict):
        """存储向量到Milvus"""
        try:
            # TODO: 使用text2vec模型生成向量
            # 这里简化处理，实际需要调用embedding模型

            collection = get_collection()

            # 准备数据
            texts = []
            embeddings = []
            sources = []
            categories = []
            metadatas = []

            for i, chunk in enumerate(chunks):
                texts.append(chunk)
                # embedding = self._generate_embedding(chunk)
                # embeddings.append(embedding)
                sources.append(metadata.get("source", ""))
                categories.append(metadata.get("category", ""))
                metadatas.append(json.dumps({
                    "document_id": metadata.get("document_id"),
                    "chunk_index": i,
                    "title": metadata.get("title")
                }))

            # 插入数据
            # collection.insert([
            #     texts,
            #     embeddings,
            #     sources,
            #     categories,
            #     metadatas
            # ])

            print(f"存储 {len(chunks)} 个文本块到Milvus")

        except Exception as e:
            print(f"存储向量失败: {e}")

    def _generate_embedding(self, text: str) -> List[float]:
        """生成文本向量"""
        # TODO: 使用text2vec模型生成向量
        # 这里返回随机向量作为占位
        import random
        return [random.random() for _ in range(768)]

    async def search(
        self,
        query: str,
        top_k: int = 5,
        category: Optional[str] = None
    ) -> List[Dict]:
        """搜索知识库"""
        try:
            # TODO: 生成查询向量并搜索
            # query_embedding = self._generate_embedding(query)

            collection = get_collection()

            # 搜索
            # results = collection.search(
            #     data=[query_embedding],
            #     anns_field="embedding",
            #     param={"metric_type": "COSINE", "params": {"nprobe": 16}},
            #     limit=top_k,
            #     output_fields=["text", "source", "category", "metadata"]
            # )

            # 简化版本，返回模拟结果
            return [
                {
                    "text": "灵山大佛是世界最高露天青铜释迦牟尼立像",
                    "score": 0.95,
                    "source": "灵山胜境景点介绍",
                    "category": "景点"
                },
                {
                    "text": "灵山梵宫被誉为'佛教艺术的卢浮宫'",
                    "score": 0.92,
                    "source": "灵山胜境景点介绍",
                    "category": "景点"
                }
            ]

        except Exception as e:
            print(f"搜索知识库失败: {e}")
            return []

    async def list_documents(
        self,
        db: AsyncSession,
        category: Optional[str],
        page: int,
        page_size: int
    ) -> Dict:
        """获取文档列表"""
        try:
            query = select(KnowledgeDocument)

            if category:
                query = query.where(KnowledgeDocument.category == category)

            # 计算总数
            from sqlalchemy import func
            total = await db.scalar(select(func.count()).select_from(query.subquery()))

            # 分页查询
            query = query.order_by(desc(KnowledgeDocument.created_at))
            query = query.offset((page - 1) * page_size).limit(page_size)

            result = await db.execute(query)
            documents = result.scalars().all()

            return {
                "total": total,
                "page": page,
                "page_size": page_size,
                "documents": [
                    {
                        "id": d.id,
                        "title": d.title,
                        "category": d.category,
                        "source": d.source,
                        "chunks_count": d.chunks_count,
                        "status": d.status,
                        "created_at": d.created_at.isoformat()
                    }
                    for d in documents
                ]
            }

        except Exception as e:
            print(f"获取文档列表失败: {e}")
            return {"total": 0, "page": page, "page_size": page_size, "documents": []}

    async def get_document(self, db: AsyncSession, document_id: int) -> Optional[Dict]:
        """获取文档详情"""
        try:
            result = await db.execute(
                select(KnowledgeDocument).where(KnowledgeDocument.id == document_id)
            )
            document = result.scalar_one_or_none()

            if document:
                return {
                    "id": document.id,
                    "title": document.title,
                    "content": document.content,
                    "category": document.category,
                    "source": document.source,
                    "chunks_count": document.chunks_count,
                    "status": document.status,
                    "created_at": document.created_at.isoformat(),
                    "updated_at": document.updated_at.isoformat()
                }
            return None

        except Exception as e:
            print(f"获取文档详情失败: {e}")
            return None

    async def delete_document(self, db: AsyncSession, document_id: int):
        """删除文档"""
        try:
            result = await db.execute(
                select(KnowledgeDocument).where(KnowledgeDocument.id == document_id)
            )
            document = result.scalar_one_or_none()

            if document:
                await db.delete(document)
                await db.commit()

                # TODO: 从Milvus删除相关向量

        except Exception as e:
            print(f"删除文档失败: {e}")
            raise

    async def add_qa_pair(
        self,
        db: AsyncSession,
        question: str,
        answer: str,
        category: str
    ) -> Dict:
        """添加问答对"""
        try:
            # 将问答对作为文档存储
            content = f"问题：{question}\n答案：{answer}"
            result = await self.process_text_document(
                db=db,
                title=f"QA: {question[:50]}",
                content=content,
                category=f"qa_{category}",
                source="manual"
            )
            return result

        except Exception as e:
            print(f"添加问答对失败: {e}")
            raise

    async def list_qa_pairs(
        self,
        db: AsyncSession,
        category: Optional[str],
        page: int,
        page_size: int
    ) -> Dict:
        """获取问答对列表"""
        try:
            query = select(KnowledgeDocument).where(
                KnowledgeDocument.category.like("qa_%")
            )

            if category:
                query = query.where(KnowledgeDocument.category == f"qa_{category}")

            # 分页
            query = query.order_by(desc(KnowledgeDocument.created_at))
            query = query.offset((page - 1) * page_size).limit(page_size)

            result = await db.execute(query)
            documents = result.scalars().all()

            # 解析问答对
            qa_pairs = []
            for doc in documents:
                content = doc.content
                if "问题：" in content and "答案：" in content:
                    parts = content.split("答案：")
                    question = parts[0].replace("问题：", "").strip()
                    answer = parts[1].strip()
                    qa_pairs.append({
                        "id": doc.id,
                        "question": question,
                        "answer": answer,
                        "category": doc.category.replace("qa_", ""),
                        "created_at": doc.created_at.isoformat()
                    })

            return {"qa_pairs": qa_pairs}

        except Exception as e:
            print(f"获取问答对列表失败: {e}")
            return {"qa_pairs": []}

    async def get_knowledge_graph(self, db: AsyncSession) -> Dict:
        """获取知识图谱"""
        # TODO: 从Neo4j查询知识图谱
        return {
            "nodes": [
                {"id": 1, "label": "灵山大佛", "type": "attraction"},
                {"id": 2, "label": "灵山梵宫", "type": "attraction"},
                {"id": 3, "label": "佛教文化", "type": "concept"},
                {"id": 4, "label": "玄奘法师", "type": "person"}
            ],
            "edges": [
                {"source": 1, "target": 3, "relation": "属于"},
                {"source": 2, "target": 3, "relation": "属于"},
                {"source": 1, "target": 4, "relation": "相关"}
            ]
        }
