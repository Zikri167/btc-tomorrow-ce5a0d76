"""Write one sharp Bitcoin call for December 13, 2026.

This program stores a single 131 character entry, checks it with two
layers of validation, and writes it to the output file. The basic layer
checks length, the one line shape, the full date, and a dollar level.
The advanced layer rejects hedging words, double spaces, and non-ASCII
characters, counts sentences while ignoring decimal points, and checks
that the close level sits on the stated side of the weekly line.
"""

import os
import re
import sys

ENTRY_TEXT = "Bitcoin December 13, 2026 closes at $45,910 under $46,409 as Dec 10 FBTC -$41.23M and GBTC -$31.34M outflows outweigh IBIT +$40.8M."
OUTPUT_PATH = "/output/entry.txt"
FALLBACK_OUTPUT_PATH = "output/entry.txt"
FULL_DATE = "December 13, 2026"
MIN_LENGTH = 1
MAX_LENGTH = 160


def check_length(text):
    if len(text) < MIN_LENGTH:
        raise ValueError("length check failed: entry is empty, length must be 1 to 160 characters")
    if len(text) > MAX_LENGTH:
        detail = "length check failed: entry has " + str(len(text)) + " characters, limit is 160"
        raise ValueError(detail)
    return True


def check_one_line(text):
    if "\n" in text:
        raise ValueError("one line check failed: entry contains a newline character")
    if "\r" in text:
        raise ValueError("one line check failed: entry contains a carriage return character")
    if text.strip() != text:
        raise ValueError("one line check failed: entry must not start or end with a space")
    return True


def check_full_date(text):
    if FULL_DATE not in text:
        raise ValueError("date check failed: entry must contain the full date December 13, 2026")
    return True


def check_dollar_level(text):
    dollar_index = text.find("$")
    if dollar_index < 0:
        raise ValueError("dollar level check failed: entry must contain a dollar level such as $45,910")
    tail = text[dollar_index + 1:]
    if not tail:
        raise ValueError("dollar level check failed: dollar sign is not followed by digits")
    if not tail[0].isdigit():
        raise ValueError("dollar level check failed: dollar level must start with a digit")
    return True


def validate_basic(text):
    check_length(text)
    check_one_line(text)
    check_full_date(text)
    check_dollar_level(text)
    return True


HEDGING_WORDS = (
    "maybe",
    "perhaps",
    "might",
    "could",
    "possibly",
    "likely",
    "probably",
    "uncertain",
    "unsure",
    "hopefully",
)


def check_no_hedging(text):
    words = re.findall("[A-Za-z]+", text.lower())
    for word in words:
        if word in HEDGING_WORDS:
            raise ValueError("hedging check failed: entry contains the hedging word " + word)
    return True


def check_no_double_space(text):
    if "  " in text:
        raise ValueError("spacing check failed: entry contains a double space, use single spaces only")
    return True


def check_ascii_only(text):
    for char in text:
        if ord(char) > 127:
            raise ValueError("encoding check failed: entry contains the non-ASCII character " + char)
    return True


def count_sentences(text):
    total = 0
    index = 0
    while index < len(text):
        char = text[index]
        if char in ".!?":
            is_decimal = False
            if char == "." and index > 0 and index + 1 < len(text):
                if text[index - 1].isdigit() and text[index + 1].isdigit():
                    is_decimal = True
            if not is_decimal:
                total += 1
        index += 1
    return total


def check_sentence_count(text):
    total = count_sentences(text)
    if total != 1:
        detail = "sentence check failed: entry must contain exactly one sentence, found " + str(total)
        raise ValueError(detail)
    return True


def parse_dollar_amounts(text):
    raw_amounts = re.findall("\\$[0-9][0-9,]*(?:\\.[0-9]+)?", text)
    amounts = []
    for raw in raw_amounts:
        cleaned = raw[1:].replace(",", "")
        amounts.append(float(cleaned))
    return amounts


def check_level_direction(text):
    amounts = parse_dollar_amounts(text)
    if len(amounts) < 2:
        raise ValueError("direction check failed: entry needs a close level and a weekly line")
    close_level = amounts[0]
    weekly_line = amounts[1]
    lowered = text.lower()
    if " under " in lowered:
        if not close_level < weekly_line:
            detail = "direction check failed: close " + str(close_level) + " is not under weekly line " + str(weekly_line)
            raise ValueError(detail)
        return True
    if " above " in lowered:
        if not close_level > weekly_line:
            detail = "direction check failed: close " + str(close_level) + " is not above weekly line " + str(weekly_line)
            raise ValueError(detail)
        return True
    raise ValueError("direction check failed: entry must state under or above the weekly line")


def validate_advanced(text):
    check_no_hedging(text)
    check_no_double_space(text)
    check_ascii_only(text)
    check_sentence_count(text)
    check_level_direction(text)
    return True


def write_entry(text):
    candidates = (OUTPUT_PATH, FALLBACK_OUTPUT_PATH)
    last_error = None
    for candidate in candidates:
        try:
            directory = os.path.dirname(candidate)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(candidate, "w", encoding="utf-8") as handle:
                handle.write(text + "\n")
            return candidate
        except OSError as error:
            last_error = error
            continue
    message = "write failed: could not write entry to any output directory"
    if last_error is not None:
        message = message + ": " + str(last_error)
    raise OSError(message)


def main():
    try:
        validate_basic(ENTRY_TEXT)
        validate_advanced(ENTRY_TEXT)
    except ValueError as error:
        sys.stderr.write("validation failed: " + str(error) + "\n")
        return 1
    try:
        write_entry(ENTRY_TEXT)
    except OSError as error:
        sys.stderr.write(str(error) + "\n")
        return 1
    sys.stdout.write(ENTRY_TEXT + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
