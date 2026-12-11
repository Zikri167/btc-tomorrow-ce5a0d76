#!/usr/bin/env python3
"""BTC Tomorrow one-line call entry.

Writes a single English sentence to the entry output path: an exact
Bitcoin close level for December 12, 2026 with one named catalyst and
a firm direction. The sentence is validated before it is written.
"""
import os
import re
import sys

ENTRY = (
    "Bitcoin closes December 12, 2026 at $45,640 as GBTC's $31.3M and "
    "FBTC's $41.2M Dec 10 outflows overwhelm IBIT's $40.8M intake."
)

FULL_DATE = "December 12, 2026"
HEDGE_WORDS = ("might", "could", "either", "maybe", "perhaps", "possibly", "may", "if")


def validate(text):
    """Raise ValueError unless text is a valid one-line call."""
    if not 1 <= len(text) <= 160:
        raise ValueError("entry must be 1-160 characters")
    if "\n" in text or "  " in text:
        raise ValueError("entry must be a single clean line")
    if not text.endswith("."):
        raise ValueError("entry must end with a period")
    body = text[:-1]
    # Decimal points inside figures (e.g. $31.3M) are not sentence breaks;
    # strip them, then any remaining period means a second sentence.
    if "." in re.sub(r"\d\.\d", "00", body):
        raise ValueError("entry must be one sentence")
    if FULL_DATE not in text:
        raise ValueError("entry must name the full date")
    if not re.search(r"\$[\d,]+", text):
        raise ValueError("entry must carry a dollar level")
    lowered = text.lower()
    for word in HEDGE_WORDS:
        if re.search(r"\b" + word + r"\b", lowered):
            raise ValueError("entry must not hedge: " + word)
    return text


def main():
    out_path = os.environ.get("ENTRY_OUTPUT_PATH", "/output/entry.txt")
    validate(ENTRY)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)
    print("wrote", len(ENTRY), "chars to", out_path)


if __name__ == "__main__":
    sys.exit(main())
