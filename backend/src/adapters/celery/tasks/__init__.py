"""Celery tasks package."""

from src.adapters.celery.tasks.triage_tasks import run_clinical_triage_task

__all__ = ["run_clinical_triage_task"]
