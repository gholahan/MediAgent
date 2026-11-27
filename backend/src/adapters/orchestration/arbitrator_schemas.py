"""Clinical Triage Arbitrator Schemas."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any


class ClinicalArbitratorResponse(BaseModel):
    """Structured clinical triage assessment response."""
    model_config = ConfigDict(extra="forbid", strict=True)

    urgency_level: str = Field(..., description="Emergency, Urgent, Routine, or Self-Care")
    primary_condition: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    supporting_evidence: List[str] = Field(default_factory=list)
    differential_diagnoses: List[Dict[str, Any]] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
    questions_for_doctor: List[str] = Field(default_factory=list)
    disclaimer: str = Field(
        default="⚠️ This is an AI-generated health assessment for informational purposes only. "
        "It is NOT a medical diagnosis. Always consult a qualified healthcare professional."
    )
