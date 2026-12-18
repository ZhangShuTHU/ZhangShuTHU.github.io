"""Transparent publication plates: paper-specific mechanisms, not reproduced figures."""
from html import escape
from math import atan2, cos, sin
from itertools import product
from publication_visuals import SHAPES

W = 1000

def words(x,y,s,k="ink",a="middle",style="label"):
    return "".join(f'<text x="{x}" y="{y+17*i}" class="am-{k} am-{style}" text-anchor="{a}">{escape(word)}</text>' for i,word in enumerate(s.split("|")))

def stroke(d,k="ink",w=1.6,kind=""):
    return f'<path class="am-{k} am-stroke {kind}" stroke-width="{w}" d="{d}"/>'

def fill(d,k,o=.19):
    return f'<path class="am-{k} am-fill" opacity="{o}" d="{d}"/>'

def dot(x,y,r,k="ink",o=1):
    return f'<circle class="am-{k} am-fill" cx="{x}" cy="{y}" r="{r}" opacity="{o}"/>'

def rect(x,y,w,h,k,o=.2,r=2):
    return f'<rect class="am-{k} am-fill" x="{x}" y="{y}" width="{w:.2f}" height="{h:.2f}" rx="{r}" opacity="{o}"/>'

def route(points,k="jade",dash=False,w=1.7):
    x,y=points[-2]; u,v=points[-1]
    ang=atan2(v-y,u-x)
    h=(u-7*cos(ang),v-7*sin(ang))
    l=(u-8*cos(ang-.51),v-8*sin(ang-.51))
    r=(u-8*cos(ang+.51),v-8*sin(ang+.51))
    d="M"+"L".join(f"{xx:g} {yy:g}" for xx,yy in [*points[:-1],h])
    return stroke(d,k,w,"am-dash" if dash else "")+fill(f"M{u:g} {v:g}L{l[0]:.2f} {l[1]:.2f} {h[0]:.2f} {h[1]:.2f} {r[0]:.2f} {r[1]:.2f}Z",k,1)

def line(points,k="rule",w=1.04):
    return stroke("M"+"L".join(f"{x:g} {y:g}" for x,y in points),k,w)

def group(x,y,s,body):
    return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'

