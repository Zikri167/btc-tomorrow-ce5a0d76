import os
import re
import sys

ENTRY = "Bitcoin closes December 12, 2026 at $48,120 as FBTC's $768.7M three-day inflow absorbs Dec 10's $39M outflow."

HEDGE_WORDS = ("might", "could", "either", "perhaps", "maybe")


def validate(text):
    if not (1 <= len(text) <= 160):
        raise ValueError("entry length out of range")
    if not text.endswith("."):
        raise ValueError("entry must end with a period")
    if ". " in text[:-1]:
        raise ValueError("entry must be a single sentence")
    if "December 12, 2026" not in text:
        raise ValueError("entry must carry the full date")
    if not re.search(r"\$\d", text):
        raise ValueError("entry must carry a dollar level")
    lowered = text.lower()
    for word in HEDGE_WORDS:
        if word in lowered:
            raise ValueError("entry must not hedge")
    if re.search(r"\bif\b", lowered):
        raise ValueError("entry must not hedge")


def main():
    validate(ENTRY)
    target = os.environ.get("ENTRY_OUTPUT_PATH", "/output/entry.txt")
    folder = os.path.dirname(target)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(ENTRY)


if __name__ == "__main__":
    sys.exit(main())
