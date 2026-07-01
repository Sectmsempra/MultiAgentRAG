"""
Web Agent: Searches for latest medical research and news using Tavily API
"""
import os
from typing import List, Dict
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults

# Load environment variables
load_dotenv()

# Medical domain restrictions for more focused searches
MEDICAL_DOMAINS = [
    "nih.gov",
    "who.int",
    "diabetes.org",
    "mayoclinic.org",
    "pubmed.ncbi.nlm.nih.gov",
    "fda.gov"
]

# Set to True for production, False for broader search during testing
RESTRICT_TO_MEDICAL_SOURCES = False


class WebAgent:
    """Agent for searching latest medical research and news via Tavily"""

    def __init__(self, max_results: int = 3):
        """
        Initialize Web Agent

        Args:
            max_results: Maximum number of search results to return (default: 3)
        """
        self.max_results = max_results

        # Verify Tavily API key
        if not os.getenv("TAVILY_API_KEY"):
            raise ValueError("TAVILY_API_KEY not found in environment variables")

        # Initialize Tavily search tool
        if RESTRICT_TO_MEDICAL_SOURCES:
            self.search_tool = TavilySearchResults(
                max_results=self.max_results,
                include_domains=MEDICAL_DOMAINS
            )
        else:
            self.search_tool = TavilySearchResults(max_results=self.max_results)

        print(f"✓ Web Agent initialized with Tavily API (max_results={self.max_results})")

    def search(self, query: str, max_results: int = None) -> List[Dict[str, str]]:
        """
        Search for medical information using Tavily

        Args:
            query: Search query string
            max_results: Override default max_results for this query

        Returns:
            List of search results with title, url, and content
        """
        try:
            # Use custom max_results if provided
            if max_results and max_results != self.max_results:
                if RESTRICT_TO_MEDICAL_SOURCES:
                    search_tool = TavilySearchResults(
                        max_results=max_results,
                        include_domains=MEDICAL_DOMAINS
                    )
                else:
                    search_tool = TavilySearchResults(max_results=max_results)
            else:
                search_tool = self.search_tool

            # Perform search
            results = search_tool.invoke({"query": query})

            # Format results
            formatted_results = []
            for i, result in enumerate(results, 1):
                formatted_results.append({
                    "rank": i,
                    "title": result.get("title", "No title"),
                    "url": result.get("url", "No URL"),
                    "content": result.get("content", "No content available")
                })

            return formatted_results

        except Exception as e:
            print(f"Error during web search: {e}")
            return []

    def search_as_string(self, query: str, max_results: int = None) -> str:
        """
        Search and return results as formatted string

        Args:
            query: Search query string
            max_results: Override default max_results for this query

        Returns:
            Formatted string with all search results
        """
        results = self.search(query, max_results)

        if not results:
            return "🌐 Web Search Results:\n\nNo results found or error occurred during search."

        output = f"🌐 Web Search Results - Top {len(results)} Results:\n\n"
        output += f"Query: {query}\n\n"

        for result in results:
            output += f"[{result['rank']}] {result['title']}\n"
            output += f"URL: {result['url']}\n"
            output += f"Snippet: {result['content']}\n"
            output += "-" * 80 + "\n\n"

        return output


def test_web_agent():
    """Test the web agent with a sample query"""
    print("Testing Web Agent...")
    print("=" * 80)

    try:
        # Initialize agent
        agent = WebAgent(max_results=3)

        # Test query
        query = "latest diabetes treatment guidelines 2025"
        print(f"\nSearch Query: {query}\n")

        # Perform search
        results = agent.search_as_string(query)
        print(results)

    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_web_agent()
