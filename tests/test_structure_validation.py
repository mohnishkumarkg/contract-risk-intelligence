from src.preprocessing.structure_validator import (
    extract_legal_patterns,
    validate_preservation,
)


class TestLegalStructureValidator:
    def test_extracts_requested_legal_structure_categories(self, sample_contract_text):
        found = extract_legal_patterns(sample_contract_text)

        assert "1.2.3" in found["clause_numbers"]
        assert "3.2" in found["clause_numbers"]
        assert found["percentages"] == ["12.5%"]
        assert found["currency"] == ["$12,500.00"]
        assert found["section_symbols"] == ["§ 14"]
        assert found["dates"] == ["2024-01-31"]
        assert found["years"] == ["2024"]
        assert found["legal_references"] == ["Section 14", "Article 3.2"]
        assert found["important_legal_terms"] == [
            "shall", "must", "indemnify", "confidentiality"
        ]

    def test_preservation_report_contains_original_cleaned_and_difference_fields(
        self, sample_contract_text
    ):
        report = validate_preservation(sample_contract_text, sample_contract_text)

        assert all(
            details
            == {
                "preserved": True,
                "original": details["original"],
                "cleaned": details["cleaned"],
                "missing": [],
                "added": [],
            }
            for details in report.values()
        )
        assert set(report) == {
            "clause_numbers",
            "percentages",
            "currency",
            "section_symbols",
            "dates",
            "years",
            "legal_references",
            "important_legal_terms",
        }

    def test_reports_missing_and_added_patterns(self):
        report = validate_preservation(
            "Pay 10% under Section 4.",
            "Pay 12% under Section 5.",
        )

        assert report["percentages"]["missing"] == ["10%"]
        assert report["percentages"]["added"] == ["12%"]
        assert report["percentages"]["preserved"] is False
        assert report["legal_references"]["missing"] == ["Section 4"]
        assert report["legal_references"]["added"] == ["Section 5"]

    def test_duplicate_occurrences_are_counted(self):
        report = validate_preservation(
            "Fees are 5% and then 5%.",
            "Fees are 5%.",
        )

        assert report["percentages"]["original"] == ["5%", "5%"]
        assert report["percentages"]["cleaned"] == ["5%"]
        assert report["percentages"]["missing"] == ["5%"]
        assert report["percentages"]["preserved"] is False

    def test_pattern_detection_is_case_insensitive(self):
        found = extract_legal_patterns("SHALL pay; Section 3 applies; INDEMNIFY.")

        assert found["important_legal_terms"] == ["SHALL", "INDEMNIFY"]
        assert found["legal_references"] == ["Section 3"]

    def test_empty_documents_have_an_accurate_empty_preservation_report(self):
        report = validate_preservation("", "")

        assert len(report) == 8
        assert all(details["preserved"] for details in report.values())
        assert all(details["original"] == [] for details in report.values())
        assert all(details["cleaned"] == [] for details in report.values())
        assert all(details["missing"] == [] for details in report.values())
        assert all(details["added"] == [] for details in report.values())

    def test_counts_newly_added_and_missing_duplicate_patterns_accurately(self):
        report = validate_preservation(
            "Section 5 shall apply.",
            "Section 5 Section 5 shall shall apply.",
        )

        assert report["legal_references"]["added"] == ["Section 5"]
        assert report["important_legal_terms"]["added"] == ["shall"]
