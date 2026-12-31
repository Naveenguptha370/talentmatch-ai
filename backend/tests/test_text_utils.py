from app.utils.text_utils import clean_skill_name, contains_phrase, normalize_whitespace, tokenize_words


def test_text_utils():
    assert normalize_whitespace("a\r\n\n\n\nb   c") == "a\n\nb c"
    assert clean_skill_name("  Node.js   ") == "Node.js"
    assert contains_phrase("built with react and sql", "react") is True
    assert contains_phrase("reactive programming", "react") is False
    assert "c++" in tokenize_words("Experience in C++ and Python")
