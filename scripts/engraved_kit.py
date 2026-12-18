"""Original isometric artwork and SVG primitives for publication figures."""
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
def arrow(d,c,w=2.75,dash=False):
 return f'<path d="{d}" class="{c} stroke {"dash" if dash else ""}" stroke-width="{w}" marker-end="url(#ah-{c})"/>'
def group(x,y,s,body):
 if callable(body):
  body = body()
 if not isinstance(body,str):
  raise TypeError("An SVG group must contain SVG markup")
 return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'
def field(c,ridges=7):
 a=shape('M-64 9L0-24 65 7 0 40Z',c,.18)+shape('M-64 9L0 40 65 7V17L0 50 -64 20Z',c,.32)+line('M-64 9L0-24 65 7 0 40ZM-64 9V20L0 50 65 17V7',c,1.5)
 for j in range(ridges):
  x=-57+j*8.5;y=10-j*4.4
  a+=line(f'M{x:g} {y:g}l57 28',c,1.45,alpha=.78)
  for n in range(5):
   ux=x+5+n*11;uy=y+3+n*5.4
   a+=line(f'M{ux:g} {uy:g}v-6m0 3q-5-3-4-6m4 6q4-3 5-5',c,.73,alpha=.84)
 return a
def tree(x,y,s):
 return group(x,y,s,line('M0-9V23','forest',1.7)+shape('M0-36l-14 23h9l-15 22H20L5-13h9Z','forest',.19)+line('M0-36l-14 23h9l-15 22H20L5-13h9Z M0-17v19','forest',1.3))
def forest():
 return shape('M-66 11L0-22 66 11 0 44Z','forest',.18)+shape('M-66 11L0 44 66 11V20L0 53 -66 20Z','forest',.27)+line('M-66 11L0-22 66 11 0 44ZM-66 11v9L0 53 66 20v-9','forest',1.45)+''.join(tree(x,y,s) for x,y,s in [(-34,-6,.84),(2,-28,.87),(36,-7,.85),(-13,11,.94),(22,15,.92)])
def land():
 a=shape('M-70 1L0-37 70 1 0 39Z','land',.12)+shape('M-70 1v22L0 61 70 23V1L0 39Z','land',.22)
 a+=line('M-70 1L0-37 70 1 0 39ZM-70 1v22L0 61 70 23V1','land',1.5)
 for j in range(1,6):
  a+=line(f'M{-70+12*j} {1+6.51*j}l70 -38m{-70} {38+13}v9','land',.85,alpha=.53)
 for j in range(1,5):
  a+=line(f'M{-70+14*j} {1-7.6*j}l70 38','land',.85,alpha=.58)
 return a
def equipment():
 a=shape('M-70 29L10-11 72 17 -8 58Z','bio',.12)+line('M-70 29L10-11 72 17 -8 58Z','bio',1.4)
 a+=shape('M-43 19v-35l32-15 23 10v35l-31 17Z','bio',.23)+line('M-43 19v-35l32-15 23 10v35l-31 17ZM-43-16l24 11 31-16M-19-5v36','bio',1.7)
 a+=r(-7,-48,8,26,'bio',.35)+line('M-7-26v-22h8v25 M-33 3l7 3v6m-8 0 8 4v6 M-13 7l18 -9m-18 18L5 7','bio',1.5)
 a+=shape('M30-22C31-29 52-28 53-22V9c-2 8-22 8-23 0Z','bio',.27)
 a+=line('M30-22C31-29 52-28 53-22V9c-2 8-22 8-23 0ZM30-22c3 7 20 7 23 0M30-6c3 7 20 7 23 0M12 3l18-8M53-3l16 8v16l-13 7','bio',1.6)
 return a
def soil_storage():
 a=shape('M-48 0L11-27 52-4 -8 23Z','bio',.12)+shape('M-48 0v36l40 24 60-27V-4l-60 27Z','bio',.20)+line('M-48 0L11-27 52-4 -8 23ZM-48 0v36l40 24 60-27V-4M-8 23v37','bio',1.45)
 for j in (11,20,29):
  a+=line(f'M-48 {j}l40 24 60-27','bio',.8,alpha=.60)
 a+=line('M15-15v40l-13 7M12-16v39l-10 5','bio',1.45)+shape('M-9 37q8-6 15-9l23-9 9 5-32 17Z','bio',.53)
 return a
