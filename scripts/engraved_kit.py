"""SVG primitives and technical drawing API for the archive."""
from html import escape
from math import atan2, cos, sin
from itertools import product

def line(d,c,w=2,extra='',alpha=1):
 return f'<path d="{d}" class="{c} stroke {extra}" stroke-width="{w}" opacity="{alpha}"/>'

def shape(d,c,alpha=1):
 return f'<path d="{d}" class="{c} fill" opacity="{alpha}"/>'

def r(x,y,w,h,c,alpha=1,rx=2):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{c} fill" opacity="{alpha}"/>'

def dot(x,y,rad,c,alpha=1):
 return f'<circle cx="{x}" cy="{y}" r="{rad}" class="{c} fill" opacity="{alpha}"/>'

def t(x,y,s,k='',c='ink',anchor='middle'):
 return f'<text x="{x}" y="{y}" class="{c} {k}" text-anchor="{anchor}">{escape(s)}</text>'

def group(x,y,s,body):
 if callable(body):
  body = body()
 if not isinstance(body,str):
  raise TypeError("An SVG group must contain SVG markup")
 return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'

def words(x,y,s,k="ink",a="middle",kind="label"):
 return ''.join(t(x,y+i*19,v,kind,k,a) for i,v in enumerate(s.split('|')))

def L(points,k='muted',w=1.2,dash=False):
 return line("M"+"L".join(f'{x} {y}' for x,y in points),k,w,'dash' if dash else '')

def conn(points,k="forest",dash=False,w=1.7):
 x,y=points[-2];u,v=points[-1]; ang=atan2(v-y,u-x)
 tip=(u,v);end=(u-10*cos(ang),v-10*sin(ang))
 l=(u-9*cos(ang-.44),v-9*sin(ang-.44));rr=(u-9*cos(ang+.44),v-9*sin(ang+.44))
 return L([*points[:-1],(u-7*cos(ang),v-7*sin(ang))],k,w,dash)+shape("M"+"L".join(f'{x:.2f} {y:.2f}' for x,y in (tip,l,end,rr))+"Z",k,1)

def cap(x,y,s):
 return words(x,y,s,"muted","start","cap")

def grid(x,y,cols,rows,a,b,k,marks=None):
 marks=marks or set()
 return ''.join(r(x+i*a,y+j*b,a-2,b-2,k,.14,1.2)+(dot(x+(i+.5)*a-1,y+(j+.5)*b-1,2,k,.72) if (i,j) in marks else "") for i,j in product(range(cols),range(rows)))

def node(x,y,fn,label,k,sz=.85):
 depth = 29
 return group(x,y,sz,fn)+words(x,y+round(depth*sz)+24,label,k,kind="strong")

# All icons used in the archive now have technical drawings. Keep the diagram
# generation API stable while keeping projection and fill rules centralized.
from technical_devices import (
    battery, calendar, chip, coil, corridor, home, lattice_pylon, meter,
    mobility, refined_plant, solar, stacks, steel_shop, turbine, vehicle,
    well_section, soil_storage, forest_stand as refined_forest,
    land_plot as refined_field, hydrology as refined_water,
)
