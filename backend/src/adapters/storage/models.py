"""Database Models - All SQLModel tables for MediAgent."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4
from pgvector.sqlalchemy import Vector
from sqlmodel import Field, SQLModel, Column, JSON
from sqlalchemy import ForeignKey, UniqueConstraint, Text, DateTime, Index, func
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
    password_hash: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    avatar_url: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    plan: str = Field(default="free", sa_column=Column(Text, nullable=False, server_default="free"))
    credits: int = Field(default=0)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False, server_default=func.now()),
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()),
    )


# ---------------------------------------------------------------------------
# 2. RefreshTokenRecord
# ---------------------------------------------------------------------------
class RefreshTokenRecord(SQLModel, table=True):
    __tablename__ = "refresh_tokens"
    __table_args__ = (
        Index("idx_refresh_tokens_user", "user_id"),
        Index("idx_refresh_tokens_expires", "expires_at"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", ondelete="CASCADE")
    token_hash: str = Field(sa_column=Column(Text, nullable=False, unique=True))
    device_name: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    ip_address: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    user_agent: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    expires_at: datetime = Field(sa_column=Column(DateTime(timezone=True), nullable=False))
    revoked_at: datetime | None = Field(default=None, sa_column=Column(DateTime(timezone=True), nullable=True))
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )


# ---------------------------------------------------------------------------
# 3. MedicalGuidelineChunkRecord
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
# 4. PatientSessionRecord
# ---------------------------------------------------------------------------
class PatientSessionRecord(SQLModel, table=True):
    """Patient intake and triage session record."""
    __tablename__ = "patient_sessions"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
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
