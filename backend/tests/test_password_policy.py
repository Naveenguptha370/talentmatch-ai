from app.utils.password_policy import evaluate_password


def test_evaluate_password_strength():
    weak = evaluate_password("short")
    assert weak["valid"] is False
    assert weak["strength"] == "weak"

    strong = evaluate_password("Str0ng!Password2026")
    assert strong["valid"] is True
    assert strong["strength"] == "strong"
    assert strong["score"] == 5
