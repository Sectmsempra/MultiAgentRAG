# Multi-Agent RAG System

A domain-agnostic multi-agent Retrieval-Augmented Generation platform that combines three knowledge sources — **document PDFs**, **a structured SQL database**, and **live web search** — into single grounded answers with citations.

Currently configured for a **medical use case** (MedCore Health synthetic data), but the architecture works for **any domain** by simply swapping data sources. The three agents (PDF, SQL, Web) are completely generic and work on any content.

---

## What Problem It Solves

In any organization, knowledge is fragmented:
- **Documents** (PDFs): policies, guidelines, manuals, research papers
- **Structured records** (databases): customers, patients, transactions, inventory
- **Live web**: news, research updates, regulatory changes, market data

A traditional single-source RAG system can only search one at a time. You'd need three separate queries to check all sources.

**This system queries all three simultaneously** and combines results using cross-encoder reranking and self-correction, giving you one grounded answer with source attribution.

---

## Domain-Agnostic by Design

The three agents are **completely generic**:
- **PDF Agent**: Works on any document (reports, guidelines, contracts, manuals)
- **SQL Agent**: Converts natural language to SQL for any schema (patients, customers, inventory, employees)
- **Web Agent**: Searches any topic via Tavily API

**Swap the data sources to build different assistants:**

| Domain | PDF Source | SQL Database | Web Search | Example Query |
|--------|------------|--------------|------------|---------------|
| **Medical** (current) | Clinical guidelines | Patient records | PubMed, FDA updates | "What's our metformin protocol and who's on it?" |
| **Finance** | Company policies | Transaction ledger | Stock news, SEC filings | "What's our expense policy for travel over $5000?" |
| **Legal** | Contract templates | Case history | Recent case law | "Show me breach of contract cases from Q4" |
| **HR** | Employee handbook | Personnel database | Labor law updates | "What's our remote work policy and who's currently remote?" |

---

## Sample Questions (Medical Configuration)

The system is currently configured with MedCore Health synthetic medical data. Here's what each type of query demonstrates:

| Query | Sources Used | Demonstrates |
|-------|--------------|--------------|
| "What is the metformin dosing protocol for Type 2 diabetes?" | **PDF only** | Clinical guideline retrieval |
| "Which patients are currently on Metformin?" | **SQL only** | Natural language → SQL query |
| "What are the latest FDA updates on hypertension medication?" | **Web only** | Live search for recent information |
| "What does our protocol say about metformin and which patients are on it?" | **PDF + SQL combined** | **Multi-source synthesis** (showcase) |
| "Summarize our diabetes guidelines and any recent research updates" | **PDF + Web combined** | Guidelines + latest research |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          User Query                                 │
└───────────────────────────────┬─────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────┐
│               LangGraph Orchestrator (StateGraph)                     │
│         Routes query to all 3 agents (sequential execution)           │
└───────────────────────────────┬───────────────────────────────────────┘
                                ↓
            ┌───────────────────┴───────────────────┐
            ↓                   ↓                   ↓
    ┌───────────────┐   ┌───────────────┐   ┌───────────────┐
    │  PDF Agent    │   │  SQL Agent    │   │  Web Agent    │
    │  (FAISS)      │   │  (SQLite)     │   │  (Tavily)     │
    │               │   │               │   │               │
    │ Retrieves     │   │ Converts NL   │   │ Searches live │
    │ top-k chunks  │   │ to SQL query  │   │ medical info  │
    └───────┬───────┘   └───────┬───────┘   └───────┬───────┘
            │                   │                   │
            └───────────────────┼───────────────────┘
                                ↓
            ┌─────────────────────────────────────────┐
            │   Cross-Encoder Reranker                │
            │   • Guaranteed 1 chunk from PDF         │
            │   • Guaranteed 1 chunk from SQL         │
            │   • Guaranteed 1 chunk from Web         │
            │   • Best remaining chunk (any source)   │
            └─────────────────┬───────────────────────┘
                              ↓
            ┌─────────────────────────────────────────┐
            │   Answer Generator                      │
            │   (Llama 3.1-8B via Groq)               │
            │   Synthesizes context into answer       │
            └─────────────────┬───────────────────────┘
                              ↓
            ┌─────────────────────────────────────────┐
            │   Self-Correction Node                  │
            │   • Validates grounding (word overlap)  │
            │   • Retries if hallucinating (max 2x)   │
            │   • Loops back to reranker if needed    │
            └─────────────────┬───────────────────────┘
                              ↓
            ┌─────────────────────────────────────────┐
            │   Final Answer with Citations           │
            └─────────────────────────────────────────┘
