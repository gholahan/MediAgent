"""Clinical Document Ingestion Schemas."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional


class IngestClinicalDocumentRequest(BaseModel):
    """Request schema for ingesting a clinical guideline PDF."""
    title: str = Field(..., description="Guideline title (e.g., NICE Asthma Guidance NG80)")
    pdf_url: HttpUrl = Field(..., description="Direct URL to downloadable guideline PDF")
    category: str = Field(..., description="Clinical category (e.g., respiratory, cardiovascular, pharmacology)")


class IngestClinicalDocumentResponse(BaseModel):
    """Response schema when background ingestion is initiated."""
    task_id: str
    title: str
    category: str
    status: str = "PENDING"
    message: str
