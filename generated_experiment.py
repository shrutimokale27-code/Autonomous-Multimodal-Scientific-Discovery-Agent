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

print("\\nResearch Topic:")
print("Last-Place Memory Rule in LLM Coding Agents")

print("\\nIMPORTANT:")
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

print("\\n--- BASELINE: NO MEMORY ---")

print("Mean Success Rate:", round(baseline_mean, 4))

print("Standard Deviation:", round(baseline_std, 4))


print("\\n--- EXPERIMENTAL: MEMORY APPROACH ---")

print("Mean Success Rate:", round(memory_mean, 4))

print("Standard Deviation:", round(memory_std, 4))


print("\\n--- COMPARISON ---")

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

print("\\n--- EXPERIMENT CONFIGURATION ---")

print("Total Streams:", TOTAL_STREAMS)

print("Total Functions:", TOTAL_FUNCTIONS)

print("Observations:", OBSERVATIONS)

print("\\n--- CONCLUSION ---")

if mean_difference > 0:

    print("Memory approach showed improvement.")

else:

    print("Memory approach showed no improvement.")

print("\\nExperiment completed successfully.")

print("Results are based on synthetic observations.")