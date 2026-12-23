#!/usr/bin/env python3
"""Check final video streams, chapter/caption timing, and build public transcripts."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import importlib.util
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('film',root/'scripts/produce-film-series.py');film=importlib.util.module_from_spec(spec);spec.loader.exec_module(film)
clips=root/'assets/media/publications'
input_path=root/'_data/publication_media.json'
media=json.loads(input_path.read_text(encoding="utf-8"))
source=film.parse(root/'scripts/publication_film_scripts.tsv')
assert set(media)==set(source)
def seconds(t):
    h,m,s=t.split(':');return int(h)*3600+int(m)*60+float(s)
def check(key):
    p=clips/(key+'.mp4')
    o=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,channels:format=duration,size','-of','json',p]))
    streams=o['streams']
    assert len(streams)==2 and streams[0]['codec_name']=='h264' and (streams[0]['width'],streams[0]['height'])==(1280,720) and streams[1]['codec_name']=='aac',key
    d=float(o['format']['duration']);assert 65<=d<=150,(key,d)
    buckets=[]
    for lang in ('en','zh','chapters'):
        track=(clips/f'{key}.{lang}.vtt').read_text(encoding="utf-8")
        items=re.findall(r'^([\d:.]+) --> ([\d:.]+)(?: line:0%)?\n([^\n]+(?:\n[^\n]+)*)',track,re.MULTILINE)
        assert len(items)==track.count(' --> '),(key,lang,"Unrecognized cue")
        assert len(items)==4 if lang=='chapters' else len(items)>=8,(key,lang,len(items))
        latest=0
        for st,ed,s in items:
            a,b=seconds(st),seconds(ed)
            assert 0<=latest<=a<b<=d+.25,(key,lang,latest,a,b,d)
            latest=b
            if lang!='chapters':assert len(s.splitlines())<=2,(key,lang,s)
        buckets.append(len(items))
    # Decode all exported samples, not only the container metadata.
    subprocess.run(['ffmpeg','-v','error','-threads','1','-i',p,'-map','0:v','-map','0:a','-f','null','-'],check=True)
    v=media[key];v['title']=source[key]['title'];v['duration']=f'{int(d+.5)//60}:{int(d+.5)%60:02d}'
    v['film_version']=hashlib.sha256(p.read_bytes()).hexdigest()[:12]
    v['scenes']=[{"chapter":c['name'],"en":" ".join(c['en']),"zh":"".join(c['zh'])} for c in source[key]['chapters']]
    return (key,round(d,2),int(o['format']['size']),buckets)
with ThreadPoolExecutor(4) as pool: rows=list(pool.map(check,source))
if '--check' in sys.argv:
    assert media==json.loads(input_path.read_text(encoding="utf-8")), "Film metadata out of date"
else:
    input_path.write_text(json.dumps(media,indent=2,ensure_ascii=False)+'\n',encoding="utf-8")
    (root/'work').mkdir(exist_ok=True)
    (root/'work/qa-report.json').write_text(json.dumps(rows,indent=2)+'\n')
print(f'All {len(rows)} decoded. Duration:',min(r[1] for r in rows),'to',max(r[1] for r in rows),'seconds. Media bytes:',sum(r[2] for r in rows))
