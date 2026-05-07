from src.chunker import chunk_records, slugify, split_text


def test_slugify_ascii_and_stable():
    assert slugify("İş Sağlığı ve Güvenliği II") == "is_sagligi_ve_guvenligi_ii"


def test_split_text_filters_tiny_text():
    assert split_text("short") == []


def test_chunk_records_preserves_metadata():
    records = [
        {
            "course": "nlp",
            "file_name": "week.pdf",
            "source_type": "pdf",
            "page": 12,
            "slide": -1,
            "section": "",
            "extraction_method": "native",
            "text": "Sentence. " * 500,
        }
    ]
    chunks = chunk_records(records)
    assert chunks
    assert chunks[0]["course"] == "nlp"
    assert chunks[0]["page"] == 12
    assert chunks[0]["chunk_id"].startswith("nlp_week_p012_c")
