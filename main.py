"""Count CSV fields for every LF-terminated line in each input file.

Only bytes 0x2C (comma) and 0x22 (double quote) are syntactically meaningful.
Every double quote toggles the quoted state, so commas in even-indexed pieces
produced by splitting on a double quote are the commas outside quoted sections.
"""

import os
import sys


def count_fields(line: bytes) -> int:
    """Return the number of fields in one input line (without its final LF)."""
    # Fast path: without any double quote every comma is outside quotes.
    if b'"' not in line:
        return line.count(b",") + 1

    parts = line.split(b'"')
    commas = 0
    for index in range(0, len(parts), 2):
        commas += parts[index].count(b",")
    return commas + 1


def count_file(src_path: str) -> bytes:
    """Return ASCII counts for one file, one decimal integer and LF per line."""
    with open(src_path, "rb") as src:
        data = src.read()

    lines = data.split(b"\n")
    # data.split(b"\n") creates one phantom segment after a final LF. Remove
    # only that segment: a genuine trailing blank line leaves an extra b"".
    if lines and lines[-1] == b"":
        lines.pop()

    if not lines:
        return b""
    counts = [str(count_fields(line)) for line in lines]
    output = ("\n".join(counts) + "\n").encode("ascii")
    if not output.endswith(b"\n"):
        raise RuntimeError("internal error: non-empty output must end with LF")
    return output


def main() -> int:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    try:
        entries = os.listdir(in_dir)
    except OSError as exc:
        print(f"error: cannot read input directory {in_dir!r}: {exc}", file=sys.stderr)
        return 1

    names = sorted(
        name
        for name in entries
        if name.endswith(".in") and os.path.isfile(os.path.join(in_dir, name))
    )

    try:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            case_id = name[:-3]
            src_path = os.path.join(in_dir, name)
            dst_path = os.path.join(out_dir, case_id + ".out")
            output = count_file(src_path)
            with open(dst_path, "wb") as dst:
                dst.write(output)
    except OSError as exc:
        print(f"error: cannot process input/output: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
