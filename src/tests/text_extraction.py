
from pathlib import Path
from extract_text import extract_text_from_pdf

pdf_directory = Path("data/raw")

total_pdfs = 0
successful_pdfs = 0
failed_pdfs = 0

for pdf_file in pdf_directory.glob("*.pdf"):

    total_pdfs += 1

    print(f"\n{'=' * 50}")
    print(f"Document: {pdf_file.name}")

    try:
        pages = extract_text_from_pdf(pdf_file)

        if not pages:
            print("No pages found!")
            failed_pdfs += 1
            continue

        successful_pdfs += 1

        empty_pages = 0

        print(f"Total pages: {len(pages)}")

        for page in pages:

            page_number = page["page_number"]
            text = page["text"]

            if not text.strip():
                empty_pages += 1
                print(f"Page {page_number}: Empty text")
            else:
                print(f"\nPage {page_number}:")
                print(text[:300])

        print(f"\nEmpty pages: {empty_pages}")

    except Exception as e:
        failed_pdfs += 1
        print(f"Extraction failed: {e}")

print("\n========== EXTRACTION SUMMARY ==========")
print(f"Total PDFs: {total_pdfs}")
print(f"Successful PDFs: {successful_pdfs}")
print(f"Failed PDFs: {failed_pdfs}")
