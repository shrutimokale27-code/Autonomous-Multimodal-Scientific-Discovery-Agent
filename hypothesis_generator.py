import pandas as pd
from pathlib import Path
import json
import urllib.request
import urllib.error


# Project directory
BASE_DIR = Path(__file__).parent

# Ollama configuration
MODEL_NAME = "llama3.2:1b"
OLLAMA_URL = "http://localhost:11434/api/generate"


def generate_with_ollama(
    title,
    research_area,
    summary,
    research_gap,
    rag_context=""
):
    """
    Generate a scientific hypothesis using Ollama
    with relevant research context retrieved through RAG.
    """

    prompt = f"""
You are an expert scientific research assistant.

Analyze the following research paper using the provided
research information and relevant RAG context.

Paper Title:
{title}

Research Area:
{research_area}

Research Abstract:
{summary[:2000]}

Existing Research Gap:
{research_gap}

Relevant Research Context Retrieved Using RAG:
{rag_context}

Your tasks:

1. Generate a specific and testable scientific hypothesis.
2. Generate a clear research question.
3. Describe an expected research outcome.

Instructions:
- Use the research paper information.
- Consider the relevant research context.
- Identify possible research gaps.
- Make the hypothesis measurable.
- Avoid generic statements.
- Do not invent experimental results.
- Do not claim that the hypothesis is proven.
- Keep each answer concise.
- If the RAG context is unavailable, use the paper information.

Return a valid JSON object with exactly these keys:

{{
    "hypothesis": "Scientific hypothesis",
    "research_question": "Research question",
    "expected_outcome": "Expected outcome"
}}
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.2,
            "num_predict": 400
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=180
        ) as response:

            api_result = json.loads(
                response.read().decode("utf-8")
            )

        model_response = api_result.get("response", "")

        if not model_response.strip():
            raise ValueError("Empty response from Ollama.")

        data = json.loads(model_response)

        required_fields = [
            "hypothesis",
            "research_question",
            "expected_outcome"
        ]

        for field in required_fields:

            if not isinstance(data.get(field), str):
                raise ValueError(
                    f"Invalid or missing field: {field}"
                )

            if not data[field].strip():
                raise ValueError(
                    f"Empty field: {field}"
                )

        return data

    except urllib.error.URLError as error:

        raise RuntimeError(
            f"Cannot connect to Ollama. "
            f"Make sure Ollama is running. Details: {error}"
        )


def generate_hypotheses(
    file_name="literature_review.csv",
    rag_context=""
):
    """
    Generate hypotheses for all research papers.
    Uses RAG context when provided.
    """

    input_file = BASE_DIR / file_name

    output_file = BASE_DIR / "research_hypotheses.csv"

    try:

        if not input_file.exists():

            print("Error: literature_review.csv not found.")
            print("Run literature_reviewer.py first.")

            return None

        df = pd.read_csv(input_file)

        required_columns = [
            "Title",
            "Research_Area",
            "Summary",
            "Potential_Research_Gap"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:

            print("Missing CSV columns:", missing_columns)
            return None

        if df.empty:

            print("No research papers found.")
            return None

        print("\n========================================")
        print(" AI SCIENTIFIC HYPOTHESIS GENERATOR")
        print("========================================")

        print("Model:", MODEL_NAME)
        print("Total Papers:", len(df))

        if rag_context.strip():
            print("RAG Context: Available")
        else:
            print("RAG Context: Not Available")

        hypotheses_data = []

        for index, paper in df.iterrows():

            title = str(paper["Title"])
            research_area = str(paper["Research_Area"])
            summary = str(paper["Summary"])
            research_gap = str(
                paper["Potential_Research_Gap"]
            )

            print(
                f"\nProcessing Paper {index + 1}/{len(df)}"
            )

            print("Title:", title)

            try:

                result = generate_with_ollama(
                    title=title,
                    research_area=research_area,
                    summary=summary,
                    research_gap=research_gap,
                    rag_context=rag_context
                )

                hypothesis = result["hypothesis"]

                research_question = result["research_question"]

                expected_outcome = result["expected_outcome"]

                generation_method = "Ollama LLM + RAG"

                print("\nHypothesis:")
                print(hypothesis)

                print("\nResearch Question:")
                print(research_question)

                print("\nExpected Outcome:")
                print(expected_outcome)

            except Exception as error:

                print("\nLLM Generation Failed:")
                print(error)

                print("Using fallback template.")

                hypothesis = (
                    f"Improving {research_area} methods "
                    f"discussed in '{title}' may improve "
                    f"measurable system performance."
                )

                research_question = (
                    f"How can the methods discussed in "
                    f"'{title}' be improved?"
                )

                expected_outcome = (
                    "Performance improvement should be "
                    "evaluated through controlled experiments."
                )

                generation_method = "Fallback Template"

            hypotheses_data.append({

                "Paper_Title": title,

                "Research_Area": research_area,

                "Hypothesis": hypothesis,

                "Research_Question": research_question,

                "Research_Gap": research_gap,

                "Expected_Outcome": expected_outcome,

                "Generation_Method": generation_method

            })

            print("-" * 60)

        # Convert results into DataFrame
        hypotheses_df = pd.DataFrame(hypotheses_data)

        # Save results
        hypotheses_df.to_csv(
            output_file,
            index=False,
            encoding="utf-8-sig"
        )

        # Generation statistics
        llm_count = sum(
            hypotheses_df["Generation_Method"] == "Ollama LLM + RAG"
        )

        fallback_count = sum(
            hypotheses_df["Generation_Method"] == "Fallback Template"
        )

        print("\n========================================")
        print(" HYPOTHESIS GENERATION SUMMARY")
        print("========================================")

        print("Total Papers:", len(hypotheses_df))
        print("LLM Generated:", llm_count)
        print("Fallback Generated:", fallback_count)

        print("\nHypothesis generation completed!")
        print("Saved at:", output_file)

        return hypotheses_df

    except Exception as error:

        print("\nError:", error)

        return None


if __name__ == "__main__":

    generate_hypotheses()