#!/usr/bin/env python3
"""Produce responsive, transparent SVG plates from curated paper-specific methods.

These are original concept diagrams, not reproductions of Nature Reviews figures.
Numerical comparisons use paper results; all other curves, networks and axes are schematic.
"""
from pathlib import Path
from html import escape
import json
from math import atan2, cos, sin

ROOT=Path(__file__).resolve().parents[1]
DB=json.loads((ROOT/'_data/publication_media.json').read_text())
# Node wording is deliberately shorter than the README and manuscript.
PLATES={
 'NC2026-2':('Lower dispatch','Monthly unit records','Low-load efficiency','Nonlinear intensity','Hidden CO₂','2023 estimate','Output factor','Energy per kWh','Operational emissions'),
 'AE2026':('CN60-No','CN60-High','China TIMES 2.0','Fleet turnover','Materials & recycling','Passenger fleet','Final energy','No uptake = 100','China, 2060'),
 'CCR2026-2':('22 studies','Different pathways','Cross-model comparison','Central estimate','P10–P90 spread','Policy needs','Common features','Structural differences','2060'),
 'Energy2026':('Future climate','Hourly load model','30 provinces','8,760 hours','Transmission options','Storage options','300+ configurations','Adequacy tests','Demand vs supply'),
 'EST2026':('Technology','Policy','Behaviour','Monte Carlo','Energy','Water','Land & food','Tail risks','2060 median'),
 'NC2026':('Coarse time slices','Hourly constraints','Sub-annual model','Dispatch','Storage','Demand response','Flexibility portfolios','Marginal abatement cost','Co-optimisation'),
 'CCR2026':('Chinese pilots','International cases','Compare deployment','Technology cost','Business models','Shared infrastructure','Policy design','Scale-up conditions','Case synthesis'),
 'NC2025':('Solar variants','Wind variants','Market shares','Technology mix','Material intensity','19 critical materials','Demand by material','Constraint risks','Power sector'),
 'JECC2025':('Provincial resources','China TIMES-30PE','Generation choices','Dispatch','Grid investment','Storage','Cross-province balance','Coordinated targets','Scenario network'),
 'AE2024':('Western resources','Eastern demand','China TIMES-30PE','Supply nodes','Transfer corridors','Demand nodes','Provincial balance','Long-distance grids','Abstract routes'),
 'NS2024':('Climate action','Sustainability policy','Model links','Cross-system effects','Energy','Water','Food & land','Air quality','Co-benefits / trade-offs'),
 'iScience2023':('Power plants','Industrial plants','Source–sink matching','Cluster hubs','Shared trunk lines','Onshore sinks','Offshore sinks','Corridor reuse','2050 network'),
 'RSER2022':('11 subsectors','Three scenarios','GCAM','Cement','Steel','Chemicals','Electrification / CCS / H₂','Industrial CO₂','2050 vs 2020'),
 'Engineering2022':('Alternative peak years','2050 emissions levels','China TIMES','Scenario comparison','Early peak','Later peak','Renewable generation','Earlier air-quality gains','Four pathways'),
 'NC2022':('Peak year','Technology','Carbon budget','3,000 cases','Energy system','Pathway spread','End-use electrification','2025 peak scenario','Monte Carlo'),
 'EST2021':('Low deployment','High deployment','China TIMES + CCUS DSS','Sources','Matched storage','Pipeline routing','Length by scenario','Distance constraints','Power sector'),
 'ICAE2020':('Net-zero pathway','Electric vehicles','China TIMES','Renewable supply','Storage demand','Night charging','Day charging','Shift in operation','Qualitative timing'),
 'AE2020':('Day-ahead forecasts','Discrete quantiles','Kernel estimation','Predictive densities','Optimised weights','Combined density','Observed load','CRPS comparison','Schematic curves'),
 'EFC2022':('Seven models','Clean power supply','Sector scenarios','Buildings','Industry','Passenger travel','Direct electrification','Sector differences','2060'),
 'THESIS2024':('Subannual dynamics','Scenario comparisons','Monte Carlo','Transition pathways','Energy','Water','Land & food','Air quality','Synergies and uncertainty'),
}

