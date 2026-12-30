from prompting import render, PANTRY


def test_total_renders():
    text = render("total", pantry=PANTRY,
                  question="Total cost?")
    assert "eggs 12 USD 3.20" in text
    assert "Question: Total cost?" in text
    assert "$" not in text
