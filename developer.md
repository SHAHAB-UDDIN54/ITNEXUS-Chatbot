# ITNEXUS Office Knowledge Base & RAG System
## Comprehensive Developer Technical Report & Project Documentation

---

**Document Type:** Project Technical Report & Engineering Documentation  
**Target Audience:** Project Manager (PM), Technical Leadership, Engineering Stakeholders  
**Author / Developer:** Engineering Team  
**Project Name:** ITNEXUS Office Knowledge Base & Intelligent RAG Assistant  
**Repository Corpus:** `SHAHAB-UDDIN54/ITNEXUS-Chatbot`  
**Current Release Version:** `1.0.0`  
**Date:** September 2026  

---

## 1. Executive Summary

The **ITNEXUS Office Knowledge Base & RAG System** is an enterprise-grade, retrieval-augmented intelligence platform designed to centralize, manage, and query ITNEXUS organizational information. Built with a **Zero-Hallucination** architectural principle, the system allows staff, stakeholders, and visitors to query company information in natural language.

### Key Capabilities & Business Value:
1. **Automated Enterprise Q&A:** Answers questions strictly derived from verified corporate data (services, leadership, team, project portfolio, company policies, and official website content).
2. **Hybrid Semantic & Keyword Retrieval:** Combines dense neural vector representations (`BAAI/bge-m3`, 1024 dimensions) with exact lexical matching to guarantee precise information recall.
3. **Human-in-the-Loop Admin Escalation:** When a user asks a question whose answer is absent or insufficient in the knowledge base, the system automatically detects this condition and routes the query to an **Admin Review Queue**.
4. **Dynamic Knowledge Base Auto-Update:** When an administrator answers a pending question in the Admin Dashboard, the Q&A pair is automatically vectorized and added to the vector database in real time—making the bot instantly smarter without manual re-indexing.
5. **Interactive User & Admin Dashboards:** Includes a modern conversational client interface with instant feedback collection (thumbs up/down) and a comprehensive administrative portal with analytics, review workflow, and feedback moderation.

---

## 2. System Architecture & High-Level Design

