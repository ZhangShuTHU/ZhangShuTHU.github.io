#!/usr/bin/env python3
"""Regenerate technical glyph groups in the three finished bespoke diagrams."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from technical_devices import *

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
DICT = {
    'AE2026': {'142 177': mobility(), '442 161': vehicle(), '705 126': retirement(),
               '713 394': coil(), '450 394': battery_materials(), '142 394': refined_plant()},
    'NC2026': {'441 155': turbine(), '598 155': solar(), '746 155': refined_plant(),
               '438 455': battery(), '611 455': vehicle(), '767 455': home('water')},
    'EST2026': {'516 116': forest_stand(), '633 118': land_plot(), '815 324': model(),
                '582 565': hydrology(), '741 452': grp(0,0,.35,lattice_pylon('muted')),
                '815 452': grp(0,0,.35,refined_plant('muted')), '891 452': grp(0,0,.36,meter('muted'))},
}
def draw(src,dst,paper,theme):
    root = ET.parse(src).getroot()
    style = root.find('{'+NS+'}style')
    style.text = style.text.split('/* technical surfaces */')[0] + '/* technical surfaces */' + SURFACES + (
        ':root{--technical-paper:#172724}' if theme == 'dark' else ':root{--technical-paper:#f6faf9}')
    seen=set()
    for node in root.findall('{'+NS+'}g'):
        m=re.match(r'translate\(([^)]+)\)', node.get('transform',''))
        if m and m[1] in DICT[paper]:
            x=m[1]; seen.add(x); node.attrib.pop('data-technical',None)
            node.set('data-technical','true')
            svg=ET.fromstring(f'<g xmlns="{NS}">'+DICT[paper][x]+'</g>')
            node[:] = list(svg)
    assert seen == set(DICT[paper])
    for node in root.findall('{'+NS+'}text'):
        if paper == 'AE2026' and node.text == 'Retirements':
            node.text='Fleet retirements'
        if paper == 'EST2026' and node.text == '↓ reliance on carbon removal':
            node.text='Less carbon removal'
        if paper == 'EST2026' and node.text == 'Power and industry water demand':
            node.set('x','665')
            node.set('y','501')
    if paper == 'NC2026':
        # Draw ports instead of a double rail with unexplained markers.
        for node in list(root):
            x=node.get('cx')
            if node.tag.endswith('circle') and x in {'379','442','599','747','843'} and node.get('cy') in {'299','305'}:
                root.remove(node)
    if paper == 'NC2026':
        changes = {
            'M763 534L763 568L611 568L611.0 543.0': 'M448 542V570H769V542',
            'M843 299L910.0 299.0': 'M848 299L910 299',
        }
        for node in list(root):
            d = node.get('d','')
            if d.startswith('M611.00 533.00L614.83 541.14'):
                root.remove(node)
                continue
            if d.startswith('M920.00 299.00L911.86'):
                root.remove(node)
                continue
            if d in changes:
                node.set('d',changes[d])
                if d.startswith('M843'): node.set('class','bio stroke dash')
            if node.text == 'Shift demand to lower-cost hours':
                node.text = 'Flexibility constraints · charging and load shifts'
            if node.text == 'Solid: operating flows   ·   Dashed: investment and scheduling links':
                node.text = 'Solid: hourly operating flows   ·   Dashed: model links and scenario comparison'
    ET.ElementTree(root).write(dst,encoding='unicode')
if __name__=='__main__':
    src=Path(sys.argv[1]); dest=Path(sys.argv[2]); dest.mkdir(parents=True,exist_ok=True)
    for key in DICT:
        for mode in ('light','dark'):
            name=f'{key}-method-{mode}.svg'
            draw(src/name,dest/name,key,mode)
