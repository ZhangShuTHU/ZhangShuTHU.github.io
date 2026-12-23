#!/usr/bin/env python3
"""Render the English narrated research films and aligned EN/ZH WebVTT.
Requires Python, Pillow, NumPy, Playwright + Chromium, FFmpeg, and kokoro-onnx.
Kokoro weights/voices are local inputs and are not stored in the repository.
"""
import argparse, hashlib, json, os, re, subprocess, textwrap, time, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parents[1]
W,H=1280,720
PAPER='#f6f8f8'; NAVY='#10292c'; DIM='#577071'; EDGE='#d7e1e0'
CHAPTERS=('Research question','Research method','Key findings','Discussion and application')
PALETTES=(('#077366','#e1efea'),('#435b97','#e6ebf7'),('#925610','#f5eadd'),('#4a4e74','#eeebf5'))
FONTS=Path('/usr/share/fonts/truetype/dejavu')
WORK_ROOT=Path(os.environ.get('PUBLICATION_FILM_WORK', ROOT/'work'))
FIG_DIR=WORK_ROOT/'figures'
ICON_DIR=WORK_ROOT/'icons'
WORK=WORK_ROOT/'production'
OUT=ROOT/'assets/media/publications'
NOTES=ROOT/'scripts/publication_film_scripts.tsv'

def parse(path):
    papers={}; k=None
    for l in path.read_text().splitlines():
        if not l or l.startswith('#'):continue
        if l.startswith('@'):
            k,title,cite=l[1:].split('|');papers[k]={'title':title,'cite':cite,'chapters':[]};continue
        name,p,q,en,zh=l.split('|')
        assert len(en.split('~'))==len(zh.split('~'))==2,k
        papers[k]['chapters'].append({'name':name,'labels':[p,q],'en':en.split('~'),'zh':zh.split('~')})
    assert papers and all(len(v['chapters'])==4 for v in papers.values())
    return papers

def ff(*args):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,args)],check=True)

def prepare_figures(inline,standalone,css,chromium):
    from playwright.sync_api import sync_playwright
    FIG_DIR.mkdir(parents=True,exist_ok=True)
    ICON_DIR.mkdir(parents=True,exist_ok=True)
    css=css.read_text()
    figs=json.loads(inline.read_text())
    for f in standalone.glob('*-method-light.svg'):
        figs[f.name.split('-method-')[0]]=f.read_text()
    assert len(figs)==20
    import base64
    fs=base64.b64encode((FONTS/'DejaVuSans.ttf').read_bytes()).decode()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=str(chromium),args=['--no-sandbox','--disable-dev-shm-usage'])
        pg=b.new_page(viewport={'width':1340,'height':1024},device_scale_factor=1.4)
        pg.set_content('<svg width="100" height="100"><text x="10" y="25">font warmup</text></svg>')
        for key,svg in figs.items():
            font=f'@font-face{{font-family:FilmSans;src:url(data:font/ttf;base64,{fs})}}body > svg{{display:block;width:1300px;height:auto}}svg text{{font-family:FilmSans,Arial,sans-serif!important}}'
            markup=f'<html data-theme="light"><style>{css}{font}body{{margin:0}}</style>{svg}</html>'
            for _ in range(3):
                pg.set_content(markup)
                pg.evaluate('document.fonts.ready')
                pg.evaluate('new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')
                if pg.locator('body > svg text').first.evaluate('x=>x.getBBox().width>0'):
                    break
            assert pg.locator('body > svg text').first.evaluate('x=>x.getBBox().width>0'),key
            pg.locator('body > svg').screenshot(path=FIG_DIR/f'{key}.png',omit_background=True)
        from technical_devices import ICONS,glyph
        pg.set_viewport_size({"width":256,"height":256})
        for name in ICONS:
            svg=glyph(name,"ink",64,32,32)
            pg.set_content('<style>body{margin:0;color:#435b97}svg{display:block}</style>'+svg)
            pg.locator('body > svg').screenshot(path=ICON_DIR/f'{name}.png',omit_background=True)


def font(n,bold=False):
    return ImageFont.truetype(str(FONTS/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),n)
