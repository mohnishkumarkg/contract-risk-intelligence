
import unicodedata
from collections import Counter


def clean_artifacts(text, return_report=False):
    """
    Remove unwanted control characters while preserving
    meaningful document formatting.
    """

    cleaned_chars = []
    removed_chars = Counter()

    for char in text:

        category = unicodedata.category(char)

        # Preserve tabs and line breaks
        if char in ("\n", "\t", "\r"):
            cleaned_chars.append(char)
            continue

        # Remove unwanted control characters
        if category == "Cc":
            removed_chars[f"CONTROL_U+{ord(char):04X}"] += 1
            continue

        # Remove Unicode replacement characters
        if char == "\ufffd":
            removed_chars["UNICODE_REPLACEMENT"] += 1
            continue

        cleaned_chars.append(char)

    cleaned_text = "".join(cleaned_chars)

    if return_report:
        return cleaned_text, {
            "removed_count": sum(removed_chars.values()),
            "removed_characters": dict(removed_chars)
        }

    return cleaned_text
