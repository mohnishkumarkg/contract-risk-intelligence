import pytest

from src.preprocessing.character_cleaner import normalize_characters


class TestCharacterNormalizer:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("\u201cAgreement\u201d", '"Agreement"'),
            ("\u2018shall\u2019", "'shall'"),
            ("\u2013", "-"),
            ("\u2014", "-"),
            ("\u2011", "-"),
        ],
    )
    def test_normalizes_quotes_and_hyphens(self, text, expected):
        assert normalize_characters(text) == expected

    def test_preserves_currency_percent_section_and_mathematical_minus(self):
        text = "₹ $ % § −"

        assert normalize_characters(text) == text

    def test_empty_text_is_unchanged(self):
        assert normalize_characters("") == ""
