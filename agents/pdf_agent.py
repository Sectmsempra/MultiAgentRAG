"""
PDF Agent: Retrieves relevant content from MedCore Health clinical guidelines PDF
using FAISS vector store and HuggingFace embeddings.
"""
import os
from typing import List, Dict
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Load environment variables
load_dotenv()

class PDFAgent:
    """Agent for retrieving information from clinical guidelines PDF"""

    def __init__(
        self,
        pdf_path: str = "data/pdf/medcore_clinical_guidelines.pdf",
        index_path: str = "data/embeddings/faiss_index",
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        """
        Initialize PDF Agent

        Args:
            pdf_path: Path to the clinical guidelines PDF
            index_path: Path to save/load FAISS index
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between chunks
        """
        self.pdf_path = pdf_path
        self.index_path = index_path
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Initialize embeddings (HuggingFace - runs locally, no API key needed)
        print("Loading HuggingFace embeddings model (all-MiniLM-L6-v2)...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

        # Load or create vector store
        self.vector_store = self._load_or_create_index()

    def _load_or_create_index(self) -> FAISS:
        """Load existing FAISS index or create new one from PDF"""

        # Check if index already exists
        if os.path.exists(self.index_path):
            print(f"Loading existing FAISS index from {self.index_path}")
            try:
                vector_store = FAISS.load_local(
                    self.index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                print(f"✓ FAISS index loaded successfully")
                return vector_store
            except Exception as e:
                print(f"Error loading index: {e}. Creating new index...")

        # Create new index from PDF
        print(f"Creating new FAISS index from {self.pdf_path}")

        # Verify PDF exists
        if not os.path.exists(self.pdf_path):
            raise FileNotFoundError(f"PDF file not found: {self.pdf_path}")

        # Load PDF
        loader = PyPDFLoader(self.pdf_path)
        documents = loader.load()
        print(f"  Loaded {len(documents)} pages from PDF")

        # Split documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
        )
        chunks = text_splitter.split_documents(documents)
        print(f"  Split into {len(chunks)} chunks")

        # Create FAISS index
        vector_store = FAISS.from_documents(chunks, self.embeddings)

        # Save index
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        vector_store.save_local(self.index_path)
        print(f"✓ FAISS index created and saved to {self.index_path}")

        return vector_store

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, str]]:
        """
        Retrieve relevant chunks from the clinical guidelines

        Args:
            query: User query string
            top_k: Number of top results to return (default: 5)

        Returns:
            List of dictionaries containing content and metadata
        """
        # Perform similarity search
        results = self.vector_store.similarity_search(query, k=top_k)

        # Format results
        formatted_results = []
        for i, doc in enumerate(results, 1):
            formatted_results.append({
                "rank": i,
                "content": doc.page_content,
                "source": doc.metadata.get("source", "Unknown"),
                "page": doc.metadata.get("page", "Unknown")
            })

        return formatted_results

    def retrieve_as_string(self, query: str, top_k: int = 5) -> str:
        """
        Retrieve relevant chunks and return as formatted string

        Args:
            query: User query string
            top_k: Number of top results to return

        Returns:
            Formatted string with all results
        """
        results = self.retrieve(query, top_k)

        if not results:
            return "No relevant information found in clinical guidelines."

        output = f"📄 Clinical Guidelines - Top {len(results)} Results:\n\n"

        for result in results:
            output += f"[Result {result['rank']}] (Page {result['page']})\n"
            output += f"{result['content']}\n"
            output += "-" * 80 + "\n\n"

        return output


def test_pdf_agent():
    """Test the PDF agent with a sample query"""
    print("Testing PDF Agent...")
    print("=" * 80)

    try:
        # Initialize agent
        agent = PDFAgent()

        # Test query
        query = "What is the metformin dosing protocol for Type 2 diabetes?"
        print(f"\nQuery: {query}\n")

        # Retrieve results
        results = agent.retrieve_as_string(query, top_k=3)
        print(results)

    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_pdf_agent()
