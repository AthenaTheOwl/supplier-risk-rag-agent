from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_micron_starter_question_cites_the_december_quarter_without_a_key():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    ask = next(tab for tab in app.tabs if tab.label == "Ask filings")
    assert "Micron" in ask.text_input[0].value
    next(button for button in ask.button if button.label == "Ask").click().run()
    assert not app.exception
    assert (
        "No customer accounted for 10% or more of total revenue for the first three months of 2027."
        in [chunk.value for chunk in app.code]
    )


def test_compare_two_quarters_and_reverse_the_selection_without_a_key():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    comparison = next(tab for tab in app.tabs if tab.label == "Compare filings")
    assert not app.exception
    assert ["16%" in chunk.value for chunk in comparison.code] == [True, False]
    assert "14%, 11%, and 11%" in comparison.code[1].value
    assert [item.value for item in comparison.markdown if "original SEC filing" in item.value] == [
        "[Read the original SEC filing](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm)",
        "[Read the original SEC filing](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm)",
    ]
    first = next(box for box in comparison.selectbox if box.label == "First filing")
    first.select("0001045810-26-000101").run()
    comparison = next(tab for tab in app.tabs if tab.label == "Compare filings")
    assert not app.exception
    assert ["16%" in chunk.value for chunk in comparison.code] == [False, True]
