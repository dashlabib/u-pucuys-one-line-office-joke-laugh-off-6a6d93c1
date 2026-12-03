#!/usr/bin/env python3
"""Publish the one-line entry for the make.fun bounty
"One-Line Office Joke Laugh-Off".

The entry is a single original joke about office life, held in the
``JOKE`` constant below. The program validates it against the bounty
gate (UTF-8 text, 1 to 200 characters, not only white space, a single
line) and writes it, with no trailing newline, to ``entry.txt`` in the
output directory.

Standard library only: no network access, no clock reads, no
randomness, so two runs always produce identical output.

The output directory is ``--output-dir`` when given, else
``$MAKEFUN_OUTPUT_DIR`` when set, else ``/output``. Pass
``--verify-only`` to check the joke without writing anything.
"""

import argparse
import os
import sys
from pathlib import Path

JOKE = (
    "I start every email with 'per my last email' because "
    "'did you even read it?' keeps getting flagged by HR."
)

MIN_CHARS = 1
MAX_CHARS = 200
DEFAULT_OUTPUT_DIR = "/output"
ENTRY_FILENAME = "entry.txt"


def validate(text: str) -> None:
    """Reject any entry that breaks the bounty gate, naming the reason."""
    if not text or text.isspace():
        raise SystemExit("error: entry is empty or only white space")
    if text != text.strip():
        raise SystemExit("error: entry has leading or trailing whitespace")
    if len(text) < MIN_CHARS:
        raise SystemExit(
            f"error: entry is {len(text)} characters, "
            f"below the {MIN_CHARS}-character minimum"
        )
    if len(text) > MAX_CHARS:
        raise SystemExit(
            f"error: entry is {len(text)} characters, "
            f"over the {MAX_CHARS}-character limit"
        )
    if "\n" in text or "\r" in text:
        raise SystemExit("error: entry must be a single line")
    if "\t" in text:
        raise SystemExit("error: entry must not contain a tab character")
    bad = [ch for ch in text if ord(ch) < 32 or ord(ch) == 127]
    if bad:
        raise SystemExit(
            "error: entry must not contain control characters "
            f"(found U+{ord(bad[0]):04X})"
        )


def resolve_output_dir(args: argparse.Namespace) -> Path:
    """Pick the output directory: CLI flag beats env var beats default."""
    if args.output_dir:
        return Path(args.output_dir)
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))


def publish(raw: bytes, out_dir: Path) -> Path:
    """Write the raw entry bytes verbatim and verify them by re-reading.

    Returns the path written. Raises SystemExit if the directory
    cannot be created, the write fails, or the bytes read back do
    not match the bytes written.
    """
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise SystemExit(f"error: cannot create output directory {out_dir}: {exc}")
    out_path = out_dir / ENTRY_FILENAME
    try:
        out_path.write_bytes(raw)
    except OSError as exc:
        raise SystemExit(f"error: cannot write {out_path}: {exc}")
    try:
        published = out_path.read_bytes()
    except OSError as exc:
        raise SystemExit(f"error: cannot read back {out_path}: {exc}")
    if published != raw:
        raise SystemExit("error: published entry does not match the joke")
    return out_path


def parse_args(argv=None) -> argparse.Namespace:
    """Parse the command-line options for this publisher."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        default=None,
        help="directory to write entry.txt into "
        "(default: $MAKEFUN_OUTPUT_DIR or /output)",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="validate the joke without writing it",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="print nothing on success (errors still go to stderr)",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    """Validate the joke and publish it to <output-dir>/entry.txt."""
    args = parse_args(argv)
    validate(JOKE)
    raw = JOKE.encode("utf-8")
    if args.verify_only:
        if not args.quiet:
            print(f"Valid: {len(JOKE)} characters")
        return 0
    out_path = publish(raw, resolve_output_dir(args))
    if not args.quiet:
        print(f"Wrote {len(JOKE)} characters to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
