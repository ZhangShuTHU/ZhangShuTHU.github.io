#!/usr/bin/env python3
"""Validate every published glyph against the pinned catalogue."""
from pathlib import Path
from collections import Counter
import json
import sys
import xml.etree.ElementTree as ET
from technical_devices import ICONS

NS="{http://www.w3.org/2000/svg}"
ROOT=Path(__file__).resolve().parents[1]
standalone=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"assets/img/research-abstracts"
inline=json.loads((ROOT/"_data/publication_detailed_figures.json").read_text())
figures={k:ET.fromstring(v) for k,v in inline.items()}
for k in ("AE2026","EST2026","NC2026"):
    for t in ("light","dark"):
        figures[k+"-"+t]=ET.parse(standalone/f"{k}-method-{t}.svg").getroot()

counts=Counter()
for key,figure in figures.items():
    icons=[n for n in figure.iter(NS+"svg") if n.get("data-icon-source")]
    assert icons,key
    assert not any("tech-face" in n.get("class","") for n in figure.iter()),key
    for node in icons:
        name=node.get("data-icon-source").removeprefix("energy-icons/")
        assert [p.get("d") for p in node]==ICONS[name]["paths"], (key,name)
        assert all(p.tag==NS+"path" and p.get("fill")=="currentColor" for p in node),name
        assert node.get("viewBox")=="0 0 48 48",name
        counts[name]+=1
print(f"Validated {sum(counts.values())} placements of {len(counts)} source icons across {len(figures)} SVG instances (20 figures).")
