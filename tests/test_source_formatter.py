from src.source_formatter import format_source, source_location


def test_pdf_source_location():
    source = {"source_type": "pdf", "page": 3, "chunk_index": 2}
    assert source_location(source) == "sayfa 3, chunk 2"


def test_format_source_with_score_and_extraction():
    source = {
        "course": "nlp",
        "file_name": "x.pdf",
        "source_type": "pdf",
        "page": 1,
        "chunk_index": 1,
        "score": 0.9,
        "extraction_method": "native",
    }
    formatted = format_source(source, 1, include_score=True, include_extraction=True)
    assert "[1]" in formatted
    assert "skor 0.900" in formatted
    assert "extraction native" in formatted
