#!/usr/bin/env python3
"""Verification script for repo/main.py output contract and determinism."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent
MAIN_PY = REPO_DIR / "main.py"
DEFAULT_OUTPUT_FILE = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 140


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def validate_entry_file(path: Path, label: str) -> bytes:
    if not path.is_file():
        fail(f"{label} does not exist: {path}")

    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"{label} is not valid UTF-8: {exc}")

    char_count = len(text)
    if char_count < MIN_CHARS or char_count > MAX_CHARS:
        fail(
            f"{label} character count out of range: got {char_count}, "
            f"expected {MIN_CHARS}..{MAX_CHARS}"
        )

    if not text.strip():
        fail(f"{label} is blank or whitespace-only")

    stripped_trailing_nl = text[:-1] if text.endswith("\n") else text
    if "\n" in stripped_trailing_nl or "\r" in text or len(text.splitlines()) != 1:
        fail(f"{label} must be one line only; got {text!r}")

    return raw


def run_main(makefun_output_dir: Path | None) -> tuple[bytes, bytes | None]:
    if DEFAULT_OUTPUT_FILE.exists():
        DEFAULT_OUTPUT_FILE.unlink()

    env = os.environ.copy()
    expected_env_file: Path | None = None
    if makefun_output_dir is not None:
        env["MAKEFUN_OUTPUT_DIR"] = str(makefun_output_dir)
        expected_env_file = makefun_output_dir / "entry.txt"
        if expected_env_file.exists():
            expected_env_file.unlink()
    else:
        env.pop("MAKEFUN_OUTPUT_DIR", None)

    result = subprocess.run(
        [sys.executable, str(MAIN_PY)],
        cwd=str(REPO_DIR),
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        fail(
            f"main.py exited with status {result.returncode}\n"
            f"stdout: {result.stdout}\n"
            f"stderr: {result.stderr}"
        )

    default_bytes = validate_entry_file(DEFAULT_OUTPUT_FILE, "/output/entry.txt")

    env_bytes: bytes | None = None
    if expected_env_file is not None:
        env_bytes = validate_entry_file(
            expected_env_file, "$MAKEFUN_OUTPUT_DIR/entry.txt"
        )
        if default_bytes != env_bytes:
            fail(
                "/output/entry.txt and $MAKEFUN_OUTPUT_DIR/entry.txt differ: "
                f"{default_bytes!r} != {env_bytes!r}"
            )

    return default_bytes, env_bytes


def main() -> None:
    if not MAIN_PY.is_file():
        fail(f"main.py does not exist at {MAIN_PY}")

    with tempfile.TemporaryDirectory(prefix="makefun-verify-1-") as dir1, \
         tempfile.TemporaryDirectory(prefix="makefun-verify-2-") as dir2:
        run1_default, run1_env = run_main(Path(dir1))
        run2_default, run2_env = run_main(Path(dir2))

    if run1_default != run2_default or run1_env != run2_env:
        fail(
            "Non-deterministic output across two runs: "
            f"run1={run1_default!r}, run2={run2_default!r}"
        )

    run3_default, _ = run_main(None)
    if run3_default != run1_default:
        fail(
            "Output without MAKEFUN_OUTPUT_DIR differs from output with it: "
            f"{run3_default!r} != {run1_default!r}"
        )

    text = run1_default.decode("utf-8")
    print(f"PASS: all checks succeeded ({len(text)} chars, {len(run1_default)} bytes)")
    print(f"ENTRY: {text}")


if __name__ == "__main__":
    main()
