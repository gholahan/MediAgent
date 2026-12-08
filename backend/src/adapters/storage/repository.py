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

    async def create_session(self, session_data: Dict[str, Any], session_id: Optional[str] = None) -> str:
        async with self.async_session() as session:
            # Use provided session_id or let the model generate one
            record_id = UUID(session_id) if session_id else None
            user_id = session_data.get("user_id")
            if isinstance(user_id, str):
                user_id = UUID(user_id)

            record = PatientSessionRecord(
                id=record_id,  # This will use provided ID or auto-generate if None
                user_id=user_id,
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

    async def get_session_by_id(self, session_id: str) -> Optional[PatientSessionRecord]:
        """Retrieve a patient session by ID."""
        async with self.async_session() as session:
            statement = select(PatientSessionRecord).where(PatientSessionRecord.id == UUID(session_id))
            result = await session.execute(statement)
            return result.scalar_one_or_none()

    async def list_sessions(
        self,
        skip: int = 0,
        limit: int = 50,
        urgency_filter: Optional[str] = None,
        user_id: Optional[UUID | str] = None
    ) -> List[PatientSessionRecord]:
        """List patient sessions with pagination, optional urgency filtering, and user_id scoping."""
        async with self.async_session() as session:
            statement = select(PatientSessionRecord).order_by(PatientSessionRecord.created_at.desc())

            if urgency_filter:
                statement = statement.where(PatientSessionRecord.urgency_level == urgency_filter)
            if user_id:
                u_id = UUID(str(user_id)) if not isinstance(user_id, UUID) else user_id
                statement = statement.where(PatientSessionRecord.user_id == u_id)

            statement = statement.offset(skip).limit(limit)
            result = await session.execute(statement)
            return list(result.scalars().all())

    async def count_sessions(
        self,
        urgency_filter: Optional[str] = None,
        user_id: Optional[UUID | str] = None
    ) -> int:
        """Count total patient sessions, optionally filtered by urgency and user_id."""
        from sqlalchemy import func
        async with self.async_session() as session:
            statement = select(func.count(PatientSessionRecord.id))

            if urgency_filter:
                statement = statement.where(PatientSessionRecord.urgency_level == urgency_filter)
            if user_id:
                u_id = UUID(str(user_id)) if not isinstance(user_id, UUID) else user_id
                statement = statement.where(PatientSessionRecord.user_id == u_id)

            result = await session.execute(statement)
            return result.scalar_one()

    async def delete_session(self, session_id: str) -> bool:
        """Delete a patient session by ID. Returns True if deleted, False if not found."""
        async with self.async_session() as session:
            statement = select(PatientSessionRecord).where(PatientSessionRecord.id == UUID(session_id))
            result = await session.execute(statement)
            record = result.scalar_one_or_none()

            if record:
                await session.delete(record)
                await session.commit()
                return True
            return False

    async def get_sessions_by_demographics(
        self,
        age_min: Optional[int] = None,
        age_max: Optional[int] = None,
        gender: Optional[str] = None,
        limit: int = 50
    ) -> List[PatientSessionRecord]:
        """Retrieve sessions filtered by patient demographics."""
        async with self.async_session() as session:
            statement = select(PatientSessionRecord).order_by(PatientSessionRecord.created_at.desc())

            if age_min is not None:
                statement = statement.where(PatientSessionRecord.patient_age >= age_min)
            if age_max is not None:
                statement = statement.where(PatientSessionRecord.patient_age <= age_max)
            if gender:
                statement = statement.where(PatientSessionRecord.patient_gender == gender)

            statement = statement.limit(limit)
            result = await session.execute(statement)
            return list(result.scalars().all())

    async def get_urgency_statistics(self) -> Dict[str, int]:
        """Get count of sessions grouped by urgency level."""
        from sqlalchemy import func
        async with self.async_session() as session:
            statement = select(
                PatientSessionRecord.urgency_level,
                func.count(PatientSessionRecord.id).label("count")
            ).group_by(PatientSessionRecord.urgency_level)

            result = await session.execute(statement)
            return {row[0]: row[1] for row in result.all()}
