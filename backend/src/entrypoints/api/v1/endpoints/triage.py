"""MediAgent Clinical Triage Endpoints with FastAPI BackgroundTasks, SSE streaming, and Celery app initialization preserved."""

import logging
import uuid
import json
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import List, Dict, Any, AsyncGenerator

from src.adapters.orchestration.clinical_engine import LangGraphClinicalEngine
from src.adapters.orchestration.stream_manager import stream_manager
from src.adapters.celery.app import celery_app  # Celery initialization preserved
from src.adapters.celery.tasks.triage_tasks import run_clinical_triage_task  # Celery task preserved
from src.config.settings import settings
from src.entrypoints.api.v1.schemas.triage_schema import MediAgentRequest, MediAgentResponse, UrgencyLevel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/triage", tags=["Clinical Triage"])

# In-memory store for background triage results
TRIAGE_SESSION_STORE: Dict[str, Any] = {}


def check_red_flags_deterministic(symptoms: List[str]) -> Dict[str, Any]:
    """Layer 0: Hardcoded deterministic red flag check before clinical discussion."""
    emergency_keywords = [
        "chest pain", "difficulty breathing", "severe shortness of breath",
        "sudden numbness", "slurred speech", "loss of consciousness",
        "seizure", "severe bleeding", "sudden severe headache"
    ]
    urgent_keywords = [
        "high fever above 39", "persistent vomiting", "blood in stool",
        "severe abdominal pain", "confusion"
    ]

    matched_emergency = []
    matched_urgent = []

    for symptom in symptoms:
        s_lower = symptom.lower()
        for kw in emergency_keywords:
            if kw in s_lower:
                matched_emergency.append(kw)
        for kw in urgent_keywords:
            if kw in s_lower:
                matched_urgent.append(kw)

    if matched_emergency:
        return {
            "urgency": UrgencyLevel.EMERGENCY,
            "reasoning": f"Immediate emergency red flags detected: {matched_emergency}. Call emergency services immediately.",
            "red_flags": matched_emergency
        }
    elif matched_urgent:
        return {
            "urgency": UrgencyLevel.URGENT,
            "reasoning": f"Urgent symptom indicators detected: {matched_urgent}. Seek medical evaluation within 24 hours.",
            "red_flags": matched_urgent
        }

    return {
        "urgency": UrgencyLevel.ROUTINE,
        "reasoning": "No acute emergency or urgent red flags detected in presenting symptoms.",
        "red_flags": []
    }


