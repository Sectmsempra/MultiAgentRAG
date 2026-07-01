"""
Test guaranteed slot reranking with query that needs all three sources
"""
from graph.state_graph import run_graph

query = "What does our protocol say about metformin and which patients are currently on metformin?"

print("=" * 80)
print("TESTING GUARANTEED SLOT RERANKING")
print("=" * 80)
print(f"\nQuery: {query}\n")

result = run_graph(query)

print("\n" + "=" * 80)
print("FINAL RESULTS")
print("=" * 80)
print(f"\nSOURCES USED: {result['sources_used']}")
print(f"RETRY COUNT: {result['retry_count']}")
print(f"IS GROUNDED: {result['is_grounded']}")

print("\n" + "=" * 80)
print("RERANKED CONTEXT (with guaranteed slots)")
print("=" * 80)
print(result["reranked_context"])

print("\n" + "=" * 80)
print("FINAL ANSWER")
print("=" * 80)
print(result["final_answer"])
