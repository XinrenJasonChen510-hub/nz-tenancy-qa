import json
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

JSON_PATH = ROOT / "data" / "processed" / "chunks.json"
DB_PATH = ROOT / "data" / "tenancy.db"


def validate_chunks(chunks: list) -> list[tuple]:
    if not isinstance(chunks, list) or not chunks:
        raise ValueError("The JSON file must contain a non-empty list.")

    rows = []
    seen_ids = set()

    for index, chunk in enumerate(chunks, start=1):
        if not isinstance(chunk, dict):
            raise ValueError(f"Chunk {index} must be a JSON object.")

        chunk_id = chunk.get("id")
        chunk_index = chunk.get("chunk_index")
        text = chunk.get("text")
        source = chunk.get("source")

        if not isinstance(chunk_id, str) or not chunk_id.strip():
            raise ValueError(f"Chunk {index} has an invalid ID.")

        if chunk_id in seen_ids:
            raise ValueError(f"Duplicate chunk ID found: {chunk_id}")

        seen_ids.add(chunk_id)

        if not isinstance(chunk_index, int) or chunk_index < 1:
            raise ValueError(f"Chunk {chunk_id} has an invalid chunk_index.")

        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Chunk {chunk_id} has empty text.")

        if not isinstance(source, dict):
            raise ValueError(f"Chunk {chunk_id} has invalid source metadata.")

        rows.append((
            chunk_id,
            chunk_index,
            source.get("title"),
            source.get("source_url"),
            text.strip(),
        ))

    return rows


def main() -> None:
    if not JSON_PATH.exists():
        raise SystemExit(f"Chunk file not found: {JSON_PATH}")

    if not DB_PATH.exists():
        raise SystemExit(f"Database not found: {DB_PATH}")

    with JSON_PATH.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    rows = validate_chunks(chunks)

    print(f"Validated {len(rows)} chunks.")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM chunks")

        conn.executemany("""
            INSERT INTO chunks
            (chunk_id, chunk_index, title, source_url, text)
            VALUES (?, ?, ?, ?, ?)
        """, rows)

        count = conn.execute(
            "SELECT COUNT(*) FROM chunks"
        ).fetchone()[0]

        if count != len(rows):
            raise RuntimeError(
                f"Expected {len(rows)} rows, but found {count}."
            )

    print(f"Successfully imported {len(rows)} chunks.")


if __name__ == "__main__":
    main()
