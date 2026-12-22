#!/usr/bin/env python3
"""Import pinned, official Energy Icons 48px SVG masters as unchanged path data.

Usage: python scripts/import-energy-icons.py /path/to/downloaded/masters
The folder must contain one <slug>.svg file per icon, from icons/<slug>/48.svg.
"""
from pathlib import Path
import hashlib
import json
import sys
import xml.etree.ElementTree as ET

UPSTREAM = "https://github.com/Sam-r-passmore/energy-icons"
REVISION = "3278ae9cc224d3880c056d0cf614b02eb19cb0ec"
NAMES = """air-quality battery-container busbar calendar-clock calendar car-share chart-line cloud-rain
co2-pipeline co2-storage pallet electric-car-x electric-car factory files flowchart forest gas-valve house kiln
ore neural-network offshore-platform pylon reactor droplet smart-meter solar-panel steel-mill tractor
water-pump wind-turbine""".split()
VENDOR = Path(__file__).resolve().parents[1] / "assets/vendor/energy-icons"
NS="{http://www.w3.org/2000/svg}"

def extract(source):
    index={}
    for name in sorted(NAMES):
        svg=(source / f"{name}.svg").read_bytes()
        root=ET.fromstring(svg)
        assert root.tag == NS+"svg" and root.get("viewBox") == "0 0 48 48", name
        assert len(root)>0 and all(p.tag==NS+"path" and set(p.attrib)=={"d","fill"} and p.get("fill")=="currentColor" for p in root),name
        index[name]={"source":f"icons/{name}/48.svg","sha256":hashlib.sha256(svg).hexdigest(),
                     "paths":[p.get("d") for p in root]}
    return {"project":UPSTREAM,"revision":REVISION,"viewBox":"0 0 48 48","licence":"MIT","icons":index}

if __name__=="__main__":
    out=extract(Path(sys.argv[1]))
    VENDOR.mkdir(parents=True,exist_ok=True)
    (VENDOR / "masters-48.json").write_text(json.dumps(out,indent=2)+"\n")
