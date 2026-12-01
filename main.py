"""Write the dinner-table argument line to the judge's output directory."""

import hashlib
import os
import sys

MIN_CHARS = 1
MAX_CHARS = 180
OUTPUT_NAME = "entry.txt"


def read_entry(source_path):
    with open(source_path, "rb") as handle:
        raw = handle.read()
    text = raw.decode("utf-8")
    return raw, text


def normalise(text):
    body = text.replace("\r\n", "\n")
    if body.endswith("\n"):
        body = body[:-1]
    return body


def validate(line):
    if "\n" in line or "\r" in line:
        raise SystemExit("entry.txt must be a single line")
    if not line.strip():
        raise SystemExit("entry.txt must not be only whitespace")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise SystemExit(
            "entry.txt must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(line))
        )


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, OUTPUT_NAME)

    _, text = read_entry(source_path)
    line = normalise(text)
    validate(line)

    payload = line.encode("utf-8")
    expected = hashlib.sha256(payload).hexdigest()

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    target_path = os.path.join(outdir, OUTPUT_NAME)

    if os.path.exists(target_path) and os.path.samefile(source_path, target_path):
        raise SystemExit("refusing to write entry.txt over its own source")

    with open(target_path, "wb") as handle:
        handle.write(payload)

    with open(target_path, "rb") as handle:
        written = handle.read()
    actual = hashlib.sha256(written).hexdigest()
    if written != payload or actual != expected:
        raise SystemExit("sha256 mismatch after writing entry.txt")

    # Read-back: the written file must decode to exactly the line we validated.
    with open(target_path, "r", encoding="utf-8") as handle:
        reread = handle.read()
    if reread != line:
        raise SystemExit("read-back mismatch in written entry.txt")

    sys.stdout.write("%s\n" % actual)


if __name__ == "__main__":
    main()
