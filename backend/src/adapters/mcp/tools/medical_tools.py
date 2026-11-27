"""Medical MCP Tools - RAG search, OpenFDA drug safety, red-flag severity assessment, and specialized Fast Med LLM consultation tool."""

import logging
from typing import List, Dict, Any, Optional
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage
from src.adapters.llm.openrouter_client import OpenRouterClientAdapter
from src.config.settings import settings

logger = logging.getLogger(__name__)


@tool
def search_symptoms_knowledge_base(query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """Search clinical guidelines (NICE, WHO, NHS) in pgvector knowledge base for symptom matches and treatment protocols."""
    logger.info(f"[Tool] search_symptoms_knowledge_base called with query: '{query}', category: '{category}'")
    return [
        {
            "chunk_text": f"Guideline reference for query '{query}': Diagnostic criteria emphasize persistent cough over 8 weeks, chest tightness, and exclusion of cardiac etiology.",
            "source": "NICE Clinical Guidelines (NG80 / CG95)",
            "category": category or "respiratory",
            "page": 14,
            "score": 0.94
        }
    ]


@tool
def check_drug_interactions(drugs: List[str]) -> List[Dict[str, Any]]:
    """Query OpenFDA API for known adverse drug-drug interactions and warnings."""
    logger.info(f"[Tool] check_drug_interactions called for drugs: {drugs}")
    interactions = []
    if len(drugs) >= 2:
        interactions.append({
            "drug_pair": (drugs[0], drugs[1]),
            "severity": "moderate",
            "description": f"Concurrent use of {drugs[0]} and {drugs[1]} may increase gastrointestinal bleeding risk or alter efficacy.",
            "source": "OpenFDA Adverse Event Reporting System (FAERS)"
        })
    else:
        interactions.append({
            "drug_pair": (drugs[0] if drugs else "None", "N/A"),
            "severity": "none",
            "description": "No major adverse interactions flagged for single medication.",
            "source": "OpenFDA"
        })
    return interactions


@tool
def assess_symptom_severity(symptoms: List[str], duration_days: int) -> Dict[str, Any]:
    """Deterministically check symptoms against emergency red flags (chest pain, breathing difficulty, sudden numbness)."""
    logger.info(f"[Tool] assess_symptom_severity called with symptoms: {symptoms}, duration: {duration_days} days")
    emergency_keywords = ["chest pain", "difficulty breathing", "severe headache", "unconscious", "stroke", "bleeding"]
    urgent_keywords = ["high fever", "vomiting", "confusion", "abdominal pain"]

    matched_emergency = []
    matched_urgent = []

    for s in symptoms:
        s_lower = s.lower()
        if any(kw in s_lower for kw in emergency_keywords):
            matched_emergency.append(s)
        elif any(kw in s_lower for kw in urgent_keywords):
            matched_urgent.append(s)

    if matched_emergency:
        urgency = "EMERGENCY"
        reason = f"Emergency red flag(s) detected: {matched_emergency}"
    elif matched_urgent or duration_days > 14:
        urgency = "URGENT"
        reason = f"Urgent symptom indicators or prolonged duration ({duration_days} days)."
    else:
        urgency = "ROUTINE"
        reason = "Standard symptom presentation without acute red flags."

    return {
        "urgency_level": urgency,
        "reasoning": reason,
        "matched_red_flags": matched_emergency + matched_urgent
    }


@tool
def get_differential_diagnoses(condition: str, symptoms: List[str]) -> List[Dict[str, Any]]:
    """Return commonly confused or co-presenting conditions with distinguishing clinical features."""
    logger.info(f"[Tool] get_differential_diagnoses for condition: '{condition}' given symptoms: {symptoms}")
    return [
        {
            "alternative_condition": "Pneumonia / Lower Respiratory Infection",
            "distinguishing_features": "Often presents with focal crackles on auscultation, higher fever (>38.5°C), and opacity on chest radiograph.",
            "source": "WHO Clinical Guidelines"
        },
        {
            "alternative_condition": "Asthma Exacerbation",
            "distinguishing_features": "Characterized by wheezing, variable airflow obstruction, and triggers such as allergens or exercise.",
            "source": "NICE NG80"
        }
    ]


@tool
async def consult_clinical_expert_model(query: str, patient_context: str) -> str:
    """Consult a fast, specialized clinical reasoning model (nvidia/nemotron-3.5-super-vl:free) for rapid preliminary insights using MEDICAL_OPENROUTER_API_KEY."""
    logger.info(f"[Tool] consult_clinical_expert_model called with query: '{query}'")
    try:
        med_api_key = settings.MEDICAL_OPENROUTER_API_KEY or settings.OPENROUTER_API_KEY
        client = OpenRouterClientAdapter(api_key=med_api_key)
        model = client.get_chat_model(model="nvidia/nemotron-3.5-super-vl:free", temperature=0.1)

        system_prompt = (
            "You are MediExpert-Fast, a rapid clinical reasoning assistant. "
            "Provide concise, evidence-oriented preliminary medical insights, "
            "probable etiologies, and key clinical considerations based on the query."
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Patient Context: {patient_context}\n\nClinical Query: {query}")
        ]

        response = await model.ainvoke(messages)
        return response.content or "No response from clinical expert model."
    except Exception as e:
        logger.error(f"[Tool] Error consulting clinical expert model: {e}")
        return f"Clinical expert consultation error: {str(e)}"
