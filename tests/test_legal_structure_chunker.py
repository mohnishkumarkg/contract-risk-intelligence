
import pytest

from src.chunking.legal_structure_chunker import (
    identify_unit_type,
    split_into_legal_units,
    create_legal_chunks
)


# --------------------------------------------------
# 1. TEST LEGAL HEADING IDENTIFICATION
# --------------------------------------------------

def test_identify_section_heading():
    assert identify_unit_type("SECTION 5 - CONFIDENTIALITY") == "section"


def test_identify_article_heading():
    assert identify_unit_type("ARTICLE 3: DEFINITIONS") == "section"


def test_identify_numbered_heading():
    assert identify_unit_type("5. CONFIDENTIALITY") == "section"


def test_identify_clause():
    assert identify_unit_type(
        "5.1 Protect confidential information."
    ) == "clause"


def test_identify_non_heading():
    assert identify_unit_type(
        "The parties agree to protect information."
    ) is None


def test_identify_empty_line():
    assert identify_unit_type("") is None


# --------------------------------------------------
# 2. TEST LEGAL UNIT SPLITTING
# --------------------------------------------------

def test_split_legal_units():

    text = (
        "5. CONFIDENTIALITY\n\n"
        "5.1 Protect confidential information.\n"
        "5.2 Do not disclose information.\n"
        "6. TERMINATION\n"
        "6.1 Either party may terminate this agreement.\n"
    )

    units = split_into_legal_units(text)

    assert len(units) == 5

    assert units[0]["unit_type"] == "section"
    assert units[1]["unit_type"] == "clause"
    assert units[2]["unit_type"] == "clause"
    assert units[3]["unit_type"] == "section"
    assert units[4]["unit_type"] == "clause"


def test_preserve_all_text():

    text = (
        "5. CONFIDENTIALITY\n\n"
        "5.1 Protect confidential information.\n\n"
        "5.2 Do not disclose information.\n"
    )

    units = split_into_legal_units(text)

    reconstructed = "".join(
        unit["text"] for unit in units
    )

    assert reconstructed == text


def test_empty_text():

    assert split_into_legal_units("") == []
    assert split_into_legal_units("   ") == []


def test_invalid_input():

    with pytest.raises(TypeError):
        split_into_legal_units(None)


# --------------------------------------------------
# 3. TEST LEGAL CHUNK CREATION
# --------------------------------------------------

def test_create_legal_chunks():

    text = (
        "5. CONFIDENTIALITY\n\n"
        "5.1 Protect confidential information.\n\n"
        "5.2 Do not disclose confidential information.\n\n"
        "6. TERMINATION\n\n"
        "6.1 Either party may terminate this agreement.\n"
    )

    chunks = create_legal_chunks(
        text,
        chunk_size=800,
        overlap=160
    )

    assert len(chunks) >= 1

    assert all(
        chunk["text"].strip()
        for chunk in chunks
    )

    assert all(
        len(chunk["text"]) <= 800
        for chunk in chunks
    )

    assert all(
        "chunk_id" in chunk
        for chunk in chunks
    )


# --------------------------------------------------
# 4. TEST OVERSIZED LEGAL UNITS
# --------------------------------------------------

def test_oversized_legal_unit():

    text = (
        "5.1 "
        + "Confidential information must be protected. " * 50
    )

    chunks = create_legal_chunks(
        text,
        chunk_size=200,
        overlap=40
    )

    assert len(chunks) > 1

    assert all(
        chunk["contains_split_unit"]
        for chunk in chunks
    )

    assert all(
        len(chunk["text"]) <= 200
        for chunk in chunks
    )


# --------------------------------------------------
# 5. TEST OVERLAP
# --------------------------------------------------

def test_legal_chunk_overlap():

    text = (
        "5.1 " + "A" * 100 + "\n"
        "5.2 " + "B" * 100 + "\n"
        "5.3 " + "C" * 100 + "\n"
    )

    chunks = create_legal_chunks(
        text,
        chunk_size=150,
        overlap=50
    )

    assert len(chunks) > 1

    # Check that overlap metadata is present as a boolean.
    assert all(
        isinstance(chunk["contains_overlap"], bool)
        for chunk in chunks
    )


# --------------------------------------------------
# 6. TEST INVALID CHUNK CONFIGURATION
# --------------------------------------------------

def test_invalid_chunk_size():

    with pytest.raises(ValueError):
        create_legal_chunks(
            "Contract text",
            chunk_size=0,
            overlap=0
        )


def test_invalid_overlap():

    with pytest.raises(ValueError):
        create_legal_chunks(
            "Contract text",
            chunk_size=100,
            overlap=100
        )


def test_negative_overlap():

    with pytest.raises(ValueError):
        create_legal_chunks(
            "Contract text",
            chunk_size=100,
            overlap=-10
        )


def test_invalid_chunk_size_type():

    with pytest.raises(TypeError):
        create_legal_chunks(
            "Contract text",
            chunk_size=100.5,
            overlap=10
        )
