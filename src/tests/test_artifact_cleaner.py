import pytest

from src.preprocessing.artifact_cleaner import clean_artifacts


class TestArtifactCleaner:
    def test_removes_null_and_unwanted_control_characters(self):
        assert clean_artifacts("A\x00B\x01C\x7fD") == "ABCD"

    def test_preserves_newline_tab_and_carriage_return(self):
        text = "line one\nline two\tcolumn\rline three"

        assert clean_artifacts(text) == text

    def test_preserves_currency_and_legal_symbols(self):
        text = "₹ $ € £ % § −"

        assert clean_artifacts(text) == text

    def test_removes_unicode_replacement_character(self):
        assert clean_artifacts("before\uFFFDafter") == "beforeafter"

    def test_reports_removal_counts_by_character_kind(self):
        cleaned, report = clean_artifacts("A\x00B\x00C\x01D\uFFFD", return_report=True)

        assert cleaned == "ABCD"
        assert report == {
            "removed_count": 4,
            "removed_characters": {
                "CONTROL_U+0000": 2,
                "CONTROL_U+0001": 1,
                "UNICODE_REPLACEMENT": 1,
            },
        }

    def test_report_is_optional(self):
        assert clean_artifacts("plain text") == "plain text"

    @pytest.mark.parametrize("text", ["", "\n\t\r"])
    def test_handles_empty_or_only_preserved_formatting(self, text):
        assert clean_artifacts(text, return_report=True) == (
            text,
            {"removed_count": 0, "removed_characters": {}},
        )
