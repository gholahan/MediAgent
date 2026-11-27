"""Document ingestion API endpoints using FastAPI BackgroundTasks replicating ingest_pdf_document pipeline."""

import logging
import uuid
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks

from src.adapters.storage.models import UserRecord
from src.entrypoints.api.dependencies import get_current_user
from src.adapters.ingestion.pdf_downloader import PDFDownloader
from src.adapters.ingestion.pdf_extractor import PDFExtractorAdapter
from src.domain.services.chunking import ChunkingService
from src.adapters.embeddings.voyage_embedding import VoyageAIEmbeddingAdapter
from src.adapters.storage.vector_store import PgVectorStore
from src.adapters.storage.repository import SQLModelCompanyRepository
from src.application.use_cases.ingest_company import IngestCompanyDocumentUseCase
from src.config.settings import settings
from src.entrypoints.api.v1.schemas.documents import (
    IngestDocumentRequest,
    IngestDocumentResponse,
    TaskStatusResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Documents"])

# In-memory store for background document ingestion tasks
DOCUMENT_TASK_STORE: Dict[str, Any] = {}


async def execute_background_ingestion(
    task_id: str,
    ticker: str,
    pdf_url: str,
    filing_type: str,
    fiscal_year: int,
    quarter: str | None = None,
):
    """Background task executing the exact IngestCompanyDocumentUseCase pipeline via FastAPI BackgroundTasks."""
    try:
        logger.info(f"[BackgroundTasks] Starting document ingestion task {task_id} for {ticker} FY{fiscal_year}")
        DOCUMENT_TASK_STORE[task_id] = {"status": "PROCESSING", "result": None}

        pdf_downloader = PDFDownloader()
        pdf_extractor = PDFExtractorAdapter()
        chunking_service = ChunkingService(chunk_size=2000, chunk_overlap=200)
        embedding_service = VoyageAIEmbeddingAdapter(api_key=settings.VOYAGE_API_KEY)
        vector_store = PgVectorStore(database_url=settings.DATABASE_URL)
        company_repo = SQLModelCompanyRepository(database_url=settings.DATABASE_URL)

        use_case = IngestCompanyDocumentUseCase(
            pdf_downloader=pdf_downloader,
            pdf_extractor=pdf_extractor,
            chunking_service=chunking_service,
            embedding_service=embedding_service,
            vector_store=vector_store,
            company_repo=company_repo,
        )

        result = await use_case.execute(
            ticker=ticker,
            pdf_url=pdf_url,
            filing_type=filing_type,
            fiscal_year=fiscal_year,
            quarter=quarter,
        )

        DOCUMENT_TASK_STORE[task_id] = {
            "status": "COMPLETED",
            "result": result
        }
        logger.info(f"[BackgroundTasks] Completed document ingestion task {task_id}")

    except Exception as e:
        logger.error(f"[BackgroundTasks] Error in document ingestion task {task_id}: {e}", exc_info=True)
        DOCUMENT_TASK_STORE[task_id] = {
            "status": "FAILED",
            "error": str(e)
        }


@router.post("/ingest", response_model=IngestDocumentResponse, status_code=status.HTTP_202_ACCEPTED)
async def ingest_document(
    request: IngestDocumentRequest,
    background_tasks: BackgroundTasks,
    current_user: UserRecord = Depends(get_current_user),
):
    """
    Start background ingestion of a company financial document using FastAPI BackgroundTasks.
    """
    try:
        # Validate filing_type
        valid_types = ["annual_report", "quarterly", "news"]
        if request.filing_type not in valid_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid filing_type. Must be one of: {valid_types}"
            )

        # Validate quarter for quarterly reports
        if request.filing_type == "quarterly" and not request.quarter:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="quarter is required for quarterly reports"
            )

        if request.quarter and request.quarter not in ["Q1", "Q2", "Q3", "Q4"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="quarter must be one of: Q1, Q2, Q3, Q4"
            )

        task_id = str(uuid.uuid4())
        DOCUMENT_TASK_STORE[task_id] = {
            "status": "PENDING",
            "result": None
        }

        background_tasks.add_task(
            execute_background_ingestion,
            task_id=task_id,
            ticker=request.ticker.upper(),
            pdf_url=str(request.pdf_url),
            filing_type=request.filing_type,
            fiscal_year=request.fiscal_year,
            quarter=request.quarter,
        )

        return IngestDocumentResponse(
            task_id=task_id,
            ticker=request.ticker.upper(),
            filing_type=request.filing_type,
            fiscal_year=request.fiscal_year,
            quarter=request.quarter,
            status="PENDING",
            message=f"Document ingestion started for {request.ticker.upper()} - {request.filing_type} FY{request.fiscal_year}",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start ingestion task: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start ingestion task: {str(e)}"
        )


@router.get("/ingest/status/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: str,
    current_user: UserRecord = Depends(get_current_user),
):
    """
    Check status of a document ingestion background task.
    """
    if task_id not in DOCUMENT_TASK_STORE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document ingestion task not found"
        )

    task_data = DOCUMENT_TASK_STORE[task_id]
    return TaskStatusResponse(
        task_id=task_id,
        status=task_data["status"],
        result=task_data.get("result"),
        error=task_data.get("error"),
    )