```

### Three Agents

1. **PDF Agent** (`agents/pdf_agent.py`)
   - Chunks documents, embeds with HuggingFace `all-MiniLM-L6-v2` (local)
   - Stores in FAISS vector index (local, no external service)
   - Retrieves top-k relevant chunks per query

2. **SQL Agent** (`agents/sql_agent.py`)
   - Powered by LangChain SQL Agent + Groq Llama 3.3-70B
   - Custom prefix with schema and data format guidance → writes correct queries on first attempt
   - Handles comma-separated values with `LIKE` queries
   - Max 8 iterations, 30s timeout

3. **Web Agent** (`agents/web_agent.py`)
   - Searches via Tavily API (configurable max results)
   - Returns structured results: title, URL, content
   - Domain-agnostic — searches any topic

### Key Features

✅ **Guaranteed Source Coverage in Reranking**
The cross-encoder reranker (`utils/reranker.py`) uses **guaranteed slot allocation**: it picks the best chunk from each source (PDF, SQL, Web) before adding any additional chunks. This prevents source bias — all three knowledge bases are always represented in the final context.

✅ **Self-Correction Loop with Grounding Validation**
The `self_correction_node` (`graph/state_graph.py`) checks if the generated answer is grounded in the retrieved context using word overlap analysis (20% threshold). If the answer appears to hallucinate, it retries up to 2 times by looping back to the reranker.

✅ **Fully Free/Local Stack ($0 Cost)**
- Embeddings: HuggingFace (local)
- Reranking: sentence-transformers (local)
- Vector store: FAISS (local)
- Database: SQLite (local)
- LLM: Groq (free tier, 30 req/min)

**Can run air-gapped for data privacy** — only the LLM and web search require internet. For fully offline deployments, swap Groq with a local Ollama instance.

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Orchestration** | LangGraph, LangChain |
| **LLM** | Groq — `llama-3.1-8b-instant` (answer generation), `llama-3.3-70b-versatile` (SQL agent) |
| **Embeddings** | HuggingFace `all-MiniLM-L6-v2` (local, no API) |
| **Reranking** | sentence-transformers `cross-encoder/ms-marco-MiniLM-L-6-v2` (local) |
| **Vector Store** | FAISS (local, no Pinecone/Weaviate) |
| **Database** | SQLite |
| **Web Search** | Tavily API |
| **Backend** | FastAPI + Uvicorn |
| **Frontend** | Streamlit |
| **Containerization** | Docker Compose (optional) |

---

## Current Demo Data (Medical Domain)

The system ships with **MedCore Health** synthetic data (fictional hospital, all synthetic):

### 1. PDF: Clinical Guidelines
- **File:** `data/pdf/medcore_clinical_guidelines.pdf`
- **Content:** Diabetes management, hypertension protocols, medication guidelines, discharge procedures
- **Pages:** 20+ pages
- **Generated by:** `scripts/generate_pdf.py`

### 2. SQLite: Patient Records
- **File:** `data/db/patients.db`
- **Schema:**
  ```sql
  CREATE TABLE patients (
      patient_id TEXT PRIMARY KEY,
      name TEXT NOT NULL,
      age INTEGER NOT NULL,
      diagnosis TEXT NOT NULL,      -- Comma-separated, capitalized (e.g., "Type 2 Diabetes Mellitus, Hypertension")
      medication TEXT NOT NULL,     -- Comma-separated, capitalized (e.g., "Metformin, Lisinopril")
      dosage TEXT NOT NULL,
      last_visit TEXT NOT NULL,
      doctor TEXT NOT NULL,
      risk_level TEXT NOT NULL      -- 'low', 'medium', 'high'
  );
  ```
- **Records:** 20 synthetic patients (P001–P020)
- **Generated by:** `scripts/populate_db.py`

### 3. Web: Live Medical Research
- **Source:** Tavily API (real-time search)
- **Queries:** PubMed, FDA updates, clinical trials, health news

---

## Running Locally

### Prerequisites

You need **free API keys** from:
- **Groq**: [console.groq.com](https://console.groq.com/) (free tier: 30 req/min)
- **Tavily**: [tavily.com](https://tavily.com/) (free tier: 1000 searches/month)

### Installation Steps

1. **Clone and install dependencies**
   ```bash
   git clone <your-repo-url>
   cd MultiAgentRAG
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Create `.env` file**
   ```bash
   cat > .env << EOF
   GROQ_API_KEY=your_groq_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here
   EOF
   ```

