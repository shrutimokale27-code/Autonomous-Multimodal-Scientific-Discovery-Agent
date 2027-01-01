from main import search_research_papers
from literature_reviewer import review_literature
from hypothesis_generator import generate_hypotheses

from rl_feedback_loop import run_feedback_loop

from experiment_generator import (
    run_experiment_generation,
    OUTPUT_FILE
)

from rag_engine import (
    build_rag_engine,
    search_research
)

from context_memory import ContextMemoryManager


# ==========================================
# MAIN RESEARCH AGENT
# ==========================================

def run_research_agent():

    print("\n========================================")
    print(" AUTONOMOUS SCIENTIFIC DISCOVERY AGENT")
    print("========================================")

    # INITIALIZE CONTEXT MEMORY

    memory = ContextMemoryManager()

    memory.add_message(
        "System",
        "Autonomous Scientific Discovery Agent started."
    )

    print("\nContext Memory Manager initialized.")

    # STEP 1: COLLECT RESEARCH PAPERS

    print("\nSTEP 1: Collecting Research Papers...")

    search_research_papers(
        topic="Artificial Intelligence",
        max_results=10
    )

    memory.add_message(
        "Agent",
        "Research paper collection completed."
    )

    # STEP 2: REVIEW LITERATURE

    print("\nSTEP 2: Reviewing Scientific Literature...")

    review_literature()

    memory.add_message(
        "Agent",
        "Scientific literature review completed."
    )

    # STEP 3: BUILD RAG ENGINE

    print("\nSTEP 3: Building RAG Engine...")

    model, index, df = build_rag_engine()

    if model is None or index is None or df is None:

        print("RAG engine initialization failed.")

        memory.add_message(
            "Agent",
            "RAG engine initialization failed."
        )

        return

    memory.add_message(
        "Agent",
        "RAG engine successfully initialized."
    )

    # STEP 4: RETRIEVE RESEARCH CONTEXT

    print("\nSTEP 4: Retrieving Relevant Research Papers...")

    rag_context = search_research(
        "Artificial Intelligence research and autonomous AI agents",
        model,
        index,
        df,
        top_k=3
    )

    memory.add_message(
        "Agent",
        "Relevant research context retrieved using RAG."
    )

    # COMBINE RAG AND MEMORY CONTEXT

    memory_context = memory.get_context()

    combined_context = f"""
RESEARCH CONTEXT FROM RAG:

{rag_context}

PREVIOUS RESEARCH MEMORY:

{memory_context}
"""

    # STEP 5: GENERATE HYPOTHESES

    print("\nSTEP 5: Generating Research Hypotheses...")

    hypotheses_df = generate_hypotheses(
        rag_context=combined_context
    )

    if hypotheses_df is None or hypotheses_df.empty:

        print("Hypothesis generation failed.")

        memory.add_message(
            "Agent",
            "Hypothesis generation failed."
        )

        return

    selected_hypothesis = str(
        hypotheses_df.iloc[0]["Hypothesis"]
    )

    selected_research_question = str(
        hypotheses_df.iloc[0]["Research_Question"]
    )

    memory.add_message(
        "Agent",
        f"Selected research hypothesis: {selected_hypothesis}"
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

        memory.add_message(
            "Agent",
            "Experiment code generation failed."
        )

        return

    memory.add_message(
        "Agent",
        "Experiment code generated successfully."
    )

    # STEP 7: EXECUTE WITH AI SELF-DEBUGGING

    print("\nSTEP 7: Executing Experiment with AI Feedback Loop...")

    result = run_feedback_loop()

    if not result["success"]:

        print("\nExperiment execution failed.")

        print(
            result.get("error", "Unknown execution error.")
        )

        memory.add_message(
            "Agent",
            f"Experiment execution failed: {result.get('error', 'Unknown error')}"
        )

        return

    print("\nExperiment executed successfully!")

    memory.add_message(
        "Agent",
        "Experiment executed successfully using Docker sandbox and AI feedback loop."
    )

    # STEP 8: SAVE FINAL RESEARCH MEMORY

    print("\nSTEP 8: Saving Research Context...")

    memory.add_message(
        "Agent",
        "Research pipeline completed successfully."
    )

    print("Research context saved successfully.")

    # STEP 9: FINAL STATUS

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
    print("7. AI Self-Debugging Feedback Loop")
    print("8. Context Window Memory Management")

    print("\nGenerated Experiment:", OUTPUT_FILE.name)

    print("\nMemory Status:")
    print("Stored Messages:", len(memory.messages))

    print("\nNote:")
    print("The experiment uses synthetic data.")
    print("It does not independently validate the hypothesis.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run_research_agent()
