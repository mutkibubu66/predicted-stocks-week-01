#!/usr/bin/env python3
"""Sandbox entrypoint for the Mutkibubu Week Equities entry.

The grader runs this file offline. Its only job is to place the
entry's PREDICTED.json declaration into the output directory,
byte for byte, so the declaration the judges read is exactly the
one committed to this repository. No network, no secrets, no
randomness: the same input always produces the same output.
"""

import os
import shutil
import sys


def candidate_sources():
    """Yield the places PREDICTED.json may live, best first."""
    here = os.path.dirname(os.path.abspath(__file__))
    yield "/bot/PREDICTED.json"
    yield os.path.join(here, "PREDICTED.json")
    yield os.path.join(os.getcwd(), "PREDICTED.json")


def find_declaration():
    for path in candidate_sources():
        if os.path.isfile(path):
            return path
    return None


def output_directory():
    """Where the declaration goes.

    The grader expects /output. An OUTPUT_DIR environment variable
    may override it, which is how the entrypoint is exercised in a
    plain temp directory during local checks without touching the
    real /output.
    """
    override = os.environ.get("OUTPUT_DIR", "").strip()
    return override if override else "/output"


def main():
    source = find_declaration()
    if source is None:
        print("PREDICTED.json not found in any known location", file=sys.stderr)
        return 1
    output_dir = output_directory()
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "PREDICTED.json")
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
