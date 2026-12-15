
from typing import Any

from pathlib import Path
def fixed_size_chunk(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
) -> list[str]:

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise TypeError("chunk_size must be an integer")

    if not isinstance(overlap, int) or isinstance(overlap, bool):
        raise TypeError("overlap must be an integer")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0:
        raise ValueError("overlap cannot be negative")

    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    if not text or not text.strip():
        return []

    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(text), step):
        end = min(start + chunk_size, len(text))

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        if end == len(text):
            break

    return chunks


def chunk_processed_pages(
    processed_pages: list[dict[str, Any]],
    chunk_size: int = 1000,
    overlap: int = 200
) -> list[dict[str, Any]]:
    if not isinstance(processed_pages, list):
        raise TypeError("processed_pages must be a list")

    all_chunks = []

    for page_index, page in enumerate(processed_pages):

        if not isinstance(page, dict):
            raise TypeError(
                f"Page at index {page_index} must be a dictionary"
            )

        text = page.get("text")

        if not isinstance(text, str):
            raise ValueError(
                f"Page at index {page_index} has invalid text"
            )

        source = page.get("source")

        if not isinstance(source, str) or not source.strip():
            raise ValueError(
                f"Page at index {page_index} has no valid source"
            )

        page_number = page.get("page_number")

        if not isinstance(page_number, int) or isinstance(page_number, bool):
            raise ValueError(
                f"Page at index {page_index} has an invalid page number"
            )

        page_metadata = page.get("metadata", {})

        if not isinstance(page_metadata, dict):
            raise ValueError(
                f"Metadata for page {page_number} must be a dictionary"
            )

        text_chunks = fixed_size_chunk(
            text=text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for chunk_index, chunk_text in enumerate(text_chunks):

            chunk_id = (
                f"{Path(source).stem}"
                f"_page_{page_number}"
                f"_chunk_{chunk_index + 1}"
            )

            chunk = {
                "chunk_id": chunk_id,
                "source": source,
                "page_number": page_number,
                "chunk_index": chunk_index,
                "text": chunk_text,
                "metadata": page_metadata.copy()
            }

            all_chunks.append(chunk)

    return all_chunks



