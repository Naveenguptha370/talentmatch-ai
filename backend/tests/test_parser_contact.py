from app.ai.parser import extract_contact_info


def test_extract_contact_info():
    text = "Ada Lovelace\nada@analytical.org | +1 (415) 555-0100 | linkedin.com/in/adalovelace | github.com/ada | https://ada.dev"
    c = extract_contact_info(text)
    assert c["name"] == "Ada Lovelace"
    assert c["email"] == "ada@analytical.org"
    assert c["phone"] is not None
    assert "linkedin.com/in/adalovelace" in c["linkedin"]
    assert "github.com/ada" in c["github"]
    assert c["portfolio"] == "https://ada.dev"
