"""Base - Import all models so Alembic autogenerate detects every MediAgent table."""

from src.adapters.storage.models import (  # noqa: F401
    UserRecord,
    MedicalGuidelineChunkRecord,
    PatientSessionRecord,
)
from sqlmodel import SQLModel

metadata = SQLModel.metadata
