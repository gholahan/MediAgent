"""Ingest Clinical Guideline Use Case - Orchestrates PDF download, extraction, chunking, embedding, and vector storage."""

import logging
import uuid
from typing import Dict, Any

from src.application.ports.outbound.pdf_downloader import PDFDownloaderPort
from src.application.ports.outbound.pdf_extractor import PDFExtractor
from src.domain.services.chunking import ChunkingService
from src.application.ports.outbound.embedding_service import EmbeddingService
from src.application.ports.outbound.vector_store import VectorStore

logger = logging.getLogger(__name__)


class IngestClinicalGuidelineUseCase:
    """Use case for downloading, extracting, chunking, embedding, and storing clinical guideline PDFs."""

    def __init__(
        self,
        pdf_downloader: PDFDownloaderPort,
        pdf_extractor: PDFExtractor,
        chunking_service: ChunkingService,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
    ):
        self.pdf_downloader = pdf_downloader
        self.pdf_extractor = pdf_extractor
        self.chunking_service = chunking_service
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    async def execute(
        self,
        title: str,
        pdf_url: str,
        category: str,
    ) -> Dict[str, Any]:
        pdf_path = None
        try:
            logger.info(f"Executing IngestClinicalGuidelineUseCase for '{title}' from {pdf_url}")

            pdf_path = await self.pdf_downloader.download_pdf(pdf_url)
            full_text = await self.pdf_extractor.extract_text(pdf_path)

            chunks = self.chunking_service.chunk_clinical_document(
                text=full_text,
                category=category,
                guideline_version=title,
            )

            records = []
            for chunk in chunks:
                chunk_text = chunk["chunk_text"]
                embedding = await self.embedding_service.embed_text(chunk_text)
                records.append({
                    "id": str(uuid.uuid4()),
                    "content": chunk_text,
                    "embedding": embedding,
                    "metadata": {
                        "title": title,
                        "category": category,
                        "source_url": pdf_url,
                        "chunk_index": chunk["chunk_index"],
                    }
                })

            await self.vector_store.insert_batch(records)

            logger.info(f"Successfully ingested {len(records)} chunks for '{title}'")
            return {
                "title": title,
                "category": category,
                "chunks_stored": len(records),
                "embedding_dimensions": len(records[0]["embedding"]) if records else 1024,
            }

        except Exception as e:
            logger.error(f"Error in IngestClinicalGuidelineUseCase for '{title}': {e}", exc_info=True)
            raise
        finally:
            if pdf_path:
                try:
                    self.pdf_downloader.cleanup_file(pdf_path)
                except Exception:
                    pass
