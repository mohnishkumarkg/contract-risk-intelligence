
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
            page_dict = page.get_text("dict")

            text_blocks = []
            for block_index, block in enumerate(page_dict.get("blocks", [])):
                if block.get("type") != 0:
                    continue

                lines = []
                font_sizes = []
                fonts = set()
                for line in block.get("lines", []):
                    spans = []
                    line_text_parts = []
                    for span in line.get("spans", []):
                        text_part = span.get("text", "")
                        line_text_parts.append(text_part)
                        if span.get("size") is not None:
                            font_sizes.append(float(span["size"]))
                        if span.get("font"):
                            fonts.add(span["font"])
                        spans.append({
                            "text": text_part,
                            "bbox": list(span.get("bbox", [])),
                            "font": span.get("font"),
                            "size": span.get("size"),
                            "flags": span.get("flags"),
                        })
                    lines.append({
                        "text": "".join(line_text_parts),
                        "bbox": list(line.get("bbox", [])),
                        "spans": spans,
                    })

                text_blocks.append({
                    "block_index": block_index,
                    "reading_order": len(text_blocks),
                    "bbox": list(block.get("bbox", [])),
                    "text": "\n".join(line["text"] for line in lines),
                    "block_type": 0,
                    "font_sizes": font_sizes,
                    "fonts": sorted(fonts),
                    "lines": lines,
                })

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
                    "warnings": warnings,
                    "page_width": float(page.rect.width),
                    "page_height": float(page.rect.height),
                    "text_blocks": text_blocks
                }
            })

    return pages
