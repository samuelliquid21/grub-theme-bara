#!/usr/bin/env python3
"""Validate a GRUB theme directory: referenced pixmaps, background, fonts, icons."""
from __future__ import annotations

import glob
import re
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_theme.py <theme-dir>", file=sys.stderr)
        return 2
    theme = Path(sys.argv[1])
    txt = (theme / "theme.txt").read_text(encoding="utf-8")
    errors: list[str] = []

    # 1. Referenced pixmaps (quoted strings ending in .png, including wildcards)
    refs = set(re.findall(r'"([^"]+\.png)"', txt))
    for ref in sorted(refs):
        matches = glob.glob(str(theme / ref))
        if not matches:
            errors.append(f"missing pixmap reference: {ref}")

    # 2. Required files
    for req in ("background.png", "theme.txt"):
        if not (theme / req).is_file():
            errors.append(f"missing required file: {req}")

    # 3. Font names referenced in theme.txt must exist inside some .pf2
    used_fonts = set()
    for key in ("terminal-font", "item_font", "selected_item_font", "font"):
        used_fonts.update(re.findall(rf"{key}\s*=\s*\"([^\"]+)\"", txt))
    pf2_files = sorted(theme.glob("*.pf2"))
    if not pf2_files:
        errors.append("no .pf2 fonts in theme dir")
    available_fonts = set()
    for pf2 in pf2_files:
        blob = pf2.read_bytes()
        idx = blob.find(b"NAME")
        if idx != -1 and idx + 8 <= len(blob):
            n = int.from_bytes(blob[idx + 4:idx + 8], "big")
            raw = blob[idx + 8:idx + 8 + n].split(b"\0", 1)[0]
            available_fonts.add(raw.decode("utf-8", "replace"))
    for fname in sorted(used_fonts):
        if fname not in available_fonts:
            errors.append(f"font not found by GRUB NAME in any .pf2: {fname!r}")

    # 4. Icons present for common classes
    icons = theme / "icons"
    if not icons.is_dir() or not list(icons.glob("*.png")):
        errors.append("icons/ directory is empty or missing")
    for cls in ("fedora", "windows", "arch", "ubuntu", "os", "gnu-linux"):
        if not (icons / f"{cls}.png").is_file():
            errors.append(f"missing icon: icons/{cls}.png")

    # 5. GRUB theme percentages must be integers (grub_strtoull rejects 57.5%)
    decimal_refs = re.findall(r"\b(?:left|top|width|height|terminal-left|terminal-top|terminal-width|terminal-height)\s*[:=]\s*\"?(\d+\.\d+%)", txt)
    for m in sorted(set(decimal_refs)):
        errors.append(f"decimal percentage not supported by GRUB theme parser: {m}")

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    print(f"ok: {len(refs)} pixmap refs, {len(used_fonts)} fonts, {len(list(icons.glob('*.png')))} icons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
