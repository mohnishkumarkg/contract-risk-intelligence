
import re
from collections import Counter


PATTERNS = {
    "clause_numbers": r"\b\d+(?:\.\d+)+\b",

    "percentages": r"\b\d+(?:\.\d+)?%",

    "currency": r"[$€£₹]\s?\d[\d,]*(?:\.\d{1,2})?",

    "section_symbols": r"§+\s*\d+",

    "dates": (
        r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b"
        r"|\b\d{4}-\d{2}-\d{2}\b"
    ),

    "years": r"\b(?:19|20)\d{2}\b",

    "legal_references": (
        r"\b(?:Section|Article|Clause|Schedule|Exhibit)"
        r"\s+\d+(?:\.\d+)*\b"
    ),

    "important_legal_terms": (
        r"\b(?:shall|must|may not|must not|"
        r"liable|indemnify|terminate|confidentiality)\b"
    ),
}


def extract_legal_patterns(text):

    extracted = {}

    for name, pattern in PATTERNS.items():

        matches = re.findall(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        extracted[name] = matches

    return extracted


def validate_preservation(original_text, cleaned_text):

    original = extract_legal_patterns(original_text)
    cleaned = extract_legal_patterns(cleaned_text)

    report = {}

    for key in original:

        original_counts = Counter(original[key])
        cleaned_counts = Counter(cleaned[key])

        missing = list(
            (original_counts - cleaned_counts).elements()
        )

        added = list(
            (cleaned_counts - original_counts).elements()
        )

        report[key] = {
            "preserved": not missing and not added,
            "original": original[key],
            "cleaned": cleaned[key],
            "missing": missing,
            "added": added
        }

    return report


def print_report(report):

    for category, details in report.items():

        status = "OK" if details["preserved"] else "FAIL"

        print(f"[{status}] {category}")

        if not details["preserved"]:
            print("Missing:", details["missing"])
            print("Added:", details["added"])

        print()
