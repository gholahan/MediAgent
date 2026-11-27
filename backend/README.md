# MediAgent Backend Architecture & Technical Spec

> **SLAY HACKS 2026 Submission** | *Enterprise Technical Backend Documentation*

The MediAgent backend is built on a rigorous **Hexagonal Architecture (Ports & Adapters)** pattern utilizing **FastAPI**, **LangGraph StateGraphs**, **SQLModel**, **PostgreSQL (`pgvector`)**, **Voyage AI Embeddings (`voyage-3`)**, and **FastAPI `BackgroundTasks`**.

---

## 🏗️ Architectural Overview & Hexagonal Structure

```text
backend/
├── src/
│   ├── adapters/          
│   │   ├── celery/        # Celery broker & task definitions (celery_app)
│   │   ├── embeddings/    # Voyage AI embedding & reranking adapters
│   │   ├── llm/           # OpenRouter ChatOpenAI client wrapper
│   │   ├── mcp/tools/     # LangChain @tool clinical tools (pgvector, OpenFDA, Tavily)
│   │   ├── orchestration/ # LangGraph StateGraph engine, prompts (.j2), and SSE stream manager
│   │   ├── storage/       # PostgreSQL pgvector vector store & SQLModel repositories
│   │   └── web_search/    # Tavily API search adapter
│   ├── application/       # Inbound/outbound ports and domain use cases
│   ├── domain/            # Clinical chunking service, state models, and report validators
│   ├── config/            # Pydantic Settings and centralized structured JSON logging
│   └── entrypoints/       # FastAPI routers, endpoints (/triage, /documents/ingest), and schemas
└── requirements.txt
```

---

## 🧬 Deep-Dive Technical Components

### 1. LangGraph State Machine & Multi-Agent Discussion Engine
MediAgent models multi-agent clinical reasoning as a cyclic state graph (`StateGraph[ClinicalState]`) compiled with additive state reduction (`Annotated[List[str], add]`):
- **Graph Nodes**: `supervisor` (orchestrator), `analyst` (dynamic router between `primary_analyst` and `differential_analyst`), and `arbitrator` (consensus synthesizer).
- **Conditional Routing**: The supervisor evaluates round counts, output parity, and convergence criteria via `_route_supervisor` to route execution dynamically between clinical perspectives.
- **Tool Binding (`@tool`)**: Agents are bound to LangChain tools (`search_symptoms_knowledge_base`, `check_drug_interactions`, `assess_symptom_severity`, `get_differential_diagnoses`, `consult_clinical_expert_model`). When tool calls occur, `ToolMessage` payloads are injected back into the LLM context loop.

### 2. High-Performance Vector Retrieval (`pgvector` + Voyage AI)
- **Embedding & Chunking**: Clinical guideline documents are processed through `ChunkingService` (1000-char window, 200-char overlap) and vectorized into 1024-dimensional embeddings via `VoyageAIEmbeddingAdapter` (`voyage-3`).
- **Cosine Distance Similarity**: Vector search executes raw SQL cosine distance queries against PostgreSQL:
  ```python
  distance_op = MedicalGuidelineChunkRecord.embedding.cosine_distance(query_embedding)
  statement = select(MedicalGuidelineChunkRecord, distance_op.label("distance")).order_by(distance_op).limit(k)
  ```
### Why FastAPI BackgroundTasks?
- Eliminates the need to manage a separate Celery worker and Redis message broker deployment.
- Runs asynchronous background tasks directly within the FastAPI event loop for seamless async/await execution.
- Preserves Celery task definitions (`celery_app`) for distributed scaling while offering a zero-infrastructure background option.

### 3. Real-Time Telemetry & Server-Sent Events (SSE)
- **Event Streaming (`DebateRunStreamManager`)**: As agents transition across nodes and execute tools, structured events (`node_start`, `node_end`, `tool_start`, `tool_end`, `agent_turn`, `run_complete`) are published with monotonic sequence numbers (`seq`).
- **Streaming Response**: Frontend clients connect via EventSource (`/api/v1/triage/stream/{session_id}`) consuming FastAPI `StreamingResponse` with `text/event-stream` headers.

### 4. Asynchronous Pipeline (`FastAPI BackgroundTasks`)
- Triage execution and document ingestion run non-blocking via FastAPI `BackgroundTasks`, returning HTTP `202 Accepted` instantly with a unique `session_id` while preserving Celery worker definitions (`celery_app`) for distributed horizontal scaling.

---

## 🛡️ Correctness & Responsible AI Guardrails

- **Layer 0 Deterministic Short-Circuit**: Python keyword scanner checks presenting symptoms for acute red flags (*chest pain, severe shortness of breath*) with zero LLM latency.
- **Strict Citation Mandate (`[REF:n]`)**: LLM prompts require explicit guideline chunk citations for every clinical claim.
- **Clinical Report Validator**: Programmatically checks response structures, citation integrity, and mandatory medical disclaimers.

---
*Backend Technical Documentation — MediAgent*
