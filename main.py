import os
import re
import sys

ENTRY_TEXT = "Bitcoin December 13, 2026 closes at $45,910 under $46,409 as Dec 10 FBTC -$41.23M and GBTC -$31.34M outflows outweigh IBIT +$40.8M."

HEDGING_WORDS = [
    "might",
    "could",
    "may",
    "if",
    "either",
    "maybe",
    "perhaps",
    "possibly",
    "likely",
    "probably",
    "uncertain",
    "watch",
]

REQUIRED_DATE = "December 13, 2026"


def check_shape(text):
    errors = []
    if len(text) < 1 or len(text) > 160:
        errors.append("length must be between 1 and 160 characters")
    if "\n" in text or "\r" in text or "\t" in text:
        errors.append("entry must be one line with no newline or tab characters")
    if text != text.strip():
        errors.append("entry must not start or end with whitespace")
    if "  " in text:
        errors.append("entry must not contain double spaces")
    if not text.isascii():
        errors.append("entry must contain ASCII characters only")
    if not text.endswith("."):
        errors.append("entry must end with a full stop")
    without_decimals = re.sub(r"\d\.\d", "00", text)
    if without_decimals.count(".") != 1:
        errors.append("entry must be exactly one sentence")
    if "!" in text or "?" in text or ";" in text:
        errors.append("entry must not contain extra sentence punctuation")
    return errors


def check_content(text):
    errors = []
    if REQUIRED_DATE not in text:
        errors.append("entry must contain the full date " + REQUIRED_DATE)
    if re.search(r"\$\d", text) is None:
        errors.append("entry must contain a dollar level")
    lowered = text.lower()
    for word in HEDGING_WORDS:
        if re.search(r"\b" + word + r"\b", lowered) is not None:
            errors.append("hedging word is not allowed: " + word)
    return errors


def validate_entry(text):
    return check_shape(text) + check_content(text)


def write_entry(text):
    output_dir = "/output"
    output_path = os.path.join(output_dir, "entry.txt")
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as handle:
            handle.write(text)
    except OSError:
        output_path = os.path.join(".", "entry.txt")
        with open(output_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("primary output directory unavailable, fallback path used: " + output_path)
    return output_path


def main():
    errors = validate_entry(ENTRY_TEXT)
    if errors:
        sys.stderr.write("validation failed:\n" + "\n".join(errors) + "\n")
        return 1
    output_path = write_entry(ENTRY_TEXT)
    print("wrote " + str(len(ENTRY_TEXT)) + " characters to " + output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
