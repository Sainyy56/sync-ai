import pytest
from app.answering import citation_quotes

def test_separated_quotes():
    source = "Policy\nFirst statement.\nHeading\nSecond statement."
    quote = "First statement. Second statement."
    assert citation_quotes(quote, source) == [
        "First statement.", "Second statement."
    ]

def test_fabricated_quote():
    source = "Refunds allowed within 14 days."
    with pytest.raises(ValueError):
        citation_quotes(
            "Refunds allowed within 365 days.",
            source
        )
