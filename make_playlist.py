#!/usr/bin/env python3
"""Write photos/playlist.js listing every image in photos/, so tribute.html
loads them automatically when served with `python3 -m http.server`."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
photos = here / "photos"
exts = {".jpg", ".jpeg", ".png", ".webp"}
names = sorted(p.name for p in photos.iterdir() if p.suffix.lower() in exts)
(photos / "playlist.js").write_text(
    "window.TRIBUTE_PHOTOS = " + json.dumps([f"photos/{n}" for n in names], indent=2) + ";\n"
)
print(f"Wrote photos/playlist.js with {len(names)} photos")
