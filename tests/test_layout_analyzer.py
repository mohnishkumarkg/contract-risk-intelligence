from src.preprocessing.layout_analyzer import analyze_layout


def layout_block(text, bbox, size=10, flags=0):
    return {
        "text": text,
        "bbox": list(bbox),
        "font_sizes": [size],
        "fonts": ["TestFont"],
        "lines": [{
            "text": text,
            "bbox": list(bbox),
            "spans": [{"text": text, "bbox": list(bbox), "font": "TestFont",
                       "size": size, "flags": flags}],
        }],
    }


class TestLayoutAnalyzer:
    def test_detects_numbered_alphabetic_and_indented_content(self):
        page = {
            "page_number": 1,
            "text": "1.2 Agreement\n(a) Payment\n    (ii) Delivery",
            "metadata": {
                "page_width": 612,
                "page_height": 792,
                "text_blocks": [
                    layout_block("1.2 Agreement", [72, 72, 300, 90]),
                    layout_block("  (a) Payment", [72, 100, 300, 118]),
                    layout_block("    (ii) Delivery", [72, 130, 300, 148]),
                ],
            },
        }

        analyze_layout([page])
        report = page["metadata"]["layout_analysis"]

        assert "1.2 Agreement" in report["numbered_items"]
        assert "  (a) Payment" in report["alphabetic_items"]
        assert report["indented_clauses"]

    def test_detects_large_bold_heading_without_flattening_text(self):
        page = {
            "page_number": 1,
            "text": "SERVICE AGREEMENT\nThe parties agree.",
            "metadata": {
                "page_width": 612,
                "page_height": 792,
                "text_blocks": [
                    layout_block("SERVICE AGREEMENT", [72, 50, 300, 70], size=16, flags=2),
                    layout_block("The parties agree.", [72, 100, 400, 118], size=10),
                ],
            },
        }

        analyze_layout([page])

        assert page["metadata"]["layout_analysis"]["headings"][0]["text"] == "SERVICE AGREEMENT"
        assert page["text"].startswith("SERVICE AGREEMENT")

    def test_detects_multi_column_and_table_layout(self):
        blocks = [
            layout_block("LEFT 1", [50, 80, 240, 100]),
            layout_block("RIGHT 1", [350, 80, 540, 100]),
            layout_block("LEFT 2", [50, 120, 240, 140]),
            layout_block("RIGHT 2", [350, 120, 540, 140]),
        ]
        page = {
            "page_number": 1,
            "text": "LEFT 1 RIGHT 1\nLEFT 2 RIGHT 2",
            "metadata": {
                "page_width": 612,
                "page_height": 792,
                "text_blocks": blocks,
            },
        }

        analyze_layout([page])
        report = page["metadata"]["layout_analysis"]

        assert report["multi_column_likely"]
        assert report["table_likely"]
        assert report["manual_layout_review_required"]
        assert report["manual_table_review_required"]

    def test_handles_missing_layout_metadata(self):
        page = {"page_number": 1, "text": "Plain text", "metadata": {}}

        analyze_layout([page])

        report = page["metadata"]["layout_analysis"]
        assert report["headings"] == []
        assert report["table_likely"] is False
        assert report["multi_column_likely"] is False
