"""
Test the full LangGraph pipeline with detailed reranker output
"""
from graph.state_graph import run_graph

result = run_graph("What is the metformin dosing protocol and which patients are currently on it?")

print("\n" + "=" * 80)
print("RERANKING DETAILS")
print("=" * 80)
print("\nRERANKED CONTEXT (with scores):")
print(result["reranked_context"])

print("\n" + "=" * 80)
print("FINAL RESULTS")
print("=" * 80)
print("\nFINAL ANSWER:", result["final_answer"])
print("\nSOURCES USED:", result["sources_used"])
print("\nRETRY COUNT:", result["retry_count"])
print("\nIS GROUNDED:", result["is_grounded"])
