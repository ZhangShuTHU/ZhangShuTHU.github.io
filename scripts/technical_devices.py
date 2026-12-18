"""Orthographic editorial drawings for the scientific plates.
All visible equipment surfaces are opaque; the surrounding SVG is transparent.
Coordinates are local, shared connector ports are outside those silhouettes.
"""
from math import cos, sin, pi

# Dark and light palettes are inherited from the figure ink, not from an
# arbitrary website background. Surface colours remain opaque on both themes.
SURFACES = """
.tech-face{fill:color-mix(in srgb,var(--pigment) 20%,var(--technical-paper,#f6faf9));stroke:var(--pigment);stroke-width:1.55;stroke-linejoin:round}
.tech-shadow{fill:color-mix(in srgb,var(--pigment) 41%,var(--technical-paper,#f6faf9))}
.tech-detail{fill:none;stroke:var(--pigment);stroke-width:.92;stroke-linecap:round;stroke-linejoin:round}
.tech-glass{fill:color-mix(in srgb,var(--pigment) 64%,var(--technical-paper,#f6faf9))}
.tech-stop{fill:color-mix(in srgb,var(--pigment) 68%,#18262b);stroke:var(--pigment);stroke-width:1}
.tech-ground{fill:none;stroke:var(--pigment);stroke-width:.72;stroke-dasharray:2.2 2.2;opacity:.55}
"""

def path(d,k,f="tech-detail"):
    return f'<path d="{d}" class="{k} {f}"/>'
