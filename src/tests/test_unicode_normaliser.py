import pytest

from src.preprocessing.unicode_normaliser import normalize_unicode


class TestUnicodeNormalizer:
    def test_normalizes_text_to_nfc(self):
        assert normalize_unicode("Cafe\u0301") == "Café"

    def test_equivalent_unicode_representations_normalize_identically(self):
        composed = "Café"
        decomposed = "Cafe\u0301"

        assert normalize_unicode(composed) == normalize_unicode(decomposed)

    @pytest.mark.parametrize(
        ("text", "anomaly_name"),
        [
            ("replacement \uFFFD character", "replacement_character"),
            ("private use \uE000 character", "private_use_character"),
            ("unassigned \u0378 character", "unassigned_character"),
        ],
    )
    def test_reports_unicode_anomalies(self, text, anomaly_name):
        normalized, report = normalize_unicode(text, return_report=True)

        assert normalized == text
        assert report == {
            "anomaly_count": 1,
            "anomalies": {anomaly_name: 1},
        }

    def test_report_is_optional(self):
        result = normalize_unicode("A\u030A")

        assert result == "Å"
        assert isinstance(result, str)

    def test_empty_text_and_empty_audit_report(self):
        assert normalize_unicode("") == ""
        assert normalize_unicode("", return_report=True) == (
            "",
            {"anomaly_count": 0, "anomalies": {}},
        )
