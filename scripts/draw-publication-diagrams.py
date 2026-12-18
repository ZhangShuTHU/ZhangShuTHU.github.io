#!/usr/bin/env python3
"""Rebuild the transparent publication atlas; the approved WEF plate is a native SVG asset."""
from pathlib import Path
from html import escape
import json
from publication_engraved import plates, W

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"

def main():
    notes = json.loads((DATA / "publication_science_notes.json").read_text())
    media = json.loads((DATA / "publication_media.json").read_text())
    designs = plates()
    assert set(designs) | {"EST2026", "NC2026", "AE2026"} == set(notes) == set(media)
    out = {}
    for key, (height, image) in designs.items():
        context = escape(notes[key]["desc"], quote=True)
        out[key] = f'<svg xmlns="http://www.w3.org/2000/svg" class="review-plate engraved-plate" viewBox="0 0 {W} {height}" role="img" aria-label="{context}">{image}</svg>'
    (DATA / "publication_detailed_figures.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"Rebuilt {len(out)} plates, plus three individually authored SVG pairs")

if __name__ == "__main__":
    main()
