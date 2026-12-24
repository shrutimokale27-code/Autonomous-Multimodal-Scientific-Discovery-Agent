from main import search_research_papers
from literature_reviewer import review_literature
from hypothesis_generator import generate_hypotheses
from code_executor import execute_python_code
from rag_engine import build_rag_engine, search_research


def run_research_agent():

    print("\n========================================")
    print(" AUTONOMOUS SCIENTIFIC DISCOVERY AGENT")
    print("========================================")

    # STEP 1: Collect research papers
    print("\nSTEP 1: Collecting Research Papers...")

    search_research_papers(
        topic="Artificial Intelligence",
        max_results=10
    )

    # STEP 2: Review literature
    print("\nSTEP 2: Reviewing Scientific Literature...")

    review_literature()

    # STEP 3: Build RAG Engine
    print("\nSTEP 3: Building RAG Engine...")

    model, index, df = build_rag_engine()

    # STEP 4: Retrieve relevant research papers
    print("\nSTEP 4: Retrieving Relevant Research Papers...")

    rag_context = search_research(
        "Artificial Intelligence research and autonomous AI agents",
        model,
        index,
        df,
        top_k=3
    )

    # STEP 5: Generate RAG-based hypotheses
    print("\nSTEP 5: Generating RAG-based Research Hypotheses...")

    if rag_context:
        generate_hypotheses(rag_context=rag_context)
    else:
        print("RAG context unavailable. Using paper information.")
        generate_hypotheses()

    # STEP 6: Execute experiment
    print("\nSTEP 6: Executing Python Experiment...")

    experiment_code = """
data = [10, 20, 30, 40, 50]

mean_value = sum(data) / len(data)

print("Scientific Discovery Experiment")
print("Dataset:", data)
print("Mean:", mean_value)
print("Maximum:", max(data))
print("Minimum:", min(data))
"""

    execute_python_code(experiment_code)

    print("\n========================================")
    print(" RESEARCH AGENT COMPLETED!")
    print("========================================")


if __name__ == "__main__":
    run_research_agent()