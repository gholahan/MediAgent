<div align="center">

# 🩺 MediAgent

**An AI clinical triage platform combining multi-agent AI, verified RAG guidelines, and live OpenFDA safety audits to bridge the gap between symptoms and safe, verifiable medical action.**

</div>

Inbound patient symptoms arrive as uncertainty. MediAgent runs a multi-round, simultaneous **discussion** between specialized AI clinical analysts that evaluates each presentation against peer-reviewed clinical guidelines (NICE, WHO, NHS) and real-time federal drug safety data (OpenFDA), returning a grounded, triaged assessment with verifiable citations — keeping patient safety as the absolute priority.

> In astronomy, a *parallax* is the apparent shift in an object's position when viewed from different vantage points. The object stays the same; the perspective changes. Multi-agent discussion is that same idea applied to clinical triage — a single LLM viewpoint introduces hallucination and bias, so we let several experts argue.

Built for SLAY HACKS 2026 (Global AI Hackathon).

---

## Contents

- [What it does](#what-it-does)
- [Architecture](#architecture)
- [The async pipeline](#the-async-pipeline)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
- [Project structure](#project-structure)
- [Engineering log](#engineering-log)

---

## What it does

- A rapid **Layer 0 Deterministic Pass** checks presenting symptoms against acute emergency red flags (chest pain, severe dyspnea, sudden numbness) with zero LLM latency—instantly short-circuiting to emergency instructions if critical flags match.
- Survivors proceed to a **moderator-driven clinical discussion**: a Primary Clinical Triage Specialist and a Differential Diagnosis & Risk Specialist take turns over one shared transcript—each cross-examining evidence—while a Chief Medical Supervisor Arbitrator judges the full discussion at the end.
- Clinical claims are grounded in ingested NICE/NHS guideline chunks retrieved via pgvector similarity search.
- Real-time **Server-Sent Events (SSE)** telemetry streams live agent turns, tool calls, and supervisor consensus directly to an interactive React Flow node graph.
- **OpenFDA Drug Safety Integration:** Automatically checks concurrent patient medications for adverse drug-drug interactions live during triage evaluation.

## Architecture

### The system
```mermaid
flowchart TD
    GH["GitHub Actions<br/>CI/CD workflow"]
    VC["Vercel<br/>Next.js frontend"]

    GH -->|"Deploy"| NG
    VC -->|"HTTPS"| NG

    subgraph ECS["Cloud Server — Docker Compose"]
        NG["Nginx<br/>:443 reverse proxy, TLS"]
        FA["FastAPI<br/>:8000 REST API"]
        BT["BackgroundTasks<br/>Async triage jobs"]
        NG --> FA
        NG --> BT
    end

    FA --> SB[("PostgreSQL<br/>Postgres + pgvector")]
    FA --> RD[("Redis<br/>SSE stream broker")]
    FA --> OR[("OpenRouter<br/>LLM inference")]
    FA --> FDA[("OpenFDA API<br/>Drug interactions")]

    classDef external fill:#EEEDFE,stroke:#534AB7,color:#26215C;
    classDef compute fill:#E6F1FB,stroke:#185FA5,color:#042C53;
    classDef service fill:#FAECE7,stroke:#993C1D,color:#4A1B0C;

    class GH,VC external;
    class ECS,NG,FA,BT compute;
    class SB,RD,OR,FDA service;
```

### The backend
Hexagonal (ports & adapters). Dependencies point inward; the domain never imports an adapter.

```mermaid
flowchart TD
    subgraph entry["entrypoints (wiring)"]
        API["FastAPI · v1 endpoints"]
    end
    subgraph app["application (use cases + ports)"]
        UC["RunClinicalTriage · IngestClinicalGuideline"]
        PORTS(["ports: LLMClient · VectorStore · PDFDownloader · PDFExtractor"])
    end
    subgraph domain["domain (pure business logic)"]
        CS["ClinicalState (discussion contract)"]
        MODELS["PatientSessionRecord · MedicalGuidelineChunkRecord"]
    end
    subgraph adapters["adapters (concrete impls)"]
        OPENROUTER["openrouter: LLM inference · embeddings · rerank"]
        STORE["storage: pgvector · SQLModel repos"]
        INGEST["ingestion: pdfplumber · NICE/NHS PDFs"]
        FDA["fda: OpenFDA drug safety API"]
    end

    API --> UC
    UC --> PORTS
    UC --> CS
    CS --> MODELS
    PORTS -.implemented by.-> adapters
```

### The async pipeline

Processing is async by design: the user triggers triage and receives real-time telemetry while the multi-agent discussion executes.

```mermaid
flowchart LR
    REQ["Patient intake<br/>(POST /api/v1/triage)"] --> L0["Layer 0<br/>Deterministic Red-Flag Check"]
    L0 -->|"Emergency"| SOS["Immediate 911 / Emergency Instructions"]
    L0 -->|"Routine / Urgent"| BT["FastAPI BackgroundTasks<br/>Async execution"]
    BT --> ENG["LangGraph Clinical Engine<br/>Multi-round discussion"]
    ENG --> RAG["pgvector RAG<br/>NICE / NHS guidelines"]
    ENG --> FDA["OpenFDA API<br/>Drug interaction audit"]
    ENG --> ARB["Chief Medical Supervisor<br/>Consensus + chat_response"]
    ARB --> DB["PostgreSQL<br/>PatientSessionRecord"]
    ARB --> SSE["SSE Stream<br/>Real-time UI telemetry"]
```

## Tech stack

| Layer | Choice |
|---|---|
| **Models** | OpenRouter — `nvidia/nemotron-3.5-super-vl:free` (Core LLM & Specialist Tool), Voyage AI (`voyage-3` for pgvector embeddings) |
| **Orchestration** | LangGraph `StateGraph` for the multi-agent clinical discussion |
| **Backend** | FastAPI + FastAPI `BackgroundTasks` |
| **Data** | PostgreSQL + `pgvector` + SQLModel + Alembic |
| **External APIs** | OpenFDA REST API (Drug safety & adverse events) · Tavily API (Medical search) |
| **Frontend** | Next.js (App Router, React 19) + Tailwind CSS + React Flow |

## Getting started

**Backend** (from `backend/`, needs Python ≥3.12):

```bash
python -m venv .venv                                               # create virtualenv
source .venv/Scripts/activate                                      # activate (Windows Git Bash)
pip install -r requirements.txt                                    # install deps
uvicorn src.main:app --reload --port 8000                          # start API server
alembic upgrade head                                               # apply database migrations
```

**Frontend** (from `frontend/`, needs `pnpm` or `npm`):

```bash
npm install     # install deps
npm run dev     # dev server on localhost:3000
npm run build   # production build
```

Configuration is via `backend/.env` (see `src/config/settings.py` for full schema).

## Project structure

```
backend/src/
  domain/         pure business logic (chunking service, report validators) — no I/O
  application/    use cases + ports (interfaces the domain depends on)
  adapters/       concrete port impls (openrouter, storage, ingestion, mcp tools)
  entrypoints/    wiring — api/ (FastAPI routers, endpoints /triage, /documents/ingest)
frontend/src/
  app/            Next.js App Router pages and dashboards
  components/     React Flow agent nodes, intake modal, triage report view
  store/          Zustand state management for triage telemetry
```

## Engineering log

A running log of non-obvious problems and how they were solved.

<details>
<summary><strong>OpenFDA Content Negotiation & Magic Byte Validation</strong></summary>

Downloading official clinical guideline PDFs directly from NICE resource URLs initially raised `ValueError: URL does not point to a valid PDF` because CDNs served HTML landing pages or required strict browser user-agent headers. 

Fixed by injecting a full browser header profile (`User-Agent: Mozilla/5.0...`, `Accept: application/pdf`) into `PDFDownloader` and validating `%PDF` magic bytes to guarantee robust ingestion without false-positive failures.
</details>

<details>
<summary><strong>FastAPI BackgroundTasks vs Celery Event Loop Sharing</strong></summary>

For simplicity and zero-infrastructure deployment during hackathons, migrating core ingestion and triage execution to FastAPI `BackgroundTasks` eliminated Redis/Celery broker crashes while fully preserving `celery_app` task definitions for future horizontal scaling. SSE telemetry streaming (`stream_manager`) shares state seamlessly across asynchronous background coroutines.
</details>

<details>
<summary><strong>LangGraph State Reduction & Additive Operator</strong></summary>

Managing multi-round agent discussions required accumulating conversation turns without overwriting previous context. Implemented `Annotated[List[str], add]` in `ClinicalState` so every turn generated by the Primary Analyst and Differential Analyst is appended cleanly across discussion rounds.
</details>

<details>
<summary><strong>Pydantic Enum Case-Sensitivity for Urgency Levels</strong></summary>

LLMs occasionally returned uppercase urgency strings (`"URGENT"`, `"ROUTINE"`), triggering Pydantic validation errors against lowercase `UrgencyLevel` enums (`"urgent"`, `"routine"`). Fixed by wrapping raw assessment values in `UrgencyLevel(str(raw_urgency).strip().lower())` with a safe fallback.
</details>

---
*Built for SLAY HACKS 2026.*
