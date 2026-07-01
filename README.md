# MedCore Health - Medical Multi-Agent RAG System

A multi-agent RAG (Retrieval-Augmented Generation) system for medical knowledge assistance, built with LangGraph, LangChain, and OpenAI.

## Tech Stack

- **Python**: 3.11
- **Orchestration**: LangGraph, LangChain
- **LLM**: OpenAI GPT-4o-mini
- **Vector Store**: FAISS
- **Database**: SQLite
- **Search**: Tavily API
- **Re-ranking**: sentence-transformers cross-encoder
- **Backend**: FastAPI
- **Frontend**: Streamlit
- **Deployment**: Docker Compose

## Architecture

### Multi-Agent System
1. **PDF Agent**: Processes clinical guidelines (PDF) → chunks → FAISS embeddings → retrieval
2. **SQL Agent**: Natural language → SQL queries → patient records from SQLite
3. **Web Agent**: Searches latest medical research/news via Tavily API

### Pipeline
- LangGraph StateGraph orchestrates all agents
- Cross-encoder re-ranker (sentence-transformers) for result refinement
- Self-correction node: validates grounding, loops back if hallucinating
- Answer generator: GPT-4o-mini with top-k re-ranked context

## Project Structure

```
MultiAgentRAG/
├── .env                      # API keys (OPENAI_API_KEY, TAVILY_API_KEY)
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── backend/                # FastAPI backend
│   ├── __init__.py
│   ├── main.py            # FastAPI app entry point
│   └── api/               # API routes
│       └── __init__.py
├── agents/                 # Multi-agent system
│   ├── __init__.py
│   ├── pdf_agent.py       # Clinical guidelines PDF retrieval
│   ├── sql_agent.py       # Patient database queries
│   ├── web_agent.py       # Tavily medical research search
│   └── orchestrator.py    # LangGraph StateGraph
├── data/                   # Data storage
│   ├── pdf/               # Clinical guidelines PDFs
│   ├── db/                # SQLite patient database
│   └── embeddings/        # FAISS vector indices
├── frontend/              # Streamlit UI
│   ├── __init__.py
│   └── app.py            # Streamlit app
├── utils/                 # Utilities
│   ├── __init__.py
│   ├── reranker.py       # Cross-encoder re-ranking
│   └── embeddings.py     # Embedding utilities
└── tests/                # Test suite
    └── __init__.py
```

## Domain

**MedCore Health** - A fictional hospital system providing:
- Clinical guidelines for diabetes, hypertension, medications, discharge procedures
- Patient records management
- Access to latest medical research

## Data Sources

1. **PDF**: MedCore Health clinical guidelines (generated)
2. **SQLite**: 20 anonymized patient records with:
   - patient_id, name, age, diagnosis, medication, dosage, last_visit, doctor, risk_level
3. **Web**: Live medical research via Tavily API

## Setup

1. Ensure `.env` file contains:
   ```
   OPENAI_API_KEY=your_key_here
   TAVILY_API_KEY=your_key_here
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. (Setup steps to be added as we build)

## Development Status

🚧 **In Progress** - Building step by step
