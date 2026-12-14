
import json
from pathlib import Path

from src.ingestion.text_extractor import extract_text_from_pdf
from src.preprocessing.preprocessing_pipeline import preprocess_contract


RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(RAW_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return

    for pdf_file in pdf_files:

        print(f"\nProcessing: {pdf_file.name}")

        try:

            # Extract pages from one contract
            pages = extract_text_from_pdf(pdf_file)

            # Preprocess the extracted pages
            processed_pages = preprocess_contract(
                pages=pages,
                source=pdf_file.name
            )

            # Save processed document
            output_file = PROCESSED_DIR / f"{pdf_file.stem}.json"

            with open(output_file, "w", encoding="utf-8") as file:

                json.dump(
                    processed_pages,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            # Generate document-level summary
            review_pages = [
                page["page_number"]
                for page in processed_pages
                if page["metadata"]["manual_review_required"]
            ]

            print("Pages extracted:", len(pages))
            print("Pages requiring review:", review_pages)
            print("Saved:", output_file)

        except Exception as error:

            print(f"Failed: {pdf_file.name}")
            print("Reason:", error)


if __name__ == "__main__":
    main()
