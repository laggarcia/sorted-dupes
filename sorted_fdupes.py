#!/usr/bin/env python3
"""
A utility script to sort 'fdupes' output by file size.

This module executes the 'fdupes' command-line tool on a list of directories
provided after a '--' delimiter, parses the resulting text blocks of duplicate
files, and sorts them numerically by their byte size.
This helps in identifying the largest space-consuming duplicates first.

It also handles potential UnicodeDecodeErrors by processing fdupes
output as bytes and decoding with error replacement for non-UTF-8 characters.

This script has been created with the help of Google Gemini.
"""

import subprocess
import sys
import re


def main():
    """
    Executes fdupes, handles output as bytes to avoid enconding crashes,
    sorts chunks by size, and prints them to stdout.
    """
    # Set target directory from arguments after '--' delimiter
    # Default to current directory
    if "--" in sys.argv:
        target_dirs = (
            sys.argv[sys.argv.index("--") + 1 :]
            if len(sys.argv) > sys.argv.index("--") + 1
            else ["."]
        )
    else:
        target_dirs = ["."]

    try:
        # Run fdupes with recursive (-r) and size (-S) flags
        result = subprocess.run(
            ["fdupes", "-r", "-S"] + target_dirs, stdout=subprocess.PIPE, check=True
        )
    except FileNotFoundError:
        print("Error: 'fdupes' does not seem to be installed.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        # fdupes exits with 1 if no duplicates are found
        if e.returncode == 1:
            print("No duplicates found.")
            sys.exit(0)
        print(f"Error running fdupes: {e}")
        sys.exit(1)

    output_bytes = result.stdout.strip()

    if not output_bytes:
        print("No duplicates found.")
        sys.exit(0)

    # Split the output into chunks anywhere there is a blank line
    # Make sure to split using byte-strings
    chunks = output_bytes.split(b"\n\n")

    parsed_chunks = []

    for chunk in chunks:
        # Decode individual chunks, replacing characters that aren't valid UTF-8
        # This prevents the script from crashing on special characters
        text_chunk = chunk.decode("utf-8", errors="replace")

        # fdupes -S starts chunks with the size, e.g., "1024 bytes each:"
        # We extract that number to use as our sorting key
        match = re.search(r"^(\d+)", text_chunk)
        if match:
            size = int(match.group(1))
            parsed_chunks.append({"size": size, "text": text_chunk})

    # Sort the list of dictionaries natively by the 'size' integer
    parsed_chunks.sort(key=lambda x: x["size"])

    # Print the sorted chunks back out with a blank line between them
    for item in parsed_chunks:
        print(item["text"] + "\n")


if __name__ == "__main__":
    main()
