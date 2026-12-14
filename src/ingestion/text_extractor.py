
import pymupdf
from pathlib import Path


def extract_text_from_pdf(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    pages = []

    with pymupdf.open(file_path) as document:

        for page_number, page in enumerate(document, start=1):

            # Extract normal page text
            text = page.get_text("text")

            # Extract text blocks with layout information
            blocks = page.get_text("blocks")

            # Count images on the page
            images = page.get_images(full=True)

            # Basic extraction statistics
            text_length = len(text.strip())
            block_count = len(blocks)
            image_count = len(images)

            # Detect potential extraction problems
            warnings = []

            if text_length == 0:
                warnings.append("No text extracted")

            elif text_length < 50:
                warnings.append("Very little text extracted")

            if block_count == 0:
                warnings.append("No text blocks detected")

            # Determine page status
            if text_length == 0 and image_count > 0:
                status = "ocr_required"

            elif text_length == 0:
                status = "empty"

            elif text_length < 50:
                status = "review_required"

            else:
                status = "extracted"

            pages.append({
                "page_number": page_number,
                "text": text,
                "metadata": {
                    "text_length": text_length,
                    "block_count": block_count,
                    "image_count": image_count,
                    "extraction_status": status,
                    "warnings": warnings
                }
            })

    return pages
