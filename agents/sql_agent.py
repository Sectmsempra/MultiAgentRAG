"""
SQL Agent: Converts natural language queries to SQL and retrieves patient data
from MedCore Health patient database.
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from langchain_community.utilities import SQLDatabase
from langchain_groq import ChatGroq
from langchain_community.agent_toolkits import create_sql_agent

# Load environment variables
load_dotenv()


class SQLAgent:
    """Agent for querying patient database using natural language"""

    def __init__(
        self,
        db_path: str = "data/db/patients.db",
        model: str = "llama-3.3-70b-versatile"
    ):
        """
        Initialize SQL Agent

        Args:
            db_path: Path to SQLite database
            model: Groq model to use for SQL generation
        """
        self.db_path = db_path

        # Verify Groq API key
        if not os.getenv("GROQ_API_KEY"):
            raise ValueError("GROQ_API_KEY not found in environment variables")

        # Verify database exists
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Database file not found: {self.db_path}")

        # Create database connection with reduced sample rows
        self.engine = create_engine(f"sqlite:///{self.db_path}")
        self.db = SQLDatabase(self.engine, sample_rows_in_table_info=3)

        # Initialize LLM (Groq) with token limit
        self.llm = ChatGroq(model=model, temperature=0, max_tokens=1000)

        # Custom prefix with data format guidance
        custom_prefix = """You are querying a patients table with columns: patient_id, name, age, diagnosis, medication, dosage, last_visit, doctor, risk_level.

IMPORTANT data format rules:
- The medication column contains capitalized, comma-separated values (e.g. 'Metformin', 'Metformin, Atorvastatin').
- The diagnosis column also contains capitalized, comma-separated values (e.g. 'Type 2 Diabetes Mellitus, Hypertension').
- To find patients on a specific medication, ALWAYS use: WHERE medication LIKE '%Metformin%' with the drug name capitalized. Never use exact match with =.
- To find patients with a condition, use: WHERE diagnosis LIKE '%Hypertension%' with the condition capitalized.
- risk_level values are exactly 'low', 'medium', 'high' in lowercase.

You are an agent designed to interact with a SQL database. Given an input question, create a syntactically correct SQLite query to run, then look at the results of the query and return the answer."""

        # Create SQL agent with token-efficient settings
        self.agent = create_sql_agent(
            llm=self.llm,
            db=self.db,
            agent_type="openai-tools",
            verbose=False,
            max_iterations=8,
            max_execution_time=30,
            prefix=custom_prefix
        )

        print(f"✓ SQL Agent initialized with database: {self.db_path}")

    def query(self, question: str) -> str:
        """
        Query the patient database using natural language

        Args:
            question: Natural language question about patient data

        Returns:
            Formatted string with SQL query and results
        """
        try:
            # Run agent
            response = self.agent.invoke({"input": question})

            # Extract result
            result = response.get("output", "No results found.")

            # Format output
            output = "🗄️ Patient Database Query Results:\n\n"
            output += f"Question: {question}\n\n"
            output += f"Answer:\n{result}\n"

            return output

        except Exception as e:
            error_msg = f"Error executing query: {str(e)}"
            print(error_msg)
            return f"🗄️ Patient Database Query Results:\n\nQuestion: {question}\n\nError: {error_msg}"

    def get_schema_info(self) -> str:
        """Get information about the database schema"""
        try:
            schema = self.db.get_table_info()
            return f"Database Schema:\n{schema}"
        except Exception as e:
            return f"Error retrieving schema: {str(e)}"


def test_sql_agent():
    """Test the SQL agent with sample queries"""
    print("Testing SQL Agent...")
    print("=" * 80)

    try:
        # Initialize agent
        agent = SQLAgent()

        # Print schema
        print("\n" + agent.get_schema_info())
        print("\n" + "=" * 80)

        # Test query
        question = "How many patients have diabetes?"
        print(f"\nTest Query: {question}\n")

        # Execute query
        result = agent.query(question)
        print(result)

        print("\n" + "=" * 80)

        # Another test query
        question2 = "List all high-risk patients with their diagnoses"
        print(f"\nTest Query: {question2}\n")

        result2 = agent.query(question2)
        print(result2)

    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_sql_agent()
