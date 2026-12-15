
import re

from src.chunking.recursive_chunker import recursive_character_chunk


# --------------------------------------------------
# 1. LEGAL STRUCTURE PATTERNS
# --------------------------------------------------

SECTION_PATTERN = re.compile(
    r"^\s*(?:SECTION|ARTICLE)\s+\d+[A-Z]?"
    r"(?:\s*[-.:]\s*|\s+).+",
    re.IGNORECASE
)

NUMBERED_HEADING_PATTERN = re.compile(
    r"^\s*\d{1,3}\.?\s+[A-Z][A-Z0-9\s,&()/\-]{2,}$"
)

CLAUSE_PATTERN = re.compile(
    r"^\s*\d+(?:\.\d+)+\.?\s+"
)


# --------------------------------------------------
# 2. IDENTIFY LEGAL UNIT TYPE
# --------------------------------------------------

def identify_unit_type(line: str) -> str | None:
    """
    Identify whether a line starts a section,
    numbered heading, or subsection.
    """

    line = line.strip()

    if not line:
        return None

    if SECTION_PATTERN.match(line):
        return "section"

    if NUMBERED_HEADING_PATTERN.match(line):
        return "section"

    if CLAUSE_PATTERN.match(line):
        return "clause"

    return None


# --------------------------------------------------
# 3. SPLIT TEXT INTO LEGAL UNITS
# --------------------------------------------------

def split_into_legal_units(text: str) -> list[dict]:
    """
    Split contract text into legal structural units.

    Preserve original characters, including blank lines.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        return []

    lines = text.splitlines(keepends=True)

    units = []
    current_lines = []
    current_type = "preamble"

    for line in lines:

        detected_type = identify_unit_type(line)

        if detected_type is not None and current_lines:

            units.append({
                "unit_type": current_type,
                "text": "".join(current_lines)
            })

            current_lines = []
            current_type = detected_type

        elif detected_type is not None:

            current_type = detected_type

        current_lines.append(line)

    if current_lines:

        units.append({
            "unit_type": current_type,
            "text": "".join(current_lines)
        })

    return [
        unit for unit in units
        if unit["text"].strip()
    ]


# --------------------------------------------------
# 4. GROUP LEGAL UNITS INTO CHUNKS
# --------------------------------------------------

def create_legal_chunks(
    text: str,
    chunk_size: int = 800,
    overlap: int = 160
) -> list[dict]:
    """
    Group legal units into chunks.

    Preserve complete units wherever possible.
    Split oversized units using recursive character chunking.

    Chunk size and overlap are measured in characters.
    """

    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise TypeError("chunk_size must be an integer")

    if not isinstance(overlap, int) or isinstance(overlap, bool):
        raise TypeError("overlap must be an integer")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size"
        )

    units = split_into_legal_units(text)

    if not units:
        return []

    core_size = chunk_size - overlap

    groups = []
    current_group = []

    def group_length(group):
        return len("".join(unit["text"] for unit in group))

    # Group complete legal units.
    for unit in units:

        unit_text = unit["text"]

        # Split an oversized legal unit.
        if len(unit_text) > core_size:

            if current_group:
                groups.append(current_group)
                current_group = []

            parts = recursive_character_chunk(
                unit_text,
                chunk_size=core_size,
                overlap=0
            )
            # Each split part must become its own chunk group.
            for part in parts:
                groups.append([
        {
            "unit_type": unit["unit_type"],
            "text": part,
            "was_split": True
        }
    ])

            continue

        candidate = current_group + [unit]

        if group_length(candidate) <= core_size:

            current_group = candidate

        else:

            if current_group:
                groups.append(current_group)

            current_group = [unit]

    if current_group:
        groups.append(current_group)

    # Add overlap using complete previous legal units.
    chunks = []

    for index, group in enumerate(groups):

        overlap_units = []

        if index > 0:

            previous_group = groups[index - 1]

            for previous_unit in reversed(previous_group):

                candidate = overlap_units + [previous_unit]

                if group_length(candidate) > overlap:
                    break

                overlap_units.insert(0, previous_unit)

        combined_units = overlap_units + group

        chunk_text = "".join(
            unit["text"] for unit in combined_units
        )

        chunks.append({
            "chunk_id": f"legal_chunk_{index + 1}",
            "text": chunk_text,
            "unit_types": [
                unit["unit_type"] for unit in combined_units
            ],
            "contains_overlap": bool(overlap_units),
            "contains_split_unit": any(
                unit.get("was_split", False)
                for unit in combined_units
            )
        })

    return chunks
