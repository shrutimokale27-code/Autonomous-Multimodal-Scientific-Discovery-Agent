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
    "Evaluating persistent scene editing "
    "in interactive world models."
)


# ==========================================
# 1. GET RESEARCH HYPOTHESIS
# ==========================================

def get_hypothesis(hypothesis=None):

    if hypothesis and str(hypothesis).strip():
        return str(hypothesis).strip()

    return RESEARCH_QUESTION


# ==========================================
# 2. GENERATE EXPERIMENT CODE
# ==========================================

def generate_experiment_code(hypothesis):

    print("\nGenerating WorldShop experiment...")

    code = f'''
import random
import math
import statistics

random.seed(42)

EXPERIMENT_NAME = "WorldShop Persistent Scene Editing Evaluation"

RESEARCH_HYPOTHESIS = {hypothesis!r}

TOTAL_TASKS = 200

BASELINE_PROBABILITY = 0.58
WORLD_SHOP_PROBABILITY = 0.74

baseline_results = []
worldshop_results = []

# Generate synthetic observations

for task in range(TOTAL_TASKS):

    baseline_success = (
        1 if random.random() < BASELINE_PROBABILITY else 0
    )

    worldshop_success = (
        1 if random.random() < WORLD_SHOP_PROBABILITY else 0
    )

    baseline_results.append(baseline_success)
    worldshop_results.append(worldshop_success)


# Calculate statistics

baseline_mean = statistics.mean(baseline_results)
worldshop_mean = statistics.mean(worldshop_results)

baseline_std = statistics.stdev(baseline_results)
worldshop_std = statistics.stdev(worldshop_results)

improvement = worldshop_mean - baseline_mean


# Approximate 95% confidence interval

standard_error = math.sqrt(
    (
        baseline_mean * (1 - baseline_mean)
        +
        worldshop_mean * (1 - worldshop_mean)
    ) / TOTAL_TASKS
)

margin = 1.96 * standard_error

ci_lower = improvement - margin
ci_upper = improvement + margin


# Display experiment results

print("\\\\n" + "=" * 60)
print("AUTONOMOUS SCIENTIFIC DISCOVERY EXPERIMENT")
print("=" * 60)

print("\\\\nRESEARCH HYPOTHESIS:")
print(RESEARCH_HYPOTHESIS)

print("\\\\nIMPORTANT:")
print("This experiment uses synthetic data.")
print("It does not execute the actual WorldShop model.")
print("Results do not independently validate the hypothesis.")


print("\\\\n--- BASELINE: STANDARD SCENE EDITING ---")

print("Success Rate:", round(baseline_mean, 4))
print("Standard Deviation:", round(baseline_std, 4))


print("\\\\n--- EXPERIMENTAL: WORLDSHOP-STYLE EDITING ---")

print("Success Rate:", round(worldshop_mean, 4))
print("Standard Deviation:", round(worldshop_std, 4))


print("\\\\n--- COMPARISON ---")

print("Mean Improvement:", round(improvement, 4))

print("Approximate 95% Confidence Interval:")
print(round(ci_lower, 4), "to", round(ci_upper, 4))


print("\\\\n--- EXPERIMENT CONFIGURATION ---")

print("Experiment:", EXPERIMENT_NAME)
print("Total Tasks:", TOTAL_TASKS)
print("Baseline Probability:", BASELINE_PROBABILITY)
print("Experimental Probability:", WORLD_SHOP_PROBABILITY)


print("\\\\n--- CONCLUSION ---")

if improvement > 0:
    print("WorldShop-style approach showed improvement.")
else:
    print("WorldShop-style approach showed no improvement.")

print("\\\\nExperiment completed successfully.")
print("Results are based on synthetic observations.")
'''

    return textwrap.dedent(code).strip()


# ==========================================
# 3. VALIDATE GENERATED CODE
# ==========================================

def validate_experiment_code(code):

    try:

        tree = ast.parse(code)

        allowed_modules = {
            "random",
            "math",
            "statistics"
        }

        forbidden_calls = {
            "eval",
            "exec",
            "compile",
            "open",
            "input",
            "__import__",
            "breakpoint"
        }

        for node in ast.walk(tree):

            if isinstance(node, (ast.Import, ast.ImportFrom)):

                if isinstance(node, ast.Import):

                    for alias in node.names:

                        if alias.name not in allowed_modules:
                            print("Blocked import:", alias.name)
                            return False

                elif node.module not in allowed_modules:
                    print("Blocked module:", node.module)
                    return False

            if isinstance(node, ast.Call):

                if isinstance(node.func, ast.Name):

                    if node.func.id in forbidden_calls:
                        print("Blocked function:", node.func.id)
                        return False

                if isinstance(node.func, ast.Attribute):

                    if node.func.attr in forbidden_calls:
                        print("Blocked function:", node.func.attr)
                        return False

        print("Code validation successful.")

        return True

    except SyntaxError as error:

        print("Syntax Error:", error)

        return False

    except Exception as error:

        print("Validation Error:", error)

        return False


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

    print("\nDebugging Attempt:", attempt)
    print("Execution Error:", error_message)

    if validate_experiment_code(code):

        print("Code passed AST validation.")
        print("Automatic AI correction is not implemented yet.")

    else:

        print("Code failed AST validation.")

    return None


# ==========================================
# 6. MAIN GENERATION PIPELINE
# ==========================================

def run_experiment_generation(hypothesis=None):

    print("\n========================================")
    print("SCIENTIFIC EXPERIMENT CODE GENERATOR")
    print("========================================")

    selected_hypothesis = get_hypothesis(hypothesis)

    print("\nSelected Research Hypothesis:")
    print(selected_hypothesis)

    code = generate_experiment_code(selected_hypothesis)

    for attempt in range(1, MAX_DEBUG_ATTEMPTS + 1):

        print("\nValidation Attempt:", attempt)

        if validate_experiment_code(code):

            if save_experiment(code):

                print("\nExperiment generation completed!")

                return True

        print("Validation failed.")

    print("\nExperiment generation failed.")

    return False


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    run_experiment_generation()