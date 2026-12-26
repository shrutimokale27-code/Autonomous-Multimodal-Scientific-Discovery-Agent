from main import search_research_papers
from literature_reviewer import review_literature
from hypothesis_generator import generate_hypotheses

from experiment_generator import (
    run_experiment_generation,
    OUTPUT_FILE
)

from code_executor import execute_generated_experiment

from rag_engine import (
    build_rag_engine,
    search_research
)


# ==========================================
# MAIN RESEARCH AGENT
# ==========================================

def run_research_agent():

    print("\n========================================")
    print(" AUTONOMOUS SCIENTIFIC DISCOVERY AGENT")
    print("========================================")

    # STEP 1: COLLECT RESEARCH PAPERS

    print("\nSTEP 1: Collecting Research Papers...")

    search_research_papers(
        topic="Artificial Intelligence",
        max_results=10
    )

    # STEP 2: REVIEW LITERATURE

    print("\nSTEP 2: Reviewing Scientific Literature...")

    review_literature()

    # STEP 3: BUILD RAG ENGINE

    print("\nSTEP 3: Building RAG Engine...")

    model, index, df = build_rag_engine()

    if model is None or index is None or df is None:
        print("RAG engine initialization failed.")
        return

    # STEP 4: RETRIEVE RESEARCH CONTEXT

    print("\nSTEP 4: Retrieving Relevant Research Papers...")

    rag_context = search_research(
        "Artificial Intelligence research and autonomous AI agents",
        model,
        index,
        df,
        top_k=3
    )

    # STEP 5: GENERATE HYPOTHESES

    print("\nSTEP 5: Generating Research Hypotheses...")

    if rag_context:
        hypotheses_df = generate_hypotheses(
            rag_context=rag_context
        )
    else:
        print("RAG context unavailable.")
        hypotheses_df = generate_hypotheses()

    if hypotheses_df is None or hypotheses_df.empty:
        print("Hypothesis generation failed.")
        return

    selected_hypothesis = str(
        hypotheses_df.iloc[0]["Hypothesis"]
    )

    selected_research_question = str(
        hypotheses_df.iloc[0]["Research_Question"]
    )

    print("\n========================================")
    print("SELECTED RESEARCH HYPOTHESIS")
    print("========================================")

    print(selected_hypothesis)

    print("\nSelected Research Question:")
    print(selected_research_question)

    # STEP 6: GENERATE EXPERIMENT CODE

    print("\nSTEP 6: Generating Experiment Code...")

    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    generation_success = run_experiment_generation(
    hypothesis=selected_hypothesis
)
    

    if not generation_success:
        print("Experiment generation failed.")
        return

    # STEP 7: EXECUTE EXPERIMENT IN DOCKER

    print("\nSTEP 7: Executing Experiment in Docker...")

    result = execute_generated_experiment()

    if not result["success"]:

        print("\nExperiment execution failed.")

        print(
            result.get("error", "Unknown execution error.")
        )

        return

    print("\nExperiment executed successfully!")

    # STEP 8: FINAL STATUS

    print("\n========================================")
    print("RESEARCH PIPELINE COMPLETED")
    print("========================================")

    print("\nCompleted Components:")

    print("1. Research Paper Collection")
    print("2. Literature Review")
    print("3. RAG-Based Research Retrieval")
    print("4. AI Hypothesis Generation")
    print("5. Hypothesis-Based Experiment Generation")
    print("6. Docker Sandbox Execution")

    print("\nGenerated Experiment:", OUTPUT_FILE.name)

    print("\nNote:")
    print("The experiment uses synthetic data.")
    print("It does not independently validate the hypothesis.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run_research_agent()