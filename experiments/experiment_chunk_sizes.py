
import json
from pathlib import Path
from statistics import mean
import sys
from pathlib import Path

# Add project root to Python's module search path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.chunking.recursive_chunker import (
    chunk_processed_pages_recursive
)

PROCESSED_DIR = Path("data/processed")

CHUNK_SIZES = [300, 500, 800, 1000, 1500]

OVERLAP_RATIO = 0.20


def load_contract(json_file):
    with open(json_file, "r", encoding="utf-8") as file:
        return json.load(file)


def run_experiment():
    json_files = sorted(PROCESSED_DIR.glob("*.json"))

    if not json_files:
        raise FileNotFoundError(
            "No processed contract JSON files found."
        )

    # Use the same contract for every experiment.
    contract_file = json_files[0]

    pages = load_contract(contract_file)

    print("Contract:", contract_file.name)
    print("Total pages:", len(pages))

    results = []

    for chunk_size in CHUNK_SIZES:

        overlap = int(chunk_size * OVERLAP_RATIO)

        chunks = chunk_processed_pages_recursive(
            processed_pages=pages,
            chunk_size=chunk_size,
            overlap=overlap
        )

        lengths = [len(chunk["text"]) for chunk in chunks]

        result = {
            "chunk_size": chunk_size,
            "overlap": overlap,
            "total_chunks": len(chunks),
            "average_chunk_length": round(mean(lengths), 2),
            "minimum_chunk_length": min(lengths) if lengths else 0,
            "maximum_chunk_length": max(lengths) if lengths else 0
        }

        results.append(result)

        print("\n" + "=" * 65)
        print(f"Chunk size: {chunk_size}")
        print(f"Overlap: {overlap}")
        print(f"Total chunks: {result['total_chunks']}")
        print(
            f"Average length: "
            f"{result['average_chunk_length']}"
        )
        print(
            f"Minimum length: "
            f"{result['minimum_chunk_length']}"
        )
        print(
            f"Maximum length: "
            f"{result['maximum_chunk_length']}"
        )

    output_dir = Path("experiments/results")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "chunk_size_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\nResults saved to:", output_file)


if __name__ == "__main__":
    run_experiment()
