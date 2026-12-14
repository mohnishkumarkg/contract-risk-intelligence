import src.preprocessing.preprocessing_pipeline as pipeline
from src.preprocessing.preprocessing_pipeline import preprocess_contract


class TestPreprocessContract:
    def test_runs_preprocessing_steps_in_expected_order(self, monkeypatch):
        calls = []

        def remove_headers(pages):
            calls.append("headers")
            return pages

        def normalize_unicode(text, return_report=False):
            calls.append("unicode")
            return text, {"anomaly_count": 0, "anomalies": {}}

        def clean_artifacts(text, return_report=False):
            calls.append("artifacts")
            return text, {"removed_count": 0, "removed_characters": {}}

        def normalize_characters(text):
            calls.append("characters")
            return text

        def normalize_whitespace(text):
            calls.append("whitespace")
            return text

        def clean_blank_lines(text):
            calls.append("blank_lines")
            return text

        def validate_preservation(original, cleaned):
            calls.append("preservation")
            return {}

        monkeypatch.setattr(pipeline, "remove_repeated_lines", remove_headers)
        monkeypatch.setattr(pipeline, "normalize_unicode", normalize_unicode)
        monkeypatch.setattr(pipeline, "clean_artifacts", clean_artifacts)
        monkeypatch.setattr(pipeline, "normalize_characters", normalize_characters)
        monkeypatch.setattr(pipeline, "normalize_whitespace", normalize_whitespace)
        monkeypatch.setattr(pipeline, "clean_blank_lines", clean_blank_lines)
        monkeypatch.setattr(pipeline, "validate_preservation", validate_preservation)

        preprocess_contract(
            [{"page_number": 1, "text": "source text", "metadata": {}}],
            source="contract.pdf",
        )

        assert calls == [
            "headers",
            "unicode",
            "artifacts",
            "characters",
            "whitespace",
            "blank_lines",
            "preservation",
        ]

    def test_preserves_source_original_text_page_numbers_and_extraction_metadata(
        self, sample_contract_text
    ):
        pages = [
            {
                "page_number": 4,
                "text": sample_contract_text,
                "metadata": {
                    "extraction_status": "extracted",
                    "text_length": len(sample_contract_text),
                    "custom_extraction_value": "kept",
                },
            }
        ]

        processed = preprocess_contract(pages, source="agreement.pdf")

        assert len(processed) == 1
        assert processed[0]["source"] == "agreement.pdf"
        assert processed[0]["page_number"] == 4
        assert processed[0]["original_text"] == sample_contract_text
        assert "12.5%" in processed[0]["text"]
        assert "$12,500.00" in processed[0]["text"]
        assert processed[0]["metadata"]["extraction_status"] == "extracted"
        assert processed[0]["metadata"]["custom_extraction_value"] == "kept"
        assert "unicode_report" in processed[0]["metadata"]
        assert "artifact_report" in processed[0]["metadata"]
        assert "preservation_report" in processed[0]["metadata"]

    def test_processes_each_page_and_preserves_page_metadata(self):
        pages = [
            {
                "page_number": 2,
                "text": "First page body " * 5,
                "metadata": {"image_count": 1, "extraction_status": "extracted"},
            },
            {
                "page_number": 7,
                "text": "Second page body " * 5,
                "metadata": {"block_count": 2, "extraction_status": "extracted"},
            },
        ]

        processed = preprocess_contract(pages, source="multi.pdf")

        assert [page["page_number"] for page in processed] == [2, 7]
        assert [page["source"] for page in processed] == ["multi.pdf", "multi.pdf"]
        assert processed[0]["metadata"]["image_count"] == 1
        assert processed[1]["metadata"]["block_count"] == 2
        assert all(page["original_text"] for page in processed)
        assert all(page["text"] for page in processed)

    def test_emits_unicode_and_artifact_audits_and_sets_manual_review(self):
        text = "Supplier\uFFFD shall pay \x00 $50."
        processed = preprocess_contract(
            [{"page_number": 1, "text": text, "metadata": {"extraction_status": "extracted"}}],
            source="audit.pdf",
        )[0]
        metadata = processed["metadata"]

        assert metadata["unicode_report"] == {
            "anomaly_count": 1,
            "anomalies": {"replacement_character": 1},
        }
        assert metadata["artifact_report"]["removed_count"] == 2
        assert metadata["artifact_report"]["removed_characters"] == {
            "UNICODE_REPLACEMENT": 1,
            "CONTROL_U+0000": 1,
        }
        assert metadata["manual_review_required"] is True
        assert "\uFFFD" not in processed["text"]
        assert "\x00" not in processed["text"]

    def test_header_footer_removals_are_audited_without_false_preservation_failure(self):
        header = "Section 99 shall not be part of the body."
        footer = "CONFIDENTIAL - Agreement"
        first_body = "\n".join(f"First body line {number}" for number in range(1, 8))
        second_body = "\n".join(f"Second body line {number}" for number in range(1, 8))
        pages = [
            {"page_number": 1, "text": f"{header}\n{first_body}\n{footer}", "metadata": {}},
            {"page_number": 2, "text": f"{header}\n{second_body}\n{footer}", "metadata": {}},
        ]

        processed = preprocess_contract(pages, source="agreement.pdf")

        for page in processed:
            assert page["metadata"]["removed_header_footer_lines"] == [header, footer]
            assert header not in page["original_text"]
            assert footer not in page["text"]
            assert "preservation_report" in page["metadata"]
            assert not page["metadata"]["preservation_failed"]
            assert not page["metadata"]["manual_review_required"]
        assert "First body line 1" in processed[0]["text"]
        assert "Second body line 1" in processed[1]["text"]

    def test_flags_a_legal_pattern_created_by_artifact_removal(self):
        processed = preprocess_contract(
            [{"page_number": 1, "text": "The amount is $\x005.", "metadata": {}}],
            source="suspicious.pdf",
        )[0]

        assert processed["metadata"]["preservation_failed"] is True
        assert processed["metadata"]["preservation_report"]["currency"]["added"] == ["$5"]
        assert processed["metadata"]["manual_review_required"] is True

    def test_manual_review_is_required_for_extraction_review_status(self):
        processed = preprocess_contract(
            [
                {
                    "page_number": 1,
                    "text": "Short text",
                    "metadata": {"extraction_status": "review_required"},
                }
            ],
            source="short.pdf",
        )[0]

        assert processed["metadata"]["manual_review_required"] is True
        assert processed["metadata"]["preservation_failed"] is False

    def test_empty_page_input_returns_empty_list(self):
        assert preprocess_contract([], source="empty.pdf") == []
