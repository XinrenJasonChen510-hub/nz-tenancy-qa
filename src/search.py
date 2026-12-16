from __future__ import annotations

import argparse
import os
import sqlite3
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "tenancy.db"
EMBEDDINGS_PATH = ROOT / "data" / "processed" / "embeddings.npy"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_CACHE = ROOT / ".model_cache"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search New Zealand tenancy guidance by meaning.",
        usage='python src/search.py "your question"',
    )
    parser.add_argument("question", help="A natural-language question")
    args = parser.parse_args()

    if not EMBEDDINGS_PATH.exists():
        print("Embedding index not found. Run python src/build_index.py first.")
        raise SystemExit(1)
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        raise SystemExit(1)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT chunk_id, chunk_index, title, source_url, text
            FROM chunks
            ORDER BY id
        """).fetchall()
    finally:
        conn.close()

    chunks = [dict(row) for row in rows]

    embeddings = np.load(EMBEDDINGS_PATH, allow_pickle=False)

    if not chunks:
        print("The chunks table is empty.")
        raise SystemExit(1)

    if embeddings.ndim != 2 or embeddings.shape[0] != len(chunks):
        print(
            "Index/chunk mismatch: "
            f"{len(chunks)} chunks but embedding shape {embeddings.shape}."
        )
        raise SystemExit(1)

    os.environ.setdefault("HF_HOME", str(MODEL_CACHE))
    os.environ.setdefault("SENTENCE_TRANSFORMERS_HOME", str(MODEL_CACHE))
    model = SentenceTransformer(MODEL_NAME, cache_folder=str(MODEL_CACHE))
    query_vector = np.asarray(
        model.encode([args.question], convert_to_numpy=True)[0],
        dtype=np.float32,
    )

    denominator = np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_vector)
    scores = np.divide(
        embeddings @ query_vector,
        denominator,
        out=np.zeros(len(chunks), dtype=np.float32),
        where=denominator != 0,
    )
    top_indices = np.argsort(scores)[::-1][:20]

    print(f'Top results for: "{args.question}"\n')
    for rank, index in enumerate(top_indices, start=1):
        chunk = chunks[int(index)]
        title = chunk.get("title") or "Unknown title"
        url = chunk.get("source_url") or "Unknown URL"
        snippet = " ".join(str(chunk.get("text", "")).split())[:500]
        print(f"{rank}. Similarity: {float(scores[index]):.4f}")
        print(f"   Chunk index: {chunk.get('chunk_index', index)}")
        print(f"   Title: {title}")
        print(f"   URL: {url}")
        print(f"   Text: {snippet}")
        print()


if __name__ == "__main__":
    main()