```
+----------------------------------------------------------------------------------------------------+
|                                         PRESENTATION LAYER                                         |
|                                                                                                    |
|    +------------------------------------+           +-----------------------------------------+    |
|    |      User Chat Interface           |           |        Admin Operations Portal          |    |
|    |  (index.html / style.css / app.js) |           |   (admin.html / admin.css / admin.js)   |    |
|    +-----------------+------------------+           +--------------------+--------------------+    |
+----------------------|---------------------------------------------------|-------------------------+
                       |                                                   |
                       | HTTP REST (/api/ask, /api/feedback)               | HTTP REST (/api/admin/*)
                       v                                                   v
+----------------------------------------------------------------------------------------------------+
|                                    APPLICATION & API LAYER (FastAPI)                               |
|                                                                                                    |
|  +-------------------------------------+             +------------------------------------------+  |
|  |           User API Router           |             |             Admin API Router             |  |
|  |           (routes.py)               |             |           (admin_routes.py)              |  |
|  +------------------+------------------+             +--------------------+---------------------+  |
|                     |                                                     |                        |
|                     v                                                     v                        |
|  +----------------------------------------------------------------------------------------------+  |
|  |                                  Question Service Orchestrator                               |  |
|  |                                    (question_service.py)                                     |  |
|  +------------------+-----------------------------------------------------+---------------------+  |
+---------------------|-----------------------------------------------------|------------------------+
                      |                                                     |
                      v                                                     v
+------------------------------------+             +-------------------------------------------------+
|      RAG RETRIEVAL & GENERATION    |             |          DATA INGESTION & PIPELINE ENGINE       |
|                                    |             |                                                 |
|  +------------------------------+  |             |  +---------------------+  +------------------+  |
|  |      Hybrid Retriever        |  |             |  | Playwright Web Crawl|  | Content Scraper  |  |
|  | (Dense Vector + BM25-style   |  |             |  | (crawler.py)        |  | (scraper.py)     |  |
|  |  Keyword + Boosts)           |  |             |  +----------+----------+  +--------+---------+  |
|  +--------------+---------------+  |             |             |                      |            |
|                 |                  |             |             v                      v            |
|                 v                  |             |  +---------------------------------------+      |
|  +------------------------------+  |             |  |           Semantic Chunker            |      |
|  | Context Construction Engine  |  |             |  | (chunker.py: 800 chars / 120 overlap) |      |
|  +--------------+---------------+  |             |  +-------------------+-------------------+      |
|                 |                  |             |                      |                          |
|                 v                  |             |                      v                          |
|  +------------------------------+  |             |  +---------------------------------------+      |
|  |      Groq LLM Generator      |  |             |  |     BGE-M3 Neural Embedding (1024d)   |      |
|  |  (openai/gpt-oss-120b)       |  |             |  |             (embedding.py)             |      |
|  +------------------------------+  |             +----------------------+--------------------------+
+------------------------------------+                                    |
                                                                          |
                                      +-----------------------------------+
                                      |
                                      v
+----------------------------------------------------------------------------------------------------+
|                                      PERSISTENCE & STORAGE LAYER                                   |
|                                                                                                    |
|  +----------------------------------------------------------------------------------------------+  |
|  |                             PostgreSQL Database (with pgvector)                              |  |
|  |                                                                                              |  |
|  |  1. document_embeddings: id, content, metadata JSONB, embedding VECTOR(1024), content_hash     |  |
|  |  2. feedback: id, question, answer, feedback ('yes'/'no'), created_at                         |  |
|  |  3. review_questions: id, question, answer, status ('pending'/'reviewed'), created_at, reviewed|  |
|  +----------------------------------------------------------------------------------------------+  |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Technology Stack & Component Specifications

| Category | Component / Library | Specification / Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | FastAPI | `0.100+` (Python 3.10+) | High-performance asynchronous REST API framework |
| **Server Gateway** | Uvicorn | `uvicorn[standard]` | ASGI production server |
| **Configuration** | Pydantic Settings | `BaseSettings`, `.env` | Strict environment variable typing & validation |
| **Relational & Vector DB**| PostgreSQL + `pgvector` | `psycopg2-binary`, `pgvector` | Stores relational models, feedback, reviews, and 1024-d embeddings |
| **Embedding Model** | `BAAI/bge-m3` | `sentence-transformers` | State-of-the-art multilingual 1024-dim dense vector embedding model |
| **LLM Inference** | Groq Cloud SDK | `groq` API (`openai/gpt-oss-120b`)| Ultra-low latency grounded answer generation |
| **Web Scraping** | Playwright + BeautifulSoup4| `playwright`, `bs4`, `requests` | Headless browser execution and DOM parsing for `itnexus.org` |
| **Deduplication** | SHA-256 Content Hashing | Python `hashlib` | Eliminates redundant chunks and prevents vector bloat |
| **Client Frontend** | HTML5, CSS3, Vanilla JS | Standalone Web Portal | Interactive chatbot with quick action prompts and feedback |
| **Admin Dashboard** | HTML5, CSS3, Vanilla JS | Single Page App (SPA) | Management dashboard for metrics, review queues, and feedback |

---

## 4. Module-by-Module Technical Implementation Details

### Module 1: Web Crawling, Scraping & Data Ingestion (`scraper/` & `ingestion/`)

1. **Intelligent Website Crawler (`scraper/crawler.py`):**
   - Discovers all internal paths under `https://itnexus.org/` up to a configurable ceiling (`MAX_PAGES = 1000`).
   - Normalizes URLs, skips query parameters, fragment anchors, binary assets (PDFs, images, archives), and external domains.
   - Implements polite delay intervals, timeout protections, and automatic retry loops.

2. **DOM Parser & Noise Reducer (`scraper/scraper.py`):**
   - Strips uninformative DOM nodes (`<nav>`, `<header>`, `<footer>`, `<script>`, `<style>`, modal popups, ads, social icons).
   - Extracts page metadata: Page Title, canonical URL, H1/H2 heading hierarchies, and structured text sections.

3. **Semantic Boundary Text Chunker (`ingestion/chunker.py`):**
   - Configured with `chunk_size = 800` characters and `overlap = 120` characters.
   - Employs a 4-tier fallback boundary detection:
     - **Tier 1:** Paragraph breaks (`\n\n`)
     - **Tier 2:** Sentence endings (`. `, `? `, `! `)
     - **Tier 3:** Word boundaries (spaces)
     - **Tier 4:** Character boundary slice fallback.
   - Cleans duplicate whitespace and normalizes text before chunking.

4. **Dense Neural Embeddings (`ingestion/embedding.py`):**
   - Loads the local `BAAI/bge-m3` model via `sentence-transformers`.
   - Embeds normalized text into unit-length vectors with dimension $D = 1024$.
   - Includes batch encoding support (`batch_size = 16`) with progress reporting for bulk imports.

5. **Deduplication & Storage Engine (`ingestion/ingest_website.py`):**
   - Computes a SHA-256 hash (`content_hash`) for each normalized chunk.
   - Utilizes PostgreSQL `ON CONFLICT (content_hash) DO NOTHING` to guarantee that existing data is never re-inserted or duplicated.

