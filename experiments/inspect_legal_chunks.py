import sys
from pathlib import Path

# Add project root to Python import path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import json

from src.chunking.legal_structure_chunker import create_legal_chunks


PROCESSED_DIR = Path("data/processed")
RESULTS_DIR = Path("experiments/results")

CHUNK_SIZE = 800
OVERLAP = 160


def load_contract():
    """Load the first available processed contract."""

    json_files = sorted(PROCESSED_DIR.glob("*.json"))

    if not json_files:
        raise FileNotFoundError(
            "No processed contract JSON files found."
        )

    file_path = json_files[0]

    with open(file_path, "r", encoding="utf-8") as file:
        pages = json.load(file)

    return file_path.name, pages


def inspect_chunks(source, pages):

    all_chunks = []

    print("=" * 80)
    print("LEGAL STRUCTURE-AWARE CHUNK INSPECTION")
    print("=" * 80)

    print("Source document:", source)
    print("Total pages:", len(pages))

    for page in pages:

        page_number = page["page_number"]
        page_text = page["text"]

        chunks = create_legal_chunks(
            text=page_text,
            chunk_size=CHUNK_SIZE,
            overlap=OVERLAP
        )

        print(f"\nPAGE {page_number}")
        print("-" * 80)

        for chunk in chunks:

            chunk_record = {
                "chunk_id": f"page_{page_number}_{chunk['chunk_id']}",
                "source": source,
                "page_number": page_number,
                "text": chunk["text"],
                "unit_types": chunk["unit_types"],
                "contains_overlap": chunk["contains_overlap"],
                "contains_split_unit": chunk["contains_split_unit"]
            }

            all_chunks.append(chunk_record)

            split_status = (
                "YES - SPLIT UNIT"
                if chunk["contains_split_unit"]
                else "NO"
            )

            print("\nChunk ID:", chunk_record["chunk_id"])
            print("Length:", len(chunk["text"]))
            print("Unit types:", chunk["unit_types"])
            print("Contains overlap:", chunk["contains_overlap"])
            print("Contains split unit:", split_status)

            print("\nChunk text:")
            print(chunk["text"])
            print("-" * 80)

    return all_chunks


def save_chunks(chunks):

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RESULTS_DIR / "legal_chunks_preview.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nTotal generated chunks:", len(chunks))
    print("Saved inspection results:", output_file)


def main():

    source, pages = load_contract()

    chunks = inspect_chunks(source, pages)

    save_chunks(chunks)


if __name__ == "__main__":
    main()
