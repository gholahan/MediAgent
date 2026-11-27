"""Tool Registry - authorized tools per clinical agent role."""

from typing import Any, Dict, List

from src.adapters.mcp.tools.medical_tools import (
    search_symptoms_knowledge_base,
    check_drug_interactions,
    assess_symptom_severity,
    get_differential_diagnoses,
    consult_clinical_expert_model,
)
from src.adapters.mcp.tools.web_searcher import web_search_medical_context


TOOL_MAP: Dict[str, Any] = {
    "search_symptoms_knowledge_base": search_symptoms_knowledge_base,
    "check_drug_interactions": check_drug_interactions,
    "assess_symptom_severity": assess_symptom_severity,
    "get_differential_diagnoses": get_differential_diagnoses,
    "web_search_medical_context": web_search_medical_context,
    "consult_clinical_expert_model": consult_clinical_expert_model,
}

_ROLE_TOOLS: Dict[str, List[str]] = {
    "supervisor": [],  # Supervisor is for bare routing only (zero tools)
    "primary_analyst": [
        "search_symptoms_knowledge_base",
        "check_drug_interactions",
        "assess_symptom_severity",
        "web_search_medical_context",
        "consult_clinical_expert_model",
    ],
    "differential_analyst": [
        "search_symptoms_knowledge_base",
        "check_drug_interactions",
        "get_differential_diagnoses",
        "web_search_medical_context",
        "consult_clinical_expert_model",
    ],
    "arbitrator": [
        "search_symptoms_knowledge_base",
        "check_drug_interactions",
        "assess_symptom_severity",
        "web_search_medical_context",
        "consult_clinical_expert_model",
    ],
}


def get_tools_for_role(role: str) -> List[str]:
    """Get list of tool names authorized for a given role."""
    return _ROLE_TOOLS.get(role, [])


def get_tools_for_role_objects(role: str) -> List[Any]:
    """Get list of actual tool callables authorized for a given role."""
    tool_names = get_tools_for_role(role)
    return [TOOL_MAP[name] for name in tool_names if name in TOOL_MAP]


def is_tool_allowed_for_role(role: str, tool_name: str) -> bool:
    return tool_name in _ROLE_TOOLS.get(role, [])
