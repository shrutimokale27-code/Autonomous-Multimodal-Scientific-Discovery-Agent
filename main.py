import arxiv
import pandas as pd
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "research_papers.csv"


# ==========================================
# 1. ARXIV PAPER COLLECTION
# ==========================================

def collect_arxiv_papers(topic, max_results=10):

    print("\n===== ARXIV PAPER COLLECTION =====")

    papers_data = []

    try:

        client = arxiv.Client()

        search = arxiv.Search(
            query=topic,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )

        for paper in client.results(search):

            print("\nTitle:", paper.title)

            papers_data.append({

                "Title": paper.title,

                "Authors": ", ".join(
                    author.name for author in paper.authors
                ),

                "Published": str(paper.published.date()),

                "Summary": paper.summary.replace("\n", " "),

                "PDF": paper.pdf_url,

                "Source": "ArXiv",

                "PMID": ""

            })

        print("\nArXiv Papers Collected:", len(papers_data))

    except Exception as error:

        print("ArXiv Error:", error)

    return papers_data


# ==========================================
# 2. PUBMED PAPER COLLECTION
# ==========================================

def collect_pubmed_papers(topic, max_results=10):

    print("\n===== PUBMED PAPER COLLECTION =====")

    papers_data = []

    try:

        # Search PubMed database

        search_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
            + urllib.parse.urlencode({

                "db": "pubmed",

                "term": topic,

                "retmax": max_results,

                "sort": "date",

                "retmode": "json"

            })
        )

        request = urllib.request.Request(
            search_url,
            headers={"User-Agent": "ScientificDiscoveryAgent/1.0"}
        )

        with urllib.request.urlopen(request, timeout=30) as response:

            search_data = response.read().decode("utf-8")

        import json

        search_result = json.loads(search_data)

        pmids = search_result.get(
            "esearchresult", {}
        ).get("idlist", [])

        if not pmids:

            print("No PubMed papers found.")

            return papers_data

        # Fetch paper details

        fetch_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
            + urllib.parse.urlencode({

                "db": "pubmed",

                "id": ",".join(pmids),

                "rettype": "abstract",

                "retmode": "xml"

            })
        )

        request = urllib.request.Request(
            fetch_url,
            headers={"User-Agent": "ScientificDiscoveryAgent/1.0"}
        )

        with urllib.request.urlopen(request, timeout=30) as response:

            xml_data = response.read()

        root = ET.fromstring(xml_data)

        for article in root.findall(".//PubmedArticle"):

            pmid = article.findtext(
                ".//PMID",
                default=""
            )

            title_element = article.find(".//ArticleTitle")

            title = "".join(title_element.itertext()) if title_element is not None else ""

            abstract_parts = article.findall(
                ".//Abstract/AbstractText"
            )

            abstract = " ".join(
                "".join(part.itertext())
                for part in abstract_parts
            )

            authors = []

            for author in article.findall(".//Author"):

                last = author.findtext("LastName", "")

                first = author.findtext("ForeName", "")

                name = f"{first} {last}".strip()

                if name:

                    authors.append(name)

            pub_date = article.find(".//PubDate")

            published = ""

            if pub_date is not None:

                year = pub_date.findtext("Year", "")

                month = pub_date.findtext("Month", "")

                day = pub_date.findtext("Day", "")

                published = " ".join(
                    part for part in [year, month, day] if part
                )

            papers_data.append({

                "Title": title,

                "Authors": ", ".join(authors),

                "Published": published,

                "Summary": abstract,

                "PDF": "",

                "Source": "PubMed",

                "PMID": pmid

            })

            print("\nTitle:", title)

        print("\nPubMed Papers Collected:", len(papers_data))

    except Exception as error:

        print("PubMed Error:", error)

    return papers_data


# ==========================================
# 3. COMBINED RESEARCH PAPER COLLECTION
# ==========================================

def search_research_papers(topic, max_results=10):

    print("\n========================================")

    print("SCIENTIFIC RESEARCH PAPER COLLECTION")

    print("========================================")

    print("Research Topic:", topic)

    arxiv_papers = collect_arxiv_papers(
        topic,
        max_results
    )

    pubmed_papers = collect_pubmed_papers(
        topic,
        max_results
    )

    all_papers = arxiv_papers + pubmed_papers

    if not all_papers:

        print("\nNo research papers collected.")

        return None

    df = pd.DataFrame(all_papers)

    # Remove duplicate titles

    df.drop_duplicates(
        subset=["Title"],
        inplace=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    print("\n========================================")

    print("RESEARCH COLLECTION SUMMARY")

    print("========================================")

    print("ArXiv Papers:", len(arxiv_papers))

    print("PubMed Papers:", len(pubmed_papers))

    print("Total Unique Papers:", len(df))

    print("\nSaved successfully:", OUTPUT_FILE)

    return df


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    search_research_papers(
        topic="Artificial Intelligence",
        max_results=10
    )