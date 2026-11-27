"""Document Ingestion Schemas."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any


class IngestDocumentRequest(BaseModel):
    """Request schema for ingesting a company financial document PDF."""
    ticker: str = Field(..., description="Company ticker (e.g., 'DANGCEM')")
    pdf_url: HttpUrl = Field(..., description="Direct URL to downloadable PDF")
    filing_type: str = Field(..., description="Filing type: annual_report, quarterly, or news")
    fiscal_year: int = Field(..., description="Fiscal year of the document")
    quarter: Optional[str] = Field(None, description="Quarter (Q1, Q2, Q3, Q4) if quarterly report")


class IngestDocumentResponse(BaseModel):
    """Response schema when background document ingestion is initiated."""
    task_id: str
    ticker: str
    filing_type: str
    fiscal_year: int
    quarter: Optional[str] = None
    status: str = "PENDING"
    message: str


class TaskStatusResponse(BaseModel):
    """Response for document ingestion task status."""
    task_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