def co2(x,y):
 return group(x,y,1,shape('M-27 8C-40 7-39-11-26-12c-1-11 14-19 22-10 7-9 23-5 25 6 12-2 18 7 18 14s-7 14-15 14h-49Z','forest',.13)+line('M-27 8C-40 7-39-11-26-12c-1-11 14-19 22-10 7-9 23-5 25 6 12-2 18 7 18 14s-7 14-15 14h-49Z','forest',1.25)+t(1,0,'CO₂','minor','forest'))
def food():
 a=shape('M-36-11H36L29 22H-29Z','crop',.18)+line('M-36-11H36L29 22H-29ZM-20-10l4 32m15-32v32m18-32-4 32','crop',1.6)
 for x,y in [(-23,-13),(-10,-16),(1,-15),(15,-17),(25,-13)]:
  a+=dot(x,y,5.2,'crop',.65)+line(f'M{x} {y-3}v-7','crop',1)
 return a
def icon_paths(paths,k,w=1,alpha=1):
 return ''.join(line(d,k,w,alpha=alpha) for d in paths)
def iso_points(points,k,alpha):
 return shape("M"+"L".join(f"{x:g} {y:g}" for x,y in points)+"Z",k,alpha)
def refined_plant():
 k='bio'
 a=shape('M-76 26l43-21 26-12 77 28-2 5-76 35-68-28Z',k,.11)
 a+=line('M-76 26L-6-7 70 21-8 56ZM-76 26v7l68 28 76-35v-4M-64 27l57 24 63-29',k,1.2)
 # Industrial envelope: walls, roof, inset louvers and raised steam headers.
 a+=shape('M-56 16v-28l31-14 27 10v30l-31 15Z',k,.16)
 a+=shape('M-56-12l31-14 27 10-31 14Z',k,.23)
 a+=shape('M-29-2l31-14v30l-31 15Z',k,.27)
 a+=line('M-56 16v-28l31-14 27 10v30l-31 15ZM-56-12l27 10 31-14M-29-2v31',k,1.3)
 a+=icon_paths(['M-50-11l23-11 20 8-22 10Z','M-45-8l23-11m-16 14 23-11','M-49-3l13 6v5l-13-6Zm0 9 13 6v4l-13-6Zm0 8 13 6','M-22 8L-5 0m-17 13 17-8m-17 13 17-8','M-56 19l27 13 30-15'],k,.76,.78)
 # Stacks at two scales; bands are pipe/stack joints, not chart marks.
 for x,y,w,h in [(5,-28,7,34),(17,-20,6,25)]:
  a+=r(x,y,w,h,k,.20,1)
  a+=line(f'M{x} {y+h}V{y}q{w/2} -3 {w} 0v{h}M{x} {y+6}q{w/2} 2 {w} 0m{-w} 9q{w/2} 2 {w} 0',k,1.05)
 # Parallel vessels, elbow, maintenance deck and a coupled equipment line.
 for x,y in [(34,-10),(50,-2)]:
  a+=shape(f'M{x} {y}c0-5 12-5 12 0v24c0 5-12 5-12 0Z',k,.19)
  a+=icon_paths([f'M{x} {y}c0-5 12-5 12 0v24c0 5-12 5-12 0Z',f'M{x} {y}c0 5 12 5 12 0m-12 8c0 5 12 5 12 0m-12 8c0 5 12 5 12 0'],k,.93)
 a+=icon_paths(['M2 11l9 4 16-8v-7l7-3m12 13 4 2m12 7 5 2v7l-10 5','M4 22l16 7 32-15m-26 18 6 2m5-8 6 2m4-8 6 2','M-21 35l13 6 11-5m-18 4 9 4 11-5'],k,.92,.83)
 return a
def pine(x,y,s):
 k='forest'
 body=line('M0-15V23m-4-1 4-2 4 2',k,1.24)
 for j,y0 in enumerate((-25,-17,-9,-1)):
  n=6+j*4
  body+=shape(f'M0 {y0-13}C{-n/2:g} {y0-4} {-n:g} {y0+4} {-n:g} {y0+7}Q0 {y0+13} {n} {y0+7}C{n} {y0+4} {n/2:g} {y0-4} 0 {y0-13}Z',k,.14+j*.018)
  body+=line(f'M0 {y0-13}Q{-n/2:g} {y0} {-n:g} {y0+7}Q0 {y0+13} {n} {y0+7}Q{n/2:g} {y0} 0 {y0-13}m0 5 -{n/3:g} 10m{n/3:g}-6 {n/2:g} 9',k,.82,alpha=.92)
 return group(x,y,s,body)
