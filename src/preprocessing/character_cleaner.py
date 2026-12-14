
def normalize_characters(text):

    replacements = {

        # Curly quotation marks
        "\u201c": '"',
        "\u201d": '"',
        "\u2018": "'",
        "\u2019": "'",

        # Dash normalization
        "\u2013": "-",
        "\u2014": "-",

        # Non-breaking hyphen
        "\u2011": "-"
    }

    for original, replacement in replacements.items():
        text = text.replace(original, replacement)

    return text