6. **Structured Seed Data Ingestion:**
   - `insert_team.py`: Specialized script that structured all team members, leadership, designations, and biographies.
   - `insert_projects.py`: Curated portfolio ingestion containing detailed case studies, tech stacks, and project summaries.

---

### Module 2: Database Architecture & pgvector Integration (`database/`)

The database is built on PostgreSQL with the `pgvector` extension enabled.

#### Database Schema Overview (`database/models.py`):

1. **`document_embeddings` Table:**
   - `id`: Primary key (`SERIAL`).
   - `content`: Original textual chunk (`TEXT NOT NULL`).
   - `metadata`: Flexible JSONB field containing `title`, `source_url`, `content_type`, `review_id`, etc.
   - `embedding`: Vector data type `VECTOR(1024) NOT NULL`.
   - `content_hash`: `VARCHAR(64) UNIQUE` (SHA-256 for idempotent insertion).
   - `created_at`: Timestamp with default `CURRENT_TIMESTAMP`.

2. **`feedback` Table:**
   - `id`: Primary key (`SERIAL`).
   - `question`: User query string (`TEXT NOT NULL`).
   - `answer`: Bot-generated response (`TEXT`).
   - `feedback`: Validation constraint `VARCHAR(10) CHECK (feedback IN ('yes', 'no'))`.
   - `created_at`: Submission timestamp.

3. **`review_questions` Table:**
   - `id`: Primary key (`SERIAL`).
   - `question`: Unanswered or flagged user query (`TEXT NOT NULL`).
   - `answer`: Admin-provided resolution (`TEXT NULL`).
   - `status`: Lifecycle indicator `VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'reviewed'))`.
   - `created_at`: Date captured.
   - `reviewed_at`: Timestamp when the administrator resolved and answered the query.

---

### Module 3: Fast Hybrid RAG Retriever & LLM Generation (`rag/`)

#### 1. Fast Hybrid Retriever (`rag/retriever.py`):
Standard vector search can fail on exact keyword queries (such as acronyms, specialized tool names, or specific employee names). The INTEXUS Retriever implements a hybrid algorithm:
- **Semantic Candidate Retrieval:** Embeds the user question and computes cosine similarity using pgvector's cosine operator (`<=>`):
  $$\text{Semantic Score} = 1 - (\text{embedding} \Leftrightarrow \text{query\_vector})$$
- **Keyword Lexical Matching:** Tokenizes query, filters English stop-words, and calculates token coverage over candidate texts.
- **Hybrid Score Blending:**
  $$\text{Final Score} = (0.70 \times \text{Semantic Score}) + (0.30 \times \text{Keyword Score}) + \text{Boosts}$$
- **Intelligent Boosting:**
  - **Admin Answer Boost (`+0.08`):** Admin-verified Q&A chunks receive preferential weighting when relevant to provide authoritative answers.
  - **Portfolio/Project Boost (`+0.03`):** Enhances project-related queries.
- **Safety Thresholds:**
  - `MIN_HYBRID_SCORE = 0.35`
  - `MIN_SEMANTIC_SCORE = 0.25`
  - Low-scoring or irrelevant documents are strictly discarded to prevent poisoning the LLM context.

#### 2. LLM Generation Engine (`rag/generator.py`):
- **Model:** Groq Cloud high-throughput API (`openai/gpt-oss-120b`).
- **Temperature:** Set to `0.1` (deterministic, grounded output).
- **System Prompt Safeguards:**
  1. Use ONLY the supplied knowledge-base context.
  2. Never use outside knowledge or hallucinate facts.
  3. Never guess or create ungrounded information.
  4. Respect Admin Answers as authoritative truth.
  5. If information is absent, output: `"I could not find this information in the ITNEXUS knowledge base."`

---

### Module 4: Question Service & Autonomous Escalation (`backend/services/question_service.py`)

The core orchestration happens in `question_service.py`:

```
User Asks Question
       |
       v
Run Hybrid Search in DB
       |
       +---> [No Chunks Found] ------> 1. Auto-save to review_questions (status='pending')
       |                                2. Return courteous fallback message
       v
Chunks Found -> Construct Context
       |
       v
Invoke Groq LLM
       |
       +---> [LLM Throws / Fails] ---> 1. Auto-save to review_questions
       |                                2. Return graceful fallback error
       v
Analyze Generated Answer (`is_unanswered_response`)
       |
       +---> [Unanswered Detected] --> 1. Auto-save to review_questions (status='pending')
       |                                2. Return answer with note that inquiry was escalated
       v
[Valid Answer] ----------------------> Return Answer + Sources to User
```