def fitlines(d,s,width,n,bold=False,lim=2):
    for size in range(n,13,-1):
        f=font(size,bold); lines=[]; row=''
        for w in s.split():
            r=(row+' '+w).strip()
            if row and d.textlength(r,font=f)>width:lines.append(row);row=w
            else:row=r
        if row:lines.append(row)
        if len(lines)<=lim and all(d.textlength(l,font=f)<=width for l in lines):return f,lines
    raise ValueError(s)

def label(d,s,x,y,width,n=22,color=NAVY,bold=False,lim=2):
    f,ls=fitlines(d,s,width,n,bold,lim)
    for i,l in enumerate(ls):d.text((x,y+i*(f.size+6)),l,font=f,fill=color)
    return y+len(ls)*(f.size+6)

def pill(d,s,x,y,w,ink,tint,active):
    d.rounded_rectangle((x,y,x+w,y+66),radius=12,fill=tint if active else PAPER,outline=None if active else EDGE,width=1)
    label(d,s,x+18,y+18,w-36,20,ink if active else DIM,True,1)

def fig_panel(im,fig,x,y,w,h,focus=None):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x,y,x+w,y+h),radius=16,fill='white',outline=EDGE,width=1)
    rgb=fig.copy()
    # Any crop is a visual spotlight only; the uncropped view is displayed in the methods chapter.
    if focus is not None:
        L,T,R,B=focus
        F,G=rgb.size; rgb=rgb.crop((int(L*F),int(T*G),int(R*F),int(B*G)))
    sc=ImageOps.contain(rgb,(w-36,h-38),Image.Resampling.LANCZOS)
    xy=(int(x+(w-sc.width)/2),int(y+(h-sc.height)/2))
    im.paste(sc,xy,sc if sc.mode=='RGBA' else None)

