import ast
import json
import re
import urllib.request
from pathlib import Path

import pandas as pd


# CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent

HYPOTHESIS_FILE = BASE_DIR / "research_hypotheses.csv"
OUTPUT_FILE = BASE_DIR / "generated_experiment.py"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:1b"

MAX_DEBUG_ATTEMPTS = 3


# 1. GET HYPOTHESIS

def get_hypothesis():

    if not HYPOTHESIS_FILE.exists():
        raise FileNotFoundError("research_hypotheses.csv not found.")

    df = pd.read_csv(HYPOTHESIS_FILE)

    if df.empty:
        raise ValueError("No hypotheses available.")

    column = next(
        (c for c in ["Hypothesis", "hypothesis",
                     "Research Hypothesis", "research_hypothesis"]
         if c in df.columns),
        None
    )

    if column is None:
        raise ValueError("Hypothesis column not found.")

    hypotheses = df[column].dropna()

    if hypotheses.empty:
        raise ValueError("No valid hypotheses found.")

    return str(hypotheses.iloc[0])


# 2. CONNECT TO OLLAMA

def ask_ollama(prompt):

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    try:

        request = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        code = result.get("response", "").strip()

        code = re.sub(
            r"^```(?:python)?\s*",
            "",
            code,
            flags=re.IGNORECASE
        )

        code = re.sub(r"\s*```$", "", code)

        return code.strip()

    except Exception as error:

        print("Ollama Error:", error)
        return None


# 3. GENERATE EXPERIMENT

def generate_experiment_code(hypothesis):

    prompt = f"""
You are a Python scientific experiment generator.

Research hypothesis:
{hypothesis}

Create a complete reproducible Python experiment.

Requirements:
1. Create baseline and experimental conditions.
2. Generate at least 100 observations for each.
3. Use random seed 42.
4. Calculate mean and standard deviation.
5. Print experiment name and results.
6. Use only random, math and statistics.
7. Do not use files, network, eval, exec, os or subprocess.
8. Return valid Python code only.
9. Do not use Markdown code fences.
10. Clearly state that the data is synthetic.

Return a complete executable program.
"""

    print("Asking Ollama to generate experiment...")

    return ask_ollama(prompt)


# 4. VALIDATE CODE

def validate_experiment_code(code):

    if not code:
        print("Empty experiment code.")
        return False

    try:
        tree = ast.parse(code)

    except SyntaxError as error:
        print("Syntax Error:", error)
        return False

    allowed_imports = {"random", "math", "statistics"}

    blocked_names = {
        "eval", "exec", "compile", "open",
        "input", "__import__", "breakpoint"
    }

    blocked_attributes = {
        "system", "popen", "remove", "unlink",
        "rmdir", "mkdir", "write", "write_text",
        "write_bytes", "read_text", "read_bytes"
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


# 5. SAVE EXPERIMENT

def save_experiment(code):

    if not validate_experiment_code(code):
        return False

    try:

        OUTPUT_FILE.write_text(code, encoding="utf-8")

        print("Experiment saved:", OUTPUT_FILE.name)

        return True

    except Exception as error:

        print("Save Error:", error)

        return False


# 6. AI SELF DEBUGGING

def debug_experiment_code(code, error_message, attempt):

    print(f"\nAI Debugging Attempt: {attempt}")

    prompt = f"""
Fix the following Python experiment.

Original code:
{code}

Error:
{error_message}

Rules:
- Return the complete corrected Python program.
- Use only random, math and statistics.
- No file access or network.
- No eval, exec, os or subprocess.
- Correct all syntax errors.
- Return Python code only.
"""

    corrected_code = ask_ollama(prompt)

    if not corrected_code:
        return None

    if not validate_experiment_code(corrected_code):
        return None

    if not save_experiment(corrected_code):
        return None

    print("Experiment correction successful.")

    return corrected_code


# 7. GENERATE WITH RETRY

def run_experiment_generation():

    print("\n========================================")
    print(" AI EXPERIMENT CODE GENERATOR")
    print("========================================")

    try:
        hypothesis = get_hypothesis()

    except Exception as error:
        print("Hypothesis Error:", error)
        return False

    print("\nSelected Hypothesis:")
    print(hypothesis)

    code = generate_experiment_code(hypothesis)

    if not code:
        return False

    for attempt in range(1, MAX_DEBUG_ATTEMPTS + 1):

        print(f"\nValidation Attempt: {attempt}")

        if validate_experiment_code(code):

            if save_experiment(code):
                print("\nExperiment generation completed!")
                return True

        if attempt < MAX_DEBUG_ATTEMPTS:

            print("\nRequesting AI correction...")

            corrected_code = debug_experiment_code(
                code,
                "Syntax or security validation failed.",
                attempt
            )

            if not corrected_code:
                break

            code = corrected_code

    print("\nExperiment generation failed.")

    return False


# MAIN

if __name__ == "__main__":
    run_experiment_generation()
