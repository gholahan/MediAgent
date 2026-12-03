"""pgvector-backed vector store implementation for medical guidelines."""

from __future__ import annotations

from uuid import UUID
from typing import Optional, List, Dict, Any
from sqlmodel import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from src.adapters.storage.models import MedicalGuidelineChunkRecord
from src.application.ports.outbound.vector_store import VectorStore, VectorSearchResult


def _make_session_factory(database_url: str) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine(database_url, echo=False)
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class PgVectorStore(VectorStore):
    """pgvector-backed implementation for clinical guideline chunks."""

    def __init__(self, database_url: Optional[str] = None, session: Optional[AsyncSession] = None) -> None:
        self._session = session
        self._session_factory = None
        if session is None:
            if database_url is not None:
                self._session_factory = _make_session_factory(database_url)
            else:
                from src.adapters.storage.database import session_factory
                self._session_factory = session_factory()

    async def _get_session(self):
        if self._session is not None:
            return self._session
        return self._session_factory()

    async def insert(
        self,
        id: str,
        embedding: List[float],
        content: str,
        metadata: Dict[str, Any],
    ) -> None:
        """Insert a single vector with metadata."""
        doc_id = UUID(id) if isinstance(id, str) else id

        async with (self._session if self._session else self._session_factory()) as session:
            existing = await session.get(MedicalGuidelineChunkRecord, doc_id)
            title = metadata.get("title", "Clinical Guideline")
            category = metadata.get("category", "respiratory")
            source_url = metadata.get("source_url", "")
            chunk_index = metadata.get("chunk_index", 0)

            if existing is not None:
                existing.chunk_text = content
                existing.embedding = embedding
                existing.title = title
                existing.category = category
                existing.source_url = source_url
                existing.chunk_index = chunk_index
                existing.metadata_json = metadata
                session.add(existing)
            else:
                session.add(
                    MedicalGuidelineChunkRecord(
                        id=doc_id,
                        title=title,
                        category=category,
                        source_url=source_url,
                        chunk_index=chunk_index,
                        chunk_text=content,
                        embedding=embedding,
                        metadata_json=metadata,
                    )
                )
            await session.commit()

    async def insert_batch(
        self,
        records: List[Dict[str, Any]],
    ) -> None:
        """Insert multiple vectors in batch."""
        async with (self._session if self._session else self._session_factory()) as session:
            for record in records:
                doc_id = UUID(record["id"]) if isinstance(record["id"], str) else record["id"]
                metadata = record["metadata"]
                content = record["content"]
                embedding = record["embedding"]
                title = metadata.get("title", "Clinical Guideline")
                category = metadata.get("category", "respiratory")
                source_url = metadata.get("source_url", "")
                chunk_index = metadata.get("chunk_index", 0)

                existing = await session.get(MedicalGuidelineChunkRecord, doc_id)
                if existing is not None:
                    existing.chunk_text = content
                    existing.embedding = embedding
                    existing.title = title
                    existing.category = category
                    existing.source_url = source_url
                    existing.chunk_index = chunk_index
                    existing.metadata_json = metadata
                    session.add(existing)
                else:
                    session.add(
                        MedicalGuidelineChunkRecord(
                            id=doc_id,
                            title=title,
                            category=category,
                            source_url=source_url,
                            chunk_index=chunk_index,
                            chunk_text=content,
                            embedding=embedding,
                            metadata_json=metadata,
                        )
                    )
            await session.commit()

    async def similarity_search(
        self,
        query_embedding: List[float],
        k: int = 5,
        filter_criteria: Optional[Dict[str, Any]] = None,
    ) -> List[VectorSearchResult]:
        """Perform cosine distance similarity search using pgvector."""
        async with (self._session if self._session else self._session_factory()) as session:
            distance_op = MedicalGuidelineChunkRecord.embedding.cosine_distance(query_embedding)
            statement = select(MedicalGuidelineChunkRecord, distance_op.label("distance")).order_by(distance_op).limit(k)

            if filter_criteria:
                if "category" in filter_criteria:
                    statement = statement.where(MedicalGuidelineChunkRecord.category == filter_criteria["category"])

            result = await session.execute(statement)
            rows = result.all()

            search_results = []
            for row in rows:
                record, distance = row
                dist_val = float(distance) if distance is not None else 0.0
                score = 1.0 - dist_val
                search_results.append(
                    VectorSearchResult(
                        id=str(record.id),
                        content=record.chunk_text,
                        metadata={
                            "title": record.title,
                            "category": record.category,
                            "source_url": record.source_url,
                            "chunk_index": record.chunk_index,
                            **record.metadata_json,
                        },
                        similarity_score=score,
                        distance=dist_val,
                    )
                )
            return search_results

    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_metadata: Optional[Dict[str, Any]] = None,
    ) -> List[VectorSearchResult]:
        """Implement abstract search method mandated by VectorStore port."""
        return await self.similarity_search(query_embedding, k=top_k, filter_criteria=filter_metadata)

    async def delete_by_id(self, id: str) -> None:
        doc_id = UUID(id) if isinstance(id, str) else id
        async with (self._session if self._session else self._session_factory()) as session:
            await session.execute(delete(MedicalGuidelineChunkRecord).where(MedicalGuidelineChunkRecord.id == doc_id))
            await session.commit()

    async def delete_by_metadata(self, filter_metadata: Dict[str, Any]) -> int:
        """Implement abstract delete_by_metadata mandated by VectorStore port."""
        async with (self._session if self._session else self._session_factory()) as session:
            statement = select(MedicalGuidelineChunkRecord)
            if "category" in filter_metadata:
                statement = statement.where(MedicalGuidelineChunkRecord.category == filter_metadata["category"])
            if "title" in filter_metadata:
                statement = statement.where(MedicalGuidelineChunkRecord.title == filter_metadata["title"])

            result = await session.execute(statement)
            records = result.scalars().all()
            count = len(records)
            for rec in records:
                await session.delete(rec)
            await session.commit()
            return count

    async def count(self, filter_metadata: Optional[Dict[str, Any]] = None) -> int:
        async with (self._session if self._session else self._session_factory()) as session:
            statement = select(func.count()).select_from(MedicalGuidelineChunkRecord)
            if filter_metadata and "category" in filter_metadata:
                statement = statement.where(MedicalGuidelineChunkRecord.category == filter_metadata["category"])
            result = await session.execute(statement)
            return result.scalar_one()
