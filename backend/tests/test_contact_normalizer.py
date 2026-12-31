from app.utils.contact_normalizer import normalize_phone, normalize_url


def test_contact_normalizers():
    assert normalize_url("github.com/dev.") == "https://github.com/dev"
    assert normalize_url("https://linkedin.com/in/x") == "https://linkedin.com/in/x"
    assert normalize_url(None) is None
    assert normalize_phone("+1 (415) 555-0192") == "+14155550192"
    assert normalize_phone("123") is None