def txt(x,y,s,kind='label',anchor='start'):
 return f'<text x="{x}" y="{y}" class="rr-{kind}" text-anchor="{anchor}">{escape(s)}</text>'
def line(x,y,u,v,k='ink'):
 return f'<path class="rr-stroke rr-{k}" d="M{x} {y}L{u} {v}"/>'
def curve(d,k='ink'):
 return f'<path class="rr-stroke rr-{k}" d="{d}"/>'
def circle(x,y,r,k='ink'):
 return f'<circle class="rr-stroke rr-{k}" cx="{x}" cy="{y}" r="{r}"/>'
def box(x,y,w,h,k='ink',rad=5):
 return f'<rect class="rr-stroke rr-{k}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}"/>'
def arrow(x,y,u,v,k='ink'):
 a=atan2(v-y,u-x)
 return line(x,y,u,v,k)+''.join(line(u,v,round(u-6*cos(a+t),2),round(v-6*sin(a+t),2),k) for t in (-.54,.54))
def orth(points,k='ink',end=True):
 d='M'+'L'.join(f'{x} {y}' for x,y in points)
 s=curve(d,k)
 if end:
  x,y=points[-2];u,v=points[-1];a=atan2(v-y,u-x)
  s+=''.join(line(u,v,round(u-5.7*cos(a+t),2),round(v-5.7*sin(a+t),2),k) for t in (-.54,.54))
 return s
def node(cx,cy,sz=5,k='ink'):
 return circle(cx,cy,sz,k)+circle(cx,cy,sz*.42,k)
def nlabel(x,y,w,s,k='ink'):
 return box(x,y,w,27,k)+txt(x+w/2,y+18,s,'node','middle')
def grid(x,y,cols,rows,dx,dy):
 return ''.join(line(x+i*dx,y,x+i*dx,y+(rows-1)*dy,'rule') for i in range(cols))+''.join(line(x,y+j*dy,x+(cols-1)*dx,y+j*dy,'rule') for j in range(rows))
def pylon(x,y,k='ink'):
 return curve(f'M{x-13} {y+20}l13 -41 13 41m-22 -11h18m-15 -10h12m-9 -14h6m-14 8h22m-25 7h28m-24 6 19 9m-19 0 19-9',k)
def battery(x,y,k='accent'):
 return box(x-12,y-13,24,26,k,2)+line(x-4,y-16,x+4,y-16,k)+curve(f'M{x+1} {y-8}l-6 9h6l-2 7 7-11h-6z',k)
def fleet(x,y,k='ink'):
 return curve(f'M{x-13} {y+6}v-7l4-5h17l5 5v7zM{x-9} {y-1}h17',k)+circle(x-7,y+7,2,k)+circle(x+8,y+7,2,k)
def wave(x,y,k='accent'):
 return curve(f'M{x} {y}q8 -11 15 0t15 0 15 0 15 0',k)
def tracks(x,y,k='rule'):
 return ''.join(line(x,y+j*6,x+37-j*4,y+j*6,k) for j in range(4))
def stage(x,y,w,label,k='ink'):
 return box(x,y,w,35,k,3)+txt(x+w/2,y+22,label,'node','middle')

def transport(labels):
 c=''
 c+=stage(20,67,116,labels[0])+stage(20,119,116,labels[1],'accent')
 c+=orth([(136,84),(159,84),(159,107),(187,107)])+orth([(136,136),(159,136),(159,107),(187,107)],'accent')
 c+=stage(189,89,133,labels[2])+arrow(322,105,340,105)+fleet(367,104)
 c+=curve('M350 78Q367 66 388 81M387 81l-7 0m7 0-3-7','accent')
 c+=curve('M385 127Q366 143 344 125M344 125l7 0m-7 0 3 7','accent')
 c+=txt(330,157,labels[3],'small')+orth([(367,164),(367,185),(258,185),(258,125)],'dash')
 c+=txt(311,206,labels[4],'small','middle')
 c+=arrow(393,105,432,105,'accent')+txt(446,58,labels[7],'small')
 for y,label,v,num in [(84,labels[5],19.5,'−80.5%'),(154,labels[6],73.5,'−26.5%')]:
  c+=txt(446,y,label,'label')+txt(695,y,num,'value','end')+line(446,y+13,696,y+13,'rule')
  c+=line(446,y+13,446+v*2.5,y+13,'bar')+txt(446,y+35,'0','small')+txt(696,y+35,'100','small','end')
 c+=txt(446,223,'Same carbon-neutral pathway','small')
 return c

