from app.ai.parser import extract_contact_info, split_sections


def test_parser_handles_symbols_and_empty():
    assert split_sections("") == {}
    c = extract_contact_info("!!! ### $$$ @@@")
    assert c["email"] is None and c["phone"] is None
