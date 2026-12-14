
from src.preprocessing.unicode_normaliser import normalize_unicode
from src.preprocessing.artifact_cleaner import clean_artifacts
from src.preprocessing.character_cleaner import normalize_characters
from src.preprocessing.whitespace_cleaner import normalize_whitespace
from src.preprocessing.line_cleaner import clean_blank_lines
from src.preprocessing.header_footer_cleaner import remove_repeated_lines
from src.preprocessing.structure_validator import validate_preservation


def preprocess_contract(pages, source):

    # Step 1: Remove recurring headers and footers
    pages = remove_repeated_lines(pages)

    processed_pages = []

    # Step 2: Process each page
    for page in pages:

        original_text = page["text"]
        text = original_text

        # Unicode normalization
        text, unicode_report = normalize_unicode(
            text,
            return_report=True
        )

        # Artifact removal
        text, artifact_report = clean_artifacts(
            text,
            return_report=True
        )

        # Character normalization
        text = normalize_characters(text)

        # Whitespace normalization
        text = normalize_whitespace(text)

        # Blank-line cleanup
        text = clean_blank_lines(text)

        # Legal structure preservation check
        preservation_report = validate_preservation(
            original_text,
            text
        )

        # Determine whether manual review is needed
        preservation_failed = any(
            not result["preserved"]
            for result in preservation_report.values()
        )

        metadata = {
            **page.get("metadata", {}),
            "unicode_report": unicode_report,
            "artifact_report": artifact_report,
            "preservation_report": preservation_report,
            "preservation_failed": preservation_failed,
            "original_character_count": len(original_text),
            "processed_character_count": len(text),
            "manual_review_required": (
                preservation_failed
                or bool(unicode_report["anomaly_count"])
                or bool(artifact_report["removed_count"])
                or page.get("metadata", {}).get("extraction_status")
                in ("ocr_required", "review_required")
            )
        }

        processed_pages.append({
            **page,
            "source": source,
            "original_text": original_text,
            "text": text,
            "metadata": metadata
        })

    return processed_pages
