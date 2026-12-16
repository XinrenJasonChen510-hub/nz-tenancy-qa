from __future__ import annotations

import json
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_PATH = PROCESSED_DIR / "chunks.json"
CHUNK_SIZE = 500
OVERLAP = 50


def parse_document(path: Path) -> tuple[dict[str, str], str]:
    content = path.read_text(encoding="utf-8")
    header, separator, body = content.partition("\n\n")
    metadata: dict[str, str] = {"file": path.name}
    if separator:
        for line in header.splitlines():
            key, colon, value = line.partition(":")
            if colon:
                metadata[key.strip().lower().replace(" ", "_")] = value.strip()
        return metadata, body.strip()
    return metadata, content.strip()


def make_chunks(text: str, metadata: dict[str, str]) -> list[dict[str, object]]:
    chunks: list[dict[str, object]] = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            lower_bound = start + int(CHUNK_SIZE * 0.8)
            sentence_boundaries = [
                text.rfind(marker, lower_bound, end) + len(marker)
                for marker in (". ", "? ", "! ", "\n")
            ]
            sentence_boundary = max(sentence_boundaries, default=-1)
            if sentence_boundary > lower_bound:
                end = sentence_boundary
            else:
                word_boundary = text.rfind(" ", lower_bound, end)
                if word_boundary > start:
                    end = word_boundary
        chunk_text = text[start:end].strip()
        if chunk_text:
            chunks.append(
                {
                    "chunk_index": len(chunks) + 1,
                    "start_char": start,
                    "end_char": end,
                    "char_count": len(chunk_text),
                    "text": chunk_text,
                    "source": metadata,
                }
            )
        if end >= len(text):
            break
        next_start = max(start + 1, end - OVERLAP)

        space_pos = text.find(" ", next_start, end)
        newline_pos = text.find("\n", next_start, end)

        valid_positions = [
            pos for pos in (space_pos, newline_pos)
            if pos >= 0
        ]

        start = min(valid_positions) + 1 if valid_positions else next_start
    return chunks


def main() -> None:
    documents = sorted(
        path for path in PROCESSED_DIR.glob("*.txt") if path.is_file()
    )
    if not documents:
        raise SystemExit(f"No cleaned .txt files found in {PROCESSED_DIR}")

    all_chunks: list[dict[str, object]] = []
    for path in documents:
        metadata, text = parse_document(path)
        chunks = make_chunks(text, metadata)
        for chunk in chunks:
            chunk["id"] = f"{path.stem}-{chunk['chunk_index']:04d}"
        all_chunks.extend(chunks)
        print(f"{path.name}: {len(chunks)} chunks")

    OUTPUT_PATH.write_text(
        json.dumps(all_chunks, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"\nSaved {len(all_chunks)} chunks to {OUTPUT_PATH.relative_to(ROOT)}")
    print("\nThree random chunks to review:\n")
    for chunk in random.sample(all_chunks, min(3, len(all_chunks))):
        preview = " ".join(str(chunk["text"]).split())[:240]
        source = chunk["source"]
        print(f"- {chunk['id']} | {source.get('title', source.get('file', 'unknown'))}")
        print(f"  {preview}\n")


if __name__ == "__main__":
    main()
