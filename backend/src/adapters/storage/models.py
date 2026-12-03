"""Database Models - All SQLModel tables for MediAgent."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4
from pgvector.sqlalchemy import Vector
from sqlmodel import Field, SQLModel, Column, JSON
from sqlalchemy import ForeignKey, UniqueConstraint, Text
from typing import Optional, List


# ---------------------------------------------------------------------------
# 1. UserRecord
# ---------------------------------------------------------------------------
class UserRecord(SQLModel, table=True):
    """System user."""
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(index=True, unique=True, max_length=255)
    name: str = Field(max_length=150)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# 2. MedicalGuidelineChunkRecord
# ---------------------------------------------------------------------------
class MedicalGuidelineChunkRecord(SQLModel, table=True):
    """Embedded chunk of clinical guidelines (NICE, WHO, NHS) using pgvector."""
    __tablename__ = "medical_guideline_chunks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str = Field(index=True, max_length=255)  # e.g., "NICE Asthma Guidance NG80"
    category: str = Field(index=True, max_length=50)  # "respiratory", "cardiovascular", "pharmacology"
    source_url: str = Field(sa_column=Column(Text))
    chunk_index: int

    # Content & Vector (1024 dimensions for Voyage AI)
    chunk_text: str = Field(sa_column=Column(Text))
    embedding: list[float] = Field(
        sa_column=Column(Vector(1024))
    )

    metadata_json: dict = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# 3. PatientSessionRecord
# ---------------------------------------------------------------------------
class PatientSessionRecord(SQLModel, table=True):
    """Patient intake and triage session record."""
    __tablename__ = "patient_sessions"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID | None = Field(default=None, foreign_key="users.id", index=True)
    patient_age: int | None = Field(default=None)
    patient_gender: str | None = Field(default=None, max_length=20)
    presenting_symptoms: list[str] = Field(default=[], sa_column=Column(JSON))
    symptom_duration_days: int = Field(default=1)
    current_medications: list[str] = Field(default=[], sa_column=Column(JSON))
    medical_history: list[str] = Field(default=[], sa_column=Column(JSON))
    additional_notes: str | None = Field(default=None, sa_column=Column(Text))

    # Triage results & conversational summary
    transcript: list[dict] = Field(default=[], sa_column=Column(JSON))
    urgency_level: str | None = Field(default=None, max_length=30)
    triage_assessment: dict | None = Field(default=None, sa_column=Column(JSON))
    chat_response: str | None = Field(default=None, sa_column=Column(Text))

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
