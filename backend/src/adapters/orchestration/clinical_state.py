"""Clinical State - State definitions for MediAgent multi-agent clinical triage."""

from typing import List, Dict, Any, Optional, TypedDict, Annotated
from operator import add
from langchain_core.messages import BaseMessage


class ClinicalState(TypedDict):
    """State graph structure for the clinical triage discussion workflow with accumulation."""

    run_id: Optional[str]
    patient_age: Optional[int]
    patient_gender: Optional[str]
    presenting_symptoms: List[str]
    symptom_duration_days: int
    current_medications: List[str]
    medical_history: List[str]
    additional_notes: Optional[str]
    medical_context: List[Dict[str, Any]]

    # Accumulated outputs (preserves history across rounds)
    primary_outputs: Annotated[List[str], add]
    differential_outputs: Annotated[List[str], add]
    supervisor_output: Optional[str]
    triage_assessment: Optional[Dict[str, Any]]
    urgency_level: Optional[str]

    # Tool execution results
    tool_results: Annotated[List[Dict[str, Any]], add]

    # Message history (accumulated)
    messages: Annotated[List[BaseMessage], add]

    # Metadata (merged)
    metadata: Dict[str, Any]

    # Supervisor state
    round_count: int
    max_rounds: int
    next_agent: Optional[str]
