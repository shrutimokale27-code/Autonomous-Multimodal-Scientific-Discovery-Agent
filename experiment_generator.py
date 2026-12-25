import ast
import textwrap
from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_FILE = BASE_DIR / "generated_experiment.py"

MAX_DEBUG_ATTEMPTS = 3

RESEARCH_QUESTION = (
    "Evaluating the Last-Place Memory Rule "
    "in LLM Coding Agents compared with No Memory."
)


# ==========================================
# 1. GET RESEARCH HYPOTHESIS
# ==========================================

def get_hypothesis():

    return RESEARCH_QUESTION


# ==========================================
# 2. GENERATE EXPERIMENT CODE
# ==========================================

def generate_experiment_code(hypothesis):

    print("\nGenerating experiment using Python template...")

    code = '''
import random
import math
import statistics


# ==========================================
# SYNTHETIC SCIENTIFIC EXPERIMENT
# ==========================================

random.seed(42)

EXPERIMENT_NAME = "Last-Place Memory Rule Evaluation"

TOTAL_STREAMS = 400
TOTAL_FUNCTIONS = 16
OBSERVATIONS = 100


print("=" * 55)
print("SCIENTIFIC DISCOVERY EXPERIMENT")
print("=" * 55)

print("\\\\nResearch Topic:")
print("Last-Place Memory Rule in LLM Coding Agents")

print("\\\\nIMPORTANT:")
print("This experiment uses synthetic data.")
print("It does not reproduce the original HumanEvalFix study.")


# ==========================================
# 1. GENERATE SYNTHETIC DATA
# ==========================================

baseline_results = []
memory_results = []

for i in range(OBSERVATIONS):

    baseline = random.uniform(0.40, 0.70)

    memory_improvement = random.uniform(0.02, 0.15)

    experimental = min(
        baseline + memory_improvement,
        1.0
    )

    baseline_results.append(baseline)
    memory_results.append(experimental)


# ==========================================
# 2. CALCULATE STATISTICS
# ==========================================

baseline_mean = statistics.mean(baseline_results)

memory_mean = statistics.mean(memory_results)

baseline_std = statistics.stdev(baseline_results)

memory_std = statistics.stdev(memory_results)

mean_difference = memory_mean - baseline_mean


# ==========================================
# 3. CONFIDENCE INTERVAL
# ==========================================

differences = [
    memory_results[i] - baseline_results[i]
    for i in range(OBSERVATIONS)
]

difference_mean = statistics.mean(differences)

difference_std = statistics.stdev(differences)

standard_error = difference_std / math.sqrt(OBSERVATIONS)

margin = 1.96 * standard_error

ci_lower = difference_mean - margin

ci_upper = difference_mean + margin


# ==========================================
# 4. RESULTS
# ==========================================

print("\\\\n--- BASELINE: NO MEMORY ---")

print("Mean Success Rate:", round(baseline_mean, 4))

print("Standard Deviation:", round(baseline_std, 4))


print("\\\\n--- EXPERIMENTAL: MEMORY APPROACH ---")

print("Mean Success Rate:", round(memory_mean, 4))

print("Standard Deviation:", round(memory_std, 4))


print("\\\\n--- COMPARISON ---")

print("Mean Improvement:", round(mean_difference, 4))

print("95% Confidence Interval:")

print(
    round(ci_lower, 4),
    "to",
    round(ci_upper, 4)
)


# ==========================================
# 5. EXPERIMENT SUMMARY
# ==========================================

print("\\\\n--- EXPERIMENT CONFIGURATION ---")

print("Total Streams:", TOTAL_STREAMS)

print("Total Functions:", TOTAL_FUNCTIONS)

print("Observations:", OBSERVATIONS)

print("\\\\n--- CONCLUSION ---")

if mean_difference > 0:

    print("Memory approach showed improvement.")

else:

    print("Memory approach showed no improvement.")

print("\\\\nExperiment completed successfully.")

print("Results are based on synthetic observations.")
'''

    return textwrap.dedent(code).strip()


# ==========================================
# 3. VALIDATE GENERATED CODE
# ==========================================

def validate_experiment_code(code):

    if not code:

        print("Empty experiment code.")

        return False

    try:

        tree = ast.parse(code)

    except SyntaxError as error:

        print("Syntax Error:", error)

        return False

    allowed_imports = {
        "random",
        "math",
        "statistics"
    }

    blocked_names = {
        "eval",
        "exec",
        "compile",
        "open",
        "input",
        "__import__",
        "breakpoint"
    }

    blocked_attributes = {
        "system",
        "popen",
        "remove",
        "unlink",
        "write",
        "write_text",
        "write_bytes",
        "read_text",
        "read_bytes"
    }

    for node in ast.walk(tree):

        if isinstance(node, ast.Import):

            for alias in node.names:

                if alias.name.split(".")[0] not in allowed_imports:

                    print("Blocked import:", alias.name)

                    return False

        elif isinstance(node, ast.ImportFrom):

            if (
                node.module is None
                or node.module.split(".")[0] not in allowed_imports
            ):

                print("Blocked import:", node.module)

                return False

        elif isinstance(node, ast.Name):

            if node.id in blocked_names or "__" in node.id:

                print("Blocked name:", node.id)

                return False

        elif isinstance(node, ast.Attribute):

            if (
                node.attr.startswith("_")
                or node.attr in blocked_attributes
            ):

                print("Blocked attribute:", node.attr)

                return False

    print("Code validation successful.")

    return True


# ==========================================
# 4. SAVE EXPERIMENT
# ==========================================

def save_experiment(code):

    if not validate_experiment_code(code):

        return False

    try:

        OUTPUT_FILE.write_text(
            code,
            encoding="utf-8"
        )

        print("Experiment saved:", OUTPUT_FILE.name)

        return True

    except Exception as error:

        print("Save Error:", error)

        return False


# ==========================================
# 5. DEBUG FUNCTION
# ==========================================

def debug_experiment_code(code, error_message, attempt):

    print("\\\\nDebugging Attempt:", attempt)

    print("Validation Error:", error_message)

    if validate_experiment_code(code):

        print("Generated code is already valid.")

        return code

    print("Code requires correction.")

    return None


# ==========================================
# 6. MAIN GENERATION PIPELINE
# ==========================================

def run_experiment_generation():

    print("\\\\n========================================")

    print("AI EXPERIMENT CODE GENERATOR")

    print("========================================")

    hypothesis = get_hypothesis()

    print("\\\\nSelected Research Question:")

    print(hypothesis)

    code = generate_experiment_code(hypothesis)

    for attempt in range(1, MAX_DEBUG_ATTEMPTS + 1):

        print("\\\\nValidation Attempt:", attempt)

        if validate_experiment_code(code):

            if save_experiment(code):

                print("\\\\nExperiment generation completed!")

                return True

        print("Validation failed.")

        if attempt == MAX_DEBUG_ATTEMPTS:

            break

    print("\\\\nExperiment generation failed.")

    return False


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    run_experiment_generation()