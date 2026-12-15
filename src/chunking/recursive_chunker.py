
import re
from pathlib import Path
from typing import Any


DEFAULT_SEPARATORS = [
    r"\n\n",             # Paragraph boundaries
    r"\n",               # Line boundaries
    r"(?<=[.!?])\s+",    # Sentence boundaries
    r"\s+",              # Word boundaries
    ""                   # Character-level fallback
]


def split_preserving_separator(
    text: str,
    separator_pattern: str
) -> list[str]:
    """
    Split text while retaining every separator.

    Each separator is attached to the text immediately before it.
    Rejoining the returned pieces reproduces the original text.
    """

    if not separator_pattern:
        return [text]

    units = []
    last_position = 0

    for match in re.finditer(separator_pattern, text):
        end_position = match.end()

        units.append(text[last_position:end_position])
        last_position = end_position

    if last_position < len(text):
        units.append(text[last_position:])

    return units if units else [text]


def recursive_character_chunk(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
    separators: list[str] | None = None
) -> list[str]:
    """
    Recursively split text while preserving separators.

    Chunk size and overlap are measured in characters.

    The first chunk contains at most chunk_size - overlap
    characters. Subsequent chunks include overlap from the
    previous chunk and remain within chunk_size.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise TypeError("chunk_size must be an integer")

    if not isinstance(overlap, int) or isinstance(overlap, bool):
        raise TypeError("overlap must be an integer")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size"
        )

    if not text.strip():
        return []

    if separators is None:
        separators = DEFAULT_SEPARATORS

    if not separators or separators[-1] != "":
        raise ValueError(
            "The final separator must be an empty string"
        )

    # Reserve space for overlap so that final chunks
    # never exceed the configured chunk size.
    core_chunk_size = chunk_size - overlap

    def character_split(current_text: str) -> list[str]:
        """Fallback when no meaningful separator works."""

        return [
            current_text[start:start + core_chunk_size]
            for start in range(0, len(current_text), core_chunk_size)
        ]

    def recursive_split(
        current_text: str,
        separator_index: int
    ) -> list[str]:

        if len(current_text) <= core_chunk_size:
            return [current_text]

        # No more separators: use character-level splitting.
        if separator_index >= len(separators):
            return character_split(current_text)

        separator = separators[separator_index]

        if separator == "":
            return character_split(current_text)

        units = split_preserving_separator(
            current_text,
            separator
        )

        # This separator could not divide the text.
        if len(units) == 1:
            return recursive_split(
                current_text,
                separator_index + 1
            )

        chunks = []
        current_chunk = ""

        for unit in units:

            # An individual unit is too large.
            # Try splitting it using the next separator.
            if len(unit) > core_chunk_size:

                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                chunks.extend(
                    recursive_split(
                        unit,
                        separator_index + 1
                    )
                )

                continue

            candidate = current_chunk + unit

            if len(candidate) <= core_chunk_size:
                current_chunk = candidate

            else:
                if current_chunk:
                    chunks.append(current_chunk)

                current_chunk = unit

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    # Generate non-overlapping chunks first.
    core_chunks = recursive_split(text, 0)

    if overlap == 0 or len(core_chunks) <= 1:
        return core_chunks

    # Add overlap only after the original text is divided.
    final_chunks = [core_chunks[0]]

    for core_chunk in core_chunks[1:]:

        previous_chunk = final_chunks[-1]

        overlap_text = previous_chunk[-overlap:]

        final_chunks.append(overlap_text + core_chunk)

    return final_chunks


def chunk_processed_pages_recursive(
    processed_pages: list[dict[str, Any]],
    chunk_size: int = 1000,
    overlap: int = 200
) -> list[dict[str, Any]]:
    """
    Recursively chunk each preprocessed page.

    Preserves document name, page number and metadata.
    """

    if not isinstance(processed_pages, list):
        raise TypeError("processed_pages must be a list")

    all_chunks = []

    for page_index, page in enumerate(processed_pages):

        if not isinstance(page, dict):
            raise TypeError(
                f"Page at index {page_index} must be a dictionary"
            )

        text = page.get("text")
        source = page.get("source")
        page_number = page.get("page_number")
        metadata = page.get("metadata", {})

        if not isinstance(text, str):
            raise ValueError(
                f"Invalid text on page index {page_index}"
            )

        if not isinstance(source, str) or not source.strip():
            raise ValueError(
                f"Invalid source on page index {page_index}"
            )

        if (
            not isinstance(page_number, int)
            or isinstance(page_number, bool)
            or page_number <= 0
        ):
            raise ValueError(
                f"Invalid page number on page index {page_index}"
            )

        if not isinstance(metadata, dict):
            raise ValueError(
                f"Invalid metadata on page {page_number}"
            )

        page_chunks = recursive_character_chunk(
            text=text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for chunk_index, chunk_text in enumerate(page_chunks):

            chunk_id = (
                f"{Path(source).stem}"
                f"_page_{page_number}"
                f"_chunk_{chunk_index + 1}"
            )

            all_chunks.append({
                "chunk_id": chunk_id,
                "source": source,
                "page_number": page_number,
                "chunk_index": chunk_index,
                "text": chunk_text,
                "metadata": metadata.copy(),
                "chunking_strategy": "recursive_character"
            })

    return all_chunks
