from pathlib import Path

from streamlit.testing.v1 import AppTest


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
