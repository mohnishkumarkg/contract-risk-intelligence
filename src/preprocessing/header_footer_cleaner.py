import re
from collections import Counter
from difflib import SequenceMatcher


PAGE_NUMBER_PATTERN = re.compile(
    r"(?i)\b(?:page\s*)?\d+\s*(?:of\s*\d+|/+\s*\d+)\b"
)
LEGAL_PROTECTION_PATTERN = re.compile(
    r"(?i)\b(?:shall|must|may\s+not|must\s+not|liable|indemnify|terminate|"
    r"confidentiality|section\s+\d+|article\s+\d+|clause\s+\d+)\b"
)


def normalize_header_text(text):
    text = PAGE_NUMBER_PATTERN.sub(" <PAGE> ", text)
    text = re.sub(r"\s+", " ", text, flags=re.UNICODE).strip().lower()
    return text


def text_similarity(left, right):
    left = normalize_header_text(left)
    right = normalize_header_text(right)
    if not left or not right:
        return 0.0
    return SequenceMatcher(None, left, right).ratio()


def _layout_candidates(pages, header_region, footer_region, position_tolerance):
    candidates = []
    for page in pages:
        metadata = page.get("metadata", {}) or {}
        height = float(metadata.get("page_height", 0) or 0)
        blocks = metadata.get("text_blocks", []) or []

        if not height or not blocks:
            continue

        for block in blocks:
            bbox = block.get("bbox", [])
            if len(bbox) != 4:
                continue
            top = float(bbox[1])
            bottom = float(bbox[3])
            center = ((top + bottom) / 2.0) / height
            text = (block.get("text") or "").strip()
            if not text:
                continue
            if center <= header_region + position_tolerance:
                classification = "header"
                normalized_y = center
            elif center >= 1.0 - footer_region - position_tolerance:
                classification = "footer"
                normalized_y = center
            else:
                continue

            if LEGAL_PROTECTION_PATTERN.search(text):
                continue

            candidates.append({
                "page_number": page["page_number"],
                "text": text,
                "bbox": bbox,
                "classification": classification,
                "normalized_y": normalized_y,
                "font_sizes": block.get("font_sizes", []),
                "fonts": block.get("fonts", []),
            })
    return candidates


def _group_candidates(candidates, text_similarity_threshold, position_tolerance):
    groups = []
    for candidate in candidates:
        matched_group = None
        for group in groups:
            representative = group["representative"]
            if (
                candidate["classification"] == representative["classification"]
                and abs(candidate["normalized_y"] - representative["normalized_y"])
                <= position_tolerance
                and text_similarity(candidate["text"], representative["text"])
                >= text_similarity_threshold
            ):
                matched_group = group
                break
        if matched_group is None:
            groups.append({
                "representative": candidate,
                "items": [candidate],
            })
        else:
            matched_group["items"].append(candidate)
    return groups


def _remove_matching_lines(text, groups, top_lines=3, bottom_lines=3):
    removed = []
    records = []
    removals_by_page = []

    for group in groups:
        representatives = group["items"]
        for item in representatives:
            page_number = item["page_number"]
            if not any(r["page_number"] == page_number for r in removals_by_page):
                removals_by_page.append({"page_number": page_number, "items": []})
            next(record for record in removals_by_page
                 if record["page_number"] == page_number)["items"].append(item)

    lines = text.splitlines()
    non_empty_indices = [
        index for index, line in enumerate(lines) if line.strip()
    ]
    boundary_indices = set(
        non_empty_indices[:top_lines] + non_empty_indices[-bottom_lines:]
    )
    kept_lines = []
    for line_index, line in enumerate(lines):
        stripped = line.strip()
        if line_index not in boundary_indices:
            kept_lines.append(line)
            continue
        matched = None
        for group in groups:
            for item in group["items"]:
                if (
                    normalize_header_text(stripped)
                    == normalize_header_text(item["text"])
                    or text_similarity(stripped, item["text"]) >= 0.95
                ):
                    matched = item
                    break
            if matched:
                break
        if matched:
            removed.append(stripped)
            records.append({
                "original_text": stripped,
                "page_number": matched["page_number"],
                "bbox": matched["bbox"],
                "classification": matched["classification"],
                "detection_reason": "Repeated boundary text with consistent position",
                "detection_confidence": text_similarity(stripped, matched["text"]),
                "removal_decision": "removed",
            })
        else:
            kept_lines.append(line)
    return "\n".join(kept_lines), removed, records


