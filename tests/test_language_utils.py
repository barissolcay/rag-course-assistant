from src.language_utils import detect_language, resolve_answer_language


def test_detect_turkish_from_characters():
    assert detect_language("Risk değerlendirmesi nedir?") == "tr"


def test_detect_english_default():
    assert detect_language("What is self attention?") == "en"


def test_resolve_explicit_language():
    assert resolve_answer_language("What is AI?", "Türkçe") == "tr"
    assert resolve_answer_language("Risk nedir?", "English") == "en"
