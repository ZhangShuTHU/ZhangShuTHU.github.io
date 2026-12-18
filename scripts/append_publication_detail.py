#!/usr/bin/env python3
"""Add paper-specific process detail while preserving original library glyph paths."""
from html import escape
from pathlib import Path
import argparse,json,re,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from technical_devices import glyph
def rows(path):
    out={}
    for line in path.read_text().splitlines():
        if not line or line.startswith('#'):continue
        key,title,*parts=line.split('|')
        out[key]=(title,[tuple(x.split(':',2)) for x in parts])
    assert len(out)==20
    return out

def layer(title,parts,w,h,ordered,key):
    # Use the site's existing ink palette and typography, without background blocks.
    h0=h-8
    dx=(w-76)/3
    def at(x,y,v,cls='muted small'):
        return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="start">{escape(v)}</text>'
    def route(x1,x2,y):
        return (f'<path d="M{x1} {y}H{x2-8}" class="muted stroke" stroke-width="1.15" opacity=".8"/>'
                f'<path d="M{x2-8} {y-3}L{x2} {y}L{x2-8} {y+3}Z" class="muted fill" opacity=".8"/>')
    s=f'<g class="paper-detail" data-paper-detail="v1"><path d="M30 {h0+12}H{w-30}" class="muted stroke" stroke-width=".8" opacity=".7"/>'
    s+=at(30,h0+38,title,'ink strong primary')
    for i,((icon,a,b),colour) in enumerate(zip(parts,['forest','bio','water'])):
        x=32+dx*i
        s+=glyph(icon,colour,32,x=x+20,y=h0+75)
        s+=at(x+45,h0+73,a,f'{colour} strong primary')
        s+=at(x+45,h0+97,b,'muted small minor')
        if ordered and i<2:
            if key=="ICAE2020" and i==0:
                s+=f'<path d="M{x+dx-42} {h0+72}h14m-7-7v14" class="muted stroke" stroke-width="1.25"/>'
            else:s+=route(x+dx-52,x+dx-14,h0+72)
    return s+'</g>'

def augment(svg,t,seq,k):
    match=re.search(r'view[Bb]ox="0 0 (\d+) (\d+)"',svg)
    if not match:raise ValueError('Missing viewBox')
    w,current_height=map(int,match.groups())
    h=current_height
    if 'data-paper-detail=' in svg:
        h-=123
        svg,n=re.subn(r'<g class="paper-detail" data-paper-detail="v1">.*?</g>', '', svg, count=1, flags=re.S)
        if n!=1:raise ValueError('Unrecognized detail layer')
    svg=svg[:match.start(2)]+str(h+123)+svg[match.end(2):]
    # Native SVG dimensions agree with the viewBox; theme images remain responsive.
    svg=re.sub(r'^(<svg[^>]*?)height="'+str(current_height)+r'"',lambda m:m[1]+f'height="{h+123}"',svg,count=1)
    stop=svg.rindex('</svg>')
    return svg[:stop]+layer(t,seq,w,h,k not in {"EST2021","EFC2022","RSER2022","Engineering2022","NS2024","THESIS2024","NC2022","Energy2026","CCR2026"},k)+svg[stop:]

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=root/'scripts/publication_detail_layers.tsv')
    p.add_argument('--inline',type=Path,required=True);p.add_argument('--standalone',type=Path,required=True)
    p.add_argument('--out-inline',type=Path,required=True);p.add_argument('--out-standalone',type=Path,required=True)
    a=p.parse_args();d=rows(a.data)
    f=json.loads(a.inline.read_text());o={k:augment(v,*d[k],k) for k,v in f.items()}
    a.out_inline.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
    a.out_standalone.mkdir(parents=True,exist_ok=True)
    for path in a.standalone.glob('*-method-*.svg'):
        k=path.name.split('-method-')[0]
        (a.out_standalone/path.name).write_text(augment(path.read_text(),*d[k],k))
if __name__=='__main__':main()
