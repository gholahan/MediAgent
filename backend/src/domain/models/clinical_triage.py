"""Domain models for clinical triage debates."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone


@dataclass
class ClinicalDebateTurn:
    """Core domain representation of a clinical agent's argument turn."""
    agent_role: str
    turn_number: int
    content: str
    citations: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class ClinicalTriageVerdict:
    """Core domain representation of the Clinical Arbitrator's final assessment."""
    urgency_level: str  # "EMERGENCY", "URGENT", "ROUTINE", "SELF_CARE"
    triage_assessment: Dict[str, Any] = field(default_factory=dict)
    rationale: Optional[str] = None


@dataclass
class ClinicalDebateSession:
    """Core domain aggregate root for a clinical triage debate session."""
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    presenting_symptoms: List[str] = field(default_factory=list)
    symptom_duration_days: int = 1
    current_medications: List[str] = field(default_factory=list)
    medical_history: List[str] = field(default_factory=list)
    primary_outputs: List[str] = field(default_factory=list)
    differential_outputs: List[str] = field(default_factory=list)
    supervisor_output: Optional[str] = None
    final_verdict: Optional[ClinicalTriageVerdict] = None
    rounds_completed: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
