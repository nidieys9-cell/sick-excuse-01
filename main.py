#!/usr/bin/env python3
"""Write the sick-day excuse entry to the requested output file."""
import os, sys, tempfile
from pathlib import Path
LINE = "Calling in sick: I threw up, felt better, got dressed, put my shoes on, then my stomach said that was just the trailer."

def validate(text):
    if not 1 <= len(text) <= 160:
        raise ValueError(f"entry must be 1-160 chars, got {len(text)}")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    for ch in text:
        code = ord(ch)
        if code < 32 or code == 127:
            raise ValueError(f"control character U+{code:04X} not allowed")
        if code > 126:
            raise ValueError(f"non-ASCII character {ch!r} not allowed")
    return text

def output_path():
    explicit = os.environ.get("ENTRY_OUTPUT")
    if explicit:
        return Path(explicit)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return Path(out_dir) / "entry.txt"
    return Path("/output/entry.txt")

def write_atomically(target, text):
    target.parent.mkdir(parents=True, exist_ok=True)
    data = text.encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush(); os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    if target.read_bytes() != data:
        raise IOError(f"read-back mismatch for {target}")
    return target

def main():
    text = validate(LINE)
    target = write_atomically(output_path(), text)
    print(f"wrote {len(text)} chars to {target}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
