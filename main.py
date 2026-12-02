#!/usr/bin/env python3
"""Generate the one-line game pitch entry for EYELINE."""

import os
from pathlib import Path

PITCH = (
    "EYELINE: Guards see through your camera; rob a vault by panning away "
    "from your thief and steering blind by footsteps and shadow."
)


def write_entry(target: Path, payload: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)


def main() -> None:
    payload = PITCH.encode("utf-8")
    targets = [Path("/output/entry.txt")]

    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        env_target = Path(env_dir) / "entry.txt"
        if env_target.resolve() != targets[0].resolve():
            targets.append(env_target)

    for target in targets:
        write_entry(target, payload)


if __name__ == "__main__":
    main()
