import arxiv

def search_research_papers(topic):
    client = arxiv.Client()

    search = arxiv.Search(
        query=topic,
        max_results=5,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    print("\nResearch Papers Found:\n")

    for paper in client.results(search):
        print("Title:", paper.title)
        print("Authors:", ", ".join(
            author.name for author in paper.authors
        ))
        print("Published:", paper.published.date())
        print("PDF:", paper.pdf_url)
        print("-" * 60)


search_research_papers("Artificial Intelligence")