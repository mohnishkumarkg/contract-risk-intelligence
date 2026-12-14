
import re


def clean_blank_lines(text):

    # Remove whitespace-only lines
    text = re.sub(r"(?m)^[ \t]+$", "", text)

    # Keep at most one blank line between paragraphs
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove leading and trailing blank space
    return text.strip()