def nexus(labels,variant):
 c=''
 extras=variant in ['NS2024','THESIS2024']
 if extras:
  outputs=[('Energy / water outcomes',labels[4]),('Cross-system effects',labels[6])]
 else:
  outputs=[('2060 median','>60% renewable primary energy'),('Resource pressure','Water efficiency · diet')]
 for i,t in enumerate(labels[:3]):
  y=67+i*56;c+=tracks(21,y-6)+txt(66,y+9,t,'label')+orth([(161,y+5),(188,y+5),(188,123),(204,123)],['ink','accent','warm'][i])
 c+=node(222,123,10)+txt(222,160,labels[3],'small','middle')
 positions=[(328,65),(309,172),(427,172),(441,65)][:4 if extras else 3]
 for i,(x,y) in enumerate(positions):
  k=['ink','accent','warm','ink'][i]
  c+=curve(f'M234 123Q{(x+232)//2} {y} {x-11} {y}',k)+node(x,y,10,k)+txt(x,y-18,labels[4+i],'small','middle')
 for (x,y),(u,v) in zip(positions,positions[1:]+positions[:1]):
  c+=curve(f'M{x} {y+9}Q{(x+u)/2} {(y+v)/2+15} {u} {v-10}','dash')
 c+=orth([(445,119),(470,119),(470,84),(494,84)],'accent')+orth([(470,119),(470,163),(494,163)],'accent')
 for i,(h,l) in enumerate(outputs):
  y=82+i*79;c+=txt(506,y,h,'label')+txt(506,y+23,l,'small')+line(506,y+36,695,y+36,'rule')
 c+=txt(18,224,'Dashed: cross-system links · Schematic','small')
 return c

def matrix(labels):
 c=''
 c+=txt(18,66,labels[0])+wave(19,92)+grid(23,122,5,4,12,11)
 for x,y in [(23,122),(47,133),(59,155),(71,144)]:c+=node(x,y,2,'accent')
 c+=txt(18,192,labels[1],'small')+orth([(103,143),(169,143),(169,113),(225,113)])
 for shift in [0,14,28]:
  c+=grid(247+shift,82-shift,8,6,26,16)
  c+=curve(f'M{247+shift} {130-shift}l26 -16 52 16 26 -32 52 16 26 16','accent')
 c+=arrow(247,180,433,180)+txt(344,204,labels[3],'label','middle')
 c+=txt(235,68,labels[2],'small')+orth([(457,119),(510,119),(510,82),(537,82)])+orth([(510,119),(510,152),(537,152)],'accent')
 c+=pylon(555,82)+battery(555,150)+txt(576,87,labels[4],'small')+txt(576,154,labels[5],'small')
 c+=txt(528,209,labels[6],'label')+txt(528,228,labels[7],'small')
 return c

