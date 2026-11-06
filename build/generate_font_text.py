#!/usr/bin/env python3
"""Collect characters from Hugo's generated HTML files."""

import argparse
from pathlib import Path


def parse_args():
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Generate a pyftsubset text file from Hugo's HTML pages."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=repo_root / "public",
        help="Directory containing Hugo's HTML output (default: public)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=repo_root / "font_text.txt",
        help="Output text file (default: font_text.txt)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.input_dir.is_dir():
        raise SystemExit(f"Input directory does not exist: {args.input_dir}")

    input_files = sorted(
        path
        for path in args.input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() == ".html"
    )
    if not input_files:
        raise SystemExit(f"No HTML files found in: {args.input_dir}")

    characters = set()
    text_file_count = 0
    for input_file in input_files:
        try:
            file_characters = set()
            with input_file.open(encoding="utf-8-sig") as source:
                while True:
                    chunk = source.read(64 * 1024)
                    if not chunk:
                        break
                    file_characters.update(chunk)
        except UnicodeDecodeError:
            print(f"Skipping non-UTF-8 file: {input_file}")
            continue

        characters.update(file_characters)
        text_file_count += 1

    if text_file_count == 0:
        raise SystemExit(f"No UTF-8 text files found in: {args.input_dir}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "".join(sorted(characters)) + "\n",
        encoding="utf-8",
    )
    print(
        f"Wrote {len(characters)} unique characters from "
        f"{text_file_count} text files to {args.output}"
    )


if __name__ == "__main__":
    main()
