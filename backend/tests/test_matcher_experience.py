from app.ai.matcher import compute_experience_score


def test_experience_fit_curve():
    assert compute_experience_score(4.0, 2.0, 6.0) == 100.0
    under = compute_experience_score(1.0, 4.0, 7.0)
    assert 15.0 <= under < 60.0
    over = compute_experience_score(15.0, 2.0, 5.0)
    assert 65.0 <= over < 100.0
