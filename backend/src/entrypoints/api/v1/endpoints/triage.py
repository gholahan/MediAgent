"""MediAgent Clinical Triage Endpoints - FastAPI Router."""

import logging
import uuid
import json
from fastapi import APIRouter, HTTPException, status, BackgroundTasks, Depends
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator, Optional

from src.adapters.orchestration.stream_manager import stream_manager
from src.adapters.storage.repository import SQLModelPatientRepository
from src.adapters.storage.models import UserRecord
from src.config.settings import settings
from src.entrypoints.api.v1.auth.dependencies import get_current_user, get_current_user_for_sse
from src.entrypoints.api.v1.schemas.triage_schema import (
    MediAgentRequest,
    MediAgentResponse,
    UrgencyLevel,
    TriageSessionSummary,
    TriageHistoryResponse,
    TriageModalResponse,
    TriageStatusResponse
)
from src.entrypoints.api.v1.endpoints.triage_helpers import check_red_flags_deterministic
from src.entrypoints.api.v1.endpoints.triage_service import execute_background_triage, TRIAGE_SESSION_STORE

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/triage", tags=["Clinical Triage"])


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def run_clinical_triage(
    request: MediAgentRequest,
    background_tasks: BackgroundTasks,
    user: UserRecord = Depends(get_current_user),
):
    """
    Start a new clinical triage session.

    Returns immediately with session_id while triage runs in background.
    Use /stream/{session_id} for real-time updates or /modal/{session_id} to retrieve results later.
    """
    try:
        logger.info(f"Received triage request for symptoms from user {user.id}: {request.presenting_symptoms}")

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
            red_flag_result=red_flag_result,
            user_id=user.id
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


@router.get("/status/{session_id}", status_code=status.HTTP_200_OK, response_model=TriageStatusResponse)
async def get_triage_in_memory_status(
    session_id: str,
    user: UserRecord = Depends(get_current_user),
):
    """
    Check real-time in-memory status of an active triage session.
    """
    if session_id not in TRIAGE_SESSION_STORE:
        raise HTTPException(status_code=404, detail="Session not found in memory")

    session_data = TRIAGE_SESSION_STORE[session_id]

    return TriageStatusResponse(
        status=session_data.get("status", "PENDING"),
        session_id=session_id,
        error=session_data.get("error")
    )


@router.get("/stream/{session_id}")
async def stream_triage_events(
    session_id: str,
    token: Optional[str] = None,
    user: UserRecord = Depends(get_current_user_for_sse),
) -> StreamingResponse:
    """Server-Sent Events (SSE) stream for real-time clinical discussion updates."""
    async def event_generator() -> AsyncGenerator[str, None]:
        async for event_data in stream_manager.stream_events(session_id):
            event_type = event_data.get("event_type", "message")
            yield f"event: {event_type}\ndata: {json.dumps(event_data)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


@router.get("/{session_id}/modal", status_code=status.HTTP_200_OK, response_model=TriageModalResponse)
async def get_triage_modal_data(
    session_id: str,
    user: UserRecord = Depends(get_current_user),
):
    """
    Get lightweight triage data for frontend modal display.

    Use this when user reopens modal after closing SSE stream.
    Returns essential fields: urgency, chat_response, recommendations, drug interactions.
    """
    try:
        patient_repo = SQLModelPatientRepository(database_url=settings.async_database_url)
        record = await patient_repo.get_session_by_id(session_id)

        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Triage session {session_id} not found"
            )

        if record.user_id and record.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: Triage session belongs to another user"
            )

        # Check if triage is completed
        if not record.triage_assessment or not record.chat_response:
            # Check in-memory store for status
            session_status = TRIAGE_SESSION_STORE.get(session_id, {})
            status_value = session_status.get("status", "PENDING")

            if status_value == "FAILED":
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Triage session {session_id} failed: {session_status.get('error', 'Unknown error')}"
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_202_ACCEPTED,
                    detail=f"Triage session {session_id} is still processing. Please try again in a moment."
                )

        # Extract essential data from triage_assessment
        assessment = record.triage_assessment

        return TriageModalResponse(
            session_id=str(record.id),
            urgency_level=UrgencyLevel(assessment.get("urgency_level", "routine")),
            urgency_reasoning=assessment.get("urgency_reasoning", ""),
            red_flags_detected=assessment.get("red_flags_detected", []),
            chat_response=record.chat_response,
            recommended_actions=assessment.get("recommended_actions", []),
            questions_for_doctor=assessment.get("questions_for_doctor", []),
            drug_interactions=assessment.get("drug_interactions", []),
            disclaimer=assessment.get("disclaimer", "⚠️ This is an AI-generated health assessment for informational purposes only."),
            created_at=record.created_at,
            status="COMPLETED"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving triage modal data for session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve triage modal data: {str(e)}"
        )


