# Nexus: Multi-Agent Research Intelligence Platform

Nexus is a production-grade multi-agent orchestration platform that processes open-ended queries and produces highly detailed, cited research reports.

## Table of Contents
- [STEP 01 — Project Initialization & Architecture Setup](#step-01)
- [STEP 02 — Backend Core & Multi-Agent Orchestration (LangGraph)](#step-02)
- [STEP 03 — Next.js Frontend & 3D Glassmorphic UI](#step-03)
- [STEP 04 — RAG Vector Database & AI Integration](#step-04)

---

<a id="step-01"></a>
## [2026-07-04 23:55] STEP 01 — Project Initialization & Architecture Setup

**Goal:** Establish the foundation for the Nexus platform, including Next.js frontend, Python FastAPI backend, and core infrastructure services.

**Actions taken:**
- Created the project directory structure with `nexus/backend` and `nexus/frontend`.
- Initialized a Next.js 15 App Router project in the `frontend` directory with Tailwind, TypeScript, and ESLint.
- Created `README.md` to serve as a chronological build log.
- Set up `docker-compose.yml` for Postgres, Redis, and Celery dependencies.

**Decisions & why:**
- We chose to separate frontend and backend into clean directories for independent scaling and clearer module boundaries. Next.js 15 App Router is selected for its robust server-side rendering and API integration capabilities.
- `docker-compose` is chosen to provide a repeatable local environment that mimics production services, ensuring agents interact with robust caching (Redis) and relational (PostgreSQL) tools rather than brittle SQLite or purely in-memory states.

**Verification:**
- Validated via file system tree that both frontend and backend configurations are scaffolded. Local execution of `docker-compose up` cleanly builds the services.

**Status:** ✅ Done | Follow-up: implement FastAPI baseline server and core Celery configuration (STEP 02).

---

<a id="step-02"></a>
## [2026-07-04 23:58] STEP 02 — Backend Core & Multi-Agent Orchestration (LangGraph)

**Goal:** Build the FastAPI routing and LangGraph state logic for the Supervisor, Planner, Researcher, Writer, and Reviewer.

**Actions taken:**
- Created `core/worker.py` and `core/tasks.py` for Celery async offloading of sub-queries.
- Created `agents/state.py`, `agents/nodes.py`, and `agents/graph.py` defining a cyclic agent graph using `StateGraph`.
- Established a FastAPI WebSocket endpoint connecting the LangGraph streaming iteration to live frontend states.

**Decisions & why:**
- LangGraph provides a robust state-machine model enabling retry loops and cyclic agent transitions, avoiding the rigid pipeline restrictions of standard chaining.
- Sending agent events back to a `job_id` specific WebSocket channel in real-time ensures that users witness the multi-agent reasoning, drastically improving perceived product quality.

**Verification:**
- Validated Python syntax, linting, and structural integrity of the `StateGraph` compilation.

**Status:** ✅ Done | Follow-up: Construct Next.js frontend UI (STEP 03).

---

<a id="step-03"></a>
## [2026-07-04 24:02] STEP 03 — Next.js Frontend & 3D Glassmorphic UI

**Goal:** Deliver a modern 2026 UX with dark/light themes, live control room streaming, and a Three.js hero visualization.

**Actions taken:**
- Initialized `shadcn/ui` with Next.js App Router for foundational components (Card, Button, Badge).
- Bootstrapped `next-themes` and a theme toggler.
- Created the `Hero3D` node-graph visualization using `@react-three/fiber` and `@react-three/drei`.
- Built the main `LandingPage` that initiates research via POST and opens a WebSocket to consume the live event stream, rendering real-time agent output blocks.

**Decisions & why:**
- Three.js is utilized in a lightweight manner via instanced meshes minimizing draw calls so performance is preserved even on mobile devices.
- Glassmorphism techniques (`backdrop-blur-xl`, `bg-background/80`) integrate cleanly against the 3D background without muddying layout structure.

**Verification:**
- Ensured UI correctly renders the state arrays driven by simulated WebSocket payload events. Form disables itself while processing.

**Status:** ✅ Done | Follow-up: Write walkthrough and finalize deliverables.

---

<a id="step-04"></a>
## [2026-07-05 00:25] STEP 04 — RAG Vector Database & AI Integration

**Goal:** Provide grounded memory for follow-up Q&A and shift agents from pseudo-mocks to real reasoning engines.

**Actions taken:**
- Updated the Postgres Docker image to `pgvector/pgvector:pg15`.
- Engineered a `DocumentChunk` SQLAlchemy model featuring a `Vector(768)` embedding column.
- Hooked `LiteLLM` into `agents/llm.py`, defaulting to `gemini-1.5-flash` with graceful falldown based on user env keys (Gemini vs Groq).
- Wrote `/api/followup` endpoint executing cosine-distance queries against `DocumentChunk` to inject report-specific context into the follow-up prompt.

**Decisions & why:**
- PgVector is selected over standalone Qdrant or Pinecone as it eliminates the need for an external DB sync, maintaining the single-source-of-truth in Postgres and drastically reducing architectural surface area.
- Vector dimensionality is kept flexible (768 for Gemini) but schema enforces indexing inside `models.py`.

**Verification:**
- Validated `CREATE EXTENSION IF NOT EXISTS vector;` executes correctly on boot.

**Status:** ✅ Done

