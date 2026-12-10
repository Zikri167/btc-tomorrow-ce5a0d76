#!/usr/bin/env python3
"""BTC Tomorrow entry writer: emits one dated BTC close call to the output file."""
import os
import pathlib
import re

ENTRY_TEXT = "Bitcoin closes December 11, 2026 at $47,350 losing the $48,583 daily pivot as breakdown sellers press lower."


def validate(text):
    assert 1 <= len(text) <= 160, "entry must be 1-160 characters"
    assert text.count(".") == 1 and text.endswith("."), "entry must be one sentence"
    assert re.search(r"\$\d{1,3}(,\d{3})+", text), "entry must carry a dollar level"
    assert len(re.findall(r"\$\d{1,3}(,\d{3})+", text)) >= 2, "entry must carry a catalyst figure"
    assert "December 11, 2026" in text, "entry must name the close date"
    lowered = text.lower()
    for word in ("might", "could", "either"):
        assert word not in lowered, "entry must not hedge"


def main():
    validate(ENTRY_TEXT)
    out = pathlib.Path(os.environ.get("ENTRY_OUTPUT_PATH", "/output/entry.txt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ENTRY_TEXT, encoding="utf-8")


if __name__ == "__main__":
    main()
