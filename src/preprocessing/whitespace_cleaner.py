import re

def normalize_whitespace(text):
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Preserve newline and indentation structure while collapsing repeated inline
    # spaces and tabs.
    normalized_lines = []
    for line in text.split("\n"):
        line = re.sub(r"[ \t]+", " ", line)
        line = re.sub(r"^ (?=\s)", " ", line)
        normalized_lines.append(line)

    return "\n".join(normalized_lines).strip()