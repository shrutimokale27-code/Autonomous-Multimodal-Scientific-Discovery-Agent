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

    df = pd.read_csv(CSV_FILE)

    df["Text"] = (
        df["Title"].fillna("") + " " +
        df["Summary"].fillna("")
    )

    print("\nLoading embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("\nGenerating embeddings...")

    embeddings = model.encode(
        df["Text"].tolist(),
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    print("\nCreating FAISS index...")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    print("\nRAG Engine built successfully!")
    print("Total Research Papers:", len(df))
    print("Embedding Dimensions:", dimension)

    return model, index, df


def search_research(query, model, index, df, top_k=3):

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

    scores, indices = index.search(query_embedding, top_k)

    for rank, (score, idx) in enumerate(
        zip(scores[0], indices[0]), start=1
    ):

        if idx == -1:
            continue

        print("\nResult:", rank)
        print("Title:", df.iloc[idx]["Title"])
        print("Similarity Score:", round(float(score), 4))
        print("Summary:", df.iloc[idx]["Summary"][:300])


if __name__ == "__main__":

    model, index, df = build_rag_engine()

    search_research(
        "Artificial Intelligence research and autonomous AI agents",
        model,
        index,
        df
    )