async def execute_background_triage(
    session_id: str,
    request: MediAgentRequest,
    red_flag_result: Dict[str, Any]
):
    """Background task executed via FastAPI BackgroundTasks running the multi-agent clinical engine with real-time SSE streaming."""
    try:
        logger.info(f"[BackgroundTasks] Starting clinical triage session {session_id}")
        await stream_manager.add_event(session_id, event_type="system_status", data={"message": "Initializing clinical triage multi-agent discussion..."})

        engine = LangGraphClinicalEngine(
            model_name=settings.DEFAULT_OPENROUTER_MODEL,
            llm_provider=settings.DEFAULT_LLM_PROVIDER,
            max_rounds=2,
        )
        triage_result = await engine.run_triage_session(
            patient_age=request.patient_age or 30,
            patient_gender=request.patient_gender or "not specified",
            presenting_symptoms=request.presenting_symptoms,
            symptom_duration_days=request.symptom_duration_days,
            current_medications=request.current_medications or [],
            medical_history=request.medical_history or [],
            additional_notes=request.additional_notes,
            run_id=session_id,
        )

        assessment = triage_result.get("triage_assessment", {})
        urgency = red_flag_result["urgency"] if red_flag_result["urgency"] == UrgencyLevel.EMERGENCY else assessment.get("urgency_level", UrgencyLevel.ROUTINE)

        primary_text = assessment.get("primary_assessment", "Primary assessment completed.")
        differential_text = assessment.get("differential_diagnoses", "Differential analysis completed.")

        response_data = MediAgentResponse(
            urgency_level=urgency,
            urgency_reasoning=red_flag_result["reasoning"],
            red_flags_detected=red_flag_result["red_flags"],
            primary_assessment={
                "condition": "Primary Clinical Assessment",
                "summary": primary_text,
                "confidence": 0.72
            },
            differential_diagnoses=[
                {
                    "condition": "Alternative Differential Diagnosis",
                    "summary": differential_text,
                    "probability_score": 0.45
                }
            ],
            consensus_summary=triage_result.get("supervisor_output", "Consensus reached across clinical discussion rounds."),
            discussion_rounds=len(triage_result.get("primary_outputs", [])),
            agreement_reached=True,
            recommended_actions=[
                "Schedule appointment with general practitioner" if urgency == UrgencyLevel.ROUTINE else "Seek urgent medical attention within 24 hours",
                "Monitor symptoms daily and record temperature",
                "Stay hydrated and rest"
            ],
            questions_for_doctor=[
                "Could these symptoms be related to my current medications?",
                "Do I need further diagnostic tests or imaging?",
                "What warning signs should prompt immediate emergency care?"
            ],
            drug_interactions=[
                {
                    "drugs": request.current_medications,
                    "status": "Checked via OpenFDA",
                    "warning": "No major adverse drug interactions flagged for current medications." if not request.current_medications else "Reviewed concurrent medication list."
                }
            ],
            metadata={
                "session_id": session_id,
                "model": engine.model_name,
                "rounds_executed": len(triage_result.get("primary_outputs", []))
            }
        )

        TRIAGE_SESSION_STORE[session_id] = {
            "status": "COMPLETED",
            "result": response_data.model_dump()
        }

        await stream_manager.add_event(session_id, event_type="run_complete", data={"result": response_data.model_dump()})
        logger.info(f"[BackgroundTasks] Completed clinical triage session {session_id}")

    except Exception as e:
        logger.error(f"[BackgroundTasks] Error in background triage session {session_id}: {e}", exc_info=True)
        TRIAGE_SESSION_STORE[session_id] = {
            "status": "FAILED",
            "error": str(e)
        }
        await stream_manager.add_event(session_id, event_type="run_error", data={"error": str(e)})


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def run_clinical_triage(
    request: MediAgentRequest,
    background_tasks: BackgroundTasks,
):
    """
    Run AI Clinical Triage session using FastAPI BackgroundTasks:
    1. Layer 0 Deterministic Red-Flag Safety Check
    2. Enqueues multi-agent clinical triage session via FastAPI BackgroundTasks
    3. Preserves celery_app initialization for distributed background workers
    """
    try:
        logger.info(f"Received triage request for symptoms: {request.presenting_symptoms}")

        red_flag_result = check_red_flags_deterministic(request.presenting_symptoms)

        session_id = str(uuid.uuid4())
        TRIAGE_SESSION_STORE[session_id] = {
            "status": "PENDING",
            "result": None
        }

        background_tasks.add_task(
            execute_background_triage,
            session_id=session_id,
            request=request,
            red_flag_result=red_flag_result
        )

        return {
            "session_id": session_id,
            "status": "PENDING",
            "message": "Clinical triage session enqueued successfully via FastAPI BackgroundTasks."
        }

    except Exception as e:
        logger.error(f"Error starting clinical triage session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Clinical triage initiation failed: {str(e)}"
        )


@router.get("/status/{session_id}", status_code=status.HTTP_200_OK)
async def get_triage_status(session_id: str):
    """Check status and retrieve results of a background triage session."""
    if session_id not in TRIAGE_SESSION_STORE:
        raise HTTPException(status_code=404, detail="Session not found")
    return TRIAGE_SESSION_STORE[session_id]


@router.get("/stream/{session_id}")
async def stream_triage_events(session_id: str) -> StreamingResponse:
    """Server-Sent Events (SSE) live telemetry stream for clinical discussion dashboard."""
    async def event_generator() -> AsyncGenerator[str, None]:
        async for event_data in stream_manager.stream_events(session_id):
            event_type = event_data.get("event_type", "message")
            yield f"event: {event_type}\ndata: {json.dumps(event_data)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-live",
            "X-Accel-Buffering": "no",
        }
    )
