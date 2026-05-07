# Data Pipeline

The ingestion pipeline scans `data/raw/<course>/`, extracts text per document type, applies OCR only when PDF native extraction is insufficient, cleans text, creates deterministic chunks with metadata, embeds chunks, and writes them to ChromaDB.
