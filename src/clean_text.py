from __future__ import annotations

import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"


def clean_text(text: str) -> str:
    """Normalize Unicode and whitespace while keeping paragraph boundaries."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = "".join(char for char in text if char in "\n\t" or unicodedata.category(char)[0] != "C")

    cleaned_lines: list[str] = []
    for line in text.split("\n"):
        line = re.sub(r"[\t ]+", " ", line).strip()
        cleaned_lines.append(line)

    cleaned = "\n".join(cleaned_lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip() + "\n"


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(path for path in RAW_DIR.glob("*.txt") if path.is_file())
    if not files:
        raise SystemExit(f"No .txt source files found in {RAW_DIR}")

    for source_path in files:
        original = source_path.read_text(encoding="utf-8")
        cleaned = clean_text(original)
        target_path = PROCESSED_DIR / source_path.name
        target_path.write_text(cleaned, encoding="utf-8", newline="\n")
        print(f"Cleaned {source_path.name}: {len(original.split())} -> {len(cleaned.split())} words")


if __name__ == "__main__":
    main()
