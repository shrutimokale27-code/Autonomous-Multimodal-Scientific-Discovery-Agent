import statistics
import math


# ==========================================
# STATISTICAL CRITIC AGENT
# ==========================================

def analyze_experiment(baseline_results, experimental_results):

    print("\n========================================")
    print("STATISTICAL CRITIC AGENT")
    print("========================================")

    # --------------------------------------
    # 1. VALIDATE INPUT DATA
    # --------------------------------------

    if not baseline_results or not experimental_results:

        print("Error: Experiment results are empty.")
        return None

    if len(baseline_results) < 2 or len(experimental_results) < 2:

        print("Error: At least two observations per group are required.")
        return None

    if any(x not in (0, 1) for x in baseline_results + experimental_results):

        print("Error: Results must contain only 0 and 1.")
        return None

    # --------------------------------------
    # 2. CALCULATE STATISTICS
    # --------------------------------------

    baseline_mean = statistics.mean(baseline_results)

    experimental_mean = statistics.mean(experimental_results)

    baseline_std = statistics.stdev(baseline_results)

    experimental_std = statistics.stdev(experimental_results)

    improvement = experimental_mean - baseline_mean

    # --------------------------------------
    # 3. CALCULATE CONFIDENCE INTERVAL
    # --------------------------------------

    baseline_se = (
        baseline_mean * (1 - baseline_mean)
        / len(baseline_results)
    )

    experimental_se = (
        experimental_mean * (1 - experimental_mean)
        / len(experimental_results)
    )

    standard_error = math.sqrt(
        baseline_se + experimental_se
    )

    margin = 1.96 * standard_error

    ci_lower = improvement - margin
    ci_upper = improvement + margin

    # --------------------------------------
    # 4. CRITIC ANALYSIS
    # --------------------------------------

    print("\n--- EXPERIMENT RESULTS ---")

    print("Baseline Success Rate:", round(baseline_mean, 4))

    print(
        "Experimental Success Rate:",
        round(experimental_mean, 4)
    )

    print("Baseline Standard Deviation:", round(baseline_std, 4))

    print(
        "Experimental Standard Deviation:",
        round(experimental_std, 4)
    )

    print("\n--- STATISTICAL COMPARISON ---")

    print("Improvement:", round(improvement, 4))

    print(
        "Approximate 95% Confidence Interval:",
        round(ci_lower, 4),
        "to",
        round(ci_upper, 4)
    )

    # --------------------------------------
    # 5. CRITIC VERDICT
    # --------------------------------------

    print("\n--- CRITIC VERDICT ---")

    if ci_lower > 0:

        print("Positive improvement detected.")
        print("Approximate confidence interval excludes zero.")

    elif ci_upper < 0:

        print("Experimental approach performed worse.")

    else:

        print("Improvement is statistically inconclusive.")
        print("Confidence interval includes zero.")

    # --------------------------------------
    # 6. LIMITATIONS
    # --------------------------------------

    print("\n--- RESEARCH LIMITATIONS ---")

    print("1. Statistical results depend on input data quality.")

    print("2. Confidence interval uses a normal approximation.")

    print("3. Statistical significance does not prove causation.")

    print("4. Synthetic observations cannot validate a real-world model.")

    print("\nStatistical Critic Analysis Completed.")

    return {
        "baseline_mean": baseline_mean,
        "experimental_mean": experimental_mean,
        "improvement": improvement,
        "confidence_interval": (ci_lower, ci_upper),
        "verdict": (
            "Positive improvement"
            if ci_lower > 0
            else "Negative improvement"
            if ci_upper < 0
            else "Inconclusive"
        )
    }


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    baseline_results = [
        1, 0, 1, 0, 1,
        0, 1, 1, 0, 1
    ]

    experimental_results = [
        1, 1, 1, 0, 1,
        1, 1, 1, 0, 1
    ]

    analyze_experiment(
        baseline_results,
        experimental_results
    )