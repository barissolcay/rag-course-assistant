# RAG Course Assistant

Local RAG application for asking source-grounded questions over course materials.

## Features

- Reads course folders under `data/raw/<course>/`.
- Supports PDF, DOCX, and optional PPTX ingestion.
- Uses native PDF extraction first and OCR fallback only for low-text pages.
- Chunks documents with source metadata.
- Embeds chunks with a multilingual sentence-transformer model.
- Stores vectors in local ChromaDB.
- Retrieves sources with optional course filtering.
- Uses MiniMax through an OpenAI-compatible API only for final answer generation.
- Provides a Streamlit interface with answer language, top-k, and developer source options.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `MINIMAX_API_KEY`.

The default LLM is `MiniMax-M3`; override `MINIMAX_MODEL` in `.env` if you want to pin a different MiniMax release.

For OCR fallback on Windows, install Tesseract OCR separately and make sure `tesseract` is available on PATH. The app can still run without OCR, but image-based PDFs will have weaker coverage.

## Build The Index

```powershell
python scripts/inspect_documents.py
python scripts/build_index.py
```

The quality report is written to `data/processed/reports/document_quality_report.md`.

## Run The App

```powershell
streamlit run app.py
```

## Useful Smoke Tests

```powershell
python scripts/test_retrieval.py "Self-attention mekanizması nedir?" --course nlp
python scripts/test_llm.py
pytest
```

## Data Notes

Real course materials are expected under `data/raw/`, but that directory is ignored by git. Processed outputs and the local ChromaDB index are also ignored so the project can always rebuild the index from raw documents.
