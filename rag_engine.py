import pandas as pd
import numpy as np
import faiss

from pathlib import Path
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "research_papers.csv"


def build_rag_engine():

    print("\n===== RAG ENGINE =====")

    print("\nLoading research papers...")

    if not CSV_FILE.exists():
        raise FileNotFoundError("research_papers.csv not found.")

    df = pd.read_csv(CSV_FILE)

    required_columns = ["Title", "Summary"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    df["Text"] = (
        df["Title"].fillna("").astype(str) + " " +
        df["Summary"].fillna("").astype(str)
    )

    if df.empty:
        raise ValueError("No research papers available.")

    print("\nLoading embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("\nGenerating embeddings...")

    embeddings = model.encode(
        df["Text"].tolist(),
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    print("\nCreating FAISS index...")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    print("\nRAG Engine built successfully!")
    print("Total Research Papers:", len(df))
    print("Embedding Dimensions:", dimension)

    return model, index, df


def search_research(
    query,
    model,
    index,
    df,
    top_k=3
):

    print("\n===== SEMANTIC SEARCH =====")

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    top_k = min(top_k, len(df))

    scores, indices = index.search(
        query_embedding,
        top_k
    )

    retrieved_context = []

    for rank, (score, idx) in enumerate(
        zip(scores[0], indices[0]),
        start=1
    ):

        if idx == -1:
            continue

        paper = df.iloc[idx]

        title = str(paper["Title"])
        summary = str(paper["Summary"])

        print("\nResult:", rank)
        print("Title:", title)
        print("Similarity Score:", round(float(score), 4))
        print("Summary:", summary[:300])

        retrieved_context.append(
            f"""
Research Paper {rank}:

Title: {title}

Summary: {summary}

Similarity Score: {float(score):.4f}
"""
        )

    context = "\n".join(retrieved_context)

    return context


if __name__ == "__main__":

    model, index, df = build_rag_engine()

    context = search_research(
        "Artificial Intelligence research and autonomous AI agents",
        model,
        index,
        df,
        top_k=3
    )

    print("\nRetrieved Context:")
    print(context)