# Tiny technical elevations, paired facets and hatching, designed at a common scale.
PLAN = {
    "plant":("M-22 19L-7 24 26 18 10 13ZM-21 1L-10 -6 4 0 17 -5 24 -1 13 5-7 6Z","M-7 7v13m-4-14v13m-3-10h3m-3 4h3m9-8h3m-3 4h3m5-6h4m-4 4h4m10-16h5m-5-5h5"),
    "grid":("M-14 24H13L0 -25Z","M-10 17 10 6m-19 0 18 12m-14-22 10 11m-11 0 11-11m-6-7 7 8m-8 0 8-8M-18-8v5m36-5v5"),
    "wind":("M-18 22h39l-6 5H-26Z","M-1-8l-2 29m5-28 2 28M-13 23l-5 3m17-3-6 3m21-3-5 3"),
    "pv":("M-21 8l7-23h36L16 8Z M-18 20h29l6 3h-32Z","M-16 3h34m-31-11h33m-29-3h27m-6-4L6 8m-15-21-7 20"),
    "water":("M0-21C-9-8-16 1-16 8a16 16 0 0 0 32 0C16 1 9-8 0-21Z","M-12 4q6-3 13 0t12 0m-24 9q6 4 13 4m-7 3q7 2 13-2"),
    "food":("M-17 22h35l-6 5h-26Z","M0-12l-12-5m12 8 11-5M0 9l-11-5M0 12l13-5m-26 17-4 3m26-3-4 3"),
    "car":("M-24 7V0l6-5 6-9h22l10 10 4 4v7Z","M-12-8h22m-19-3-2 7m12-7v7M-23 2h5m35 0h5m-28 1h8m-17 3h25"),
    "fleet":("M-22 12V2l5-4 6-8h21l7 8 5 4v10Z","M-18 5h5m25 0h6m-26 1h13m-18-9h25m-16 1 4-5m8 0 4 5"),
    "city":("M-21 22V-4h11v-9H6v12h14v23Z","M-16 0h3m-3 5h3m-3 5h3m-3 5h3m8-20h6m-6 5h6m-6 5h6m-6 5h6m-6 5h6m10-11h5m-5 4h5m-5 4h5m-5 4h5"),
    "battery":("M-20-14h36l4-5h-33Z M16-14l4-5v26l-4 7Z","M-17-10h5m-5 4h5m-5 12h5m17 4h6m-6-20h6m-21 23h15"),
    "matrix":("M-21-18h42l5-5h-42Z M21-18l5-5v34l-5 7Z","M-21 12h41M-18-6l4-4m1 4 4-4m5 4 4-4m5 4 4-4m5 4 4-4m-34 28 5-5m9 5 5-5"),
    "weather":("M-19 2a8 8 0 0 1 7-9 12 12 0 0 1 22 1 7 7 0 0 1 1 13h-24q-6 0-6-5Z","M-12 12l-4 4m11-4-4 4m11-4-4 4m11-4-4 4M20-16l6-2"),
    "layers":("M-25-10 0-23 25-10 0 4Z M-25 1 0 15 25 1 0 5Z","M-18-10l18-9 18 9m-31 12 13 7 13-7m-28 12L0 22l15-8"),
    "clock":("M0-21a21 21 0 1 0 .01 0Z","M-13-13l3 3m20 20 3 3m-26 0 3-3m20-20 3-3m-16 30h6"),
    "network":("M-22-4 0-23 22-4l-5 20-17 8-18-8Z","M-20-13l36 27m-37 0 34-31m-13 38 13-38"),
    "tech":("M-16-16h32l4-5h-30Z M16-16l4-5v34l-4 3Z","M-13-12h4m-4 4h4m18-4h4m-4 4h4m-26 16h4m-4 4h4m18-4h4m-4 4h4"),
    "tank":("M-17-13q17-12 34 0v24q-17 12-34 0Z","M-15-8q15 10 30 0m-30 13q15 10 30 0M-10 11V-6m21-1v17"),
    "well":("M-25-9h50v29h-50Z","M-25 4h50m-48 9h45m-44 4h44m-34-20h5m17 8h7"),
    "gas":("M-22-8h44l4-3h-44Z","M-21-4h12m-12 8h12m17-8h12M8 4h12M11-12h10"),
    "switch":("M-24 10h49l6 4h-49Z","M-13-2V4m31-2v6M-6 16v2m15-2v2m13-2v2"),
    "molecule":("M-20-10 3-3 18-17M3-3l13 18m-13-18-23 18","M-14-11 2-6m7 5 8 11m-18-9-13 11"),
    "steel":("M-16 21l4-20 8-18h8L12 1l4 20Z","M-10 10h19m-21 6h23m-17-19H6m-10-9h8"),
    "kiln":("M-23 7l7-19 35 11-7 18Z","M-20 5l34 10m-29-24-6 15m20-11-6 15m19-11-6 14"),
    "lab":("M-2-20v13l-15 23v5h34v-5L2-7v-13Z","M-11 15h22m-18-8 3 2m4-8 3 3m5 10 2 2"),
    "moon":("M10-21C-22-28-38 12-11 23 2 30 16 23 22 10 1 17-12-3 10-21Z","M-15-12q-12 8-11 19m8 0 3 3m-2 8 4 2"),
    "sun":("M0-13a13 13 0 1 0 .01 0Z","M-8-4a9 9 0 0 1 9-5m-9 14a9 9 0 0 0 8 4"),
    "air":("", "M-20-13h16m-15 25h12m-6 7h16"),
}

def icon(key,x,y,k="jade",scale=1):
    shade,detail=PLAN[key]
    body=fill(shade,k,.14) if shade else ""
    body+=stroke(SHAPES[key],k,1.24)+stroke(detail,k,.65)
    return group(x,y,scale,body)

def site(key,x,y,k,name,s=1.1,caption=None):
    a=icon(key,x,y,k,s)+words(x,y+42,name,k,style="strong")
    return a+(words(x,y+61,caption,"muted",style="small") if caption else "")

def key(x,y,value,label,k="jade"):
    return words(x,y,value,k,style="value")+words(x,y+22,label,"muted",style="small")

