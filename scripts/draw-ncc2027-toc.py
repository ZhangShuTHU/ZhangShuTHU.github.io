#!/usr/bin/env python3
"""Rebuild the theme-specific NCC2027 graphical abstract from verified values."""
from pathlib import Path
from xml.sax.saxutils import escape
import json, math, os
REPO=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('NCC2027_MEDIA_WORK', REPO/'work/ncc2027'))
I=json.loads((REPO/'assets/vendor/energy-icons/masters-48.json').read_text())['icons']
OUT=ROOT/'media'; OUT.mkdir(parents=True,exist_ok=True)
def build(dark=False):
    ink,muted,grid,soft=('#e7edf3','#bac7d2','#526479','#263647') if dark else ('#1d353c','#566a70','#c2d1d2','#e9f1f0')
    C={'teal':'#65c4ae' if dark else '#217969','blue':'#90a8ec' if dark else '#4468a4','gold':'#eac07a' if dark else '#a26b29','purple':'#c0a1e5' if dark else '#8063a8','red':'#f0ac99' if dark else '#ad5744','muted':muted,'ink':ink,'grid':grid}
    a=[]
    def add(s):a.append(s)
    def text(x,y,s,size=21,col='ink',weight=400,anchor='start'):
        add(f'<text x="{x}" y="{y}" fill="{C.get(col,col)}" font-family="Noto Sans, Arial, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
    def line(x1,y1,x2,y2,col='grid',w=1.8,arrow=False,dash=False):
        path(f'M{x1} {y1}L{x2} {y2}',col,w,arrow,dash)
    def path(d,col='grid',w=1.8,arrow=False,dash=False,fill='none',opacity=1):
        color=C.get(col,col); add(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"'+(f' marker-end="url(#arr-{col})"' if arrow else '')+(' stroke-dasharray="7 6"' if dash else '')+'/>')
    def circle(x,y,r,col,fill=True,opacity=1):
        color=C.get(col,col);add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color if fill else "none"}" stroke="{color}" stroke-width="1.5" opacity="{opacity}"/>')
    def rect(x,y,w,h,col='grid',op=.14,rx=7,outline=False):
        color=C.get(col,col);add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}" fill-opacity="{op}"'+(f' stroke="{color}" stroke-width="1.3"' if outline else '')+'/>')
    def icon(name,x,y,s,col):
        if name not in I: return
        add(f'<svg x="{x-s/2}" y="{y-s/2}" width="{s}" height="{s}" viewBox="0 0 48 48" aria-hidden="true" data-icon-source="energy-icons/{name}" style="color:{C.get(col,col)}">')
        for d in I[name]['paths']:add(f'<path d="{d}" fill="currentColor"/>')
        add('</svg>')
    def head(x,y,s):
        text(x,y,s,25,'ink',650);line(x,y+13,x+300,y+13,'grid',1.5)
    desc='A shared 400 Gt carbon budget generates alternative emissions trajectories. Uniform sampling and Bayesian optimization inform GCAM 8.2 simulations; an LLM agent orchestrates auditable deterministic modules. 432 converged pathways produce 24 indicators for 12 SDGs, grouped and ranked into climate-prioritized, multi-balanced and affordability-prioritized representatives. The multi-balanced representative ranks strictly worst in 18 of 640 regional indicator comparisons versus 235 for the carbon-tax benchmark.'
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 920" width="1560" height="920" role="img" aria-label="{escape(desc)}"><title>Mitigation pacing and sustainable development</title><desc>{escape(desc)}</desc><defs>')
    for k,col in C.items():add(f'<marker id="arr-{k}" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="{col}"/></marker>')
    add('</defs>')
    # LEFT: timing and pathway parameterization
    head(44,48,'One budget, many pathways')
    text(44,99,'400 Gt CO₂',42,'teal',750);text(44,130,'2020–2100 · cumulative net emissions',18,'muted')
    x0,y0,x1,y1=62,340,367,171
    line(x0,155,x0,405,'muted',1.5);line(x0,340,x1,340,'muted',1.5)
    for yy in [210,275,390]:line(x0,yy,x1,yy,'grid',1)
    text(51,345,'0',17,'muted',400,'end');text(62,430,'2020',17,'muted');text(367,430,'2100',17,'muted',400,'end')
    text(64,158,'Net CO₂ emissions',17,'muted')
    path('M62 204 C73 198 77 194 82 200 S129 309 173 340 C228 340 280 340 367 340','teal',3.6)
    path('M62 204 C82 197 91 187 101 196 S169 300 190 340 S298 366 367 372','blue',3.6)
    path('M62 204 C84 196 95 178 108 188 S170 280 205 340 S295 381 367 403','gold',3.6)
    for yy,co,lab in [(462,'teal','Climate-prioritized'),(490,'blue','Multi-balanced'),(518,'gold','Affordability-prioritized')]:
        line(63,yy-6,85,yy-6,co,3.4);text(96,yy,lab,17,co,600)
    text(62,548,'Schematic pacing profiles',16,'muted')
    # parameter dimensions
    text(44,596,'Trajectory parameters',22,'ink',650)
    for i,(lab,sub,ic) in enumerate([('Peak year','tₚ','calendar'),('Peak level','Eₚ','chart-line'),('2100 emissions','E₂₁₀₀','co2-storage')]):
        yy=632+i*58;icon(ic,65,yy+14,40,'blue');text(99,yy+9,lab,19,'ink',550);text(99,yy+33,sub,18,'muted')
    path('M370 670H410V140H444','blue',2.3,True)
    # CENTER: exploration chain and algorithm
    head(444,48,'SDG-guided adaptive exploration')
    # agent coordination line
    icon('neural-network',675,91,47,'purple');text(710,96,'LLM agent',24,'purple',700)
    text(710,119,'Coordinates runs & diagnosis',16,'muted')
    path('M680 122V135H565V150','purple',1.9,True,True)
    path('M795 125H921V150','purple',1.9,True,True)
    # separate strategy tracks
    rect(448,155,289,93,'blue',.08,6);rect(756,155,289,93,'purple',.08,6)
    for r in range(3):
      for c in range(4):circle(468+c*14,175+r*14,3.3,'blue',True,.85)
    text(534,184,'Uniform sampling',20,'blue',650);text(534,213,'350 converged',18,'muted')
    for r in range(3):
      for c in range(4):circle(776+c*12,175+r*14,2.7,'purple',True,.33)
    for xx,yy in [(783,191),(798,172),(809,179),(819,164)]:circle(xx,yy,4,'purple',True,.95)
    text(837,184,'Bayesian optimization',19,'purple',650);text(837,213,'82 converged',18,'muted')
    path('M592 249V265H746M900 249V265H746V289','blue',2.2,True)
    # GCAM internal coupling, true computational relationships
    rect(451,293,594,330,'teal',.055,12,True)
    text(472,328,'GCAM 8.2',29,'teal',720);text(1019,326,'2020–2100 · SSP2 · 32 regions',17,'muted',400,'end')
    # central market mechanism
    rect(663,410,175,83,'blue',.13,9)
    icon('busbar',750,431,34,'blue');text(750,468,'Market equilibrium',18,'blue',650,'middle');text(750,486,'Supply = demand',13,'muted',400,'middle')
    # nodes around market
    nodes=[(531,379,'wind-turbine','Energy','teal'),(963,379,'tractor','Land / food','gold'),(531,540,'factory','Economy','purple'),(963,540,'water-pump','Water','blue'),(750,552,'air-quality','Climate · Hector','red')]
    for x,y,ic,lab,col in nodes:
        circle(x,y,36,col,True,.09);icon(ic,x,y,51,col);text(x,y+56,lab,17,col,650,'middle')
    icon('solar-panel',603,351,29,'teal');icon('pylon',627,389,27,'teal');icon('electric-car',579,454,30,'purple');icon('forest',908,350,30,'gold');icon('droplet',911,459,26,'blue');icon('co2-storage',819,551,29,'red');icon('co2-pipeline',683,551,29,'red');
    path('M570 382H622V433H661','teal',2.1,True)
    path('M928 382H878V433H840','gold',2.1,True)
    path('M570 530H622V471H661','purple',2.1,True)
    path('M928 530H878V471H840','blue',2.1,True)
    line(750,493,750,514,'red',2.0,True)
    path('M531 415V490','teal',1.4,True,True);path('M963 415V490','blue',1.4,True,True)
    # indicator feedback
    path('M748 624V646','teal',2.5,True)
    rect(453,650,591,83,'purple',.08,8)
    icon('files',492,691,42,'purple')
    text(527,686,'24 indicators · 12 SDGs',26,'purple',700);text(527,714,'Deterministic extraction & calculation',17,'muted')
    path('M1039 679H1062V200H1049','purple',2.0,True,True)
    add(f'<text x="0" y="0" transform="translate(1078 442) rotate(-90)" fill="{C['purple']}" font-family="Noto Sans, Arial, sans-serif" font-size="15" font-weight="650" text-anchor="middle">SDG feedback</text>')
    path('M748 735V753','teal',2.5,True)
    text(452,797,'432',43,'teal',750);text(545,785,'Converged pathways',20,'ink',620)
    text(545,812,'K-means → TOPSIS',17,'muted')
    # The three node groups indicate profile classification; counts are schematic.
    for k,col in enumerate(['teal','blue','gold']):
        x=858+k*63;y=785
        for j,(dx,dy) in enumerate([(-14,-9),(8,-13),(15,7),(-8,13),(0,0)]):
            if j!=4:line(x,y,x+dx,y+dy,col,1.0)
            circle(x+dx,y+dy,3.7 if j!=4 else 5.2,col,True,.85)
        path(f'M{x} 807V822',col,1.4,True)
    text(924,846,'Three profiles',16,'muted',400,'middle')
    path('M1046 796H1089V134H1116','teal',2.2,True)
    # RIGHT: non-dominance examples
    head(1118,48,'Sustainability profiles')
    text(1118,90,'Three representatives + benchmark',17,'muted')
    # chart with actual comparisons
    series=[('Climate','teal',2049,10.1,4.13,30.94),('Multi-balanced','blue',2050,14.7,3.21,2.81),('Affordability','gold',2055,17.1,2.69,29.06),('Carbon-tax','muted',None,12.55,3.09,36.72)]
    text(1118,135,'Approach net zero',19,'ink',650)
    for i,(lab,col,yr,o,c,w) in enumerate(series[:3]):
        yy=167+i*34;circle(1126,yy-6,5,col);text(1140,yy,lab,18,col,550);text(1509,yy,str(yr),20,col,650,'end')
    line(1118,266,1515,266,'grid',1.3)
    text(1118,299,'Warming overshoot',21,'ink',650);text(1512,299,'°C·yr',16,'muted',400,'end')
    for i,(lab,col,yr,o,c,w) in enumerate(series):
        yy=329+i*37;text(1118,yy+13,lab,16,col,550);rect(1263,yy,194*o/18,16,col,.87,3);text(1515,yy+14,('12.55' if i==3 else f'{o:.1f}'),17,col,650,'end')
    text(1118,509,'Mitigation cost',21,'ink',650);text(1512,509,'Global GDP (%)',16,'muted',400,'end')
    for i,(lab,col,yr,o,c,w) in enumerate(series):
        yy=539+i*37;text(1118,yy+13,lab,16,col,550);rect(1263,yy,194*c/4.5,16,col,.87,3);text(1515,yy+14,f'{c:.2f}',17,col,650,'end')
    line(1118,703,1515,703,'grid',1.3)
    text(1118,735,'Strictly worst',21,'ink',650)
    text(1118,762,'640 regional indicator comparisons',16,'muted')
    text(1118,817,'2.81%',43,'blue',750);text(1300,817,'36.72%',43,'muted',750)
    text(1120,844,'Multi-balanced (18)',16,'blue');text(1302,844,'Carbon-tax (235)',16,'muted')
    # bottom mechanism policy strip
    line(44,866,1515,866,'grid',1.4)
    text(44,897,'Front-load: earlier air-quality gains, near-term pressure',17,'teal',600)
    text(1515,897,'Delay: greater overshoot, late-century removal and water demand',17,'gold',600,'end')
    add('</svg>')
    return ''.join(a)
for dark in (False,True):
    (OUT/f'NCC2027-mechanism-{"dark" if dark else "light"}.svg').write_text(build(dark))
