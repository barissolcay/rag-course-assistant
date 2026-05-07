# Setup

1. Create and activate a Python virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set `MINIMAX_API_KEY`.
4. For OCR fallback on Windows, install Tesseract OCR and ensure `tesseract` is available on PATH.
5. Build the index with `python scripts/build_index.py`.
6. Run the app with `streamlit run app.py`.