@router.get("/{session_id}", status_code=status.HTTP_200_OK, response_model=MediAgentResponse)
async def get_triage_result(
    session_id: str,
    user: UserRecord = Depends(get_current_user),
):
    """
    Get full detailed triage assessment from database.

    Returns complete MediAgentResponse with all clinical data.
    """
    try:
        patient_repo = SQLModelPatientRepository(database_url=settings.async_database_url)
        record = await patient_repo.get_session_by_id(session_id)

        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Triage session {session_id} not found"
            )

        if record.user_id and record.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: Triage session belongs to another user"
            )

        if record.triage_assessment:
            return MediAgentResponse(**record.triage_assessment)
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Triage assessment not yet completed for session {session_id}"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving triage result for session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve triage result: {str(e)}"
        )


@router.get("", status_code=status.HTTP_200_OK, response_model=TriageHistoryResponse)
async def list_triage_sessions(
    skip: int = 0,
    limit: int = 50,
    urgency: Optional[str] = None,
    user: UserRecord = Depends(get_current_user),
):
    """
    List all triage sessions scoped to the authenticated user with pagination and optional filtering.

    - skip: Pagination offset (default: 0)
    - limit: Max results, capped at 100 (default: 50)
    - urgency: Filter by level (emergency, urgent, routine, self_care)
    """
    try:
        if limit > 100:
            limit = 100

        patient_repo = SQLModelPatientRepository(database_url=settings.async_database_url)

        # Validate urgency filter
        if urgency and urgency not in [u.value for u in UrgencyLevel]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid urgency level. Must be one of: {[u.value for u in UrgencyLevel]}"
            )

        sessions = await patient_repo.list_sessions(skip=skip, limit=limit, urgency_filter=urgency, user_id=user.id)
        total = await patient_repo.count_sessions(urgency_filter=urgency, user_id=user.id)

        session_summaries = [
            TriageSessionSummary(
                session_id=str(session.id),
                patient_age=session.patient_age,
                patient_gender=session.patient_gender,
                presenting_symptoms=session.presenting_symptoms,
                urgency_level=session.urgency_level,
                created_at=session.created_at,
                symptom_duration_days=session.symptom_duration_days
            )
            for session in sessions
        ]

        return TriageHistoryResponse(
            total=total,
            skip=skip,
            limit=limit,
            sessions=session_summaries
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing triage sessions: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list triage sessions: {str(e)}"
        )


@router.delete("/{session_id}", status_code=status.HTTP_200_OK)
async def delete_triage_session(
    session_id: str,
    user: UserRecord = Depends(get_current_user),
):
    """
    Permanently delete a triage session.

    Removes from both database and in-memory store. Cannot be undone.
    """
    try:
        patient_repo = SQLModelPatientRepository(database_url=settings.async_database_url)
        record = await patient_repo.get_session_by_id(session_id)

        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Triage session {session_id} not found"
            )

        if record.user_id and record.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: Triage session belongs to another user"
            )

        deleted = await patient_repo.delete_session(session_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Triage session {session_id} not found"
            )

        # Remove from in-memory store
        TRIAGE_SESSION_STORE.pop(session_id, None)

        return {
            "success": True,
            "message": f"Triage session {session_id} deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting triage session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete triage session: {str(e)}"
        )
