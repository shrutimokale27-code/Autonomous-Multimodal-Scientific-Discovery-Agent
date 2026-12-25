from pathlib import Path

from main import search_research_papers
from literature_reviewer import review_literature
from hypothesis_generator import generate_hypotheses

from experiment_generator import (
    run_experiment_generation,
    debug_experiment_code,
    OUTPUT_FILE,
    MAX_DEBUG_ATTEMPTS
)

from code_executor import execute_generated_experiment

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

    # STEP 5: Generate research hypotheses
    print("\nSTEP 5: Generating Research Hypotheses...")

    if rag_context:
        generate_hypotheses(rag_context=rag_context)
    else:
        print("RAG context unavailable.")
        generate_hypotheses()

    # STEP 6: Generate experiment code
    print("\nSTEP 6: Generating AI Experiment Code...")

    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    generation_success = run_experiment_generation()

    if not generation_success:

        print("\nExperiment generation failed.")

        return

    # STEP 7: Execute and self-debug
    print("\nSTEP 7: Executing Experiment with Self-Debugging...")

    experiment_code = OUTPUT_FILE.read_text(encoding="utf-8")

    execution_success = False

    for attempt in range(1, MAX_DEBUG_ATTEMPTS + 1):

        print("\n----------------------------------------")
        print(f"EXECUTION ATTEMPT: {attempt}")
        print("----------------------------------------")

        result = execute_generated_experiment()

        if result["success"]:

            print("\nExperiment executed successfully!")

            execution_success = True

            break

        print("\nExperiment execution failed.")

        error_message = result.get("error", "Unknown execution error.")

        if attempt < MAX_DEBUG_ATTEMPTS:

            print("\nSending error to AI for correction...")

            corrected_code = debug_experiment_code(
                experiment_code,
                error_message,
                attempt
            )

            if not corrected_code:

                print("\nAI debugging unsuccessful.")

                break

            experiment_code = corrected_code

        else:

            print("\nMaximum debugging attempts reached.")

    # STEP 8: Final status
    print("\n========================================")

    if execution_success:
        print(" RESEARCH EXPERIMENT COMPLETED!")
    else:
        print(" RESEARCH EXPERIMENT FAILED!")

    print("========================================")


if __name__ == "__main__":

    run_research_agent()