def pathways(labels,variant):
 is_geo=variant in ['network','corridor','hub']
 is_unc=variant in ['ensemble','density']
 is_time=variant in ['curve','timeline','layers']
 c=''
 if is_geo:
  for j in range(3):
   y=60+49*j;k=['ink','warm','accent'][j];c+=pylon(26,y+1,k) if j==0 else (battery(27,y,k) if j==1 else fleet(26,y,k))
   c+=txt(52,y+5,labels[j],'small')+curve(f'M166 {y}Q193 {y} 210 109',k)
  for x,y in [(220,108),(270,69),(275,150),(320,112),(365,62),(370,151),(425,103)]:
   c+=node(x,y,6,'accent')
  for x,y,u,v in [(220,108,270,69),(220,108,275,150),(270,69,320,112),(275,150,320,112),(320,112,365,62),(320,112,370,151),(365,62,425,103),(370,151,425,103)]:
   c+=curve(f'M{x} {y}Q{(x+u)/2+6} {(y+v)/2-13} {u} {v}','rule')
  c+=txt(275,186,labels[3],'small','middle')+txt(366,186,labels[4],'small','middle')+arrow(433,103,506,103,'accent')
 elif is_unc:
  for j in range(3):
   y=57+54*j;k=['ink','warm','accent'][j];c+=wave(20,y,k)+txt(20,y+21,labels[j],'small')+curve(f'M146 {y+7}Q178 {y+7} 215 112',k)
  c+=node(221,112,7)
  for j in range(7):
   y=56+j*18;k=['ink','warm','accent'][j%3]
   if variant=='density':
    c+=curve(f'M233 145C{265+j*2} 145 {267+j*4} {y} {299+j*7} {y}S{368+j*4} 145 455 145',k)
   else:
    c+=curve(f'M232 112Q302 {103-j*3} 341 {y+12}T457 {y}',k)+node(457,y,2,k)
  c+=txt(218,188,labels[3],'small')+txt(468,188,labels[4],'small','end')+arrow(467,104,506,104,'accent')
 elif is_time:
  for j in range(3):
   y=61+52*j;k=['ink','warm','accent'][j];c+=txt(19,y,labels[j],'small')+wave(96,y-4,k)
  c+=orth([(163,108),(187,108),(187,116),(213,116)])
  for j in range(3):
   y=75+j*38;c+=line(218,y+12,474,y+12,'rule')
   for i in range(11):c+=line(218+25*i,y+12,218+25*i,y+17,'rule')
   c+=curve(f'M219 {y+10}q34 -20 65 -2t65 1 65 -6 47 2',['ink','accent','warm'][j])
  c+=txt(218,195,labels[3],'small')+txt(474,195,labels[4],'small','end')+arrow(478,110,506,110,'accent')
 else:
  for j in range(3):
   y=60+50*j;k=['ink','warm','accent'][j];c+=node(24,y,4,k)+txt(38,y+4,labels[j],'small')+curve(f'M168 {y}Q192 {y} 214 111',k)
  c+=node(218,111,8)
  for j,t in enumerate(labels[3:6]):
   y=59+j*48;k=['ink','warm','accent'][j];c+=orth([(226,111),(249,111),(249,y+13),(267,y+13)],k)+nlabel(269,y,135,t,k)+orth([(404,y+13),(460,y+13),(460,110),(475,110)],k)
  c+=arrow(478,110,506,110,'accent')
 for i,t in enumerate(labels[6:8]):
  y=68+55*i;c+=node(521,y,4,['ink','accent'][i])+txt(537,y+4,t,'small')+line(519,y+20,700,y+20,'rule')
 c+=txt(516,193,labels[8],'small')+txt(18,226,'Conceptual schematic · No curve or route represents measured data','small')
 return c

def svg(k,meta):
 labels=PLATES[k]
 if k=='AE2026': body=transport(labels)
 elif k=='Energy2026': body=matrix(labels)
 elif k in ('EST2026','NS2024','THESIS2024'): body=nexus(labels,k)
 else: body=pathways(labels,meta['variant'])
 desc='; '.join([meta['title'],meta['problem'],meta['method'],meta['result'],meta['note']])
 return f'<svg xmlns="http://www.w3.org/2000/svg" class="review-plate" viewBox="0 35 720 209" role="img" aria-label="{escape(desc,quote=True)}">{body}</svg>'

def main():
 assert set(DB)==set(PLATES)
 data={k:svg(k,v) for k,v in DB.items()}
 (ROOT/'_data/publication_detailed_figures.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 print(len(data), 'responsive SVG plates')
if __name__=='__main__':main()
