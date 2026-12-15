import re
from collections import Counter
from statistics import median


NUMBERED_LIST = re.compile(r"^\s*(?:\(?[A-Za-z]\)?|(?:[ivxlcdm]+[.)])|\d+(?:\.\d+)*[.)]?)\s+", re.IGNORECASE)
SENTENCE_CONTINUATION_END = re.compile(r"[.!?][)\]\"']?$")


def analyze_layout(pages):
    """Add conservative layout observations without changing extracted text."""
    for page in pages:
        metadata = page.setdefault("metadata", {})
        width = float(metadata.get("page_width", 0) or 0)
        height = float(metadata.get("page_height", 0) or 0)
        blocks = metadata.get("text_blocks", []) or []

        font_sizes = [
            size
            for block in blocks
            for size in block.get("font_sizes", [])
            if isinstance(size, (int, float))
        ]
        median_size = median(font_sizes) if font_sizes else 0

        headings = []
        numbered_items = []
        alphabetic_items = []
        roman_items = []
        indented_clauses = []
        column_centers = []
        table_rows = Counter()

        for block in blocks:
            bbox = block.get("bbox", [])
            if len(bbox) != 4:
                continue
            x0, y0, x1, y1 = map(float, bbox)
            block_text = block.get("text", "")
            text = block_text.strip()
            block_sizes = block.get("font_sizes", [])
            block_max_size = max(block_sizes, default=0)
            bold = any(
                (span.get("flags") or 0) & 2
                for line in block.get("lines", [])
                for span in line.get("spans", [])
            )

            if text and median_size and block_max_size >= median_size + 2 and (
                bold or len(text) < 150
            ):
                headings.append({
                    "text": text,
                    "bbox": [x0, y0, x1, y1],
                    "font_size": block_max_size,
                })

            for line in block_text.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                if re.match(r"^\(?[A-Za-z]\)?[\s.)-]", stripped):
                    alphabetic_items.append(line)
                if re.match(r"^[ivxlcdm]+[.)]\s+", stripped, re.IGNORECASE):
                    roman_items.append(line)
                if re.match(r"^\d+(?:\.\d+)*[.)]\s+", stripped):
                    numbered_items.append(line)
                if re.match(r"^\d+(?:\.\d+)+(?:\s|$)", stripped):
                    numbered_items.append(line)
                if len(line) > len(stripped) + 2:
                    indented_clauses.append(stripped)

            column_centers.append(round((x0 + x1) / 2, 1))
            table_rows[(round(y0, 1), round(y1, 1))] += 1

        unique_centers = sorted(set(column_centers))
        multi_column = (
            width > 0
            and len(unique_centers) >= 2
            and len(blocks) >= 4
            and unique_centers[-1] - unique_centers[0] > width * 0.25
        )

        table_likely = any(count >= 2 for count in table_rows.values())

        lines = page.get("text", "").splitlines()
        continuation = (
            bool(lines)
            and bool(blocks)
            and not SENTENCE_CONTINUATION_END.search(lines[-1].strip())
        )

        metadata["layout_analysis"] = {
            "headings": headings,
            "numbered_items": numbered_items,
            "alphabetic_items": alphabetic_items,
            "roman_items": roman_items,
            "indented_clauses": indented_clauses,
            "paragraph_boundaries_preserved": True,
            "table_likely": table_likely,
            "multi_column_likely": multi_column,
            "likely_page_continuation": continuation,
            "manual_table_review_required": table_likely,
            "manual_layout_review_required": multi_column,
        }

    return pages
