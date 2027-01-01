import subprocess
import tempfile
import os
from pathlib import Path


DOCKER_IMAGE = "python:3.12-slim"


def execute_python_code(code):

    print("\n===== SECURE CODE EXECUTOR =====\n")

    file_path = None

    try:

        # Step 1: Check Docker availability

        print("Checking Docker status...")

        docker_check = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            text=True,
            timeout=20
        )

        if docker_check.returncode != 0:

            raise RuntimeError(
                "Docker is not running. Start Docker Desktop first."
            )

        # Step 2: Check Docker image

        print("Checking Docker image...")

        image_check = subprocess.run(
            ["docker", "image", "inspect", DOCKER_IMAGE],
            capture_output=True,
            text=True,
            timeout=20
        )

        if image_check.returncode != 0:

            print("Downloading Python Docker image...")

            subprocess.run(
                ["docker", "pull", DOCKER_IMAGE],
                check=True,
                timeout=300
            )

        # Step 3: Create temporary Python file

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as file:

            file.write(code)
            file_path = file.name

        docker_file_path = Path(file_path).resolve().as_posix()

        # Step 4: Docker sandbox execution

        print("Starting Docker sandbox...")

        command = [
            "docker", "run", "--rm",
            "--network", "none",
            "--memory=256m",
            "--cpus=0.5",
            "--pids-limit=64",
            "--read-only",
            "--security-opt", "no-new-privileges",
            "--cap-drop", "ALL",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
            "--mount",
            f"type=bind,source={docker_file_path},target=/app/experiment.py,readonly",
            "-w", "/app",
            DOCKER_IMAGE,
            "python", "/app/experiment.py"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=120
        )

        print("\n===== EXPERIMENT OUTPUT =====")

        if result.stdout:
            print(result.stdout)

        if result.stderr:
            print("\nErrors:")
            print(result.stderr)

        if result.returncode == 0:

            print("\nExperiment executed successfully!")

        else:

            print("\nExperiment failed!")

        return {
            "success": result.returncode == 0,
            "output": result.stdout,
            "error": result.stderr
        }

    except subprocess.TimeoutExpired:

        print("\nError: Docker execution timed out.")

        return {
            "success": False,
            "output": "",
            "error": "Docker execution time limit exceeded."
        }

    except Exception as e:

        print("\nExecution Error:", e)

        return {
            "success": False,
            "output": "",
            "error": str(e)
        }

    finally:

        if file_path and os.path.exists(file_path):

            os.remove(file_path)


def execute_generated_experiment():

    experiment_file = (
        Path(__file__).parent / "generated_experiment.py"
    )

    if not experiment_file.exists():

        print("Error: generated_experiment.py not found.")

        return {
            "success": False,
            "output": "",
            "error": "Generated experiment file not found."
        }

    print("\nExecuting AI-generated experiment...")

    code = experiment_file.read_text(encoding="utf-8")

    return execute_python_code(code)


if __name__ == "__main__":

    sample_code = """
print("Scientific Discovery Experiment")

a = 10
b = 20

result = a + b

print("Addition Result:", result)
"""

    execute_python_code(sample_code)