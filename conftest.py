from pathlib import Path

import pytest
import pymupdf


@pytest.fixture
def pdf_factory(tmp_path):
    def create_pdf(path, page_texts):
        path = Path(path)
        if not path.is_absolute():
            path = tmp_path / path
        path.parent.mkdir(parents=True, exist_ok=True)
        document = pymupdf.open()

        for text in page_texts:
            page = document.new_page()
            if text:
                page.insert_text((72, 72), text)

        document.save(path)
        document.close()
        return path

    return create_pdf


@pytest.fixture
def sample_contract_text():
    return (
        "1.2.3 The Client shall pay 12.5% and $12,500.00 under § 14. "
        "Dated 2024-01-31; Section 14 and Article 3.2 apply. "
        "The parties must indemnify and maintain confidentiality."
    )
