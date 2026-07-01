"""
LangGraph State Graph: Orchestrates PDF, SQL, and Web agents with self-correction
"""
import os
from typing import TypedDict, List, Annotated
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
import operator

# Import our agents
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.pdf_agent import PDFAgent
from agents.sql_agent import SQLAgent
from agents.web_agent import WebAgent
from utils.reranker import CrossEncoderReranker

# Load environment variables
load_dotenv()


class AgentState(TypedDict):
    """State object for the multi-agent RAG system"""
    query: str  # User's question
    pdf_results: str  # Output from PDF agent
    sql_results: str  # Output from SQL agent
    web_results: str  # Output from web agent
    reranked_context: str  # Output from reranker
    final_answer: str  # Generated answer
    sources_used: List[str]  # Which agents contributed
    retry_count: int  # For self-correction loop, max 2
    is_grounded: bool  # Did self-correction pass?


# Initialize agents (reused across graph invocations)
pdf_agent = None
sql_agent = None
web_agent = None
reranker = None
llm = None


def initialize_agents():
    """Initialize all agents and LLM"""
    global pdf_agent, sql_agent, web_agent, reranker, llm

    if pdf_agent is None:
        print("Initializing agents...")

        # Verify Groq API key
        if not os.getenv("GROQ_API_KEY"):
            raise ValueError("GROQ_API_KEY not found in environment variables")

        pdf_agent = PDFAgent()
        sql_agent = SQLAgent()
        web_agent = WebAgent(max_results=3)
        reranker = CrossEncoderReranker()
        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
        print("✓ All agents initialized")


# ===== GRAPH NODES =====

def route_query(state: AgentState) -> AgentState:
    """
    Orchestrator node - determines which agents to activate
    For now, always activates all 3 agents
    """
    print(f"\n🔀 Routing query: {state['query']}")

    # Always use all three agents for now
    state["sources_used"] = ["pdf", "sql", "web"]
    state["retry_count"] = 0
    state["is_grounded"] = False

    print(f"  → Activating agents: {', '.join(state['sources_used'])}")

    return state


def pdf_retrieval_node(state: AgentState) -> AgentState:
    """
    Retrieve relevant information from clinical guidelines PDF
    """
    print("\n📄 PDF Agent: Retrieving from clinical guidelines...")

    try:
        results = pdf_agent.retrieve_as_string(state["query"], top_k=5)
        state["pdf_results"] = results
        print("  ✓ PDF retrieval complete")
    except Exception as e:
        print(f"  ✗ PDF retrieval failed: {e}")
        state["pdf_results"] = f"Error retrieving PDF results: {str(e)}"

    return state


def sql_retrieval_node(state: AgentState) -> AgentState:
    """
    Query patient database using natural language
    """
    print("\n🗄️  SQL Agent: Querying patient database...")

    try:
        results = sql_agent.query(state["query"])
        state["sql_results"] = results
        print("  ✓ SQL query complete")
    except Exception as e:
        print(f"  ✗ SQL query failed: {e}")
        state["sql_results"] = f"Error querying database: {str(e)}"

    return state


def web_search_node(state: AgentState) -> AgentState:
    """
    Search web for latest medical research and news
    """
    print("\n🌐 Web Agent: Searching latest medical research...")

    try:
        results = web_agent.search_as_string(state["query"], max_results=3)
        state["web_results"] = results
        print("  ✓ Web search complete")
    except Exception as e:
        print(f"  ✗ Web search failed: {e}")
        state["web_results"] = f"Error during web search: {str(e)}"

    return state