def refined_forest():
 a=shape('M-67 10L0-22 66 10 0 43Z','forest',.12)+shape('M-67 10L0 43 66 10v10L0 53-67 20Z','forest',.24)
 a+=line('M-67 10L0-22 66 10 0 43ZM-67 10v10L0 53 66 20V10m-118 7 51 26 50-26','forest',1.17)
 a+=icon_paths(['M-48 13q15-2 30-14m-24 20q13-2 25-10m30 18q17-5 30-16m-51 27 46-23','M-48 26v4m13 2v5m18 4v5m33-8v5m14-12v5m15-12v5'], 'forest',.71,.59)
 for x,y,z in [(-28,-8,.66),(2,-24,.8),(30,-9,.64),(-15,12,.87),(20,12,.76)]:
  a+=pine(x,y,z)
 return a
def refined_field():
 k='land'
 a=shape('M-64 7L0-25 64 7 0 39Z',k,.12)+shape('M-64 7v11L0 50 64 18V7L0 39Z',k,.24)
 a+=line('M-64 7L0-25 64 7 0 39ZM-64 7v11L0 50 64 18V7M0 39v11',k,1.13)
 for j in range(8):
  x=-58+j*7.5;y=6-j*3.75
  a+=line(f'M{x:g} {y:g}l58 28m-53-26 48 23',k,.68,alpha=.64)
  for n in range(5):
   xx=x+6+n*10; yy=y+3+n*4.85
   a+=line(f'M{xx:g} {yy:g}v-3.6m0 1.2q-2.4-1-2.9-3.5m2.9 3.5q2.1-2.2 3.8-2.9',k,.59,alpha=.87)
 a+=line('M-58 16L0 45 57 17','land',.8,alpha=.64)
 return a
def refined_water():
 k='water'
 # Terrain, river and two differentiated subsurface layers within one isometric tile.
 a=shape('M-58-2L-1-31 59-2 0 29Z',k,.15)+shape('M-58-2v28L0 56 59 26V-2L0 29Z',k,.18)
 a+=shape('M-58 11L0 42 59 12v8L0 50-58 20Z',k,.33)
 a+=line('M-58-2L-1-31 59-2 0 29ZM-58-2v28L0 56 59 26V-2M0 29v27m-58-45L0 42l59-30m-117 8L0 50l59-30',k,1.15)
 a+=shape('M-13-25q12 3 16 10 2 6 13 6 13 0 11 9-2 8-11 13L1 22l-9-4q14-6 18-10 5-4 0-5-16-2-18-10-3-7-14-11Z',k,.36)
 a+=icon_paths(['M-19-21q15 4 18 13 3 8 17 8t-1 12L2 19','M-41 0l11-5 9 4m-20 8 17-9m25-21 17 9m-9-1 16 7m5-2 15 7','M-35 17l3 3m10 3 5 3m5 2 5 2m14 9 6-3m8-4 5-3m9-4 7-3','M-38 22l7 5m9 3 5 3m43 0 7-3m7-5 6-3'],k,.72,.79)
 return a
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
def platform(k):
 return shape("M-48 14L3-11 48 13-3 40Z",k,.13)+shape("M-48 14v8l45 25 51-25v-9L-3 40Z",k,.22)+line("M-48 14 3-11 48 13-3 40ZM-48 14v8l45 25 51-25v-9M-3 40v7",k,1.3)
def solar():
 k="forest";a=platform(k)
 for dx,dy in [(-24,11),(-2,1),(20,-9)]:
  a+=group(dx,dy,1,shape("M-13 1l18-8 10 12-19 9Z",k,.28)+line("M-13 1l18-8 10 12-19 9ZM-5-3l10 12m-5-15 9 13M-8 8l18-9m-18 5 18-9m-14 13-2 11m9-15v10",k,.77))
 return a
def turbine():
 k='forest';a=platform(k)
 for x,y,z in [(-20,10,.73),(1,19,1),(27,4,.76)]:
  a+=group(x,y,z,shape("M-2 15L-1-28H2l2 43Z",k,.25)+line("M-2 15L-1-28H2l2 43M-6 15H8m-6-45 2-23 3-1-2 25M2-30l22 6 2 3-26-6m1-5-17 15-3-1 18-17",k,1.35)+dot(1,-30,2.6,k)+line("M-1 9h4m-3-19 2 0m-3-19 5-3m-11 46 15 2",k,.55,alpha=.82))
 return a
