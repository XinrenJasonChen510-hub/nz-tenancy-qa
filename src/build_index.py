from __future__ import annotations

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

# Keep downloaded model files out of tracked project data.
os.environ.setdefault("HF_HOME", str(MODEL_CACHE))
os.environ.setdefault("SENTENCE_TRANSFORMERS_HOME", str(MODEL_CACHE))


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit(f"Database not found: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)

    try:
        rows = conn.execute("""
            SELECT chunk_id, chunk_index, text
            FROM chunks
            ORDER BY id
        """).fetchall()
    finally:
        conn.close()

    if not rows:
        raise SystemExit("The chunks table contains no data.")

    chunks = [
        {
            "id": row[0],
            "chunk_index": row[1],
            "text": row[2],
        }
        for row in rows
    ]

    print(f"Loaded {len(chunks)} chunks from SQLite.")

    texts: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        if not isinstance(chunk, dict) or not isinstance(chunk.get("text"), str):
            raise SystemExit(f"Chunk {index} is missing a text string.")
        text = chunk["text"].strip()
        if not text:
            raise SystemExit(f"Chunk {index} has empty text.")
        texts.append(text)

    model = SentenceTransformer(MODEL_NAME, cache_folder=str(MODEL_CACHE))
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True,
    )
    embeddings = np.asarray(embeddings, dtype=np.float32)
    if embeddings.ndim != 2 or embeddings.shape[0] != len(chunks):
        raise SystemExit(
            f"Unexpected embedding shape {embeddings.shape} for {len(chunks)} chunks."
        )

    EMBEDDINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.save(EMBEDDINGS_PATH, embeddings)
    print(f"Chunk total: {len(chunks)}")
    print(f"Vector dimension: {embeddings.shape[1]}")
    print(f"Saved index: {EMBEDDINGS_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

