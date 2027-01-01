import json
import urllib.request
from pathlib import Path

from code_executor import execute_python_code


BASE_DIR = Path(__file__).parent
EXPERIMENT_FILE = BASE_DIR / "generated_experiment.py"

MODEL_NAME = "llama3.2:1b"
OLLAMA_URL = "http://localhost:11434/api/generate"

MAX_RETRIES = 3


def generate_fixed_code(code, error_message, attempt):

    print("\nAI DEBUGGING ATTEMPT:", attempt)

    prompt = f"""
You are an expert Python debugging assistant.

The following Python experiment failed during execution.

ERROR:
{error_message}

ORIGINAL CODE:
{code}

Tasks:
1. Identify the execution error.
2. Correct the Python code.
3. Preserve the original experiment's purpose.
4. Return only the complete corrected Python code.
5. Do not use markdown code fences.
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    fixed_code = result.get("response", "").strip()

    if fixed_code.startswith("```"):
        fixed_code = fixed_code.split("\n", 1)[1]
        fixed_code = fixed_code.rsplit("```", 1)[0].strip()

    if not fixed_code:
        raise ValueError("Ollama returned empty corrected code.")

    compile(fixed_code, "<generated_experiment>", "exec")

    return fixed_code


def run_feedback_loop():

    print("\n========================================")
    print("RL SELF-DEBUGGING FEEDBACK LOOP")
    print("========================================")

    if not EXPERIMENT_FILE.exists():
        return {
            "success": False,
            "output": "",
            "error": "Experiment file not found."
        }

    code = EXPERIMENT_FILE.read_text(encoding="utf-8")

    for attempt in range(MAX_RETRIES + 1):

        print(f"\nExecution Attempt: {attempt + 1}")

        result = execute_python_code(code)

        if result["success"]:

            print("\nExperiment executed successfully!")

            return result

        print("\nExecution failed.")
        print("Error:", result.get("error", "Unknown error"))

        if attempt == MAX_RETRIES:
            print("\nMaximum debugging attempts reached.")
            return result

        try:

            code = generate_fixed_code(
                code,
                result.get("error", ""),
                attempt + 1
            )

            EXPERIMENT_FILE.write_text(
                code,
                encoding="utf-8"
            )

            print("AI generated corrected code.")

        except Exception as error:

            print("AI Debugging Error:", error)

            return {
                "success": False,
                "output": result.get("output", ""),
                "error": str(error)
            }

    return result