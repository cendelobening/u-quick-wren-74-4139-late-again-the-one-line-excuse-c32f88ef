"""Late Again: The One-Line Excuse.

Writes a single-sentence excuse for arriving late to /output/entry.txt
and validates it against the competition gate before finishing.
Pure Python standard library only.
"""

import os
import stat

FRAGMENTS = [
    "I got stuck behind a funeral procession this morning",
    "and it felt rude to overtake the hearse,",
    "so I followed it for six miles.",
]

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 140
SENTENCE_ENDERS = (".", "!", "?")


def build_excuse():
    """Join the fragments into one clean single sentence."""
    text = " ".join(fragment.strip() for fragment in FRAGMENTS)
    while "  " in text:
        text = text.replace("  ", " ")
    return text


def check_gate(text):
    """Return a list of gate failures; empty means the text passes."""
    failures = []
    if not text.strip():
        failures.append("empty or whitespace only")
    if len(text) > MAX_CHARS:
        failures.append("too long: %d chars" % len(text))
    if "\n" in text or "\r" in text:
        failures.append("must be a single line")
    if "  " in text:
        failures.append("contains double spaces")
    enders = sum(text.count(mark) for mark in SENTENCE_ENDERS)
    if enders != 1 or not text.endswith(SENTENCE_ENDERS):
        failures.append("must be exactly one sentence")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        failures.append("not valid UTF-8: %s" % exc)
    return failures


def write_entry(text, path):
    """Write the excuse, force world-readable mode, read it back."""
    failures = check_gate(text)
    if failures:
        raise ValueError("gate failed: " + "; ".join(failures))
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        raw = handle.read()
    written = raw.decode("utf-8")
    if written != text:
        raise ValueError("read-back mismatch")
    failures = check_gate(written)
    if failures:
        raise ValueError("written text failed gate: " + "; ".join(failures))
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise ValueError("output mode is %o, expected 644" % mode)
    return written, len(raw)


def main():
    excuse = build_excuse()
    written, byte_count = write_entry(excuse, OUTPUT_PATH)
    print("Wrote %d chars (%d bytes) to %s"
          % (len(written), byte_count, OUTPUT_PATH))
    print(written)


if __name__ == "__main__":
    main()