def battery():
 k='water';a=platform(k)
 for x,y in [(-24,5),(-6,-4),(12,-13)]:
  a+=group(x,y,1,shape("M-10 6v-20l20-10 13 7V3L3 13Z",k,.16)+shape("M-10-14l20-10 13 7-20 10Z",k,.23)+line("M-10 6v-20l20-10 13 7V3L3 13ZM-10-14 3-7l20-10M3-7v20m4-18 13-6m-13 11 13-6m-13 11 13-6m-25-5v10",k,.88)+line("M6-2l13-6m-13 11 13-6m-13 11 13-6M-7-10l5 3v6l-5-2Z",k,.54,alpha=.77)+dot(-4,2,1,k,.85))
 return a
def vehicle(k='bio'):
 a=shape("M-37 4l11-7 14-15 24-8 14 4 12 13 9 3v12L17 23-14 25-35 16Z",k,.26)+shape("M-26-3l14-15 24-8 14 4 12 13L11 4-14 7Z",k,.14)
 a+=line("M-37 4l11-7 14-15 24-8 14 4 12 13 9 3v12L17 23-14 25-35 16ZM-34 6l20 4 25-6 27-13M-21-4l12-12 22-7 7 3-14 15-18 5ZM12 3l13-17 6 6Zm4 6 20-11m-37 16 12-3m-44-1h10m-10 4h8M41-2l4-2m-13 15 14-7",k,1.18)
 a+=group(-18,16,1,shape("M-5-8q8-4 11 3t-4 13Q-5 10-7 2t2-10Z",k,.73)+dot(0,-1,2.7,k,.55))
 a+=group(26,13,1,shape("M-4-6q7-5 8 2 0 6-5 9t-5-4q-1-3 2-7Z",k,.72)+dot(0,-1,2.1,k,.55))
 a+=line("M-7 19l17-3",k,.75)
 return a
def mobility():
 k='violet' if 'violet' in palette_light else 'bio'
 a=platform(k)+line("M-42 16 24-12m-53 41L41 0m-40-10L39 15m-60-17L22 26",k,1.1)
 a+=group(-16,4,.49,vehicle(k))+group(16,20,.43,vehicle(k))
 for x,y in [(-32,4),(5,-8),(34,20)]:
  a+=dot(x,y,2.5,k)+line(f"M{x} {y}v-10",k,.77)
 return a
def water_pump():
 k="water";a=platform(k)
 a+=shape("M-41 12l14-18 21 2 12 21-17 11ZM1 16-7-15h9l7 29m13-5-4-25h13l8 24",k,.26)
 a+=line("M-41 12l14-18 21 2 12 21-17 11ZM-36 14q9-4 20 3m-12 7q9-4 16 0M1 16-7-15h9l7 29m13-5-4-25h13l8 24M-2-17v-8m30 8v-8",k,1.21)
 return a
def coil():
 k='land';a=platform(k)
 for x,y in ((-22,9),(-5,1),(14,-9)):
  a+=group(x,y,1,shape("M-10 3c-3-5 3-11 9-11l13-5q8 0 8 7t-9 9l-13 6q-7 1-8-6Z",k,.25)+line("M-10 3c-3-5 3-11 9-11l13-5q8 0 8 7t-9 9l-13 6q-7 1-8-6Zm0 0q1-6 6-7t6 4q0 6-5 7m5-11q6-3 8 3",k,.91))
 return a
def meter():
 k="water";a=platform(k)
 a+=shape("M-18 15v-19l-3-9L-4-28 17-19l4 10v20L1 22Z",k,.20)+line("M-18 15v-19l-3-9L-4-28 17-19l4 10v20L1 22ZM-18-5l19 8 20-11M1 3v19m-14-7 9 5m11-6 8-5",k,1.17)
 a+=line("M-15-12l12-11 16 6-15 11Zm4 0 11-8 7 3-9 8",k,.8)
 return a
def plot_trace(d,k):
 return line(d,k,1.75)
def node(x,y,fn,label,k,sz=.85):
 depth = {refined_plant: 62, soil_storage: 61, well_section: 52, refined_forest: 54}.get(fn, 48)
 return group(x,y,sz,fn)+words(x,y+round(depth*sz)+24,label,k,kind="strong")


