# NZ Tenancy QA

A beginner-friendly learning project exploring semantic search and question answering over official New Zealand tenancy guidance.

The project collects information from official Tenancy Services webpages, processes the text into smaller chunks, stores the chunks in SQLite, and creates vector embeddings for semantic search.

**Disclaimer:** This project is for educational purposes only and is not legal advice. Always check current official guidance or seek qualified advice for your situation.

## Current Progress

- [x] Created a public GitHub repository.
- [x] Collected 13 official Tenancy Services webpages.
- [x] Built a webpage text extraction script.
- [x] Cleaned and processed the collected text.
- [x] Split the documents into 133 text chunks.
- [x] Stored the chunks in a SQLite database.
- [x] Generated vector embeddings using `all-MiniLM-L6-v2`.
- [x] Created a semantic search command-line tool.
- [x] Tested retrieval for general bond and pet bond questions.

## Project Technologies

- Python
- SQLite
- Sentence Transformers
- all-MiniLM-L6-v2
- NumPy
- Git and GitHub

## Project Structure

```text
nz-tenancy-qa/
├── data/
│   ├── raw/
│   ├── processed/
│   │   ├── chunks.json
│   │   └── embeddings.npy
│   └── tenancy.db
├── src/
│   ├── fetch_sources.py
│   ├── clean_text.py
│   ├── chunk_text.py
│   ├── import_chunks.py
│   ├── build_index.py
│   └── search.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup

Create a virtual environment:

```powershell
py -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Data Processing Workflow

Run the following scripts in order:

### 1. Fetch official sources

```powershell
.\.venv\Scripts\python.exe src/fetch_sources.py
```

### 2. Clean extracted text

```powershell
.\.venv\Scripts\python.exe src/clean_text.py
```

### 3. Generate text chunks

```powershell
.\.venv\Scripts\python.exe src/chunk_text.py
```

### 4. Import chunks into SQLite

```powershell
.\.venv\Scripts\python.exe src/import_chunks.py
```

### 5. Build the vector index

```powershell
.\.venv\Scripts\python.exe src/build_index.py
```

## Semantic Search

Run a search using a natural-language question:

```powershell
.\.venv\Scripts\python.exe src/search.py "How much pet bond can a landlord charge in New Zealand?"
```

The search tool generates a query embedding and retrieves the most semantically similar text chunks from the vector index.

Each result includes:
- Similarity score
- Chunk index
- Source title
- Official source URL
- Retrieved text

## Current Dataset

| Item | Current Status |
|---|---:|
| Official webpages | 13 |
| Text chunks | 133 |
| Embedding model | all-MiniLM-L6-v2 |
| Vector dimensions | 384 |
| Database | SQLite |

Chunking configuration:
- Chunk size: approximately 500 characters
- Overlap: 50 characters

## Retrieval Tests

Tested the following questions:

| Question | Top Result | Similarity |
|---|---|---:|
| How much pet bond can a landlord charge in New Zealand? | Charging a pet bond | 0.7895 |
| What is the maximum general bond a landlord can charge? | Charging a general bond | 0.7450 |

Both tests successfully retrieved the relevant official guidance.

## Future Improvements

- Improve retrieval accuracy with reranking.
- Explore metadata filtering by source and topic.
- Develop a retrieval-augmented generation (RAG) question-answering interface.
- Improve source attribution and answer generation.
- Add more official Tenancy Services guidance.

## Important Notes

The SQLite database and generated vector index are local project artifacts and are excluded from Git using `.gitignore`.

This project is a learning exercise and does not replace official tenancy guidance or professional legal advice.