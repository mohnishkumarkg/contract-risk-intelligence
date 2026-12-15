from src.preprocessing.header_footer_cleaner import remove_repeated_lines


def make_page(page_number, header, middle, footer):
    return {
        "page_number": page_number,
        "text": "\n".join(
            [
                header,
                f"top body 1 on page {page_number}",
                f"top body 2 on page {page_number}",
                f"top body 3 on page {page_number}",
            ]
            + middle
            + [
                f"bottom body 1 on page {page_number}",
                f"bottom body 2 on page {page_number}",
                footer,
            ]
        ),
        "metadata": {"extraction_status": "extracted", "custom": page_number},
    }


class TestHeaderFooterCleaner:
    def make_layout_page(self, page_number, header, body, footer, height=100):
        return {
            "page_number": page_number,
            "text": f"{header}\n{body}\n{footer}",
            "metadata": {
                "page_width": 200,
                "page_height": height,
                "text_blocks": [
                    {"text": header, "bbox": [20, 5, 180, 12], "font_sizes": [10], "fonts": ["Arial"]},
                    {"text": body, "bbox": [20, 40, 180, 55], "font_sizes": [10], "fonts": ["Arial"]},
                    {"text": footer, "bbox": [20, 92, 180, 98], "font_sizes": [8], "fonts": ["Arial"]},
                ],
            },
        }

    def test_coordinate_layout_removes_repeated_header_and_footer(self):
        pages = [
            self.make_layout_page(number, "ACME Contract", f"Page {number} body", "Page {number} of 20")
            for number in range(1, 4)
        ]

        cleaned = remove_repeated_lines(pages)

        assert all("ACME Contract" not in page["text"] for page in cleaned)
        assert all(page["metadata"]["removed_header_footer_blocks"] for page in cleaned)

    def test_variable_page_numbers_are_normalized_for_matching(self):
        pages = [
            self.make_layout_page(
                number,
                "ACME Contract",
                f"Body on page {number}",
                f"Page {number} of 20",
                height=100,
            )
            for number in range(1, 4)
        ]

        cleaned = remove_repeated_lines(
            pages,
            text_similarity_threshold=0.80,
        )

        assert all("Page " not in page["text"].splitlines()[-1] for page in cleaned)

    def test_repeated_middle_clause_is_never_a_header_candidate(self):
        clause = "Section 8 shall survive termination."
        page = self.make_layout_page(1, "Header", clause, "Footer")
        page["metadata"]["text_blocks"][1] = {
            "text": clause,
            "bbox": [20, 45, 180, 55],
            "font_sizes": [10],
            "fonts": ["Arial"],
        }
        cleaned = remove_repeated_lines([page, self.make_layout_page(2, "Header", clause, "Footer")])

        assert all(clause in item["text"] for item in cleaned)

    def test_removes_repeated_headers_and_footers_from_page_boundaries(self):
        pages = [
            make_page(number, "ACME AGREEMENT", [f"unique body {number}"], "Page footer")
            for number in range(1, 4)
        ]

        cleaned = remove_repeated_lines(pages)

        assert all("ACME AGREEMENT" not in page["text"] for page in cleaned)
        assert all("Page footer" not in page["text"] for page in cleaned)
        assert all(page["metadata"]["removed_header_footer_lines"] ==
                   ["ACME AGREEMENT", "Page footer"] for page in cleaned)

    def test_preserves_non_repeated_boundary_lines(self):
        pages = [
            make_page(1, "Unique first header", ["body middle"], "Unique first footer"),
            make_page(2, "Different header", ["other middle"], "Different footer"),
        ]

        cleaned = remove_repeated_lines(pages)

        assert "Unique first header" in cleaned[0]["text"]
        assert "Unique first footer" in cleaned[0]["text"]
        assert cleaned[0]["metadata"]["removed_header_footer_lines"] == []

    def test_repeated_middle_legal_clause_is_not_removed(self):
        clause = "Section 8 shall survive termination."
        pages = [
            {
                "page_number": number,
                "text": "\n".join(
                    [f"Header {number}", "top 1", "top 2", "top 3", clause,
                     "middle 2", "middle 3", "bottom 1", "bottom 2", f"Footer {number}"]
                ),
                "metadata": {},
            }
            for number in range(1, 3)
        ]

        cleaned = remove_repeated_lines(pages)

        assert all(clause in page["text"] for page in cleaned)
        assert all(clause not in page["metadata"]["removed_header_footer_lines"]
                   for page in cleaned)

    def test_only_removes_matching_lines_at_boundaries(self):
        repeated = "Repeated header also quoted in the body"
        pages = [
            make_page(number, repeated, ["body A", repeated, "body C"], f"Footer {number}")
            for number in range(1, 3)
        ]

        cleaned = remove_repeated_lines(pages)

        assert repeated in cleaned[0]["text"]
        assert cleaned[0]["text"].count(repeated) == 1
        assert cleaned[0]["metadata"]["removed_header_footer_lines"] == [repeated]

    def test_threshold_controls_repetition_removal(self):
        pages = [
            make_page(1, "Repeating header", ["body 1"], "Footer 1"),
            make_page(2, "Repeating header", ["body 2"], "Footer 2"),
            make_page(3, "Unique header", ["body 3"], "Footer 3"),
        ]

        threshold_met = remove_repeated_lines(pages, threshold=0.6)
        threshold_not_met = remove_repeated_lines(pages, threshold=0.7)

        assert all("Repeating header" not in page["text"] for page in threshold_met[:2])
        assert all("Repeating header" in page["text"] for page in threshold_not_met[:2])
        assert "Unique header" in threshold_not_met[2]["text"]

    def test_empty_page_list(self):
        assert remove_repeated_lines([]) == []

    def test_single_page_does_not_count_its_lines_as_repeated(self):
        page = make_page(1, "One page header", ["body text"], "One page footer")

        cleaned = remove_repeated_lines([page])

        assert len(cleaned) == 1
        assert cleaned[0]["text"] == page["text"]
        assert cleaned[0]["metadata"]["removed_header_footer_lines"] == []

    def test_preserves_existing_page_and_metadata_fields(self):
        page = make_page(1, "Header", ["body"], "Footer")
        page["document_id"] = "doc-1"

        cleaned = remove_repeated_lines([page, make_page(2, "Header", ["body2"], "Footer")])

        assert cleaned[0]["page_number"] == 1
        assert cleaned[0]["document_id"] == "doc-1"
        assert cleaned[0]["metadata"]["extraction_status"] == "extracted"
        assert cleaned[0]["metadata"]["custom"] == 1
        assert cleaned[0]["metadata"]["removed_header_footer_lines"] == ["Header", "Footer"]

    def test_audit_metadata_records_removed_lines_in_removal_order(self):
        pages = [
            make_page(1, "Header", ["body 1"], "Footer"),
            make_page(2, "Header", ["body 2"], "Footer"),
        ]

        cleaned = remove_repeated_lines(pages)

        assert cleaned[0]["metadata"]["removed_header_footer_lines"] == ["Header", "Footer"]
