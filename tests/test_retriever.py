from src.retriever import _lexical_score


def test_lexical_score_boosts_exact_turkish_phrase():
    source = {"text": "Risk değerlendirmesinin yapılması potansiyel acil durumların listelenmesini içerir."}
    assert _lexical_score("Risk değerlendirmesi nedir? Kısaca açıkla.", source) > 0.5


def test_lexical_score_low_for_unrelated_text():
    source = {"text": "Word sense disambiguation is an NLP task."}
    assert _lexical_score("Risk değerlendirmesi nedir?", source) < 0.2
