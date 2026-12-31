import os
import re
import sys
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, DenseVectorQuery


BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "research_papers.csv"
INDEX_NAME = "scientific-discovery-papers"
NAMESPACE = "research-papers"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
VECTOR_DIMENSION = 384


def clean_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def load_papers():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Could not find {CSV_PATH.name}. Run main.py first to create it."
        )

    df = pd.read_csv(CSV_PATH)

    required = {"Title", "Summary"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing CSV columns: {', '.join(sorted(missing))}. "
            f"Available columns: {', '.join(df.columns)}"
        )

    papers = []
    for row_number, row in df.iterrows():
        title = clean_text(row.get("Title"))
        summary = clean_text(row.get("Summary"))

        if not title and not summary:
            continue

        # Include title and abstract/summary in the semantic representation.
        text = f"Title: {title}\nAbstract: {summary}".strip()

        papers.append({
            "id": f"paper-{row_number + 1}",
            "title": title or f"Untitled paper {row_number + 1}",
            "text": text,
            "source": clean_text(row.get("Source")),
            "authors": clean_text(row.get("Authors")),
            "published": clean_text(row.get("Published")),
            "pmid": clean_text(row.get("PMID")),
        })

    if not papers:
        raise ValueError("No usable research papers found in research_papers.csv.")

    return papers


def get_pinecone_index():
    load_dotenv(BASE_DIR / ".env", override=False)
    api_key = os.getenv("PINECONE_API_KEY")

    if not api_key:
        raise RuntimeError(
            "PINECONE_API_KEY was not found. Check the .env file in the project folder."
        )

    pc = Pinecone(api_key=api_key)

    existing_names = {
        item.name for item in pc.indexes.list()
    }

    if INDEX_NAME not in existing_names:
        print(f"Creating Pinecone index: {INDEX_NAME}")
        pc.indexes.create(
            name=INDEX_NAME,
            schema={
                "fields": {
                    "embedding": {
                        "type": "dense_vector",
                        "dimension": VECTOR_DIMENSION,
                        "metric": "cosine",
                    }
                }
            },
            deployment={
                "deployment_type": "managed",
                "cloud": "aws",
                "region": "us-east-1",
            },
        )
        print("Pinecone index created and ready.")

    return pc.index(INDEX_NAME)


def upsert_papers(index, papers, model):
    texts = [paper["text"] for paper in papers]
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    documents = []
    for paper, embedding in zip(papers, embeddings):
        documents.append({
            "_id": paper["id"],
            "embedding": embedding.tolist(),
            "title": paper["title"][:1000],
            "source": paper["source"][:100],
            "authors": paper["authors"][:1000],
            "published": paper["published"][:100],
            "pmid": paper["pmid"][:100],
        })

    response = index.documents.upsert(
        namespace=NAMESPACE,
        documents=documents,
    )
    print(f"Accepted for upsert: {response.upserted_count} papers")
    return model


def run_semantic_search(index, model, query, top_k=5):
    query_vector = model.encode(
        query,
        normalize_embeddings=True,
    ).tolist()

    response = index.documents.search(
        namespace=NAMESPACE,
        top_k=top_k,
        score_by=[
            DenseVectorQuery(
                field="embedding",
                values=query_vector,
            )
        ],
        include_fields=["title", "source", "authors", "published", "pmid"],
    )

    print("\n========================================")
    print("PINECONE SEMANTIC SEARCH RESULTS")
    print("========================================")
    print(f"Query: {query}")

    if not response.matches:
        print("No matches returned yet. Pinecone upserts can take a short time to become searchable.")
        return

    for rank, match in enumerate(response.matches, start=1):
        title = match.get("title", "Title unavailable")
        source = match.get("source", "Unknown")
        print(f"\n{rank}. {title}")
        print(f"   Source: {source}")
        print(f"   Similarity score: {match.score:.4f}")


def main():
    print("========================================")
    print("PINECONE VECTOR DATABASE INTEGRATION")
    print("========================================")

    papers = load_papers()
    print(f"Research papers loaded: {len(papers)}")

    print(f"\nLoading embedding model: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)

    index = get_pinecone_index()
    upsert_papers(index, papers, model)

    # Pinecone writes are eventually consistent; allow a short indexing interval.
    time.sleep(3)

    query = "What are recent methods and applications of artificial intelligence?"
    run_semantic_search(index, model, query, top_k=5)

    print("\nPinecone integration run finished.")
    print(f"Index: {INDEX_NAME}")
    print(f"Namespace: {NAMESPACE}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nPINECONE INTEGRATION ERROR: {exc}")
        sys.exit(1)
