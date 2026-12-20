#!/usr/bin/env python3
"""One Line: The Funniest Excuse for Calling in Sick — entry writer.

Writes the single line to the output path chosen by the environment, with
no trailing newline:

1. $ENTRY_OUTPUT, if set, is the exact file path.
2. Otherwise $MAKEFUN_OUTPUT_DIR/entry.txt, if that variable is set.
3. Otherwise /output/entry.txt (the scoring harness default).

The line is checked before writing (1-160 characters, single line, pure
ASCII, no leading/trailing whitespace, no control characters) and read
back afterwards to confirm the bytes on disk match. The write is atomic
(temp file in the same directory, renamed into place), so a concurrent
reader never sees a partial entry. The output file is left mode 0644 so
the scoring harness can read it regardless of umask.
"""

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "Calling in sick: I threw up, felt better, got dressed, "
    "put my shoes on, then my stomach said that was just the trailer."
)
MAX_CHARS = 160


def output_path() -> Path:
    entry_output = os.environ.get("ENTRY_OUTPUT")
    if entry_output:
        return Path(entry_output)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        return Path(output_dir) / "entry.txt"
    return Path("/output/entry.txt")


def check_line(line: str) -> None:
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"line is {len(line)} characters, must be 1-{MAX_CHARS}")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if not line.isascii():
        raise ValueError("line must be pure ASCII")
    if not line.strip():
        raise ValueError("line must not be only whitespace")
    # A stray leading/trailing space or tab would silently eat into the
    # 160-character budget and could be trimmed differently by a scorer,
    # so reject it outright instead of writing an ambiguous entry.
    if line != line.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    # Reject C0/C1-style control characters (tab, bell, escape, DEL, ...):
    # they are ASCII, so isascii() alone lets them through, but they have
    # no place in a one-line entry and can garble terminal scoring.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line must not contain control characters")


def main() -> int:
    check_line(LINE)
    path = output_path()
    # Create the parent directory if needed. The scoring environment's
    # /output already exists; exist_ok keeps this a no-op there. We never
    # delete or chmod the output directory itself.
    path.parent.mkdir(parents=True, exist_ok=True)
    # If the destination is a symlink (a harness may plant one), write
    # through to its target so the link itself stays in place; renaming
    # over the link would silently replace it with a regular file.
    target = path.resolve() if path.is_symlink() else path
    if target.is_dir():
        raise IsADirectoryError(f"output path is a directory: {path}")
    target.parent.mkdir(parents=True, exist_ok=True)
    data = LINE.encode("utf-8")  # no trailing newline
    # Write atomically: fill a temp file in the same directory, then
    # os.replace() it over the destination. Writing in place truncates
    # first, so a scorer reading entry.txt concurrently — or a crash
    # mid-write — could observe a partial or empty entry. With rename,
    # readers only ever see the old complete file or the new one.
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=f".{target.name}.", suffix=".tmp"
    )
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            # Best-effort durability before the rename; some virtual
            # filesystems reject fsync, and atomicity (the rename)
            # does not depend on it.
            try:
                os.fsync(fh.fileno())
            except OSError:
                pass
        # Guarantee the scorer can read the entry even under a
        # restrictive umask (mkstemp creates mode 0600). chmod before
        # the rename so the visible file is never momentarily
        # unreadable. Best-effort: on a filesystem that rejects chmod,
        # the read-back check below still validates the content itself.
        try:
            tmp.chmod(0o644)
        except OSError:
            pass
        os.replace(tmp, target)
    except BaseException:
        # Never leave a stray temp file behind on failure.
        tmp.unlink(missing_ok=True)
        raise

    written = path.read_bytes()
    if written != data:
        raise IOError(f"read-back mismatch: wrote {data!r}, read {written!r}")
    decoded = written.decode("utf-8")
    check_line(decoded)
    print(f"wrote {len(decoded)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
