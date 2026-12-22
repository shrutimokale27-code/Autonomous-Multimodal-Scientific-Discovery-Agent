
from main import search_research_papers
from literature_reviewer import review_literature
from hypothesis_generator import generate_hypotheses
from code_executor import execute_python_code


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

    # STEP 3: Generate hypotheses
    print("\nSTEP 3: Generating Research Hypotheses...")

    generate_hypotheses()

    # STEP 4: Execute experiment
    print("\nSTEP 4: Executing Python Experiment...")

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
