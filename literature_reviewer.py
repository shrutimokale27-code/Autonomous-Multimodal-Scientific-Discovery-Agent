
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).parent


def identify_research_area(text):

    text = str(text).lower()

    research_areas = {
        "Machine Learning": ["machine learning", "deep learning"],
        "Natural Language Processing": [
            "language model", "nlp", "text generation"
        ],
        "Computer Vision": [
            "computer vision", "image recognition", "visual"
        ],
        "Robotics": ["robot", "robotics", "manipulation"],
        "Reinforcement Learning": [
            "reinforcement learning", "policy learning"
        ],
        "Generative AI": [
            "generative ai", "generation", "llm"
        ],
        "Multimodal AI": ["multimodal", "vision-language"]
    }

    for area, keywords in research_areas.items():
        if any(keyword in text for keyword in keywords):
            return area

    return "Artificial Intelligence - General"


def find_research_gap(summary):

    summary = str(summary).lower()

    gap_keywords = [
        "limitation",
        "future work",
        "remains challenging",
        "open question",
        "research gap",
        "remains an open problem"
    ]

    found = [
        keyword for keyword in gap_keywords
        if keyword in summary
    ]

    if found:
        return (
            "Potential research gap indicators found: "
            + ", ".join(found)
            + ". Further full-paper review is required."
        )

    return (
        "No explicit research gap identified in the abstract. "
        "Full-paper analysis is required."
    )


def review_literature(file_name="research_papers.csv"):

    input_file = BASE_DIR / file_name
    output_file = BASE_DIR / "literature_review.csv"

    try:

        df = pd.read_csv(input_file)

        required_columns = [
            "Title", "Authors", "Published", "Summary"
        ]

        for column in required_columns:
            if column not in df.columns:
                print("Missing column:", column)
                return None

        if df.empty:
            print("No research papers available.")
            return None

        review_data = []

        print("\n===== LITERATURE REVIEW =====\n")

        for index, paper in df.iterrows():

            title = paper["Title"]
            authors = paper["Authors"]
            published = paper["Published"]
            summary = paper["Summary"]

            research_area = identify_research_area(summary)

            research_gap = find_research_gap(summary)

            print(f"\nPaper {index + 1}")
            print("Title:", title)
            print("Authors:", authors)
            print("Published:", published)
            print("Research Area:", research_area)

            print("\nAbstract Summary:")
            print(str(summary)[:500])

            print("\nPotential Research Gap:")
            print(research_gap)

            print("-" * 60)

            review_data.append({
                "Title": title,
                "Authors": authors,
                "Published": published,
                "Research_Area": research_area,
                "Summary": summary,
                "Potential_Research_Gap": research_gap
            })

        review_df = pd.DataFrame(review_data)

        review_df.to_csv(output_file, index=False)

        print("\nTotal Papers Reviewed:", len(review_df))
        print("Literature review completed!")
        print("Saved at:", output_file)

        return review_df

    except FileNotFoundError:

        print("Error: research_papers.csv not found.")

    except Exception as e:

        print("Error during literature review:", e)

    return None


if __name__ == "__main__":

    review_literature()