def rerank_node(state: AgentState) -> AgentState:
    """
    Re-rank with guaranteed slot allocation - ensures all sources are represented
    """
    print("\n🔄 Reranking with guaranteed source coverage...")

    query = state["query"]

    # Tag each chunk with its source before mixing
    pdf_chunks = []
    sql_chunks = []
    web_chunks = []

    # Split PDF results into chunks
    if state.get("pdf_results"):
        chunks = [c.strip() for c in state["pdf_results"].split("\n\n") if len(c.strip()) > 50]
        pdf_chunks = chunks
        print(f"  → PDF: {len(pdf_chunks)} chunks")

    # Keep SQL results as ONE chunk - don't split it
    if state.get("sql_results"):
        sql_chunks = [state["sql_results"]]  # entire SQL result = one chunk
        print(f"  → SQL: {len(sql_chunks)} chunk (kept whole)")

    # Split web results by separator
    if state.get("web_results"):
        chunks = [c.strip() for c in state["web_results"].split("-" * 80) if len(c.strip()) > 50]
        web_chunks = chunks
        print(f"  → Web: {len(web_chunks)} chunks")

    guaranteed = []
    sources_in_context = []

    # Guaranteed slot: best chunk from PDF
    if pdf_chunks:
        best = reranker.rerank(query, pdf_chunks, top_k=1)
        if best:
            guaranteed.append(best[0]["document"])
            sources_in_context.append("pdf")

    # Guaranteed slot: best chunk from SQL (usually just one chunk anyway)
    if sql_chunks:
        best = reranker.rerank(query, sql_chunks, top_k=1)
        if best:
            guaranteed.append(best[0]["document"])
            sources_in_context.append("sql")

    # Guaranteed slot: best chunk from Web
    if web_chunks:
        best = reranker.rerank(query, web_chunks, top_k=1)
        if best:
            guaranteed.append(best[0]["document"])
            sources_in_context.append("web")

    # 4th slot: best remaining chunk from all sources combined
    all_remaining = [c for c in pdf_chunks + web_chunks if c not in guaranteed]
    if all_remaining:
        best = reranker.rerank(query, all_remaining, top_k=1)
        if best:
            guaranteed.append(best[0]["document"])

    # Format final context
    context = f"Top {len(guaranteed)} most relevant chunks (guaranteed source coverage):\n\n"
    for i, chunk in enumerate(guaranteed, 1):
        source_label = sources_in_context[i-1] if i <= len(sources_in_context) else "additional"
        context += f"[Chunk {i} - Source: {source_label.upper()}]\n{chunk}\n\n"

    print(f"  ✓ Guaranteed slots: {sources_in_context}")
    print(f"  ✓ Final context: {len(context)} chars")

    state["reranked_context"] = context
    return state


def generate_answer_node(state: AgentState) -> AgentState:
    """
    Generate final answer using Groq Llama 3.1 with retrieved context
    """
    print("\n🤖 Generating answer with Groq Llama 3.1-8B...")

    # Build prompt
    system_prompt = """You are a medical knowledge assistant for MedCore Health hospital.
Use the provided context from clinical guidelines, patient database, and web research to answer the user's question.

IMPORTANT:
- Only use information from the provided context
- If the context doesn't contain enough information, say so
- Cite which source(s) you used (clinical guidelines, patient database, or web research)
- Be concise but thorough
- Use medical terminology appropriately"""

    user_prompt = f"""Context from our knowledge sources:

{state['reranked_context']}

---

User Question: {state['query']}

Please provide a comprehensive answer based on the context above."""

    try:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        response = llm.invoke(messages)
        state["final_answer"] = response.content
        print(f"  ✓ Answer generated ({len(state['final_answer'])} chars)")

    except Exception as e:
        print(f"  ✗ Answer generation failed: {e}")
        state["final_answer"] = f"Error generating answer: {str(e)}"

    return state


def self_correction_node(state: AgentState) -> AgentState:
    """
    Self-correction: Check if answer is grounded in the retrieved context
    Simple implementation: checks if key terms from context appear in answer
    """
    print("\n✅ Self-correction: Checking if answer is grounded...")

    # Extract some key terms from context (simple word overlap check)
    context_words = set(state["reranked_context"].lower().split())
    answer_words = set(state["final_answer"].lower().split())

    # Remove common stop words for better checking
    stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
                  "of", "with", "from", "by", "as", "is", "was", "are", "were", "be",
                  "been", "being", "have", "has", "had", "do", "does", "did", "will",
                  "would", "could", "should", "may", "might", "can", "this", "that",
                  "these", "those", "i", "you", "he", "she", "it", "we", "they"}

    context_words -= stop_words
    answer_words -= stop_words

    # Check overlap - if at least 20% of answer words appear in context, consider it grounded
    if len(answer_words) > 0:
        overlap = len(context_words.intersection(answer_words))
        overlap_ratio = overlap / len(answer_words)

        if overlap_ratio >= 0.2 or state["retry_count"] >= 2:
            state["is_grounded"] = True
            print(f"  ✓ Answer is grounded (overlap: {overlap_ratio:.1%}) or max retries reached")
        else:
            state["is_grounded"] = False
            state["retry_count"] += 1
            print(f"  ✗ Answer may be hallucinating (overlap: {overlap_ratio:.1%})")
            print(f"  ↻ Retry {state['retry_count']}/2")
    else:
        state["is_grounded"] = True  # Empty answer, don't retry

    return state


