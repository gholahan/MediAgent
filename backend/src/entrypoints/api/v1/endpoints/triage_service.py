"""Background task for executing clinical triage."""

import logging
from typing import Dict, Any

from src.adapters.orchestration.clinical_engine import LangGraphClinicalEngine
from src.adapters.orchestration.stream_manager import stream_manager
from src.adapters.storage.repository import SQLModelPatientRepository
from src.config.settings import settings
from src.entrypoints.api.v1.schemas.triage_schema import MediAgentRequest, MediAgentResponse, UrgencyLevel
from src.entrypoints.api.v1.endpoints.triage_helpers import extract_drug_interactions

logger = logging.getLogger(__name__)

# In-memory store for background triage results
TRIAGE_SESSION_STORE: Dict[str, Any] = {}


async def execute_background_triage(
    session_id: str,
    request: MediAgentRequest,
    red_flag_result: Dict[str, Any],
    user_id: Optional[str | uuid.UUID] = None
):
    """Background task: Run multi-agent clinical engine, stream SSE telemetry, generate chat_response, and persist PatientSessionRecord to PostgreSQL."""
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
        # Priority: emergency red flags > arbitrator assessment
        if red_flag_result["urgency"] == UrgencyLevel.EMERGENCY:
            urgency = UrgencyLevel.EMERGENCY
        else:
            # Get urgency from arbitrator (now returns enum value string)
            urgency_str = assessment.get("urgency_level", "routine")
            urgency = UrgencyLevel(urgency_str) if isinstance(urgency_str, str) else urgency_str

        primary_outputs = triage_result.get("primary_outputs", [])
        differential_outputs = triage_result.get("differential_outputs", [])

        primary_text = primary_outputs[-1] if primary_outputs else assessment.get("primary_assessment", "Primary assessment completed.")
        differential_text = differential_outputs[-1] if differential_outputs else assessment.get("differential_diagnoses", "Differential analysis completed.")
        consensus_text = triage_result.get("supervisor_output", "Consensus reached across clinical discussion rounds.")

        # Construct clear, empathetic markdown chat_response
        chat_response = (
            f"### 🩺 MediAgent Clinical Triage Report\n\n"
            f"**Urgency Determination:** `{urgency.upper()}`\n"
            f"*Reasoning:* {red_flag_result['reasoning']}\n\n"
            f"#### 📊 Primary Assessment\n{primary_text}\n\n"
            f"#### ⚖️ Differential Analysis\n{differential_text}\n\n"
            f"#### 🤝 Consensus Summary\n{consensus_text}\n\n"
            f"⚠️ *Disclaimer:* This is an AI-generated health assessment for informational purposes only. Always consult a qualified healthcare professional."
        )

        response_data = MediAgentResponse(
            urgency_level=urgency,
            urgency_reasoning=red_flag_result["reasoning"],
            red_flags_detected=red_flag_result["red_flags"],
            primary_assessment={
                "condition": "Primary Clinical Assessment",
                "summary": primary_text
            },
            differential_diagnoses=[
                {
                    "condition": "Alternative Differential Diagnosis",
                    "summary": differential_text
                }
            ],
            consensus_summary=consensus_text,
            chat_response=chat_response,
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
            drug_interactions=extract_drug_interactions(triage_result, request.current_medications),
            metadata={
                "session_id": session_id,
                "model": engine.model_name,
                "rounds_executed": len(triage_result.get("primary_outputs", []))
            }
        )

        # Persist to PostgreSQL using PatientSessionRecord with chat_response
        try:
            patient_repo = SQLModelPatientRepository(database_url=settings.async_database_url)
            db_session_id = await patient_repo.create_session(
                session_data={
                    "user_id": user_id,
                    "patient_age": request.patient_age,
                    "patient_gender": request.patient_gender,
                    "presenting_symptoms": request.presenting_symptoms,
                    "symptom_duration_days": request.symptom_duration_days,
                    "current_medications": request.current_medications,
                    "medical_history": request.medical_history,
                    "additional_notes": request.additional_notes,
                    "urgency_level": urgency,
                    "triage_assessment": response_data.model_dump(),
                    "chat_response": chat_response,
                    "transcript": triage_result.get("primary_outputs", []) + triage_result.get("differential_outputs", []),
                },
                session_id=session_id  # Pass the session_id so DB uses the same UUID
            )
            logger.info(f"[Database] Successfully persisted PatientSessionRecord with chat_response for session {db_session_id}")
        except Exception as db_err:
            logger.error(f"[Database] Failed to persist patient session {session_id}: {db_err}")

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