def lattice_pylon():
    k="forest"
    a=platform(k)
    a+=line("M-17 21L0-50 17 21m-28-15h22m-19-11h16m-14-13h12m-9-14h6M-24-20H24M-19-31H19M-26-7H26M-25-20v10m49-10v10m-42-21v9m37-9v9M-13 16 12 5m-24 0 24 11m-19-22 15 11m-15 0 15-11m-11-12 11 12m-11 0 11-12",k,1.15)
    a+=line("M-24-20q18 12 49 16m-43-28q15 8 38 12",k,.65,alpha=.75)
    return a

def well_section():
    k="water"
    a=platform(k)
    a+=shape("M-38 18l41-20 35 17v18L0 51-38 33Z",k,.17)
    a+=line("M-38 18l41-20 35 17v18L0 51-38 33ZM-38 18L0 36l38-21m-38 21v15m-37-25L0 44l37-18m-28-12h-10V-17h12V13l18 8",k,1.05)
    a+=line("M-4-18h17m-15-3H11m-4 6v38m-7-4 5 3 11-3",k,.83)
    return a

def corridor(k="bio"):
    a=platform(k)
    a+=shape("M-44 11l64-28 17 10-62 32Z",k,.30)
    for i in range(3):
        d=5*i
        a+=line(f"M{-44+d} {11+d*.6}q21-11 43-21l21-8",k,1.5)
    a+=line("M-39 20l58-27 13 7-57 28m-7-3 57-27m-38 17 7 3m0-6 7 3m0-6 7 3m0-6 7 3m0-6 7 3",k,.72,alpha=.66)
    a+=line("M-27 1v16m11-21v15m11-20v14m11-18v13m11-16V-7m-43 13 13 7m19-22 16 8",k,.69)
    return a

def stacks(k="bio"):
    a=platform(k)
    for x,y in [(-27,9),(-6,-1),(15,-11)]:
        a+=group(x,y,.7,shape("M-10-13l15-8 18 8v30l-13 6-20-9Z",k,.24)+line("M-10-13l15-8 18 8v30l-13 6-20-9ZM-10-13l20 8 13-8m-13 8v28m-17-29 13 6m-13 0 13 6m-13 0 13 6m-13 0 13 6m7-23 7-3m-7 10 7-3",k,1.25))
    return a

def home(k="land"):
    a=platform(k)
    for x,y,s in [(-21,14,.64),(12,-7,.76),(23,10,.82)]:
        a+=group(x,y,s,shape("M-17 11v-23L0-25l21 12v26L1 22Z",k,.23)+line("M-17 11v-23L0-25l21 12v26L1 22ZM-17-12L1-3l20-10M1-3v25m-12-27 5 3v7l-5-3Zm19 5 7-4v7l-7 4ZM-5 17V8l-6-3v9m24 0v-8l5-3",k,1.08))
    return a

def steel_shop():
    k="bio";a=platform(k)
    a+=shape("M-31 12l5-24 12-11h12L13-8l4 21-17 9Z",k,.23)
    a+=line("M-31 12l5-24 12-11h12L13-8l4 21-17 9ZM-26-12l21 8 18-4m-18 4v22m-6-25v-25h8v25m-18-5h12m-10 4h14m-15 8 14 5m3-8 14-4m-2 17h15v-22l-11 4m9 8 7 5v8m-61 3 19 8",k,1.14)
    return a

def calendar(k="bio"):
    a=platform(k)
    a+=shape("M-31-25l12-7 50 15v38l-13 7-49-15Z",k,.15)
    a+=line("M-31-25l12-7 50 15v38l-13 7-49-15ZM-31-25l49 15 13-7m-13 7v38m-49-42L18 1m-40-30v-9m20 15v-9",k,1.25)
    for i,j in product(range(5),range(3)):
        a+=r(-26+i*8,-9+j*6+i*2.45,5,3.4,k,.25,.5)
    return a

def chip(k="bio"):
    a=platform(k)
    a+=shape("M-22-5L3-18 22-6 -3 8Z",k,.24)+line("M-22-5L3-18 22-6-3 8ZM-22-5v7l19 13 25-14v-7",k,1.18)
    a+=line("M-14-5 3-13l10 7-16 8Zm-8 5-9 4m15 0-9 4m15 0-8 5m22-2 7 4m2-8 7 4m0-8 7 4",k,1.01)
    for x,y in [(-5,-5),(0,-7),(5,-9),(1,-2),(6,-4),(11,-6)]:
        a+=dot(x,y,.95,k)
    return a
