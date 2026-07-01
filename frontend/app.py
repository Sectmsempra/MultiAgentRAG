"""
Streamlit Frontend for MedCore Health Multi-Agent RAG System
"""
import streamlit as st
import requests
import time

# Configure page
st.set_page_config(
    page_title="MedCore Health - Medical Knowledge Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for medical theme
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .status-connected {
        color: #10b981;
        font-weight: bold;
    }
    .status-disconnected {
        color: #ef4444;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f8fafc;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    .source-badge-pdf {
        background-color: #3b82f6;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        margin-right: 0.5rem;
        display: inline-block;
    }
    .source-badge-sql {
        background-color: #10b981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        margin-right: 0.5rem;
        display: inline-block;
    }
    .source-badge-web {
        background-color: #f59e0b;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        margin-right: 0.5rem;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

# API configuration
API_BASE_URL = "http://localhost:8000"

# ===== HELPER FUNCTIONS =====

def check_api_health():
    """Check if the FastAPI backend is healthy"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def query_api(query_text):
    """Send query to FastAPI backend"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/query",
            json={"query": query_text},
            timeout=300  # 5 minutes timeout for long queries
        )
        if response.status_code == 200:
            return response.json(), None
        else:
            return None, f"Error {response.status_code}: {response.text}"
    except requests.exceptions.ConnectionError:
        return None, "Cannot connect to API. Please ensure the FastAPI server is running at http://localhost:8000"
    except requests.exceptions.Timeout:
        return None, "Request timed out. The query took too long to process."
    except Exception as e:
        return None, f"Error: {str(e)}"

def render_source_badges(sources):
    """Render colored badges for sources"""
    badge_html = ""
    for source in sources:
        if source.lower() == "pdf":
            badge_html += '<span class="source-badge-pdf">📄 PDF</span>'
        elif source.lower() == "sql":
            badge_html += '<span class="source-badge-sql">🗄️ SQL</span>'
        elif source.lower() == "web":
            badge_html += '<span class="source-badge-web">🌐 Web</span>'
    return badge_html

# ===== HEADER SECTION =====

st.markdown("""
<div class="main-header">
    <h1>🏥 MedCore Health — Medical Knowledge Assistant</h1>
    <p style="font-size: 1.1rem; margin-top: 0.5rem;">
        Powered by Multi-Agent RAG | PDF + SQL + Web
    </p>
</div>
""", unsafe_allow_html=True)

# API Status indicator
api_status = check_api_health()
if api_status:
    st.markdown('<p class="status-connected">✅ API Connected</p>', unsafe_allow_html=True)
else:
    st.markdown('<p class="status-disconnected">❌ API Disconnected - Please start the FastAPI server</p>', unsafe_allow_html=True)

st.markdown("---")

# ===== QUERY SECTION =====

st.subheader("💬 Ask a Medical Question")

# Text input
query = st.text_area(
    "Enter your question:",
    placeholder="Ask a medical question...",
    height=100,
    label_visibility="collapsed"
)

# Submit button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    submit_button = st.button("🔍 Submit Query", type="primary", use_container_width=True)

st.markdown("---")

# Example queries
st.markdown("**📋 Example Queries:**")
example_queries = [
    "What is the metformin dosing protocol for Type 2 diabetes?",
    "Which high-risk patients are due for a follow-up?",
    "What are the latest FDA updates on hypertension medication?",
    "What does our protocol say about metformin and which patients are on it?",
    "Summarize our diabetes guidelines and recent research updates"
]

# Create 5 columns for example buttons
cols = st.columns(5)
for i, example_query in enumerate(example_queries):
    with cols[i]:
        if st.button(f"Example {i+1}", key=f"example_{i}", use_container_width=True):
            query = example_query
            submit_button = True

# Display selected example query
if query and query in example_queries:
    st.info(f"**Selected:** {query}")

st.markdown("---")

# ===== RESULTS SECTION =====

# Process query when submit is clicked or example is selected
if submit_button and query:
    if not api_status:
        st.error("⚠️ Cannot submit query: API is not connected. Please start the FastAPI server with: `uvicorn backend.api.main:app --reload --port 8000`")
    else:
        with st.spinner("🔄 Processing your query through multi-agent RAG system..."):
            result, error = query_api(query)

        if error:
            st.error(f"❌ {error}")
        else:
            st.success("✅ Query processed successfully!")

            # Display answer
            st.markdown("### 📝 Answer")
            st.markdown(result["answer"])

            st.markdown("---")

            # Metrics cards in 3 columns
            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.metric(
                    label="📚 Sources Used",
                    value=len(result["sources_used"]),
                    help="Number of agents that contributed to the answer"
                )
                # Display source badges
                st.markdown(render_source_badges(result["sources_used"]), unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.metric(
                    label="⏱️ Processing Time",
                    value=f"{result['processing_time_seconds']}s",
                    help="Total time to process the query"
                )
                st.markdown('</div>', unsafe_allow_html=True)

            with col3:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                grounding_status = "✅ Grounded" if result["is_grounded"] else "⚠️ Not Grounded"
                st.metric(
                    label="🎯 Grounding Status",
                    value=grounding_status,
                    help="Whether the answer is grounded in retrieved context"
                )
                st.caption(f"Retry count: {result['retry_count']}")
                st.markdown('</div>', unsafe_allow_html=True)

            st.markdown("---")

            # Expandable section for reranked context
            with st.expander("🔍 View Reranked Context (Top Chunks with Relevance Scores)"):
                st.markdown("**Cross-Encoder Reranked Results:**")
                st.text(result["reranked_context"])

            st.markdown("---")

            # Additional metadata
            with st.expander("📊 Technical Details"):
                st.json({
                    "sources_used": result["sources_used"],
                    "retry_count": result["retry_count"],
                    "is_grounded": result["is_grounded"],
                    "processing_time_seconds": result["processing_time_seconds"],
                    "context_length": len(result["reranked_context"])
                })

elif submit_button and not query:
    st.warning("⚠️ Please enter a question before submitting.")

# ===== FOOTER =====
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; font-size: 0.875rem;">
    <p>MedCore Health Medical Knowledge Assistant v1.0.0</p>
    <p>Multi-Agent RAG System | PDF Agent + SQL Agent + Web Agent + Cross-Encoder Reranking</p>
</div>
""", unsafe_allow_html=True)
