from app.utils.csv_export import rows_to_csv, sanitize_cell


def test_csv_formula_escape():
    assert sanitize_cell("=SUM(A1:A2)").startswith("'")
    out = rows_to_csv(["Name", "Score"], [["Alice", 92]])
    assert "Name,Score" in out and "Alice,92" in out
