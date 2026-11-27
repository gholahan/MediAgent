"""Celery tasks for asynchronous multi-agent clinical triage."""

from typing import Dict, Any, List, Optional
from src.adapters.celery.app import celery_app
from src.adapters.celery.tasks.base import AsyncTask
from src.adapters.orchestration.clinical_engine import LangGraphClinicalEngine
from src.config.settings import settings


@celery_app.task(base=AsyncTask, bind=True, name="run_clinical_triage_task")
async def run_clinical_triage_task(
    self,
    patient_age: int,
    patient_gender: str,
    presenting_symptoms: List[str],
    symptom_duration_days: int,
    current_medications: Optional[List[str]] = None,
    medical_history: Optional[List[str]] = None,
    additional_notes: Optional[str] = None,
    max_rounds: int = 2,
) -> Dict[str, Any]:
    """Background task: Run multi-agent clinical triage session."""
    engine = LangGraphClinicalEngine(
        model_name=settings.DEFAULT_OPENROUTER_MODEL,
        llm_provider=settings.DEFAULT_LLM_PROVIDER,
        max_rounds=max_rounds,
    )

    result = await engine.run_triage_session(
        patient_age=patient_age,
        patient_gender=patient_gender,
        presenting_symptoms=presenting_symptoms,
        symptom_duration_days=symptom_duration_days,
        current_medications=current_medications or [],
        medical_history=medical_history or [],
        additional_notes=additional_notes,
        run_id=self.request.id,
    )

    return result
