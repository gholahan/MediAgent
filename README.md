<div align="center">

# 🩺 MediAgent
### Multi-Agent AI Clinical Triage & Decision Support Platform

[![SLAY HACKS 2026](https://img.shields.io/badge/SLAY_HACKS-2026_Submission-cyan?style=for-the-badge&logo=openai)](https://slayy-hacks.devpost.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.162.0-teal?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi_Agent-blue?style=for-the-badge&logo=langchain)](https://langchain.com/)
[![Next.js](https://img.shields.io/badge/Next.js-React_Flow-slate?style=for-the-badge&logo=next.js)](https://nextjs.org/)

*An advanced, safety-first clinical decision support system that orchestrates adversarial multi-agent discussions, verified guideline RAG, and live OpenFDA safety checks to eliminate AI hallucination in healthcare.*

</div>

---

## 🚀 Overview

In healthcare AI, single-prompt LLM wrappers are notoriously prone to hallucinations, confirmation bias, and dangerous medical oversights. **MediAgent** solves this by introducing a hospital-board-grade **Multi-Agent Clinical Discussion Engine**. 

When a patient inputs their symptoms, duration, current medications, and medical history, MediAgent executes a rigorous, multi-layered safety and consensus pipeline—combining static clinical ground truth (NICE, WHO, NHS) with real-time federal drug safety data (OpenFDA) and deterministic red-flag short-circuiting.

---

## 🏗️ Core Architecture & Innovations

### 1. Layer 0 Deterministic Safety Red-Flag Filter
* **Zero LLM involvement for emergencies:** Instantly scans presenting symptoms against emergency keywords (*chest pain, severe shortness of breath, sudden numbness*). 
* **Instant short-circuit:** Bypasses discussion rounds to trigger immediate emergency dispatch instructions if critical red flags are detected.

### 2. Multi-Agent Clinical Discussion Engine (LangGraph)
Orchestrates an adversarial multi-round discussion between specialized clinical AI personas powered by **`nvidia/nemotron-3.5-super-vl:free`**:
* **Primary Clinical Triage Analyst:** Builds the primary clinical assessment based on symptom presentation and evidence-based guidelines.
* **Differential Diagnosis & Risk Specialist:** Critiques the primary assessment, proposes alternative differential diagnoses, and audits medication safety.
* **Chief Medical Supervisor:** Mediates discussion rounds, verifies citations, and synthesizes a definitive, structured urgency verdict.

### 3. Hybrid Data & Correctness Stack
* **Static Ground Truth (pgvector + Voyage AI):** Ingests cleaned, semantically chunked clinical guidelines from NICE, WHO, and NHS with **Voyage AI (`voyage-3`)** embeddings and reranking.
* **Real-Time Drug Safety (OpenFDA API):** Dynamically queries official FDA drug labels and adverse event databases live during evaluation to catch critical drug-drug interactions.
* **Specialized LLM Tool (`consult_clinical_expert_model`):** Agents can dynamically invoke a fast specialist LLM tool for rapid second opinions.

### 4. Real-Time Telemetry Dashboard (Next.js + React Flow)
* Streams live agent turns, tool calls, and supervisor decisions to an interactive React Flow node graph and event timeline via **Server-Sent Events (SSE)**.

---

## 🔌 API Request & Response Specification

### Request (`POST /api/v1/triage`)
```json
{
  "patient_age": 42,
  "patient_gender": "male",
  "presenting_symptoms": ["persistent dry cough", "chest tightness"],
  "symptom_duration_days": 8,
  "current_medications": ["aspirin", "ibuprofen"],
  "medical_history": ["mild hypertension"],
  "additional_notes": "Cough worsens at night."
}
```

### Response (`MediAgentResponse`)
```json
{
  "urgency_level": "urgent",
  "urgency_reasoning": "Urgent symptom indicators detected: prolonged duration (8 days) with chest tightness.",
  "red_flags_detected": [],
  "primary_assessment": {
    "condition": "Primary Clinical Assessment",
    "summary": "Symptoms strongly correlate with acute bronchitis and lower respiratory inflammation...",
    "confidence": 0.82
  },
  "differential_diagnoses": [
    {
      "condition": "Alternative Differential Diagnosis",
      "summary": "Pneumonia or atypical respiratory infection must be ruled out via clinical examination...",
      "probability_score": 0.45
    }
  ],
  "consensus_summary": "Clinical triage complete across discussion rounds. Both analysts agree on respiratory origin.",
  "discussion_rounds": 2,
  "agreement_reached": true,
  "recommended_actions": [
    "Seek urgent medical attention within 24 hours",
    "Monitor symptoms daily and record temperature"
  ],
  "drug_interactions": [
    {
      "drugs": ["aspirin", "ibuprofen"],
      "status": "Checked via OpenFDA",
      "warning": "Moderate interaction risk between aspirin and NSAIDs — consult physician."
    }
  ],
  "disclaimer": "⚠️ This is an AI-generated health assessment for informational purposes only. It is NOT a medical diagnosis. Always consult a qualified healthcare professional."
}
```

---

## 🛠️ Technology Stack

* **Backend & API:** Python, FastAPI, Uvicorn, FastAPI `BackgroundTasks`
* **Agent Orchestration:** LangGraph, LangChain, OpenRouter (`nvidia/nemotron-3.5-super-vl:free`)
* **Vector Database & RAG:** PostgreSQL (`pgvector`), Voyage AI (`voyage-3`)
* **External APIs:** OpenFDA REST API, Tavily AI Search API
* **Task Queue & Telemetry:** Celery (initialized), Redis, Server-Sent Events (SSE)
* **Frontend Visualization:** Next.js, React, TypeScript, Tailwind CSS, React Flow

---

## 🚀 Quickstart Guide

### 1. Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate  # On Windows Git Bash
pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) to access the real-time clinical triage dashboard.

---

## 🏆 Evaluation Alignment (SLAY HACKS 2026)

* **Innovation & Originality (25%):** Applies multi-agent adversarial discussion (MAD) to healthcare triage.
* **Technical Implementation (25%):** Robust FastAPI async backend, pgvector RAG, Voyage AI embeddings, and multi-agent debate system
* **Real World Impact (20%):** Solves critical triage delays and provides structured, evidence-backed preliminary health guidance.
* **AI Integration & Responsible Use (15%):** Layer 0 deterministic safety guardrails, citation enforcement, explicit disclaimers, and zero-hallucination validation.
* **User Experience & Presentation (15%):** Clean real-time React Flow visualization and high-end clinical triage reporting.

---
*Built for SLAY HACKS 2026.*
