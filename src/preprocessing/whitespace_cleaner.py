import re

def normalize_whitespace(text):
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Normalize spaces and tabs without destroying newlines
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()