def top(*labels):
    return "".join(words(x,28,txt,"muted","start","caption")+line([(x,41),(end,41)]) for x,end,txt in labels)

def lattice(x,y,cols,rows,w,h,k,selected=()):
    a=""
    picked=set(selected)
    for c,j in product(range(cols), range(rows)):
        xx=x+c*w; yy=y+j*h
        a+=rect(xx,yy,w-2,h-2,k,.13,1.4)
        if (c,j) in picked:a+=dot(xx+(w-2)/2,yy+(h-2)/2,min(w,h)*.20,k,.9)
    return a

def label_arrow(x,y,u,v,label,k="jade",dash=False):
    return route([(x,y),(u,v)],k,dash)+(words((x+u)/2,min(y,v)-9,label,k,style="small") if label else "")

def result_bar(x,y,w,f,delta,k,label):
    return (words(x,y-14,label,"ink","start","small")+rect(x,y,w,8,"rule",.28,4)
            +rect(x,y,w*f,8,k,.95,4)+words(x+w+12,y+9,delta,k,"start","strong"))

def atlas():
    A={}
    a=top((30,276,"Unit observations"),(318,662,"Part-load response"),(712,969,"China · 2023"))
    a+=site("plant",77,125,"slate","Coal units",1.30)+site("clock",215,125,"violet","Monthly data",1.04)
    a+=label_arrow(116,126,178,126,"", "slate")+label_arrow(250,126,318,126,"", "violet")
    a+=line([(335,65),(335,224),(646,224)])+stroke("M360 84C420 160 501 179 624 185","jade",2.7)
    a+=stroke("M344 187H637","rule",1.3,"am-dash")+dot(415,142,4,"jade")+line([(415,148),(415,223)])
    a+=words(337,58,"CO₂ / kWh","muted","start","small")+words(495,250,"Unit output factor →","muted",style="small")
    a+=words(618,210,"Schematic","muted","end","small")+route([(643,143),(720,143)],"jade")
    a+=key(839,144,"0.1029 Gt CO₂","Additional emissions","jade")
    A["NC2026-2"]=(300,a)

    a=top((30,240,"Shared mobility"),(285,704,"Fleet and material accounting"),(756,969,"CN60-High vs CN60-No"))
    for x,y in [(50,84),(77,113),(43,158),(86,183)]:
        a+=dot(x,y,4,"violet")+line([(x+5,y),(123,134)],"violet",1)
    a+=site("car",158,134,"violet","Pooled trips")+site("fleet",321,134,"jade","Fleet turnover",1.22)
    a+=site("plant",490,134,"amber","Material production",1.15)+site("battery",663,134,"blue","Battery metals",1.02)
    a+=route([(191,134),(281,134)],"violet")+route([(359,134),(452,134)],"jade")+route([(527,134),(628,134)],"amber")
    a+=stroke("M663 104Q583 49 493 102","blue",1.5,"am-dash")+route([(506,94),(493,102)],"blue",True)
    a+=words(582,66,"Recycling","blue",style="small")
    a+=route([(322,190),(322,245),(480,245)],"jade")+route([(664,189),(664,227),(740,227)],"blue")
    a+=result_bar(769,116,147,.195,"−80.5%","jade","2060 · fleet")+result_bar(769,185,147,.224,"−77.6%","blue","2050 · battery metals")
    a+=words(578,252,"China TIMES 2.0","muted",style="small")
    A["AE2026"]=(290,a)

    a=top((30,274,"Literature synthesis"),(324,622,"Align reported indicators"),(694,969,"Across models · 2060"))
    a+=lattice(54,94,6,4,20,19,"violet",[(i,j) for i,j in product(range(6),range(4)) if i+6*j<22])
    a+=words(111,193,"22 models","violet",style="strong")+route([(183,132),(280,132)],"violet")
    a+=site("switch",338,110,"jade","Harmonise definitions")+site("clock",528,110,"blue","Match years")
    a+=route([(387,110),(491,110)],"jade")+route([(564,110),(634,110),(634,97),(697,97)],"blue")
    a+=route([(634,110),(634,173),(697,173)],"blue")
    for y,low,hi,mid,label in [(97,77,97,80,"Non-fossil energy"),(173,56,77,62,"End-use electrification")]:
        sx=lambda v:705+2.38*v
        a+=words(710,y-21,label,"ink","start","small")+line([(705,y),(948,y)])
        a+=line([(sx(low),y),(sx(hi),y)],"jade",5)+dot(sx(mid),y,4.5,"jade")
        a+=words(sx(mid),y-7,f"{mid}%","jade",style="small")+words(sx(mid),y+21,f"{low}–{hi}%","muted",style="small")
    a+=words(947,224,"Central value · P10–P90","muted","end","small")
    A["CCR2026-2"]=(280,a)

    a=top((30,241,"Climate-sensitive demand"),(310,688,"Hourly adequacy simulation"),(765,969,"Infrastructure tests"))
    a+=site("weather",81,117,"blue","Climate fields",1.35)+site("layers",216,117,"violet","HELM forecasts")
    a+=label_arrow(120,117,180,117,"","blue")+route([(254,118),(303,118)],"violet")
    a+=lattice(325,76,12,6,13,14,"violet",[(i,j) for i,j in product(range(12),range(6)) if (i*3+j*5)%11<4])
    a+=words(403,183,"30 provinces × 8,760 h","violet",style="strong")+words(405,205,"Schematic model grid","muted",style="small")
    a+=route([(490,120),(555,120),(555,90),(610,90)],"jade")
    a+=route([(555,120),(555,179),(610,179)],"jade")
    a+=icon("grid",649,89,"jade",1.2)+icon("battery",649,179,"blue",1.0)
    a+=words(690,94,"Transmission","jade","start","small")+words(690,183,"Storage","blue","start","small")
    a+=route([(742,109),(804,109),(804,137),(856,137)],"jade")
    a+=route([(743,169),(804,169),(804,137)],"blue")
    a+=key(912,126,">300","Configurations / scenario","violet")
    a+=words(906,214,"+16.25% adequacy","jade",style="strong")
    A["Energy2026"]=(280,a)

    a=top((30,248,"Time representation"),(305,678,"Co-optimised flexibility"),(742,969,"Two distinct comparisons"))
    a+=icon("layers",71,99,"slate",1.24)+words(111,104,"Coarse time slices","slate","start","small")
    a+=icon("clock",71,192,"violet",1.26)+words(111,197,"Hourly balance","violet","start","small")
    a+=route([(232,101),(273,101),(273,130),(333,130)],"slate")
    a+=route([(232,190),(273,190),(273,148),(333,148)],"violet")
    a+=site("grid",397,138,"jade","Dispatch")+site("battery",542,92,"blue","Storage")
    a+=site("switch",542,204,"violet","Demand response")
    a+=route([(436,126),(468,126),(468,92),(507,92)],"jade")
    a+=route([(436,150),(468,150),(468,204),(507,204)],"violet")
    a+=route([(573,91),(665,91),(665,96),(748,96)],"blue")
    a+=route([(577,204),(666,204),(666,196),(748,196)],"violet")
    a+=key(853,90,">9%","Marginal abatement cost ↑","violet")+words(853,132,"Hourly vs coarse","muted",style="small")
    a+=key(853,191,"−23%","Pumped-hydro investment","jade")
    a+=words(853,233,"With demand response","muted",style="small")
    A["NC2026"]=(295,a)

    a=top((30,266,"Comparative review"),(322,743,"Barriers on the project chain"),(790,969,"Policy levers"))
    a+=site("plant",84,121,"slate","Chinese pilots",1.2)+site("network",218,121,"blue","International cases",1.15)
    a+=route([(243,122),(299,122),(299,158),(330,158)],"blue")+line([(110,126),(138,126),(138,187),(307,187),(307,158)],"slate")
    a+=line([(332,160),(760,160)],"rule",2)
    for x,k,ic,barrier,lever in [(374,"violet","tech","High costs","R&D"),(520,"jade","gas","Fragmented chains","Coordination"),(667,"amber","switch","Immature markets","Market rules")]:
        a+=icon(ic,x,105,k,1.08)+words(x,62,barrier,k,style="small")+dot(x,160,6,k)+route([(x,166),(x,202)],k)
        a+=words(x,222,lever,k,style="strong")
    a+=route([(746,161),(824,161)],"jade")+site("layers",875,158,"jade","Scale-up")
    A["CCR2026"]=(275,a)

    a=top((30,250,"Generation mix"),(315,690,"Technology-specific accounting"),(742,969,"Material constraints"))
    a+=site("pv",81,99,"jade","PV types")+site("wind",81,201,"blue","Wind types")
    a+=lattice(151,79,5,3,13,13,"jade",[(0,1),(1,2),(2,0),(3,1),(4,2)])
    a+=lattice(151,181,5,3,13,13,"blue",[(0,0),(1,1),(2,0),(3,2),(4,1)])
    a+=route([(222,98),(300,98),(300,145),(351,145)],"jade")+route([(222,201),(300,201),(300,145)],"blue")
    a+=site("matrix",404,145,"violet","Market shares")+route([(436,145),(514,145)],"violet")
    a+=site("molecule",557,145,"violet","Material intensities")+words(557,213,"19 critical materials","muted",style="small")
    a+=route([(595,145),(673,145),(673,105),(737,105)],"violet")
    a+=route([(673,145),(673,205),(737,205)],"jade")
    a+=key(853,103,"56×","Gallium from PV","violet")+key(853,203,"52.2 Mt","Cumulative · net zero to 2060","jade")
    A["NC2025"]=(280,a)

    a=top((30,234,"Provincial heterogeneity"),(310,688,"China TIMES-30PE"),(746,969,"Power-sector milestones"))
    a+=site("wind",59,98,"jade","Resources",.90)+site("city",170,98,"blue","Demand",.90)
    a+=route([(78,140),(78,192),(281,192)],"jade")+route([(170,140),(170,171),(281,171)],"blue")
    a+=site("pv",350,138,"jade","Generation")+site("grid",493,138,"blue","Dispatch and grid")
    a+=site("battery",644,138,"violet","Storage")
    a+=route([(281,171),(281,137),(315,137)],"jade")+label_arrow(385,138,457,138,"","jade")+label_arrow(530,138,607,138,"","blue")
    a+=route([(644,206),(644,231),(493,231),(493,205)],"violet",True)
    a+=route([(675,139),(751,139)],"violet")
    a+=line([(752,141),(961,141)],"rule",2)+dot(787,141,6,"jade")+dot(927,141,6,"violet")
    a+=key(787,113,"≈2050","Named provincial examples","jade")
    a+=key(927,205,"2060","All provinces|net-negative power","violet")
    A["JECC2025"]=(280,a)

    a=top((30,244,"Resource and demand geography"),(293,713,"Province-level grid optimisation"),(758,969,"Modelled routes · 2060"))
    a+=site("wind",69,96,"jade","Western supply",.88)+icon("pv",147,91,"jade",.90)+icon("battery",208,92,"violet",.83)
    a+=site("city",145,206,"blue","Eastern demand",1.18)
    a+=route([(243,95),(274,95),(274,145),(334,145)],"jade")+route([(191,205),(274,205),(274,145)],"blue")
    a+=site("grid",392,143,"violet","TIMES-30PE",1.45)
    a+=route([(434,145),(485,145)],"violet")
    for y,k,src,dest,q in [(86,"jade","Northwest","Central China",89),(132,"blue","Northwest / Sichuan","Yangtze River Delta",144),(213,"jade","Yunnan","Guangdong",214)]:
        a+=line([(485,145),(485,y),(512,y)],"rule")
        a+=dot(522,y,4,k)+words(538,y-11,src,k,"start","small")
        a+=route([(523,y),(687,y),(724,q),(768,q)],k)
        a+=icon("city",801,q,k,.56)+words(828,q+5,dest,k,"start","small")
    a+=words(970,253,"Selected corridors · schematic","muted","end","small")
    A["AE2024"]=(290,a)

    a=top((30,239,"Policy experiments"),(321,678,"Multi-model linkage"),(750,969,"Gains and trade-offs"))
    a+=site("switch",74,98,"violet","Net-zero pathways",.86)+site("layers",74,207,"slate","SDG measures",.89)
    a+=route([(170,97),(234,97),(234,143),(314,143)],"violet")+route([(166,206),(234,206),(234,157),(314,157)],"slate")
    for x,y,k,ic,name in [(370,101,"jade","grid","Energy"),(554,101,"blue","water","Water"),(370,223,"amber","food","Food + land"),(554,223,"violet","air","Air quality")]:
        a+=icon(ic,x,y,k,1.02)+words(x,y+41,name,k,style="small")
    a+=stroke("M399 105H521M374 153V189M549 153V189M399 227H522","slate",1.4,"am-dash")
    a+=words(463,167,"Linked assessment","muted",style="small")
    a+=route([(584,127),(693,127),(693,97),(749,97)],"jade")
    a+=route([(586,205),(693,205),(693,181),(749,181)],"amber")
    a+=words(778,100,"Energy + water gains","jade","start","strong")
    a+=words(778,186,"Food + energy security risks","amber","start","strong")
    a+=words(778,225,"Demand, diet, irrigation","muted","start","small")
    A["NS2024"]=(313,a)

    a=top((30,250,"Capture sources"),(320,699,"Spatial source–sink matching"),(754,969,"Candidate storage"))
    for y,k,ic,n in [(98,"violet","plant","Power"),(190,"slate","steel","Industry")]:
        a+=site(ic,73,y,k,n,1.05)+route([(105,y),(170,y),(208,144),(255,144)],k)
    a+=site("network",307,144,"jade","Cluster hubs")+route([(339,144),(413,144)],"jade")
    a+=icon("gas",470,144,"jade",1.36)+line([(420,158),(626,158)],"jade",2.5)
    a+=stroke("M423 175H544","violet",1.8,"am-dash")
    a+=words(522,203,"Oil and gas rights-of-way","violet",style="small")
    a+=route([(627,157),(688,157),(688,99),(754,99)],"jade")+route([(688,157),(688,212),(754,212)],"blue")
    a+=site("well",796,100,"slate","Onshore",.98)+site("tank",796,213,"blue","Offshore",.91)
    a+=key(912,125,"≈19,000 km","Shared trunk lines","jade")+words(912,184,"≈50% route overlap","violet",style="strong")
    A["iScience2023"]=(302,a)

    a=top((30,237,"GCAM industrial detail"),(297,748,"Mitigation pathways by subsector"),(792,969,"Combined contribution"))
    a+=lattice(51,98,6,2,20,21,"violet",[(i,j) for i,j in product(range(6), range(2)) if i+6*j<11])
    a+=words(110,169,"11 subsectors","violet",style="strong")+words(110,190,"3 net-zero scenarios","muted",style="small")
    a+=route([(184,118),(244,118),(244,147),(296,147)],"violet")
    for x,k,icon_name,n in [(357,"slate","kiln","Cement"),(480,"violet","steel","Steel"),(604,"jade","lab","Chemicals")]:
        a+=site(icon_name,x,127,k,n,1.12)
        a+=line([(x,182),(x,206)],k)
    a+=line([(355,206),(606,206)],"rule")+route([(481,207),(481,239),(715,239)],"jade")
    a+=words(479,265,"Energy savings, CCS and hydrogen","muted",style="small")
    a+=route([(638,124),(747,124)],"jade")+key(852,128,"83–85%","Share of industrial CO₂ cuts","jade")
    a+=words(852,174,"2015–2050","muted",style="small")
    A["RSER2022"]=(307,a)

    a=top((30,246,"Four China TIMES scenarios"),(305,688,"Transition levers"),(752,969,"Renewables · 2050"))
    a+=lattice(62,82,2,2,45,44,"violet",list(product(range(2),range(2))))
    a+=words(105,193,"Peak timing × 2050 ambition","violet",style="small")
    a+=route([(166,126),(261,126),(261,154),(322,154)],"violet")
    a+=site("plant",389,112,"slate","Coal phase-out",1.07)+site("pv",537,112,"jade","Renewable build-out",1.06)
    a+=site("air",476,223,"blue","Air quality",1.02)
    a+=route([(427,112),(500,112)],"jade")+route([(389,167),(389,224),(438,224)],"slate",True)
    a+=route([(572,114),(637,114),(637,102),(733,102)],"jade")+route([(637,114),(637,182),(733,182)],"jade")
    a+=result_bar(751,100,145,.90,"≈90%","jade","Electricity generation")
    a+=result_bar(751,180,145,.60,"≈60%","violet","Total energy use")
    a+=words(755,222,"Different denominators","muted","start","small")
    A["Engineering2022"]=(303,a)

    a=top((30,235,"Uncertain assumptions"),(295,690,"Monte Carlo + China TIMES"),(748,969,"2050 · 2025 peak cases"))
    for k,ic,y,label in [("slate","clock",88,"Peak year"),("violet","tech",151,"Technology"),("jade","layers",214,"Carbon budget")]:
        a+=icon(ic,56,y,k,.74)+words(91,y+5,label,k,"start","small")+route([(180,y),(210,y),(240,151),(285,151)],k)
    a+=lattice(304,106,9,6,12,13,"violet",[(i,j) for i,j in product(range(9), range(6)) if (i+j*3)%7<2])
    a+=words(357,220,"3,000 cases","violet",style="strong")
    a+=route([(422,153),(497,153)],"violet")+site("plant",545,153,"jade","Optimisation")
    a+=route([(585,153),(661,153),(661,101),(739,101)],"jade")
    a+=route([(661,153),(661,186),(739,186)],"blue")
    for y,lo,hi,k,n in [(101,45,62,"jade","Electrification"),(186,47,78,"blue","Renewables in primary energy")]:
        sx=lambda v:750+2.12*v
        a+=words(750,y-22,n,"ink","start","small")+line([(750,y),(963,y)])
        a+=line([(sx(lo),y),(sx(hi),y)],k,5)
        a+=words((sx(lo)+sx(hi))/2,y+24,f"{lo}–{hi}%",k,style="strong")
    A["NC2022"]=(278,a)

    a=top((30,243,"Power-sector scenarios"),(291,630,"China TIMES + CCUS DSS"),(692,969,"Annual capture and route length"))
    a+=site("plant",83,130,"slate","Capture sources",1.23)+site("well",216,130,"blue","Storage sinks",1.05)
    a+=route([(116,130),(142,130),(142,223),(278,223),(278,144),(309,144)],"slate")
    a+=route([(250,130),(278,130),(278,144)],"blue")
    a+=site("network",362,145,"jade","Source–sink match",1.42)+route([(398,145),(460,145)],"jade")
    a+=site("gas",510,145,"violet","Distance constraint",1.2)
    a+=route([(546,145),(658,145)],"violet")
    a+=line([(715,63),(715,217),(949,217)])
    a+=words(715,58,"Pipeline km","muted","start","small")
    for tick in (0,10000,20000,30000,40000):
        y=217-tick*.0037
        a+=line([(709,y),(715,y)])+words(704,y+4,f"{tick//1000}k","muted","end","small")
    for volume,km,k in [(0.4,5100,"slate"),(1.1,18000,"jade"),(1.7,37000,"violet")]:
        xx,yy=715+volume*126,217-km*.0037
        s,n=f"{km:,}",f"{volume:g}"
        a+=stroke(f"M{xx:g} {yy:g}V217","rule",1,"am-dash")+dot(xx,yy,6,k)
        a+=words(xx-12,yy-5,s,k,"end","strong")+words(xx,240,n,"muted",style="small")
    a+=words(948,264,"Gt CO₂ / yr","muted","end","small")
    A["EST2021"]=(304,a)

    a=top((30,229,"Technology uptake"),(295,689,"China TIMES operations"),(748,969,"Storage charging"))
    a+=site("car",70,95,"violet","EV uptake",1.07)+site("pv",70,207,"jade","Renewables",1.13)
    a+=route([(152,94),(221,94),(221,148),(304,148)],"violet")+route([(152,205),(221,205),(221,148)],"jade")
    a+=site("grid",365,147,"slate","Power balance",1.30)+label_arrow(402,147,484,147,"","slate")
    a+=site("battery",531,147,"jade","Storage dispatch",1.27)
    a+=route([(573,150),(672,150),(672,107),(734,107)],"violet")
    a+=icon("moon",787,97,"slate",.84)+icon("sun",905,180,"jade",.98)
    a+=words(787,142,"Night","slate",style="strong")+words(905,222,"Day","jade",style="strong")
    a+=stroke("M814 102C853 101 874 126 893 151","jade",2.0)
    a+=route([(881,136),(893,151)],"jade")
    a+=words(858,256,"Schematic timing shift","muted",style="small")
    A["ICAE2020"]=(293,a)

    a=top((30,222,"Day-ahead quantiles"),(282,720,"Transform and optimise"),(781,969,"Out-of-sample skill"))
    a+=icon("matrix",61,135,"slate",.98)+route([(100,135),(132,135)],"slate")
    a+=line([(144,188),(229,188)])+''.join(dot(x,y,3.9,"jade") for x,y in [(151,164),(173,134),(193,140),(219,162)])
    a+=words(183,217,"Discrete forecasts","muted",style="small")+route([(236,146),(290,146)],"jade")
    a+=stroke("M307 180Q333 180 355 111T406 179M307 180Q365 180 380 115T438 179","violet",1.65)
    a+=words(370,220,"Kernel densities","violet",style="small")
    a+=route([(446,145),(497,145)],"violet")
    a+=icon("switch",537,145,"blue",.89)+words(537,194,"Optimised weights","blue",style="small")
    a+=route([(574,145),(623,145)],"blue")
    a+=stroke("M636 179C665 179 668 112 690 109S716 180 740 180","jade",2.55)
    a+=words(691,219,"Combined density","jade",style="small")+route([(747,145),(782,145)],"jade")
    a+=key(875,133,"2.9%","Better CRPS · ISO New England","jade")+words(875,204,"vs best individual model","muted",style="small")
    a+=words(30,270,"Forecast shapes are schematic","muted","start","small")
    A["AE2020"]=(301,a)

    a=top((30,252,"Seven-model ensemble"),(312,680,"Sectoral synthesis"),(747,969,"End-use electrification · 2060"))
    a+=lattice(48,90,4,2,24,23,"violet",[(i,j) for i,j in product(range(4),range(2)) if i+4*j<7])
    a+=words(94,177,"Common scenarios","violet",style="small")
    a+=route([(157,112),(232,112),(232,158),(299,158)],"violet")
    a+=site("grid",358,158,"jade","Cleaner power",1.14)
    for y,k,ico,nam,value in [(89,"jade","city","Buildings",80),(158,"violet","plant","Industry",65),(226,"blue","car","Passenger transport",60)]:
        a+=route([(393,158),(446,158),(446,y),(512,y)],k)
        a+=icon(ico,558,y,k,.87)+words(593,y+5,nam,k,"start","small")
        a+=route([(690,y),(739,y)],k)+result_bar(754,y-3,140,value/100,f"≈{value}%",k,"")
    A["EFC2022"]=(284,a)

    a=top((30,236,"Subannual scenarios"),(307,684,"Integrated assessment framework"),(747,969,"Water withdrawals"))
    a+=site("clock",63,105,"slate","Hourly balance",.88)+site("matrix",63,213,"violet","Monte Carlo",.95)
    a+=route([(155,103),(217,103),(217,142),(299,142)],"slate")
    a+=route([(155,211),(217,211),(217,142)],"violet")
    a+=site("grid",354,139,"violet","Energy",1.3)
    for x,y,k,ic,name in [(498,83,"jade","food","Land and food"),(630,141,"blue","water","Water"),(498,221,"slate","air","Air quality")]:
        a+=route([(388,139),(433,139),(433,y),(x-32,y)],k,True)+site(ic,x,y,k,name,1.0)
    a+=route([(540,90),(577,90),(577,125),(601,125)],"jade",True)
    a+=route([(595,154),(578,154),(578,186),(392,186)],"blue",True)
    a+=route([(664,143),(739,143)],"blue")
    a+=result_bar(754,102,145,.28,"−28%","violet","Total withdrawals")
    a+=result_bar(754,184,145,.78,"−78%","blue","Power withdrawals")
    a+=words(754,229,"2060 vs 2019","muted","start","small")
    A["THESIS2024"]=(310,a)
    return A