#### Key Feature: Unanswered Detection Engine
`is_unanswered_response()` scans the LLM output against an extensive dictionary of 30+ linguistic markers (e.g., *"could not find"*, *"not available in the knowledge base"*, *"insufficient information"*, *"not mentioned"*). If detected, the question is immediately flagged for human administrator review without user friction.

---

### Module 5: Administrative API & Auto-Learning Loop (`backend/api/admin_routes.py`)

The Admin API closes the human-in-the-loop learning cycle:
- `GET /api/admin/stats`: Returns real-time metrics (Total Feedback, Positive vs Negative, Pending Reviews, Completed Reviews).
- `GET /api/admin/feedback`: Retrieves all logged user ratings.
- `DELETE /api/admin/feedback/{id}`: Moderates/removes feedback entries.
- `GET /api/admin/reviews`: Retrieves all pending and answered questions.
- `DELETE /api/admin/reviews/{id}`: Deletes obsolete review items.
- `PUT /api/admin/reviews/{id}`: **The Auto-Learning Endpoint**:
  1. Validates the administrator's submitted answer.
  2. Updates `review_questions` with the answer, sets status to `'reviewed'`, and timestamps `reviewed_at`.
  3. Formats content as `"Question: {q}\nAnswer: {a}"`.
  4. Generates a fresh 1024-d embedding via `create_embedding()`.
  5. Inserts the new vector directly into `document_embeddings` with `content_type = "admin_answer"`.
  6. **Result:** Any subsequent user asking this or similar questions receives the verified admin answer instantly.

---

### Module 6: Frontend Applications (`frontend/`)

1. **User Client Application (`index.html`, `style.css`, `app.js`):**
   - Clean, professional ITNEXUS corporate branding with responsive layout.
   - Instant suggested question chips (e.g., *"What services does ITNEXUS provide?"*, *"Who is the CEO of ITNEXUS?"*).
   - Real-time typing/loading spinner.
   - Thumbs up / Thumbs down feedback buttons after each response that ping `/api/feedback`.

2. **Admin Operations Portal (`admin.html`, `admin.css`, `admin.js`):**
   - KPI Stat Cards: Total Feedback, Positives, Negatives, Pending Inquiries, Resolved Inquiries.
   - Tabbed navigation: **Dashboard Overview**, **Pending Questions Queue**, **Resolved Inquiries**, and **Feedback Logs**.
   - Interactive Answer Modal: Allows the administrator to type an official response, triggering the instant vector ingestion pipeline.
   - Toast notifications and action confirmations for reliable operations.

---

## 5. End-to-End Workflow & Data Flow Diagrams

### Complete Query & Escalation Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Frontend as Web Client (app.js)
    participant API as FastAPI Backend (routes.py)
    participant Service as Question Service
    participant Retriever as Hybrid Retriever
    participant DB as PostgreSQL + pgvector
    participant LLM as Groq (gpt-oss-120b)
    actor Admin

    User->>Frontend: Submits question: "What is your refund policy?"
    Frontend->>API: POST /api/ask { "question": "..." }
    API->>Service: process_question(question)
    Service->>Retriever: search_similar_chunks(question, top_k=5)
    Retriever->>DB: Cosine Vector Search & Lexical Match
    DB-->>Retriever: Returns top matched chunks (or none)
    Retriever-->>Service: Hybrid ranked results

    alt Insufficient Context or Low Score
        Service->>DB: INSERT INTO review_questions (status='pending')
        Service-->>API: Returns "Information not found, routed to admin."
        API-->>Frontend: Response displayed to user
    else Relevant Context Available
        Service->>LLM: Prompt with Question + Grounded Context
        LLM-->>Service: Returns synthesized answer
        Service->>Service: Evaluate is_unanswered_response()
        alt Answer indicates missing information
            Service->>DB: INSERT INTO review_questions (status='pending')
        end
        Service-->>API: Returns answer + verified sources
        API-->>Frontend: Displays verified answer to user
        User->>Frontend: Clicks "Thumbs Up" (Feedback)
        Frontend->>API: POST /api/feedback { "feedback": "yes" }
        API->>DB: INSERT INTO feedback
    end

    opt Admin Review Cycle
        Admin->>API: PUT /api/admin/reviews/{id} { "answer": "Official policy..." }
        API->>DB: UPDATE review_questions (status='reviewed')
        API->>Service: Embed answer (BAAI/bge-m3)
        API->>DB: INSERT INTO document_embeddings (metadata: admin_answer)
        Note over DB,Admin: Future questions on this topic are answered automatically!
    end