def remove_repeated_lines(
    pages,
    threshold=0.6,
    top_lines=3,
    bottom_lines=3,
    header_region=0.12,
    footer_region=0.12,
    position_tolerance=0.04,
    text_similarity_threshold=0.85,
    minimum_pages=2,
):
    if not pages:
        return []
    if len(pages) < minimum_pages:
        return [
            {
                **page,
                "original_text": page.get("original_text", page["text"]),
                "metadata": {
                    **page.get("metadata", {}),
                    "removed_header_footer_lines": [],
                    "removed_header_footer_blocks": [],
                },
            }
            for page in pages
        ]

    coordinate_candidates = _layout_candidates(
        pages,
        header_region,
        footer_region,
        position_tolerance,
    )
    coordinate_grouped = _group_candidates(
        coordinate_candidates,
        text_similarity_threshold,
        position_tolerance,
    )

    removable_groups = []
    total_pages = len(pages)
    page_numbers_seen = {}
    for group in coordinate_grouped:
        unique_pages = {
            item["page_number"]
            for item in group["items"]
        }
        page_numbers_seen[group["representative"]["text"]] = len(unique_pages)
        if (
            len(unique_pages) >= minimum_pages
            and len(unique_pages) / total_pages >= threshold
        ):
            removable_groups.append(group)

    cleaned_pages = []
    for page in pages:
        original_text = page.get("original_text", page["text"])
        removed_lines = []
        removed_records = []

        if removable_groups:
            page_groups = [
                {
                    "representative": group["representative"],
                    "items": [
                        item
                        for item in group["items"]
                        if item["page_number"] == page["page_number"]
                    ],
                }
                for group in removable_groups
            ]
            page_groups = [group for group in page_groups if group["items"]]
            cleaned_text, removed_lines, removed_records = _remove_matching_lines(
                page["text"],
                page_groups,
                top_lines,
                bottom_lines,
            )
        else:
            cleaned_text = page["text"]

        if not coordinate_candidates:
            cleaned_text = page["text"]
            removed_lines = []
            removed_records = []
            lines = page["text"].splitlines()
            non_empty_indices = [
                index for index, line in enumerate(lines) if line.strip()
            ]
            candidates = set(
                [
                    lines[index].strip()
                    for index in non_empty_indices[:top_lines]
                    + non_empty_indices[-bottom_lines:]
                ]
            )
            page_candidate_lines = []
            for candidate in candidates:
                counts = sum(
                    1
                    for other in pages
                    if candidate in [
                        line.strip()
                        for line in other["text"].splitlines()
                        if line.strip()
                    ]
                )
                if counts / total_pages >= threshold:
                    page_candidate_lines.append(candidate)

            kept = []
            boundary_indices = set(
                non_empty_indices[:top_lines] + non_empty_indices[-bottom_lines:]
            )
            for line_index, line in enumerate(lines):
                if line.strip() in page_candidate_lines:
                    if line_index not in boundary_indices:
                        kept.append(line)
                        continue
                    removed_lines.append(line.strip())
                    removed_records.append({
                        "original_text": line.strip(),
                        "page_number": page["page_number"],
                        "bbox": None,
                        "classification": (
                            "header" if line in lines[:top_lines] else "footer"
                        ),
                        "detection_reason": "Repeated plain-text boundary line",
                        "detection_confidence": counts / total_pages if counts else 0.0,
                        "removal_decision": "removed",
                    })
                else:
                    kept.append(line)
            cleaned_text = "\n".join(kept)

        cleaned_pages.append({
            **page,
            "original_text": original_text,
            "text": cleaned_text,
            "metadata": {
                **page.get("metadata", {}),
                "removed_header_footer_lines": removed_lines,
                "removed_header_footer_blocks": removed_records,
            },
        })
    return cleaned_pages