def rect(x,y,w,h,k,f="tech-face",rx=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{k} {f}"/>'
def disk(x,y,r,k,f="tech-face"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" class="{k} {f}"/>'
def grp(x,y,z,s):
    return f'<g transform="translate({x} {y}) scale({z})">{s}</g>'
def _base(k,x1=-47,x2=47,y=25):
    return path(f'M{x1} {y}H{x2}',k,'tech-ground')

def vehicle(k="bio"):
    # Body is a single side elevation. The wheel openings are part of the outline.
    outline="M-42 12v-9q1-5 8-7l12-4 10-12q4-5 11-5h18q7 0 11 4L39-8l7 4v16l-7 4h-5v-3a10 10 0 0 0-20 0v3H-15v-3a10 10 0 0 0-20 0v3h-4Z"
    a=_base(k,y=25)
    for x in (-25,24):
        a+=disk(x,14,8.5,k,'tech-stop')+disk(x,14,4.05,k)+disk(x,14,1.25,k,'tech-glass')
    a+=path(outline,k,'tech-face')
    a+=path("M-19-8l9-10q3-4 8-4H2v14ZM6-22h11q5 0 8 4l8 10H6Z",k,'tech-face tech-glass')
    a+=path("M-16-6v12m21-12v18m31-16v9M-13 12H12M-10 0h5m14 0h5M-38 1h7m69-2h6M-38 7h3m76 0h4",k)
    a+=path("M-7-18l-4 6m31-6-4 6",k)
    return a

def mobility(k="bio"):
    # Passenger service: two vehicle types shown on separate lanes, with demand cue.
    return (grp(-15,-10,.62,vehicle(k))+grp(19,14,.58,vehicle(k))
            +path("M-50 10H-23m44 0h28",k,"tech-ground"))

def retirement(k="land"):
    # Removed battery tray beneath a side elevation; distinguish retirement from running stock.
    a=grp(-5,-12,.74,vehicle(k))
    a+=path("M-5 4v12m-4-5 4 5 4-5",k)
    a+=rect(-27,19,44,10,k,rx=2)
    for x in (-23,-13,-3,7):a+=rect(x,21,7,6,k,'tech-shadow')
    a+=path("M23 24h15m-5-4 5 4-5 4",k)
    return a

def battery(k="water"):
    # Outdoor BESS and inverter cabinet: independent feet, vents and cable bus.
    a=_base(k,-49,49,29)
    for x in (-43,-6,28):
        a+=rect(x,24,10,4,k,'tech-shadow')+rect(x+16,24,8,4,k,'tech-shadow')
    a+=rect(-47,-22,31,46,k,rx=2)+rect(-12,-22,31,46,k,rx=2)+rect(24,-14,22,38,k,rx=2)
    for x in (-43,-8):
        a+=rect(x,-16,23,34,k,rx=1)
        for y in (-11,-8,-5,3,6,9):a+=path(f"M{x+3} {y}h11",k)
        a+=rect(x+16,-9,3,10,k,'tech-shadow')+disk(x+18,13,1.25,k,'tech-glass')
    a+=rect(28,-9,14,8,k,'tech-face tech-glass')
    a+=path("M29 13h12m-12 3h12M-27-22v-5h42v5m4 37h5",k)
    return a

def storage_schedule(k="water"):
    a=grp(-12,0,.72,battery(k))
    # Clock indicates scheduling; no invented hourly trajectory.
    a+=disk(31,-9,13,k)+path("M31-18v9l5 4M31-20v2m11 9h-2m-9 11v-2m-11-9h2",k)
    return a

def lattice_pylon(k="forest"):
    # Front elevation: tapering steel legs and bracing terminate at real joints.
    a=_base(k,-36,36,28)
    a+=path("M-15 25L-4-35H4l11 60M-15 25l25-18h-20l23 18M-10 7 7-10H-7L10 7M-7-10 5-25H-5l12 15",k)
    a+=path("M-27-24h54l-22-6h-10Zm-5 13h64l-25-6h-14Zm6 11h52l-17-5H-9Z",k,'tech-face')
    for x,y in ((-26,-23),(26,-23),(-31,-10),(31,-10),(-25,1),(25,1)):
        a+=path(f'M{x} {y}v5',k)+disk(x,y+5,1.2,k,'tech-glass')
    a+=rect(-18,25,7,3,k,'tech-shadow')+rect(11,25,7,3,k,'tech-shadow')
    return a

def balance(k="forest"):
    # A balance equation's graphical grammar: two inputs join one bus, two uses leave.
    a=path("M-45-20h15l13 18M-45 18h15l13-18M9-2l15-17h20M9-2l15 18h20",k)
    a+=path("M-22-2H17",k,'tech-shadow')+rect(-22,-5,40,7,k,rx=2)
    for x,y in [(-45,-20),(-45,18),(44,-19),(44,16)]:a+=disk(x,y,3,k)
    a+=path("M-7-22H5m-12-4H5M-7 19H5m-12 4H5",k)
    return a

def solar(k="forest"):
    a=_base(k,-50,50,22)
    for x,y in ((-42,-14),(2,-14)):
        a+=path(f"M{x} {y}l11 -8h34l-10 23h-39Z",k,'tech-face tech-glass')
        a+=path(f"M{x+2} {y+6}h36m-39 6h36m-29 10 9-21m2 21 9-21m3 21 9-21",k)
        a+=path(f"M{x+15} {y+15}v20m-6 1h12m11-22v17",k)
    return a

def turbine(k="forest"):
    a=_base(k,-50,50,24)
    for x,y,z in ((-26,-2,.78),(3,0,1),(32,1,.66)):
        dr=path("M-3 20l2-40h2l3 40ZM0-21l-4-25 4-3 3 25Zm1 0 23 12-2 4-22-13Zm-3 0-18 15-4-3 20-15Z",k,'tech-face')
        dr+=disk(0,-21,2.8,k,'tech-glass')
        a+=grp(x,y,z,dr)
    return a

def refined_plant(k="bio"):
    # Boiler hall, stack, turbine hall and service bay, all front elevations.
    a=_base(k,-56,56,27)
    for x,y in ((20,-35),(37,-27)):
        a+=path(f"M{x} 19l3 {y-19}h7l4 {19-y}Z",k,'tech-face')
        a+=path(f"M{x+3} {y+6}h7m-8 7h9",k)
    a+=path("M-51 24v-30h19v-15h29v15h25v30Z",k,'tech-face')
    a+=rect(23,2,29,22,k,rx=0)
    for x in (-46,-35,-24,-13,-2,9,29,39,46):
        a+=rect(x,6,5,6,k,'tech-face tech-glass',0)
    a+=path("M-49 17h66m-42-33h16m-16 4h16m33 21h21m-15 14V13h8v11",k)
    return a

def steel_shop(k="bio"):
    # Front elevation of furnace and transfer ladle.
    a=_base(k,-51,51,28)
    a+=path("M-34 22l4-31 10-11V-35h12v15l10 11 4 31Z",k,'tech-face')
    a+=path("M-31-8H2m-26-5h20m-26 13h19m-23 7h26m-27 9h28m-25 9h34",k)
    a+=path("M14 7h31l-4 15H18Z",k,'tech-face')
    a+=path("M13 7l4-7h21l8 7M27-1v-14h15m-26 42h30",k)
    return a

def corridor(k="bio"):
    # Longitudinal pipe cutaway and a visible branch with flange joints.
    a=path("M-46 21H46m-92 4H46",k,'tech-ground')
    a+=path("M-48 3h34l14-14h44v9H4L-10 12h-38Z",k,'tech-face')
    a+=path("M-43 7h31l15-14h37M-25 3v-3m0 12v3m45-26v-3m0 12v4",k)
    for x,y in ((-30,1),(-40,1),(11,-13),(31,-13)):
        a+=rect(x,y,3,13,k,'tech-shadow',0)
    return a

def calendar(k="bio"):
    a=rect(-34,-22,68,48,k,rx=3)+rect(-34,-22,68,10,k,'tech-face tech-shadow',3)
    a+=path("M-23-26v9m46-9v9M-29-6h58m-58 8h58m-58 8h58m-58 8h58",k)
    for x in (-20,-10,0,10,20):a+=path(f"M{x} -7v25",k)
    for x,y in ((-19,-5),(1,3),(11,11)):a+=rect(x,y,8,6,k,'tech-shadow',.5)
    return a

def stacks(k="bio"):
    a=path("M-36-12l6-7h69v42h-75Z",k,'tech-face')
    a+=path("M-39-14l6-7h69v41h-75Z",k,'tech-face')
    a+=path("M-43-16l6-7h69v40h-75Z",k,'tech-face')
    a+=path("M-34-14h19m-19 8h55m-55 6h49m-49 6h44",k)
    return a

def chip(k="bio"):
    # PCB, package and leads. Faces only; no outline behind the visible package.
    a=rect(-39,-22,78,44,k,rx=4)
    a+=rect(-18,-14,36,28,k,'tech-face tech-shadow',2)
    a+=rect(-11,-8,22,16,k,'tech-face',1)
    for x in (-14,-7,0,7,14):a+=path(f'M{x} -14v-5m0 33v5',k)
    for y in (-9,-3,3,9):a+=path(f'M-18 {y}h-7l-5 {y/3:.1f}M18 {y}h7l5 {y/3:.1f}',k)
    for x in (-34,34):
        for y in (-17,17):a+=disk(x,y,1.8,k,'tech-glass')
    return a

def home(k="land"):
    a=_base(k,-48,48,26)
    for x,z in ((-27,.78),(0,1),(28,.73)):
        a+=grp(x,25*(1-z),z,path("M-15 23v-25L0-19 15-2v25Z",k,'tech-face')+
               path("M-18-1 0-22 18-1m-8-8v-8h4v12M-3 23V10h6v13",k)+
               rect(-11,3,5,6,k,'tech-face tech-glass')+rect(6,3,5,6,k,'tech-face tech-glass'))
    return a

def coil(k="land"):
    a=_base(k,-52,50,23)
    for x,y,z in ((-33,0,.8),(-4,-2,1),(26,3,.87)):
        a+=grp(x,y,z,path("M-14 0q0-11 10-11h15q12 0 12 12t-12 12H-4Q-14 13-14 0Z",k,'tech-face')
          +disk(-3,1,10,k)+disk(-3,1,5,k,'tech-face tech-glass')+path("M2-7h12m-9 12h11m-14 4h9",k))
    return a

def soil_storage(k="bio"):
    a=rect(-43,-14,86,43,k,'tech-face',1)
    a+=path("M-42 -1q15-5 29 0t28 0t27 0m-84 12q15-5 29 0t28 0t27 0m-84 11q15-5 29 0t28 0t27 0",k)
    a+=path("M-12 17q14-8 39-2l8 4q-17 6-38 3Z",k,'tech-shadow')
    a+=path("M-4-24h8v40h-8zm4 40v4m-11-45h22m-12 3h2",k,'tech-face')
    return a

def well_section(k="water"):
    a=rect(-42,-9,84,35,k,'tech-face',1)
    a+=path("M-42 0q12-4 24 0t24 0t35 0m-83 10q12-4 24 0t24 0t35 0m-83 10q12-4 24 0t24 0t35 0",k)
    a+=path("M-5-24h10v39H-5zm5 39v7m-12-47h24",k,'tech-face')
    return a

def meter(k="water"):
    return rect(-24,-25,48,51,k,rx=3)+rect(-16,-17,32,16,k,'tech-face tech-glass',2)+path("M-14-8h8l3-4 5 8 4-4h8m-27 17h26m-26 6h26",k)+disk(0,20,2,k)

def forest_stand(k="forest"):
    a=_base(k,-51,50,30)
    for x,y,z in [(-33,4,.64),(-12,-1,.82),(13,2,.72),(34,5,.58),(-1,11,.76)]:
        a+=grp(x,y,z,path("M-2 26V12h4v14Z",k,'tech-face')+
               path("M0-39l-9 16h4l-10 17h6l-11 19h40L9-6h6L5-23h4Z",k,'tech-face')+
               path("M0-27v33m0-5 7-4m-7 7-8-4m8-10-4-3m4 2 4-3",k))
    return a

def land_plot(k="land"):
    a=rect(-49,-27,98,54,k,'tech-face',4)
    a+=path("M-41-20h26v21h-26Zm34 0h45v21H-7Zm-34 28h37v11h-37Zm46 0h33v11H5Z",k,'tech-face tech-shadow')
    for x,y,w,h in ((-40,-18,23,16),(-6,-18,41,16),(-40,10,34,6),(6,10,29,6)):
        for yy in range(y,y+h,4):a+=path(f"M{x} {yy}h{w}",k)
    a+=path("M-11-20v19l12 6v15M39-23v46M-44 5h83",k)
    return a

def hydrology(k="water"):
    a=rect(-47,-27,94,54,k,'tech-face',4)
    a+=path("M-40-17q20 6 25-5m-25 17q26 4 27-11m-27 22q28 5 28-11m51-16q-20 5-22 17m22-9q-17 2-18 19m18-11q-10 6-11 18M-41 18q18 7 29-4m46 6q-15 5-22-9",k)
    a+=path("M-13-25q0 15 7 18l8 7 3 9q3 10 13 15m-45-7 16-6 12-2m24-22-8 4L4 5",k)
    a+=disk(5,9,3,k,'tech-face tech-glass')
    return a

def weather(k="water"):
    a=path("M-38 0q-8-9 6-17 4-14 20-13 9-16 26-11 10 4 12 17 12 0 16 9 6 13-8 15Z",k,'tech-face')
    for x in (-35,-22,-9,4,17,30):
        a+=path(f"M{x} 7l-4 9m{4} 1-3 8",k)
    return a

def model(k="bio"):
    a=rect(-45,-27,90,54,k,'tech-face',4)
    a+=path("M-29 0H-16m13 0h13m13 0h9M-8-5v-9h25v9m0 10v8H-8v-8",k)
    a+=rect(-41,-6,11,12,k,'tech-face tech-shadow',2)
    a+=rect(-15,-6,12,12,k,'tech-face tech-shadow',2)
    a+=rect(11,-6,12,12,k,'tech-face tech-shadow',2)
    a+=rect(32,-6,9,12,k,'tech-face tech-shadow',2)
    a+=path("M-43-18h80m-80 37h33m24 0h23",k)
    return a

def load_series(k="water"):
    a=path("M-45-24v45h87m-83-20h80m-80-11h80m-80 22h80",k)
    a+=path("M-41 12q11 5 20-3t13-11l8 2 10-12 9 4 8-11 9 6 7-3",k)
    return a

def kiln(k="land"):
    a=_base(k,-48,49,27)
    a+=path("M-38-9l52-12 4 16-52 13Z",k,'tech-face')
    a+=path("M-37-1l54-13m-40 1 4 17m17-21 4 17",k)
    a+=path("M-16 6l-5 20h10l6-23m11-2 6 25h9l-7-28",k,'tech-face')
    a+=path("M20 25V-5h25v30Zm4-30v-27h7v27m5 9v8h5V4Z",k,'tech-face')
    return a

def reactor(k="bio"):
    a=_base(k,-48,48,27)
    for x,y,z in ((-26,-4,.88),(3,-5,1),(28,2,.73)):
        a+=grp(x,y,z,path("M-9 18v-34q0-6 9-8 9 2 9 8v34q0 4-9 4t-9-4Z",k,'tech-face')
         +path("M-9-14q10 4 18 0m-18 17q10 4 18 0M-2-24v-7h8m-12 54v6m12-6v6",k))
    a+=path("M-44 11H-34m44 0h11m12 0h13",k)
    return a

def hub(k="bio"):
    a=path("M-48-17h18l16 17h28l15-17h19m-96 34h18L-14 0m28 0 15 17h19",k)
    for x,y in ((-45,-17),(45,-17),(-45,17),(45,17)):
        a+=disk(x,y,2.7,k)
    a+=rect(-13,-9,26,18,k,'tech-face tech-shadow',2)
    a+=path("M-5-8v16M5-8v16m-18 11h26",k)
    return a

def offshore(k="water"):
    a=soil_storage(k)
    a+=path("M-44-18q7-5 14 0t14 0m31 0q7-5 14 0t14 0M-14-23h28M-12-23v9m24-9v9",k)
    return a

def battery_materials(k="water"):
    # A cell cross-section and separated metal foils, rather than a stationary BESS.
    a=_base(k,-48,45,24)
    a+=rect(-41,-16,34,36,k,'tech-face',3)
    a+=rect(-32,-21,15,5,k,'tech-face tech-shadow',1)
    for i in range(4):
        a+=rect(-37+i*7,-11,4,24,k,'tech-shadow',.4)
    a+=path("M-4 1h13m-4-4 4 4-4 4",k)
    for i in range(3):
        x=12+i*8
        a+=path(f"M{x} -10l15 4v21l-15-4Z",k,'tech-face')
        a+=path(f"M{x+3} -6v14",k)
    return a

def air_quality(k="bio"):
    # Particulate plume and observation, distinct from precipitation/climate.
    a=path("M-42 18v-28h10v28Zm-4 1h33v7h-33Z",k,'tech-face')
    a+=path("M-35-10q9-8 22-5m-8 8q10-7 23-5m-12 5q11-3 21 1",k)
    for x,y,z in ((-12,-9,2),(2,-13,2),(14,-3,2.5),(25,-9,1.4),(28,1,2),(37,-4,1.5),(-1,2,1.6),(10,9,1.3)):
        a+=disk(x,y,z,k,'tech-glass')
    a+=path("M-4 18h42m-36 5h27",k,'tech-ground')
    return a
