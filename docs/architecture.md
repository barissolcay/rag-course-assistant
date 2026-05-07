# Architecture

Raw course documents are loaded by format-specific loaders, cleaned, chunked, embedded with a multilingual sentence-transformer model, and persisted in ChromaDB. User questions are embedded locally, relevant chunks are retrieved with optional course filtering, and MiniMax receives only the retrieved context plus the question.
