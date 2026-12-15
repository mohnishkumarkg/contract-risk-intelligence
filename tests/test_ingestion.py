import pytest
import pymupdf

from src.ingestion.document_loader import discover_documents
from src.ingestion.text_extractor import extract_text_from_pdf


class TestPdfTextExtraction:
    def test_extracts_text_and_page_metadata(self, pdf_factory):
        pdf_path = pdf_factory("contract.pdf", ["The supplier shall provide services."])

        pages = extract_text_from_pdf(pdf_path)

        assert len(pages) == 1
        assert set(pages[0]) == {"page_number", "text", "metadata"}
        assert pages[0]["page_number"] == 1
        assert "The supplier shall provide services." in pages[0]["text"]
        assert pages[0]["metadata"]["text_length"] == len(pages[0]["text"].strip())
        assert pages[0]["metadata"]["block_count"] == 1
        assert pages[0]["metadata"]["image_count"] == 0
        assert pages[0]["metadata"]["extraction_status"] == "review_required"
        assert pages[0]["metadata"]["warnings"] == ["Very little text extracted"]
        assert pages[0]["metadata"]["page_width"] > 0
        assert pages[0]["metadata"]["page_height"] > 0
        assert len(pages[0]["metadata"]["text_blocks"]) == 1
        assert pages[0]["metadata"]["text_blocks"][0]["text"]
        assert len(pages[0]["metadata"]["text_blocks"][0]["bbox"]) == 4

    def test_extracts_multiple_pages_with_one_based_page_numbers(self, pdf_factory):
        pdf_path = pdf_factory(
            "multi-page.pdf",
            ["First page " * 12, "Second page " * 12, "Third page " * 12],
        )

        pages = extract_text_from_pdf(pdf_path)

        assert [page["page_number"] for page in pages] == [1, 2, 3]
        assert ["First page" in pages[0]["text"],
                "Second page" in pages[1]["text"],
                "Third page" in pages[2]["text"]] == [True, True, True]
        assert all(page["metadata"]["extraction_status"] == "extracted" for page in pages)

    @pytest.mark.parametrize(
        ("text", "expected_status", "expected_warning"),
        [
            ("", "empty", "No text extracted"),
            ("Only a short line.", "review_required", "Very little text extracted"),
        ],
    )
    def test_reports_empty_and_low_text_pages(
        self, pdf_factory, text, expected_status, expected_warning
    ):
        pdf_path = pdf_factory("sparse.pdf", [text])

        page = extract_text_from_pdf(pdf_path)[0]

        assert page["metadata"]["extraction_status"] == expected_status
        assert page["metadata"]["text_length"] == len(page["text"].strip())
        assert expected_warning in page["metadata"]["warnings"]

    def test_reports_image_count_without_treating_text_image_pages_as_scanned(
        self, tmp_path
    ):
        pdf_path = tmp_path / "image-and-text.pdf"
        document = pymupdf.open()
        page = document.new_page()
        pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 2, 2), 0)
        pixmap.clear_with(255)
        page.insert_image(page.rect, stream=pixmap.tobytes("png"))
        page.insert_text((72, 72), "A readable text block on an image page.")
        document.save(pdf_path)
        document.close()

        extracted = extract_text_from_pdf(pdf_path)[0]

        assert extracted["metadata"]["image_count"] == 1
        assert extracted["metadata"]["block_count"] >= 1
        assert extracted["metadata"]["text_length"] > 0
        assert extracted["metadata"]["extraction_status"] == "review_required"

    def test_image_only_page_uses_extractor_status_without_claiming_scan_detection(
        self, tmp_path
    ):
        pdf_path = tmp_path / "image-only.pdf"
        document = pymupdf.open()
        page = document.new_page()
        pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 2, 2), 0)
        pixmap.clear_with(255)
        page.insert_image(page.rect, stream=pixmap.tobytes("png"))
        document.save(pdf_path)
        document.close()

        metadata = extract_text_from_pdf(pdf_path)[0]["metadata"]

        assert metadata["image_count"] == 1
        assert metadata["text_length"] == 0
        assert metadata["extraction_status"] == "ocr_required"
        assert "No text extracted" in metadata["warnings"]

    def test_missing_pdf_raises_file_not_found(self, tmp_path):
        with pytest.raises(FileNotFoundError, match="File not found"):
            extract_text_from_pdf(tmp_path / "missing.pdf")

    def test_unsupported_extension_raises_value_error(self, tmp_path):
        text_file = tmp_path / "contract.txt"
        text_file.write_text("not a PDF", encoding="utf-8")

        with pytest.raises(ValueError, match="Only PDF files are supported"):
            extract_text_from_pdf(text_file)

    @pytest.mark.parametrize(
        ("filename", "contents", "exception_type"),
        [
            ("empty.pdf", b"", pymupdf.EmptyFileError),
            ("unreadable.pdf", b"not a PDF document", pymupdf.FileDataError),
        ],
    )
    def test_empty_or_unreadable_pdf_raises_pdf_error(
        self, tmp_path, filename, contents, exception_type
    ):
        pdf_path = tmp_path / filename
        pdf_path.write_bytes(contents)

        with pytest.raises(exception_type):
            extract_text_from_pdf(pdf_path)


class TestDocumentDiscovery:
    def test_discovers_valid_pdfs_and_rejects_empty_or_invalid_files(
        self, tmp_path, pdf_factory
    ):
        raw_directory = tmp_path / "raw"
        raw_directory.mkdir()
        pdf_factory(raw_directory / "valid.pdf", ["A valid document " * 8])
        (raw_directory / "empty.pdf").write_bytes(b"")
        (raw_directory / "broken.pdf").write_bytes(b"not a PDF")
        (raw_directory / "ignored.txt").write_text("not a PDF", encoding="utf-8")

        accepted, rejected = discover_documents(raw_directory)

        assert {file.name for file in accepted} == {"valid.pdf"}
        assert {file.name for file in rejected} == {"empty.pdf", "broken.pdf"}

    def test_rejects_missing_or_non_directory_discovery_path(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            discover_documents(tmp_path / "missing")

        file_path = tmp_path / "not-a-directory"
        file_path.write_text("x", encoding="utf-8")
        with pytest.raises(NotADirectoryError):
            discover_documents(file_path)
