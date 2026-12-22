
import arxiv
import pandas as pd
from pathlib import Path


def search_research_papers(topic, max_results=10):

    print("\n===== RESEARCH PAPER COLLECTION =====\n")
    print("Research Topic:", topic)

    try:
        client = arxiv.Client()

        search = arxiv.Search(
            query=topic,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )

        papers_data = []

        for paper in client.results(search):

            print("\nTitle:", paper.title)
            print("Published:", paper.published.date())

            papers_data.append({
                "Title": paper.title,
                "Authors": ", ".join(
                    author.name for author in paper.authors
                ),
                "Published": str(paper.published.date()),
                "Summary": paper.summary.replace("\n", " "),
                "PDF": paper.pdf_url
            })

            print("-" * 60)

        if not papers_data:
            print("No research papers found.")
            return None

        df = pd.DataFrame(papers_data)

        output_file = Path(__file__).parent / "research_papers.csv"

        df.to_csv(output_file, index=False)

        print("\nTotal Papers Collected:", len(df))
        print("Research papers saved successfully!")
        print("Saved at:", output_file)

        return df

    except Exception as e:
        print("Error while collecting research papers:", e)
        return None


if __name__ == "__main__":

    search_research_papers(
        topic="Artificial Intelligence",
        max_results=10
    )
