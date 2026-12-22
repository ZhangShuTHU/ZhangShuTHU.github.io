#!/usr/bin/env python3
"""Rebuild the transparent publication atlas; the approved WEF plate is a native SVG asset."""
from pathlib import Path
from html import escape
import json
from xml.etree import ElementTree as ET
from publication_engraved import plates, W
from append_publication_detail import augment, rows

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"

def main():
    notes = json.loads((DATA / "publication_science_notes.json").read_text())
    media = json.loads((DATA / "publication_media.json").read_text())
    designs = plates()
    assert set(designs) | {"EST2026", "NC2026", "AE2026"} == set(notes) == set(media)
    out = {}
    details = rows(ROOT / "scripts" / "publication_detail_layers.tsv")
    for key, (height, image) in designs.items():
        context = escape(notes[key]["desc"], quote=True)
        out[key] = f'<svg xmlns="http://www.w3.org/2000/svg" class="review-plate engraved-plate" viewBox="0 0 {W} {height}" role="img" aria-label="{context}">{image}</svg>'
    out = {key: augment(svg, *details[key], key) for key, svg in out.items()}
    # Validate the SVG as XML before publishing. This rejects leaked function
    # representations or malformed elements that HTML may otherwise hide.
    for key, content in out.items():
        svg = ET.fromstring(content)
        labels = list(svg.iter("{http://www.w3.org/2000/svg}text"))
        if not labels or any(not label.text for label in labels):
            raise ValueError(f"{key}: missing or empty graphical-abstract labels")
        if any(node.tail and node.tail.strip() for node in svg.iter()):
            raise ValueError(f"{key}: unexpected text outside labels")
    (DATA / "publication_detailed_figures.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"Rebuilt {len(out)} plates, plus three individually authored SVG pairs")

if __name__ == "__main__":
    main()
