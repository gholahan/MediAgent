"""Helper functions for clinical triage processing."""

from typing import List, Dict, Any
from src.entrypoints.api.v1.schemas.triage_schema import UrgencyLevel


def extract_drug_interactions(triage_result: Dict[str, Any], medications: List[str]) -> List[Dict[str, Any]]:
    """Extract real drug interaction data from tool results, or return fallback."""
    tool_results = triage_result.get("tool_results", [])

    # Find check_drug_interactions tool calls
    for tool_call in tool_results:
        if tool_call.get("tool_name") == "check_drug_interactions" and tool_call.get("result"):
            result = tool_call["result"]
            # Return the actual OpenFDA results
            if isinstance(result, list) and result:
                return result

    # Fallback if no tool was called or failed
    if not medications:
        return [{
            "drug": "None",
            "status": "skipped",
            "description": "No medications provided for interaction check.",
            "source": "OpenFDA"
        }]
    else:
        return [{
            "drugs": medications,
            "status": "not_checked",
            "description": "Drug interaction check was not performed during triage. Tool may not have been invoked.",
            "source": "OpenFDA"
        }]


def check_red_flags_deterministic(symptoms: List[str]) -> Dict[str, Any]:
    """Layer 0: Hardcoded deterministic red flag check before clinical discussion."""
    emergency_keywords = [
        "chest pain", "difficulty breathing", "severe shortness of breath",
        "sudden numbness", "slurred speech", "loss of consciousness",
        "seizure", "severe bleeding", "sudden severe headache"
    ]
    urgent_keywords = [
        "high fever above 39", "persistent vomiting", "blood in stool",
        "severe abdominal pain", "confusion"
    ]

    matched_emergency = []
    matched_urgent = []

    for symptom in symptoms:
        s_lower = symptom.lower()
        for kw in emergency_keywords:
            if kw in s_lower:
                matched_emergency.append(kw)
        for kw in urgent_keywords:
            if kw in s_lower:
                matched_urgent.append(kw)

    if matched_emergency:
        return {
            "urgency": UrgencyLevel.EMERGENCY,
            "reasoning": f"Immediate emergency red flags detected: {matched_emergency}. Call emergency services immediately.",
            "red_flags": matched_emergency
        }
    elif matched_urgent:
        return {
            "urgency": UrgencyLevel.URGENT,
            "reasoning": f"Urgent symptom indicators detected: {matched_urgent}. Seek medical evaluation within 24 hours.",
            "red_flags": matched_urgent
        }

    return {
        "urgency": UrgencyLevel.ROUTINE,
        "reasoning": "No acute emergency or urgent red flags detected in presenting symptoms.",
        "red_flags": []
    }
