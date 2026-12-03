"""Repository implementations using SQLModel for MediAgent."""

from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from uuid import UUID, uuid4
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from src.adapters.storage.models import (
    UserRecord,
    MedicalGuidelineChunkRecord,
    PatientSessionRecord,
)


def _make_session_factory(database_url: str) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine(
        database_url,
        echo=False,
        pool_pre_ping=True,
        pool_recycle=300,
    )
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class SQLModelPatientRepository:
    """Repository for managing patient triage sessions."""

    def __init__(self, database_url: str):
        self.async_session = _make_session_factory(database_url)

    async def create_session(self, session_data: Dict[str, Any]) -> str:
        async with self.async_session() as session:
            record = PatientSessionRecord(
                patient_age=session_data.get("patient_age"),
                patient_gender=session_data.get("patient_gender"),
                presenting_symptoms=session_data.get("presenting_symptoms", []),
                symptom_duration_days=session_data.get("symptom_duration_days", 1),
                current_medications=session_data.get("current_medications", []),
                medical_history=session_data.get("medical_history", []),
                additional_notes=session_data.get("additional_notes"),
                urgency_level=session_data.get("urgency_level"),
                triage_assessment=session_data.get("triage_assessment"),
                chat_response=session_data.get("chat_response"),
                transcript=session_data.get("transcript", []),
            )
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return str(record.id)
