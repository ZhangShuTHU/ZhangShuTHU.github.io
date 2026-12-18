"""Place official Energy Icons on SVG plates without modifying path geometry."""
from html import escape
from pathlib import Path
import json

CATALOG = Path(__file__).resolve().parents[1] / "assets/vendor/energy-icons/masters-48.json"
ICONS = json.loads(CATALOG.read_text())["icons"]
ICON_CSS = ".library-glyph{color:var(--pigment,currentColor)}"
PLACEMENTS = {
    "vehicle": ("electric-car", "bio", 78),
    "mobility": ("car-share", "bio", 77),
    "retirement": ("electric-car-x", "land", 71),
    "battery": ("battery-container", "water", 77),
    "lattice_pylon": ("pylon", "forest", 76),
    "balance": ("busbar", "forest", 76),
    "solar": ("solar-panel", "forest", 76),
    "turbine": ("wind-turbine", "forest", 74),
    "refined_plant": ("factory", "bio", 71),
    "steel_shop": ("steel-mill", "bio", 74),
    "corridor": ("co2-pipeline", "bio", 73),
    "calendar": ("calendar", "bio", 66),
    "stacks": ("files", "bio", 65),
    "chip": ("neural-network", "bio", 65),
    "home": ("house", "land", 67),
    "coil": ("pallet", "land", 70),
    "soil_storage": ("co2-storage", "bio", 74),
    "well_section": ("water-pump", "water", 69),
    "meter": ("smart-meter", "water", 66),
    "forest_stand": ("forest", "forest", 77),
    "land_plot": ("tractor", "land", 75),
    "hydrology": ("droplet", "water", 70),
    "weather": ("cloud-rain", "water", 69),
    "model": ("flowchart", "bio", 75),
    "load_series": ("chart-line", "water", 75),
    "kiln": ("kiln", "land", 71),
    "reactor": ("reactor", "bio", 65),
    "hub": ("gas-valve", "bio", 70),
    "offshore": ("offshore-platform", "water", 74),
    "battery_materials": ("ore", "water", 65),
    "air_quality": ("air-quality", "bio", 70),
}

def grp(x, y, scale, svg):
    return f'<g transform="translate({x} {y}) scale({scale})">{svg}</g>'

def glyph(icon, pigment, size, x=0, y=0):
    paths="".join(f'<path d="{escape(d, quote=True)}" fill="currentColor"/>' for d in ICONS[icon]["paths"])
    return (f'<svg x="{x-size/2:g}" y="{y-size/2:g}" width="{size:g}" height="{size:g}" '
            f'viewBox="0 0 48 48" class="{pigment} library-glyph" data-icon-source="energy-icons/{icon}" '
            f'aria-hidden="true">{paths}</svg>')

def _icon(placement):
    name,default,size=placement
    def draw(pigment=default):
        return glyph(name,pigment,size)
    return draw

for _key,_placement in PLACEMENTS.items():
    globals()[_key]=_icon(_placement)


def storage_schedule(pigment="water"):
    """Pair existing container and calendar icons, with no new paths."""
    return glyph("battery-container", pigment, 62, x=-17) + glyph("calendar-clock", pigment, 31, x=32, y=-4)