def card(key,obj,ch,beat,fig):
    """One editorial composition per scene rather than a grid of UI cards."""
    ink,tint=PALETTES[ch]
    c=obj['chapters'][ch]
    im=Image.new('RGB',(W,H),'#f4f7f4')
    d=ImageDraw.Draw(im)
    text='#1c3334'; secondary='#516363'; rule='#c4d0cb'
    d.text((51,35),obj['cite'],font=font(18),fill=secondary)
    d.text((1226,35),f'{ch+1:02d} / 04',font=font(18,True),fill=ink,anchor='ra')
    d.line((52,67,1228,67),fill=rule,width=1)
    d.text((52,89),('The research question','How the study works','What the study found','Implications and limits')[ch],font=font(19,True),fill=ink)

    def artwork(x,y,w,h):
        plate=ImageOps.contain(fig,(w,h),Image.Resampling.LANCZOS)
        im.paste(plate,(x+(w-plate.width)//2,y+(h-plate.height)//2),plate)

    if ch in (0,3):
        end=label(d,c['name'],52,128,450,43,text,True,3)
        for n,msg in enumerate(c['labels'][:beat+1]):
            y=max(348,end+28)+n*96
            d.line((54,y+7,77,y+7),fill=ink,width=3)
            label(d,msg,94,y-2,400,25,text,n==beat,2)
        artwork(499,123,729,447)
    elif ch==1:
        label(d,c['name'],52,124,1160,36,text,True,2)
        from append_publication_detail import rows as mechanism_rows
        method,parts=mechanism_rows(ROOT/'scripts/publication_detail_layers.tsv')[key]
        label(d,method,54,222,1150,21,secondary,False,1)
        d.line((54,269,1226,269),fill=rule,width=1)
        for idx,(icon,heading,qualifier) in enumerate(parts):
            x=54+idx*400
            if idx:d.line((x-22,287,x-22,518),fill=rule,width=1)
            glyph_img=Image.open(ICON_DIR/f'{icon}.png').convert('RGBA')
            glyph_img=ImageOps.contain(glyph_img,(86,86),Image.Resampling.LANCZOS)
            im.paste(glyph_img,(x,293),glyph_img)
            y=label(d,heading,x,404,340,30,ink,True,2)
            label(d,qualifier,x,y+3,340,20,secondary,False,2)
        d.rectangle((54,567,78,570),fill=ink)
        label(d,c['labels'][beat],94,551,1120,27,text,True,2)
    else:
        label(d,c['name'],52,124,1160,38,text,True,2)
        artwork(45,219,758,386)
        d.line((828,233,828,572),fill=rule,width=1)
        for n,msg in enumerate(c['labels'][:beat+1]):
            y=278+n*127
            d.text((854,y),f'0{n+1}',font=font(17,True),fill=ink)
            label(d,msg,906,y-5,315,29,text,True,3)
    # A quiet chapter index. No animation or decorative panel competes with the evidence.
    for i,l in enumerate(('Question','Method','Findings','Application')):
        x=53+i*295
        d.line((x,641,x+274,641),fill=ink if i==ch else rule,width=3 if i==ch else 1)
        d.text((x,654),l,font=font(16,i==ch),fill=ink if i==ch else secondary)
    return im


SPOKEN={
 'CO₂':'carbon dioxide','CCUS':'C C U S','TIMES–30PE':'TIMES thirty P E','CN60':'C N sixty',
 'China TIMES':'China TIMES','HELM':'H E L M','ISO':'I S O','GCAM':'G CAM',
 'GLOBIOM–G4M':'GLOBIOM G four M','CWatM':'C Wat M','PCBs':'P C Bs',
}
def spoken(s):
    for a,b in SPOKEN.items():s=s.replace(a,b)
    return s.replace('–','-').replace('  ',' ')

def stamp(t):
    ms=round(t*1000); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
def cue_parts(s,lang):
    if lang=='en':
        sentences=re.split(r'(?<=[.!?;])\s+',s)
        out=[]
        for sent in sentences:
            lines=textwrap.wrap(sent,width=42,break_long_words=False,break_on_hyphens=False)
            for i in range(0,len(lines),2):
                out.append('\n'.join(lines[i:i+2]))
        return out
    parts=[p for p in re.split(r'(?<=[。！？；，])',s) if p]
    out=[]; row=''
    for p in parts:
        if row and len(row+p)>38:out.append(row);row=''
        row+=p
    if row:out.append(row)
    def wrap(s):
        if len(s)<=24:return s
        want=min(23,len(s)//2+2)
        protected=set()
        for m in re.finditer(r'\d+(?:[,.]\d+)*(?:\s*(?:%|％|亿吨|万吨|吉瓦|吉吨|公里|年))?',s):
            protected.update(range(m.start()+1,m.end()))
        allowed=[i for i in range(max(1,len(s)-24),min(25,len(s))) if i not in protected and s[i] not in '，。；！？、）%％.']
        split=min(allowed,key=lambda k:abs(k-want)) if allowed else want
        return s[:split]+'\n'+s[split:]
    return [wrap(p) for p in out]

def caption_cues(s,start,stop,lang):
    parts=cue_parts(s,lang); n=sum(len(p) for p in parts); t=start; out=[]
    for i,p in enumerate(parts):
        end=stop if i+1==len(parts) else t+(stop-start)*len(p)/n
        out.append(f'{stamp(t)} --> {stamp(end)}\n{p}\n');t=end
    return out

def output_audio(key,item,model,voice):
    d=WORK/key;d.mkdir(parents=True,exist_ok=True)
    clips=[];rate=24000; t=0.; caps={'en':[],'zh':[]}; timings=[]; chapter=[]
    for i,c in enumerate(item['chapters']):
        st=t
        for j,en in enumerate(c['en']):
            a=d/f'voice-{i}-{j}.npy'
            if a.exists():y=np.load(a)
            else:
                y,sr=model.create(spoken(en),voice=voice,speed=.99,lang='en-us')
                assert sr==rate and len(y)/rate>4 and np.max(np.abs(y))>.03
                np.save(a,y)
            # Narration has natural punctuation. The short editorial pause marks a scene change.
            head=0.24 if j==0 else .11; tail=.67 if j==1 else .17
            clips.append(np.concatenate([np.zeros(round(head*rate)), y, np.zeros(round(tail*rate))]))
            stop=t+len(clips[-1])/rate
            for l in caps:caps[l]+=caption_cues(c[l][j],t+head,stop-tail,l)
            timings.append(stop-t);t=stop
        chapter.append(f'{stamp(st)} --> {stamp(t)}\n{CHAPTERS[i]}: {c["name"]}\n')
    for l,v in caps.items():(OUT/f'{key}.{l}.vtt').write_text('WEBVTT\n\n'+'\n'.join(v))
    (OUT/f'{key}.chapters.vtt').write_text('WEBVTT\n\n'+'\n'.join(chapter))
    buf=np.concatenate(clips)
    with wave.open(str(d/'voice.wav'),'wb') as f:
        f.setparams((1,2,rate,0,'NONE','NONE'));f.writeframes((np.clip(buf,-1,1)*32767).astype('<i2').tobytes())
    (d/'timing.json').write_text(json.dumps(timings))
    return timings

def output_video(key,item,timings):
    d=WORK/key; fig=Image.open(FIG_DIR/f'{key}.png').convert('RGBA'); timeline=[]
    previous=None
    for idx,dt in enumerate(timings):
        c=card(key,item,idx//2,idx%2,fig)
        frame=d/f'card-{idx}.png'; c.save(frame)
        clip=d/f'card-{idx}.mp4'; n=max(1,round(dt*24))
        # Eight pitch-neutral motion frames: ease between chapter/cue layouts,
        # then hold stable for reading. No extra transitions alter audio timing.
        m=min(8,n)
        if previous is None:previous=Image.new('RGB',c.size,PAPER)
        frames=b"".join(Image.blend(previous,c,1-(1-(j+1)/m)**3).tobytes() for j in range(m))
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
                        '-video_size',f'{W}x{H}','-framerate','24','-i','-','-vf',f'tpad=stop_mode=clone:stop={n-m}',
                        '-frames:v',str(n),'-an','-pix_fmt','yuv420p','-c:v','libx264','-threads','2','-preset','veryfast',
                        '-tune','stillimage','-crf','25',str(clip)],input=frames,check=True)
        timeline.append(f"file '{clip.resolve()}'")
        previous=c
    concat=d/'concat.txt';concat.write_text('\n'.join(timeline)+'\n')
    ff('-f','concat','-safe','0','-i',concat,'-i',d/'voice.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','48k','-af','highpass=f=70,loudnorm=I=-17:TP=-3:LRA=8,aresample=48000,volume=-2dB','-shortest','-movflags','+faststart',OUT/f'{key}.mp4')
    Image.open(d/'card-0.png').save(OUT/f'{key}.poster.webp',quality=81,method=6)
    return key,round(sum(timings),1),(OUT/f'{key}.mp4').stat().st_size

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--script',type=Path,default=NOTES)
    p.add_argument('--model',type=Path,required=True);p.add_argument('--voices',type=Path,required=True)
    p.add_argument('--voice',default='af_heart');p.add_argument('--chromium',type=Path)
    p.add_argument('--inline',type=Path,default=ROOT/'_data/publication_detailed_figures.json')
    p.add_argument('--standalone',type=Path,default=ROOT/'assets/img/research-abstracts')
    p.add_argument('--css',type=Path,default=ROOT/'assets/css/publication-media.css')
    p.add_argument('--figures-only',action='store_true');p.add_argument('--cached-captions',action='store_true');p.add_argument('--only',nargs='*');p.add_argument('--audio-only',action='store_true');p.add_argument('--video-only',action='store_true')
    a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True);WORK.mkdir(parents=True,exist_ok=True)
    data=parse(a.script);keys=a.only or [k for k in data if k != 'NCC2027']
    if 'NCC2027' in keys: p.error('NCC2027 uses scripts/produce-ncc2027-film.py')
    if a.chromium:prepare_figures(a.inline,a.standalone,a.css,a.chromium)
    if a.figures_only:return
    if a.cached_captions:
        for key in keys:
            assert len(list((WORK/key).glob('voice-*.npy')))==8,key
            output_audio(key,data[key],None,a.voice)
        return
    if not a.video_only:
        from kokoro_onnx import Kokoro
        import onnxruntime as ort
        opt=ort.SessionOptions()
        opt.intra_op_num_threads=2
        opt.inter_op_num_threads=1
        opt.add_session_config_entry("session.intra_op.allow_spinning","0")
        model=Kokoro.from_session(ort.InferenceSession(str(a.model),sess_options=opt,providers=["CPUExecutionProvider"]),str(a.voices))
        for key in keys:
            start=time.monotonic();timing=output_audio(key,data[key],model,a.voice)
            print('audio',key,round(sum(timing),1),round(time.monotonic()-start,1),flush=True)
    if not a.audio_only:
        with ThreadPoolExecutor(3) as ex:
            for r in ex.map(lambda k:output_video(k,data[k],json.loads((WORK/k/'timing.json').read_text())),keys):
                print('video',*r,flush=True)

if __name__=='__main__':main()
