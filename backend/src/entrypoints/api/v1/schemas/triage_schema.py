"""MediAgent Clinical Triage API Schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UrgencyLevel(str, Enum):
    EMERGENCY = "emergency"
    URGENT = "urgent"
    ROUTINE = "routine"
    SELF_CARE = "self_care"


class MediAgentRequest(BaseModel):
    """Request schema for initiating an AI clinical triage session."""

    patient_age: Optional[int] = Field(None, ge=0, le=120, description="Age in years")
    patient_gender: Optional[str] = Field(None, description="Gender (e.g., 'male', 'female', 'other')")
    presenting_symptoms: List[str] = Field(..., min_items=1, description="List of symptoms reported by the patient")
    symptom_duration_days: int = Field(1, ge=0, description="Number of days symptoms have been present")
    current_medications: Optional[List[str]] = Field(default=[], description="List of current medications")
    medical_history: Optional[List[str]] = Field(default=[], description="Pre-existing medical conditions")
    additional_notes: Optional[str] = Field(None, description="Additional context or notes")


class MediAgentResponse(BaseModel):
    """Response schema for clinical triage results and multi-agent discussion consensus."""

    urgency_level: UrgencyLevel
    urgency_reasoning: str
    red_flags_detected: List[str] = Field(default_factory=list)
    primary_assessment: Dict[str, Any]
    differential_diagnoses: List[Dict[str, Any]] = Field(default_factory=list)
    consensus_summary: str
    chat_response: str = Field(..., description="Conversational, empathetic clinical summary formatted in markdown")
    discussion_rounds: int = 2
    agreement_reached: bool = True
    recommended_actions: List[str] = Field(default_factory=list)
    questions_for_doctor: List[str] = Field(default_factory=list)
    drug_interactions: List[Dict[str, Any]] = Field(default_factory=list)
    disclaimer: str = (
        "⚠️ This is an AI-generated health assessment for informational purposes only. "
        "It is NOT a medical diagnosis. Always consult a qualified healthcare professional "
        "for medical advice, diagnosis, or treatment. In case of emergency, call your local emergency number immediately."
    )
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TriageSessionSummary(BaseModel):
    """Summary schema for listing triage sessions."""

    session_id: str
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    presenting_symptoms: List[str]
    urgency_level: str
    created_at: datetime
    symptom_duration_days: int


class TriageHistoryResponse(BaseModel):
    """Paginated response for triage session history."""

    total: int
    skip: int
    limit: int
    sessions: List[TriageSessionSummary]


class TriageModalResponse(BaseModel):
    """Lightweight response for frontend modal/UI display after SSE stream closes."""

    session_id: str
    urgency_level: UrgencyLevel
    urgency_reasoning: str
    red_flags_detected: List[str] = Field(default_factory=list)
    chat_response: str = Field(..., description="Full markdown clinical summary for display")
    recommended_actions: List[str] = Field(default_factory=list)
    questions_for_doctor: List[str] = Field(default_factory=list)
    drug_interactions: List[Dict[str, Any]] = Field(default_factory=list)
    disclaimer: str = (
        "⚠️ This is an AI-generated health assessment for informational purposes only. "
        "It is NOT a medical diagnosis. Always consult a qualified healthcare professional "
        "for medical advice, diagnosis, or treatment. In case of emergency, call your local emergency number immediately."
    )
    created_at: datetime
    status: str = Field(..., description="COMPLETED, PENDING, or FAILED")


class TriageStatusResponse(BaseModel):
    """Quick status check response for in-memory triage session."""

    status: str = Field(..., description="PENDING, COMPLETED, or FAILED")
    session_id: str
    error: Optional[str] = None
