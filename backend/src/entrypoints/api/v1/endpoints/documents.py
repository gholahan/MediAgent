"""Clinical Document Ingestion Endpoints."""

import logging
import uuid
from fastapi import APIRouter, HTTPException, status, BackgroundTasks, Depends
from typing import Dict, Any

from src.adapters.storage.vector_store import PgVectorStore
from src.adapters.embeddings.voyage_embedding import VoyageAIEmbeddingAdapter
from src.adapters.storage.models import UserRecord
from src.entrypoints.api.v1.auth.dependencies import get_current_user
from src.domain.services.chunking import ChunkingService
from src.adapters.ingestion.pdf_downloader import PDFDownloader
from src.adapters.ingestion.pdf_extractor import PDFExtractorAdapter
from src.application.use_cases.ingest_clinical_guideline import IngestClinicalGuidelineUseCase
from src.config.settings import settings
from src.entrypoints.api.v1.schemas.documents import (
    IngestClinicalDocumentRequest,
    IngestClinicalDocumentResponse,
    DocumentTaskStatusResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Clinical Document Ingestion"])

DOCUMENT_JOB_STORE: Dict[str, Any] = {}


async def process_clinical_document_background(
    job_id: str,
    title: str,
    pdf_url: str,
    category: str,
):
    try:
        DOCUMENT_JOB_STORE[job_id] = {"status": "PROCESSING", "title": title}

        use_case = IngestClinicalGuidelineUseCase(
            pdf_downloader=PDFDownloader(),
            pdf_extractor=PDFExtractorAdapter(),
            chunking_service=ChunkingService(chunk_size=2000, chunk_overlap=200),
            embedding_service=VoyageAIEmbeddingAdapter(api_key=settings.VOYAGE_API_KEY),
            vector_store=PgVectorStore(database_url=settings.async_database_url),
        )

        result = await use_case.execute(
            title=title,
            pdf_url=pdf_url,
            category=category,
        )

        DOCUMENT_JOB_STORE[job_id] = {
            "status": "COMPLETED",
            "title": title,
            **result,
        }
    except Exception as e:
        logger.error(f"Error in document ingestion job {job_id}: {e}", exc_info=True)
        DOCUMENT_JOB_STORE[job_id] = {
            "status": "FAILED",
            "title": title,
            "error": str(e)
        }


@router.post("/documents/ingest", response_model=IngestClinicalDocumentResponse, status_code=status.HTTP_202_ACCEPTED)
async def ingest_clinical_document(
    request: IngestClinicalDocumentRequest,
    background_tasks: BackgroundTasks,
    user: UserRecord = Depends(get_current_user),
):
    try:
        job_id = str(uuid.uuid4())
        DOCUMENT_JOB_STORE[job_id] = {"status": "PENDING", "title": request.title}

        background_tasks.add_task(
            process_clinical_document_background,
            job_id=job_id,
            title=request.title,
            pdf_url=str(request.pdf_url),
            category=request.category,
        )

        return IngestClinicalDocumentResponse(
            task_id=job_id,
            title=request.title,
            category=request.category,
            status="PENDING",
            message=f"Ingestion pipeline initiated for '{request.title}'.",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start ingestion: {str(e)}"
        )


@router.get("/documents/ingest/status/{task_id}", response_model=DocumentTaskStatusResponse)
async def get_document_task_status(
    task_id: str,
    user: UserRecord = Depends(get_current_user),
):
    if task_id not in DOCUMENT_JOB_STORE:
        raise HTTPException(status_code=404, detail="Ingestion task not found")

    job = DOCUMENT_JOB_STORE[task_id]
    response = DocumentTaskStatusResponse(
        task_id=task_id,
        status=job["status"],
    )

    if job["status"] == "COMPLETED":
        response.result = job
    elif job["status"] == "FAILED":
        response.error = job.get("error", "Unknown error")

    return response
