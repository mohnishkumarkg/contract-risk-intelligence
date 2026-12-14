
import unicodedata
from collections import Counter


def normalize_unicode(text, return_report=False):

    normalized_text = unicodedata.normalize("NFC", text)

    anomalies = Counter()

    for char in normalized_text:

        category = unicodedata.category(char)

        # Detect replacement characters
        if char == "\ufffd":
            anomalies["replacement_character"] += 1

        # Detect unexpected private-use characters
        elif category == "Co":
            anomalies["private_use_character"] += 1

        # Detect unassigned Unicode characters
        elif category == "Cn":
            anomalies["unassigned_character"] += 1

    if return_report:
        return normalized_text, {
            "anomaly_count": sum(anomalies.values()),
            "anomalies": dict(anomalies)
        }

    return normalized_text
