"""Jinja2 prompt template reader for clinical orchestration."""

from pathlib import Path
from typing import Any, Dict, Optional
from jinja2 import Environment, FileSystemLoader, TemplateNotFound

from src.adapters.orchestration.personas import AgentRole, get_persona


class PromptTemplateReader:
    """Loader and renderer for Jinja2 prompt templates."""

    def __init__(self, templates_dir: Optional[Path] = None):
        if templates_dir is None:
            current_file = Path(__file__).resolve()
            templates_dir = current_file.parent / "prompts"

        self.templates_dir = templates_dir

        if not self.templates_dir.exists():
            raise FileNotFoundError(f"Templates directory not found: {self.templates_dir}")

        self.env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        try:
            template = self.env.get_template(template_name)
            return template.render(**context)
        except TemplateNotFound:
            raise FileNotFoundError(f"Template '{template_name}' not found in {self.templates_dir}")
        except Exception as e:
            raise RuntimeError(f"Error rendering template '{template_name}': {str(e)}")


def build_agent_prompt(
    role: AgentRole,
    patient_age: Optional[int] = None,
    patient_gender: Optional[str] = None,
    presenting_symptoms: Optional[list] = None,
    symptom_duration_days: Optional[int] = None,
    current_medications: Optional[list] = None,
    medical_history: Optional[list] = None,
    additional_notes: Optional[str] = None,
    medical_context: Optional[list] = None,
    **extra_context
) -> str:
    """Build clinical agent system prompt by rendering the appropriate Jinja2 template."""
    persona = get_persona(role)
    reader = PromptTemplateReader()

    context = {
        "name": persona.name,
        "title": persona.title,
        "voice": persona.voice,
        "patient_age": patient_age,
        "patient_gender": patient_gender,
        "presenting_symptoms": presenting_symptoms or [],
        "symptom_duration_days": symptom_duration_days or 1,
        "current_medications": current_medications or [],
        "medical_history": medical_history or [],
        "additional_notes": additional_notes,
        "medical_context": medical_context or [],
        **extra_context
    }

    return reader.render(persona.template_file, context)
