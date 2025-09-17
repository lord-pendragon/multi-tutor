#!/usr/bin/env python3
"""
Recursively strip # comments from all .py files under the current directory.

- Preserves a shebang on line 1 (#!...).
- Preserves encoding cookies on line 1 or 2 (e.g. # -*- coding: utf-8 -*-).
- Creates a .bak backup the first time a file is changed.
- Skips strings/docstrings safely via tokenize.
"""

from pathlib import Path
import io
import re
import tokenize

CODING_RE = re.compile(r"^#.*coding[:=]\s*([-\w.]+)")

def strip_comments_bytes(code_bytes: bytes) -> bytes:
    reader = io.BytesIO(code_bytes).readline
    out = []

    try:
        for tok in tokenize.tokenize(reader):
            ttype, tstr, start, end, line = tok

            if ttype == tokenize.ENCODING:
                                                                                 
                out.append(tok)
                continue

            if ttype == tokenize.COMMENT:
                line_no = start[0]
                                                     
                if line_no == 1 and tstr.startswith("#!"):
                    out.append(tok)
                    continue
                                                     
                if line_no in (1, 2) and CODING_RE.match(tstr):
                    out.append(tok)
                    continue
                                         
                continue

            out.append(tok)

        return tokenize.untokenize(out)
    except tokenize.TokenError:
                                                     
        return code_bytes

def process_file(p: Path) -> None:
    original = p.read_bytes()
    stripped = strip_comments_bytes(original)
    if stripped != original:
        backup = p.with_suffix(p.suffix + ".bak")
        if not backup.exists():
            backup.write_bytes(original)
        p.write_bytes(stripped)
        print(f"Stripped comments: {p}")
    else:
        print(f"No changes:       {p}")

def main() -> None:
    root = Path(".").resolve()
    for p in root.rglob("*.py"):
        if p.is_file():
            process_file(p)

if __name__ == "__main__":
    main()
