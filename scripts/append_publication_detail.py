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
    """Set the research-specific inset on a transparent rail; retain upstream icon geometry."""
    from textwrap import wrap
    dx=(w-64)/3
    top=h+4
    def at(x,y,v,cls='muted small'):
        return f'<text x="{x:g}" y="{y:g}" class="{cls}" text-anchor="start">{escape(v)}</text>'
    def route(x1,x2,y,kind='muted'):
        return (f'<path d="M{x1:g} {y:g}H{x2-7:g}" class="{kind} stroke" stroke-width="1.1" opacity=".86"/>'
                f'<path d="M{x2-7:g} {y-3:g}L{x2:g} {y:g}L{x2-7:g} {y+3:g}Z" class="{kind} fill" opacity=".86"/>')
    s=f'<g class="paper-detail" data-paper-detail="v2"><path d="M30 {top}H{w-30}" class="muted stroke" stroke-width=".8" opacity=".65"/>'
    s+=at(30,top+29,title,'ink strong primary')
    for i,((icon,a,b),colour) in enumerate(zip(parts,['forest','bio','water'])):
        x=32+dx*i
        s+=glyph(icon,colour,42,x=x+22,y=top+80)
        y=top+68
        for row in wrap(a,width=28,break_long_words=False,break_on_hyphens=False):
            s+=at(x+54,y,row,f'{colour} strong primary');y+=19
        for row in wrap(b,width=33,break_long_words=False,break_on_hyphens=False):
            s+=at(x+54,y+3,row,'muted small minor');y+=17
        if i<2:
            boundary=x+dx
            if key=="ICAE2020" and i==0:
                s+=f'<path d="M{boundary-20:g} {top+111:g}h12m-6-6v12" class="muted stroke" stroke-width="1.25"/>'
            elif ordered:s+=route(boundary-34,boundary-5,top+117)
            else:s+=f'<path d="M{boundary-12:g} {top+58:g}v49" class="muted stroke" stroke-width=".8" opacity=".5"/>'
    return s+'</g>'

def augment(svg,t,seq,k):
    match=re.search(r'view[Bb]ox="0 0 (\d+) (\d+)"',svg)
    if not match:raise ValueError('Missing viewBox')
    w,current_height=map(int,match.groups())
    h=current_height
    if 'data-paper-detail=' in svg:
        h-=154 if 'data-paper-detail="v2"' in svg else 123
        svg,n=re.subn(r'<g class="paper-detail" data-paper-detail="v[12]">.*?</g>', '', svg, count=1, flags=re.S)
        if n!=1:raise ValueError('Unrecognized detail layer')
    svg=svg[:match.start(2)]+str(h+154)+svg[match.end(2):]
    # Native SVG dimensions agree with the viewBox; theme images remain responsive.
    svg=re.sub(r'^(<svg[^>]*?)height="'+str(current_height)+r'"',lambda m:m[1]+f'height="{h+154}"',svg,count=1)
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
