import json

import run_preprocessing
from src.ingestion.document_loader import discover_documents


class TestPreprocessingWorkflow:
    def test_discovers_extracts_preprocesses_and_serializes_multiple_pdfs(
        self, tmp_path, monkeypatch, pdf_factory
    ):
        raw_directory = tmp_path / "raw"
        processed_directory = tmp_path / "processed"
        raw_directory.mkdir()
        texts = {
            "first.pdf": (
                "The Supplier shall provide support for a period of twelve months. "
                "Payment of $500 is due on 2024-01-31."
            ),
            "second.pdf": (
                "The Client must pay EUR 750 for services in this agreement. "
                "The parties agree to delivery."
            ),
        }
        expected_phrases = {
            "first.pdf": "The Supplier shall provide support",
            "second.pdf": "The Client must pay EUR 750",
        }
        for filename, text in texts.items():
            pdf_factory(raw_directory / filename, [text])

        accepted, rejected = discover_documents(raw_directory)
        assert {file.name for file in accepted} == set(texts)
        assert rejected == []

        unrelated_file = processed_directory / "keep.json"
        processed_directory.mkdir()
        unrelated_file.write_text('{"untouched": true}', encoding="utf-8")
        monkeypatch.setattr(run_preprocessing, "RAW_DIR", raw_directory)
        monkeypatch.setattr(run_preprocessing, "PROCESSED_DIR", processed_directory)

        run_preprocessing.main()

        outputs = {
            file.name: json.loads(file.read_text(encoding="utf-8"))
            for file in processed_directory.glob("*.json")
            if file.name != "keep.json"
        }
        assert set(outputs) == {"first.json", "second.json"}
        assert unrelated_file.read_text(encoding="utf-8") == '{"untouched": true}'
        for source_name in texts:
            result = outputs[f"{source_name[:-4]}.json"]
            assert len(result) == 1
            page = result[0]
            assert page["page_number"] == 1
            assert page["source"] == source_name
            assert expected_phrases[source_name] in page["original_text"]
            assert expected_phrases[source_name] in page["text"]
            assert page["metadata"]["extraction_status"] == "extracted"
            assert "preservation_report" in page["metadata"]

    def test_runs_multiple_pages_through_extraction_and_preprocessing(
        self, tmp_path, monkeypatch, pdf_factory
    ):
        raw_directory = tmp_path / "raw"
        processed_directory = tmp_path / "processed"
        raw_directory.mkdir()
        texts = [
            "First page: The Supplier shall deliver the service and provide support. " * 2,
            "Second page: The Client must pay $900 for all delivered services. " * 2,
        ]
        pdf_factory(raw_directory / "pages.pdf", texts)
        monkeypatch.setattr(run_preprocessing, "RAW_DIR", raw_directory)
        monkeypatch.setattr(run_preprocessing, "PROCESSED_DIR", processed_directory)

        run_preprocessing.main()

        result = json.loads((processed_directory / "pages.json").read_text(encoding="utf-8"))
        assert [page["page_number"] for page in result] == [1, 2]
        assert all(page["source"] == "pages.pdf" for page in result)
        assert "First page:" in result[0]["original_text"]
        assert "Second page:" in result[1]["original_text"]

    def test_individual_document_failure_does_not_block_others_or_damage_unrelated_files(
        self, tmp_path, monkeypatch, pdf_factory, capsys
    ):
        raw_directory = tmp_path / "raw"
        processed_directory = tmp_path / "processed"
        raw_directory.mkdir()
        (raw_directory / "a-broken.pdf").write_bytes(b"not a PDF")
        pdf_factory(
            raw_directory / "b-good.pdf",
            ["The Supplier shall provide support under the terms of this agreement. " * 2],
        )
        processed_directory.mkdir()
        unrelated_file = processed_directory / "unrelated.bin"
        unrelated_file.write_bytes(b"\x00unmodified\xff")
        monkeypatch.setattr(run_preprocessing, "RAW_DIR", raw_directory)
        monkeypatch.setattr(run_preprocessing, "PROCESSED_DIR", processed_directory)

        run_preprocessing.main()

        output = capsys.readouterr().out
        assert "Failed: a-broken.pdf" in output
        assert "Processing: b-good.pdf" in output
        assert not (processed_directory / "a-broken.json").exists()
        assert (processed_directory / "b-good.json").exists()
        assert unrelated_file.read_bytes() == b"\x00unmodified\xff"
