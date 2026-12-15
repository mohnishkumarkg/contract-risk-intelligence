
import pytest

from src.chunking.recursive_chunker import (
    recursive_character_chunk,
    chunk_processed_pages_recursive
)


def test_empty_text():
    assert recursive_character_chunk("   ") == []


def test_short_text():
    text = "This is a short contract."

    chunks = recursive_character_chunk(
        text,
        chunk_size=100,
        overlap=20
    )

    assert chunks == [text]


def test_chunk_size():
    text = "A" * 250

    chunks = recursive_character_chunk(
        text,
        chunk_size=100,
        overlap=20
    )

    assert all(len(chunk) <= 100 for chunk in chunks)


def test_overlap():
    text = "A" * 250

    chunks = recursive_character_chunk(
        text,
        chunk_size=100,
        overlap=20
    )

    assert chunks[0][-20:] == chunks[1][:20]


def test_preserves_all_text():
    text = (
        "First paragraph.\n\n"
        "Second paragraph with several sentences. "
        "Another sentence follows.\n"
        "Final paragraph."
    )

    overlap = 10

    chunks = recursive_character_chunk(
        text,
        chunk_size=50,
        overlap=overlap
    )

    reconstructed = chunks[0]

    for index, chunk in enumerate(chunks[1:], start=1):

        prefix_length = min(
            overlap,
            len(chunks[index - 1])
        )

        reconstructed += chunk[prefix_length:]

    assert reconstructed == text


def test_preserves_separators():
    text = "Clause one.\n\nClause two.\nClause three."

    chunks = recursive_character_chunk(
        text,
        chunk_size=30,
        overlap=0
    )

    assert "".join(chunks) == text


def test_page_metadata():
    pages = [{
        "source": "contract_1.pdf",
        "page_number": 1,
        "text": "This is a contract. " * 30,
        "metadata": {"manual_review_required": False}
    }]

    chunks = chunk_processed_pages_recursive(
        pages,
        chunk_size=100,
        overlap=20
    )

    assert len(chunks) > 1

    assert all(
        chunk["source"] == "contract_1.pdf"
        for chunk in chunks
    )

    assert all(
        chunk["page_number"] == 1
        for chunk in chunks
    )


def test_invalid_overlap():
    with pytest.raises(ValueError):
        recursive_character_chunk(
            "Contract text",
            chunk_size=100,
            overlap=100
        )


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        recursive_character_chunk(
            "Contract text",
            chunk_size=0,
            overlap=0
        )
