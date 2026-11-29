#!/usr/bin/env python3
"""Pack deck.html, its img/ and fonts/ into ONE self-contained HTML file.

Use it when render.py can't run (no Chromium where Claude is working):
    python3 standalone.py deck.html deck-standalone.html

The agent opens deck-standalone.html in Chrome, chooses Print, sets Destination to
"Save as PDF", Margins "None", turns ON "Background graphics", and saves.
Pages are already sized 8.5 x 11 in. Standard library only.
"""
import base64
import mimetypes
import re
import sys
from pathlib import Path

TYPES = {".woff2": "font/woff2", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


def main() -> int:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    deck = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    html = deck.read_text(encoding="utf-8")
    missing, cache = [], {}

    def data_uri(rel: str) -> str:
        if rel in cache:
            return cache[rel]
        f = deck.parent / rel
        if not f.is_file():
            missing.append(rel)
            return rel
        mime = TYPES.get(f.suffix.lower()) or mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        cache[rel] = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
        return cache[rel]

    pat = re.compile(r"""(url\(\s*["']?|src=["'])((?:img|fonts)/[^"')\s]+)""")
    html = pat.sub(lambda m: m.group(1) + data_uri(m.group(2)), html)
    out.write_text(html, encoding="utf-8")
    mb = out.stat().st_size / 1e6
    print(f"Wrote {out} ({mb:.1f} MB, {len(cache)} files packed)")
    if missing:
        print("Missing files:\n  " + "\n  ".join(sorted(set(missing))), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
