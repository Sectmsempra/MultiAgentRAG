"""
FastAPI Backend for MedCore Health Multi-Agent RAG System
"""
import os
import sys
import time
from typing import Dict, Any
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Load environment variables
load_dotenv()

# Import our graph
from graph.state_graph import run_graph

# Create FastAPI app
app = FastAPI(
    title="MedCore Health RAG API",
    version="1.0.0",
    description="Multi-Agent RAG system for medical knowledge assistance using PDF, SQL, and Web agents with cross-encoder reranking"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class QueryRequest(BaseModel):
    """Request model for query endpoint"""
    query: str

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the metformin dosing protocol for Type 2 diabetes?"
            }
        }


class QueryResponse(BaseModel):
    """Response model for query endpoint"""
    answer: str
    sources_used: list[str]
    retry_count: int
    is_grounded: bool
    reranked_context: str
    processing_time_seconds: float

    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Based on the clinical guidelines...",
                "sources_used": ["pdf", "sql", "web"],
                "retry_count": 0,
                "is_grounded": True,
                "reranked_context": "Top 4 most relevant context chunks...",
                "processing_time_seconds": 12.45
            }
        }


class HealthResponse(BaseModel):
    """Response model for health endpoint"""
    status: str
    agents: list[str]
    reranker: str


class InfoResponse(BaseModel):
    """Response model for root endpoint"""
    name: str
    version: str
    description: str
    endpoints: Dict[str, str]


# ===== ENDPOINTS =====

@app.get("/", response_model=InfoResponse)
async def root():
    """
    Get basic API information
    """
    return InfoResponse(
        name="MedCore Health RAG API",
        version="1.0.0",
        description="Multi-Agent RAG system for medical knowledge assistance. Combines PDF clinical guidelines, SQL patient database, and web search with cross-encoder reranking.",
        endpoints={
            "POST /query": "Submit a medical query and get an answer",
            "GET /health": "Check API health status",
            "GET /": "API information"
        }
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """
    Health check endpoint - verify all agents are configured
    """
    # Check environment variables
    required_vars = ["GROQ_API_KEY", "TAVILY_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        raise HTTPException(
            status_code=503,
            detail=f"Service unavailable: Missing environment variables: {', '.join(missing_vars)}"
        )

    return HealthResponse(
        status="healthy",
        agents=["pdf", "sql", "web"],
        reranker="cross-encoder/ms-marco-MiniLM-L-6-v2"
    )


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Process a medical query through the multi-agent RAG system

    This endpoint:
    1. Routes the query to PDF, SQL, and Web agents
    2. Retrieves relevant information from each source
    3. Reranks results using cross-encoder
    4. Generates answer with self-correction
    5. Returns answer with sources and metadata
    """
    if not request.query or not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    # Start timing
    start_time = time.time()

    try:
        # Run the graph
        result = run_graph(request.query)

        # Calculate processing time
        processing_time = time.time() - start_time

        # Return response
        return QueryResponse(
            answer=result["final_answer"],
            sources_used=result["sources_used"],
            retry_count=result["retry_count"],
            is_grounded=result["is_grounded"],
            reranked_context=result["reranked_context"],
            processing_time_seconds=round(processing_time, 2)
        )

    except Exception as e:
        # Calculate processing time even for errors
        processing_time = time.time() - start_time

        # Log error (in production, use proper logging)
        print(f"Error processing query: {str(e)}")

        # Return 500 error with details
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}. Processing time: {processing_time:.2f}s"
        )


# Run with: uvicorn backend.api.main:app --reload --port 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