3. **Generate demo data** (if not already present)
   ```bash
   python3 scripts/generate_pdf.py    # Creates data/pdf/medcore_clinical_guidelines.pdf
   python3 scripts/populate_db.py     # Creates data/db/patients.db with 20 patients
   ```

   The FAISS index (`data/embeddings/faiss_index/`) will be created automatically on first run.

4. **Start backend** (Terminal 1)
   ```bash
   source .venv/bin/activate
   uvicorn backend.api.main:app --host 0.0.0.0 --port 8000
   ```

5. **Start frontend** (Terminal 2)
   ```bash
   source .venv/bin/activate
   streamlit run frontend/app.py
   ```

6. **Access the application**
   - Frontend: [http://localhost:8501](http://localhost:8501)
   - Backend API: [http://localhost:8000](http://localhost:8000)
   - API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Project Structure

```
MultiAgentRAG/
├── agents/
│   ├── pdf_agent.py         # FAISS-based document retrieval
│   ├── sql_agent.py         # LangChain SQL agent with custom prefix
│   └── web_agent.py         # Tavily web search
│
├── graph/
│   └── state_graph.py       # LangGraph StateGraph with self-correction loop
│
├── utils/
│   └── reranker.py          # Cross-encoder with guaranteed slot allocation
│
├── data/
│   ├── pdf/
│   │   └── medcore_clinical_guidelines.pdf   (generated)
│   ├── db/
│   │   └── patients.db                       (generated)
│   └── embeddings/
│       └── faiss_index/                      (auto-created on first run)
│
├── scripts/
│   ├── generate_pdf.py      # Creates synthetic clinical guidelines PDF
│   └── populate_db.py       # Populates SQLite with 20 synthetic patients
│
├── backend/
│   └── api/
│       └── main.py          # FastAPI REST API
│
├── frontend/
│   └── app.py               # Streamlit web UI
│
├── .env                      # API keys (create from instructions above)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## API Usage

### `POST /query`

**Request:**
```json
{
  "query": "What is the metformin dosing protocol and which patients are on it?"
}
```

**Response:**
```json
{
  "query": "What is the metformin dosing protocol and which patients are on it?",
  "answer": "According to MedCore Health clinical guidelines, metformin dosing typically starts at 500mg once daily and is titrated up to 1000mg twice daily based on response. Currently, 11 patients are on metformin: William Taylor (P001), Mary Miller (P002), Linda Brown (P003)...",
  "sources_used": ["pdf", "sql"],
  "reranked_context": "Top 4 most relevant chunks (guaranteed source coverage):\n[Chunk 1 - Source: PDF]...",
  "retry_count": 0,
  "is_grounded": true,
  "processing_time": 3.2
}
```

### `GET /health`

Health check endpoint. Returns `{"status": "healthy"}`.

---

## Testing Individual Components

**PDF Agent:**
```bash
python agents/pdf_agent.py
```

**SQL Agent:**
```bash
python agents/sql_agent.py
```

**Web Agent:**
```bash
python agents/web_agent.py
```

**Full graph:**
```bash
python graph/state_graph.py
```

---

## Roadmap

- [ ] **Config-driven domain switching**: YAML config file to swap PDF, database, and web sources without code changes
- [ ] **Auto schema detection**: Inspect any database and generate SQL agent prefix automatically
- [ ] **Configurable web source restrictions**: Limit Tavily search to specific domains (e.g., only `.gov` or `.edu`)
- [ ] **Agent routing logic**: Route queries to only relevant agents (e.g., skip SQL if query is purely conceptual)
- [ ] **Streaming responses**: Stream LLM output token-by-token to frontend
- [ ] **Multi-document support**: Index multiple PDFs with source attribution
- [ ] **Conversation memory**: Multi-turn conversations with context
- [ ] **LangSmith/Langfuse integration**: Observability and tracing

---

## Configuration

### Agent Settings

Edit agent files directly or pass parameters:

**PDF Agent** (`agents/pdf_agent.py`):
```python
top_k = 5           # Number of chunks to retrieve
chunk_size = 1000   # Characters per chunk
```

**SQL Agent** (`agents/sql_agent.py`):
```python
max_iterations = 8           # Max query refinement attempts
max_execution_time = 30      # Query timeout (seconds)
temperature = 0              # Deterministic SQL generation
```

**Web Agent** (`agents/web_agent.py`):
```python
max_results = 3     # Number of search results
```

**Reranker** (`utils/reranker.py`):
```python
model = "cross-encoder/ms-marco-MiniLM-L-6-v2"
guaranteed_slots = 3   # One per source (PDF, SQL, Web)
additional_slots = 1   # Best remaining chunk
```

---

## Adapting to Other Domains

To build a **Finance assistant**, **Legal assistant**, or **HR assistant**:

1. **Swap PDF**: Replace `data/pdf/medcore_clinical_guidelines.pdf` with your domain's documents
   - Finance: Company policies, investment guidelines
   - Legal: Contract templates, legal precedents
   - HR: Employee handbook, benefits documentation

2. **Swap database**: Replace `data/db/patients.db` with your domain's database
   - Finance: `transactions.db` (customer_id, amount, date, category)
   - Legal: `cases.db` (case_id, client, status, filed_date)
   - HR: `employees.db` (emp_id, name, department, hire_date)

3. **Update SQL agent prefix**: Edit `agents/sql_agent.py` line 48-58 to describe your new schema

4. **Web search works automatically**: Tavily adapts to any query domain

5. **Regenerate embeddings**: Delete `data/embeddings/faiss_index/` and restart — the PDF agent will re-index your new documents

---

## Troubleshooting

**1. `ModuleNotFoundError: No module named 'dotenv'`**
```bash
pip install python-dotenv
```

**2. FAISS index not found**
- Delete `data/embeddings/faiss_index/` and restart
- Index is auto-generated on first run

**3. SQL agent max iterations exceeded**
- Check your database schema matches the format described in the agent prefix
- Increase `max_iterations` in `agents/sql_agent.py:66` if needed

**4. API key errors**
```bash
# Verify .env file exists
cat .env

# Test keys are loaded
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GROQ_API_KEY'))"
```

**5. Streamlit "Connection error"**
- Ensure backend is running on port 8000
- Check backend logs for errors

---

## License

MIT License

---

## Acknowledgments

Built with:
- **LangChain** and **LangGraph** for agent orchestration
- **Groq** for ultra-fast LLM inference
- **Tavily** for web search API
- **HuggingFace** for embeddings and reranking models
- **FAISS** for efficient vector similarity search

---

**Questions?** Open an issue on GitHub.
