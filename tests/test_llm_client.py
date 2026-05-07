from src.llm_client import sanitize_model_text


def test_sanitize_model_text_removes_think_block():
    assert sanitize_model_text("<think>hidden reasoning</think>\nFinal answer.") == "Final answer."


def test_sanitize_model_text_removes_bare_tags():
    assert "think" not in sanitize_model_text("<think>Hidden without close").lower()
