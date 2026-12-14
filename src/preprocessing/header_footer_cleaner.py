
from collections import Counter


def remove_repeated_lines(
    pages,
    threshold=0.6,
    top_lines=3,
    bottom_lines=3
):
    if not pages:
        return []

    if len(pages) == 1:
        page = pages[0]
        return [{
            **page,
            "metadata": {
                **page.get("metadata", {}),
                "removed_header_footer_lines": []
            }
        }]

    page_boundary_lines = []

    # Step 1: Collect candidate lines from page boundaries
    for page in pages:

        lines = page["text"].splitlines()

        non_empty_lines = [
            line.strip()
            for line in lines
            if line.strip()
        ]

        candidates = set(
            non_empty_lines[:top_lines] +
            non_empty_lines[-bottom_lines:]
        )

        page_boundary_lines.append(candidates)

    # Step 2: Count how many pages contain each candidate
    line_counts = Counter()

    for candidates in page_boundary_lines:
        line_counts.update(candidates)

    total_pages = len(pages)

    # Step 3: Identify recurring boundary lines
    repeated_lines = {
        line
        for line, count in line_counts.items()
        if count / total_pages >= threshold
    }

    cleaned_pages = []

    # Step 4: Remove matching boundary lines only
    for page in pages:

        lines = page["text"].splitlines()
        non_empty_indices = [
            index
            for index, line in enumerate(lines)
            if line.strip()
        ]

        boundary_indices = set(
            non_empty_indices[:top_lines] +
            non_empty_indices[-bottom_lines:]
        )

        removed_lines = []
        cleaned_lines = []

        for index, line in enumerate(lines):

            if (
                index in boundary_indices
                and line.strip() in repeated_lines
            ):
                removed_lines.append(line.strip())
                continue

            cleaned_lines.append(line)

        cleaned_pages.append({
            **page,
            "text": "\n".join(cleaned_lines),
            "metadata": {
                **page.get("metadata", {}),
                "removed_header_footer_lines": removed_lines
            }
        })

    return cleaned_pages
