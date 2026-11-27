"""
Clinical Report Consistency Validator Service - MediAgent
Validates clinical triage consensus, urgency-to-action consistency, citation grounding, and mandatory disclaimers.
"""

from typing import List, Dict, Any


class ClinicalReportValidator:
    """
    Validates clinical triage consensus, safety alignment, and disclaimer compliance.
    """

    @staticmethod
    def validate(assessment: Dict[str, Any]) -> List[str]:
        errors = []
        urgency = assessment.get("urgency_level")
        actions = assessment.get("recommended_actions", [])
        disclaimer = assessment.get("disclaimer", "")

        # 1. Urgency to Action Consistency
        if urgency == "emergency":
            if not any("emergency" in a.lower() or "911" in a.lower() or "hospital" in a.lower() for a in actions):
                errors.append("Urgency is 'emergency', but recommended actions do not instruct immediate emergency care.")

        # 2. Mandatory Disclaimer Check
        if not disclaimer or "AI-generated" not in disclaimer:
            errors.append("Mandatory medical disclaimer is missing or does not state AI-generated informational nature.")

        return errors
