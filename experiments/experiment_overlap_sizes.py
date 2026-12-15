
import json
import sys
from pathlib import Path
from statistics import mean

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.chunking.recursive_chunker import (
    chunk_processed_pages_recursive
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

CHUNK_SIZE = 800
OVERLAP_SIZES = [0, 80, 160, 240, 400]


def load_contract(json_file):
    with open(json_file, "r", encoding="utf-8") as file:
        return json.load(file)


def run_experiment():
    json_files = sorted(PROCESSED_DIR.glob("*.json"))

    if not json_files:
        raise FileNotFoundError("No processed contract JSON files found.")

    contract_file = json_files[0]
    pages = load_contract(contract_file)

    print("Contract:", contract_file.name)
    print("Total pages:", len(pages))

    results = []

    for overlap in OVERLAP_SIZES:

        chunks = chunk_processed_pages_recursive(
            processed_pages=pages,
            chunk_size=CHUNK_SIZE,
            overlap=overlap
        )

        lengths = [len(chunk["text"]) for chunk in chunks]

        result = {
            "chunk_size": CHUNK_SIZE,
            "overlap": overlap,
            "overlap_ratio": round(overlap / CHUNK_SIZE, 2),
            "total_chunks": len(chunks),
            "average_chunk_length": round(mean(lengths), 2) if lengths else 0,
            "minimum_chunk_length": min(lengths) if lengths else 0,
            "maximum_chunk_length": max(lengths) if lengths else 0
        }

        results.append(result)

        print("\n" + "=" * 60)
        for key, value in result.items():
            print(f"{key}: {value}")

    output_dir = PROJECT_ROOT / "experiments" / "results"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "overlap_size_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\nResults saved to:", output_file)


if __name__ == "__main__":
    run_experiment()