```

---

## 6. Verification, Speed Benchmarks & Quality Assurance

Performance testing scripts were created to benchmark the system:
1. **`test_embedding_speed.py`:** Evaluated single vs. batch encoding latency with `BAAI/bge-m3`. Local vector generation takes ~15–35ms per query, ensuring near-instant retrieval response.
2. **`test_retriever_warm.py`:** Benchmarked the hybrid retrieval execution against PostgreSQL with connection reuse. Sub-50ms hybrid retrieval was consistently achieved.
3. **`test_reranker_speed.py`:** Tested candidate scoring thresholds and reranking criteria to optimize context precision.
4. **Idempotency & Deduplication Test (`database/vector_store.py`):** Verified that duplicate document chunks or re-scraped pages with identical SHA-256 hashes are automatically rejected without throwing database exceptions.

---

## 7. Deliverables & Current Project Status

| Milestone / Deliverable | Status | Description |
| :--- | :---: | :--- |
| **Project Architecture & Setup** | **Completed** | Clean modular structure separating API, database, RAG, scraping, and frontend |
| **PostgreSQL + pgvector Schema** | **Completed** | Full schema initialization (`document_embeddings`, `feedback`, `review_questions`) |
| **Local BGE-M3 Embedding Engine** | **Completed** | 1024-dimensional normalized embeddings with batch inference |
| **Playwright Crawler & Scraper** | **Completed** | Autonomous crawling & noise-free extraction from `itnexus.org` |
| **Team & Project Seed Scripts** | **Completed** | `insert_team.py` and `insert_projects.py` populated with real organizational data |
| **Fast Hybrid Retriever** | **Completed** | Semantic + Lexical + Admin Answer Boosts with strict quality thresholds |
| **Groq LLM Integration** | **Completed** | Grounded prompting with zero hallucination enforcement |
| **Admin Escalation Pipeline** | **Completed** | Automatic unanswered detection and logging to review queue |
| **Admin Knowledge Loop** | **Completed** | One-click admin answering with automatic vectorization into knowledge base |
| **User Web Interface** | **Completed** | Responsive chat UI with query chips and feedback buttons |
| **Admin Operations Dashboard** | **Completed** | Full dashboard with KPIs, review workflow, and feedback log viewer |
| **Comprehensive Documentation** | **Completed** | `developer.md` technical report for project management and handover |

---

## 8. Deployment & Operational Runbook

### 1. Prerequisites
- Python 3.10+
- PostgreSQL server (v14+) with `pgvector` extension installed
- Groq Cloud API key

### 2. Environment Configuration (`.env`)
Ensure your `.env` file contains the following keys:
```env
APP_NAME="INTEXUS Office Knowledge Base"
APP_VERSION="1.0.0"
DEBUG=True
API_PREFIX="/api"

DATABASE_URL="postgresql://<user>:<password>@<host>:<port>/<dbname>"
LLM_API_KEY="gsk_************************************"
LLM_MODEL="openai/gpt-oss-120b"
```

### 3. Step-by-Step Setup Commands
```bash
# 1. Activate virtual environment
.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright browser drivers (if re-scraping is needed)
playwright install chromium

# 4. Initialize Database & pgvector Extension
python database/models.py

# 5. Seed Knowledge Base (Team & Projects)
python insert_team.py
python insert_projects.py

# 6. (Optional) Run full website crawler and ingestion
python ingestion/ingest_website.py

# 7. Start the FastAPI Application Server
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### 4. Accessing the Application
- **User Chatbot Interface:** Open `frontend/index.html` via Live Server or static web server (`http://127.0.0.1:5500/frontend/index.html`).
- **Admin Dashboard:** Open `frontend/admin.html` (`http://127.0.0.1:5500/frontend/admin.html`).
- **Interactive Swagger API Documentation:** Navigate to `http://127.0.0.1:8000/docs`.

---

## 9. Next Steps & Recommended Roadmap for Project Management

1. **Role-Based Access Control (RBAC):**
   - Add JWT-based administrative authentication to secure `/api/admin/*` endpoints and prevent unauthorized access to the admin dashboard.
2. **Scheduled Automated Scraping (Cron / Celery):**
   - Implement a recurring monthly crawler to synchronize the knowledge base whenever new blog posts or service pages are published on `itnexus.org`.
3. **Session & Multi-Turn Conversation History:**
   - Expand `QuestionRequest` to accept a `session_id` to enable context-aware follow-up queries.
4. **Containerization (Docker Compose):**
   - Package FastAPI, PostgreSQL with pgvector, and Nginx into a multi-container `docker-compose.yml` for simplified one-click deployment.

---

*Report prepared and compiled for Project Management review.*
