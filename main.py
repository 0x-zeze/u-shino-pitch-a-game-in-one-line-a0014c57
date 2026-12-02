#!/usr/bin/env python3
"""One-line game pitch entry for Pitch a Game in One Line.

This module emits the 128-character pitch for EYELINE. The line was chosen
because it pairs an immediately original mechanical inversion (the player's
own camera serves as the guards' sightline) with a concrete sensory moment
of play (panning away from the thief and steering blind by footsteps and
shadow), stays clear on a first read without jargon, and keeps every word
working within the 140-character limit.
"""

import os
from pathlib import Path

# Sealed gate requires single-line UTF-8 text of 1 to 140 characters (128 chars here).
PITCH_LINE = (
    "EYELINE: Guards see through your camera; rob a vault by panning away "
    "from your thief and steering blind by footsteps and shadow."
)
ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT_PATH = Path("/output") / ENTRY_FILENAME
OUTPUT_DIR_ENV = "MAKEFUN_OUTPUT_DIR"


def resolve_output_paths() -> list[Path]:
    paths = [DEFAULT_OUTPUT_PATH]
    env_dir = os.environ.get(OUTPUT_DIR_ENV, "").strip()
    if env_dir:
        env_path = Path(env_dir) / ENTRY_FILENAME
        if env_path.resolve() != DEFAULT_OUTPUT_PATH.resolve():
            paths.append(env_path)
    return paths


def write_entry(line: str, output_paths: list[Path]) -> None:
    """Write the UTF-8 pitch line with no trailing newline to each output path."""
    payload = line.encode("utf-8")
    for path in output_paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)


def main() -> None:
    write_entry(PITCH_LINE, resolve_output_paths())


if __name__ == "__main__":
    main()