def should_retry(state: AgentState) -> str:
    """
    Conditional edge: determine if we should retry or finish
    """
    if state["is_grounded"] or state["retry_count"] >= 2:
        return "end"
    else:
        return "retry"


# ===== BUILD GRAPH =====

def build_graph() -> StateGraph:
    """
    Build and compile the LangGraph state graph
    """
    print("\n🏗️  Building LangGraph state graph...")

    # Initialize agents
    initialize_agents()

    # Create graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("route_query", route_query)
    workflow.add_node("pdf_retrieval", pdf_retrieval_node)
    workflow.add_node("sql_retrieval", sql_retrieval_node)
    workflow.add_node("web_search", web_search_node)
    workflow.add_node("rerank", rerank_node)
    workflow.add_node("generate_answer", generate_answer_node)
    workflow.add_node("self_correction", self_correction_node)

    # Add edges - Sequential execution to avoid concurrent updates
    # START → route_query
    workflow.add_edge(START, "route_query")

    # route_query → pdf_retrieval → sql_retrieval → web_search → rerank (sequential)
    workflow.add_edge("route_query", "pdf_retrieval")
    workflow.add_edge("pdf_retrieval", "sql_retrieval")
    workflow.add_edge("sql_retrieval", "web_search")
    workflow.add_edge("web_search", "rerank")

    # rerank → generate_answer
    workflow.add_edge("rerank", "generate_answer")

    # generate_answer → self_correction
    workflow.add_edge("generate_answer", "self_correction")

    # self_correction → conditional (END or retry to rerank)
    workflow.add_conditional_edges(
        "self_correction",
        should_retry,
        {
            "end": END,
            "retry": "rerank"
        }
    )

    print("✓ Graph structure built")

    # Compile graph
    compiled_graph = workflow.compile()
    print("✓ Graph compiled successfully")

    return compiled_graph


# ===== MAIN EXECUTION FUNCTION =====

def run_graph(query: str) -> AgentState:
    """
    Run the compiled graph with a user query

    Args:
        query: User's question

    Returns:
        Final state with answer and all intermediate results
    """
    print("\n" + "=" * 80)
    print(f"🚀 STARTING MULTI-AGENT RAG SYSTEM")
    print("=" * 80)

    # Build and compile graph
    graph = build_graph()

    # Initialize state
    initial_state: AgentState = {
        "query": query,
        "pdf_results": "",
        "sql_results": "",
        "web_results": "",
        "reranked_context": "",
        "final_answer": "",
        "sources_used": [],
        "retry_count": 0,
        "is_grounded": False
    }

    # Run graph
    print(f"\n📝 Query: {query}\n")
    final_state = graph.invoke(initial_state)

    print("\n" + "=" * 80)
    print("✅ GRAPH EXECUTION COMPLETE")
    print("=" * 80)

    return final_state


def test_graph():
    """Test the graph with a sample query"""
    print("Testing LangGraph State Graph...")
    print("=" * 80)

    # Test query that requires both PDF and SQL agents
    query = "What is the metformin dosing protocol and which patients are currently on it?"

    try:
        # Run graph
        final_state = run_graph(query)

        # Display results
        print("\n" + "=" * 80)
        print("📊 FINAL RESULTS")
        print("=" * 80)

        print(f"\n🔍 Query: {final_state['query']}")
        print(f"\n📚 Sources Used: {', '.join(final_state['sources_used'])}")
        print(f"\n🔄 Retry Count: {final_state['retry_count']}")
        print(f"\n✅ Is Grounded: {final_state['is_grounded']}")

        print(f"\n💬 FINAL ANSWER:")
        print("-" * 80)
        print(final_state['final_answer'])
        print("-" * 80)

    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_graph()
