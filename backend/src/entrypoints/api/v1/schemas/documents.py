"""Clinical Document Ingestion Schemas."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any


class IngestClinicalDocumentRequest(BaseModel):
    """Request schema for ingesting a clinical guideline PDF."""
    title: str = Field(..., description="Guideline title (e.g., NICE Asthma Guidance NG80)")
    pdf_url: HttpUrl = Field(..., description="Direct URL to downloadable guideline PDF")
    category: str = Field(..., description="Clinical category (respiratory, cardiovascular, pharmacology)")


class IngestClinicalDocumentResponse(BaseModel):
    """Response schema when background document ingestion is initiated."""
    task_id: str
    title: str
    category: str
    status: str = "PENDING"
    message: str


class DocumentTaskStatusResponse(BaseModel):
    """Response for document ingestion task status."""
    task_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
