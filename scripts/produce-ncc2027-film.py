#!/usr/bin/env python3
"""Render topic-specific NCC2027 footage and aligned bilingual caption tracks."""
from pathlib import Path
import json, subprocess, math, wave, hashlib, textwrap, os
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
import onnxruntime as ort
REPO=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('NCC2027_MEDIA_WORK', REPO/'work/ncc2027'))
OUT=ROOT/'media';WORK=ROOT/'film-work';WORK.mkdir(parents=True,exist_ok=True)
(ROOT/'qa').mkdir(exist_ok=True)
W,H=1280,720; fps=24
BG='#f8faf8'; INK='#20373e'; MUTED='#62757b'; GRID='#c7d4d3'
TEAL='#217969'; BLUE='#4468a4'; GOLD='#a26b29'; PURPLE='#8063a8'; GREY='#78878a'; RED='#ad5744'
C=[TEAL,BLUE,GOLD,GREY]
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(size,b=False):return ImageFont.truetype(BOLD if b else FONT,size)
def title(d,txt,x=64,y=92,size=36,col=INK,anchor=None):d.text((x,y),txt,font=f(size,True),fill=col,anchor=anchor)
def txt(d,txt,x,y,size=22,col=MUTED,b=False,anchor=None):d.text((x,y),txt,font=f(size,b),fill=col,anchor=anchor)
def line(d,xy,col=GRID,w=2):d.line(xy,fill=col,width=w,joint='curve')
def rr(d,x,y,w,h,col,outline=None,r=8):d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=col,outline=outline,width=2)
def arrow(d,x,y,xx,yy,col=TEAL):
    line(d,[(x,y),(xx,yy)],col,3)
    a=math.atan2(yy-y,xx-x);d.polygon([(xx,yy),(xx-13*math.cos(a-.45),yy-13*math.sin(a-.45)),(xx-13*math.cos(a+.45),yy-13*math.sin(a+.45))],fill=col)
def base(scene):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    txt(d,'Nature Climate Change  |  Research film',64,31,19,MUTED,True)
    txt(d,f'{scene//2+1:02} / 04',1216,31,19,MUTED,True,'ra')
    line(d,[(64,64),(1216,64)],GRID,1)
    for j,l in enumerate(['Question','Method','Findings','Discussion']):
        x=64+j*290;col=[TEAL,BLUE,GOLD,PURPLE][j]
        line(d,[(x,674),(x+270,674)],col if scene//2==j else GRID,4)
        txt(d,l,x,688,17,col if scene//2==j else MUTED,scene//2==j)
    return im,d
figure=OUT/'NCC2027-mechanism-light.svg'
if not figure.exists():subprocess.run(['python',str(REPO/'scripts/draw-ncc2027-toc.py')],check=True)
subprocess.run(['inkscape',str(figure),'--export-type=png',f'--export-filename={ROOT}/qa/light.png'],check=True)
fig=Image.open(ROOT/'qa/light.png').convert('RGBA')
def crop(im,box,x,y,w,h):
    raw=fig.crop(box); raw.thumbnail((w,h),Image.Resampling.LANCZOS)
    im.paste(raw,(int(x+(w-raw.width)/2),int(y+(h-raw.height)/2)),raw)
def bars(d,x,y,w,labels,values,colors,maxval,unit,step=63,progress=1):
    for i,(lab,val,col) in enumerate(zip(labels,values,colors)):
        yy=y+i*step;txt(d,lab,x,yy,22,col,True); bx=x+245;bw=w-340
        rr(d,bx,yy+3,bw,21,'#e0e8e6',r=4)
        rr(d,bx,yy+3,max(2,bw*val/maxval*progress),21,col,r=4)
        txt(d,f'{val:g}{unit}',x+w,yy,22,col,True,'ra')
def make(scene,progress=1):
    im,d=base(scene)
    if scene==0:
        title(d,'One carbon budget, different futures')
        title(d,'400 Gt CO₂',70,190,60,TEAL)
        txt(d,'Cumulative net emissions · 2020–2100',72,268,22)
        # simple, precise schematic trajectories; no numerical simulated data implied
        x0,y0=555,465; x1=1175
        line(d,[(x0,197),(x0,560)],MUTED,2);line(d,[(x0,y0),(x1,y0)],MUTED,2)
        txt(d,'Net CO₂ emissions',555,165,22);txt(d,'0',546,y0,19,MUTED,False,'ra')
        for c,pts in [(TEAL,[(0,.82),(.08,.86),(.20,.55),(.35,0),(.55,0),(1,0)]),(BLUE,[(0,.82),(.10,.90),(.25,.80),(.40,.13),(.48,0),(.65,-.12),(1,-.22)]),(GOLD,[(0,.82),(.13,.94),(.27,.86),(.45,.30),(.53,0),(.76,-.24),(1,-.38)])]:
            drawpts=[]
            for t,v in pts:
                if t<=progress:drawpts.append((int(x0+t*(x1-x0)),int(y0-v*280)))
            for (t0,v0),(t1,v1) in zip(pts,pts[1:]):
                if t0<progress<t1:
                    v=v0+(v1-v0)*(progress-t0)/(t1-t0);drawpts.append((int(x0+progress*(x1-x0)),int(y0-v*280)));break
            if len(drawpts)>1:line(d,drawpts,c,5)
        txt(d,'2020',x0,572,20);txt(d,'2100',x1,572,20,MUTED,False,'ra')
        for i,(s,c) in enumerate([('Front-loaded',TEAL),('Intermediate',BLUE),('Delayed',GOLD)]):
            line(d,[(72,356+i*57),(104,356+i*57)],c,5);txt(d,s,118,339+i*57,27,c,True)
        txt(d,'Illustrative timing profiles',x0,612,18)
    elif scene==1:
        title(d,'Changing pace changes the burden')
        txt(d,'Representative pathways approach net zero at different times',64,147,22)
        x0,x1=380,1178
        for year in [2020,2040,2060,2080,2100]:
            x=x0+(year-2020)/80*(x1-x0);line(d,[(x,215),(x,520)],GRID,1);txt(d,str(year),x,526,18,MUTED,False,'ma')
        for k,(label,peak,zero,col,end) in enumerate([('Climate-prioritized',2023,2049,TEAL,'No net negative'),('Multi-balanced',2027,2050,BLUE,'≈ −6 Gt CO₂'),('Affordability',2029,2055,GOLD,'−13.6 Gt CO₂')]):
            y=260+k*105;txt(d,label,64,y-14,21,col,True);xpeak=x0+(peak-2020)/80*(x1-x0);xz=x0+(zero-2020)/80*(x1-x0)
            line(d,[(x0,y),(xpeak,y)],col,4);line(d,[(xpeak,y),(xpeak+(xz-xpeak)*progress,y)],col,10);line(d,[(xz,y),(xz+(x1-xz)*progress,y)],col,3)
            for x in ([xpeak,xz] if progress>.95 else [xpeak]):d.ellipse((x-7,y-7,x+7,y+7),fill=col)
            txt(d,str(peak),xpeak,y-39,19,col,True,'ma');txt(d,str(zero),xz,y-39,19,col,True,'ma');txt(d,end,x1,y-38,19,col,True,'ra')
        txt(d,'Peak year',64,581,22,MUTED);txt(d,'Approach to net zero',335,581,22,MUTED);txt(d,'2100 net emissions',1178,581,22,MUTED,False,'ra')
    elif scene==2:
        title(d,'Adaptive exploration, not a single least-cost path')
        txt(d,'Numerical modules remain deterministic; the agent coordinates their execution.',64,150,20)
        # Two deterministic search strategies; direct graphical data rather than a small duplicate figure.
        crop(im,(444,58,1048,265),258,185,760,256)
        title(d,'350',68,452,53,BLUE);txt(d,'Uniform sampling',68,516,22,BLUE,True)
        title(d,'+ 82',413,452,53,PURPLE);txt(d,'Bayesian optimization',413,516,22,PURPLE,True)
        arrow(d,775,487,875,487,TEAL)
        title(d,'432',916,444,68,TEAL);txt(d,'Converged pathways',916,524,22,TEAL,True)
        txt(d,'GCAM returns all 24 indicators to guide additional evaluations.',64,613,20,INK)
    elif scene==3:
        title(d,'The model resolves coupled systems')
        txt(d,'GCAM 8.2 · SSP2 · 32 regions · five-year equilibrium steps',64,146,23)
        crop(im,(448,291,1048,626),70,206,670,402)
        title(d,'24',812,221,75,PURPLE);txt(d,'Indicators',812,304,28,PURPLE,True)
        title(d,'12',812,367,75,BLUE);txt(d,'Sustainable Development Goals',812,451,23,BLUE,True)
        txt(d,'SDG outcomes feed back to the search.',812,528,19,MUTED)
    elif scene==4:
        title(d,'The same budget is not development-equivalent')
        txt(d,'Three representative pathways and the carbon-tax benchmark',64,147,21)
        labs=['Climate','Multi-balanced','Affordability','Carbon-tax']
        title(d,'Warming overshoot',64,205,27,INK);txt(d,'°C·yr above 1.5 °C',64,242,18)
        # compact comparisons separate metrics
        for i,(lab,v,c) in enumerate(zip(labs,[10.1,14.7,17.1,12.55],C)):
            yy=286+i*69;txt(d,lab,64,yy,19,c,True);rr(d,240,yy+2,240,19,'#e0e8e6',r=3);rr(d,240,yy+2,max(1,240*v/18*progress),19,c,r=3);txt(d,f'{v:g}',590,yy,21,c,True,'ra')
        line(d,[(626,214),(626,578)],GRID,1)
        title(d,'Mitigation cost',660,205,27,INK);txt(d,'% of global GDP · 2020–2100',660,242,18)
        for i,(lab,v,c) in enumerate(zip(labs,[4.13,3.21,2.69,3.09],C)):
            yy=286+i*69;txt(d,lab,660,yy,19,c,True);rr(d,836,yy+2,240,19,'#e0e8e6',r=3);rr(d,836,yy+2,max(1,240*v/4.5*progress),19,c,r=3);txt(d,f'{v:.2f}',1216,yy,21,c,True,'ra')
        txt(d,'Neither lower overshoot nor lower cost automatically improves all SDG outcomes.',64,614,20,INK)
    elif scene==5:
        title(d,'Timing moves resource pressure across decades')
        txt(d,'Modelled outcomes for the three representative pathways',64,147,21)
        labs=['Climate','Multi-balanced','Affordability']
        title(d,'2030 biomass production',64,213,27,INK);txt(d,'EJ yr⁻¹',64,250,18)
        for i,(lab,v,c) in enumerate(zip(labs,[100.2,50.7,33.8],C)):
            yy=300+i*85;txt(d,lab,64,yy,19,c,True);rr(d,240,yy+2,240,19,'#e0e8e6',r=3);rr(d,240,yy+2,max(1,240*v/105*progress),19,c,r=3);txt(d,f'{v:.1f}',589,yy,21,c,True,'ra')
        line(d,[(626,214),(626,582)],GRID,1)
        title(d,'2100 CO₂ capture',660,213,27,INK);txt(d,'Gt CO₂ yr⁻¹ · total capture, not net removal',660,250,18)
        for i,(lab,v,c) in enumerate(zip(labs,[24.4,30.2,37.5],C)):
            yy=300+i*85;txt(d,lab,660,yy,19,c,True);rr(d,836,yy+2,240,19,'#e0e8e6',r=3);rr(d,836,yy+2,max(1,240*v/40*progress),19,c,r=3);txt(d,f'{v:.1f}',1216,yy,21,c,True,'ra')
        txt(d,'Earlier action brings biomass demand forward; delay increases late-century capture.',64,614,20,INK)
    elif scene==6:
        title(d,'Regional trade-offs are not evenly distributed')
        txt(d,'Strictly worst among the four pathways · 32 regions × 20 indicators',64,148,21)
        bars(d,64,218,1152,['Climate','Multi-balanced','Affordability','Carbon-tax'],[30.94,2.81,29.06,36.72],C,40,'%',75,progress)
        title(d,'18 of 640',64,543,36,BLUE);txt(d,'Multi-balanced strictly-worst comparisons',286,556,20,BLUE)
        title(d,'235 of 640',737,543,36,GREY);txt(d,'Benchmark',1008,556,20,GREY)
        txt(d,'Relative ranking is not a claim that every regional outcome meets an absolute threshold.',64,615,18,INK)
    else:
        title(d,'Track development alongside mitigation milestones')
        txt(d,'Use pacing as a policy-design variable, not merely a carbon-budget constraint.',64,147,22)
        # show policy mechanisms: early gain, later burden, local water caveat
        for x,w,col,main,sub,detail in [(64,348,TEAL,'Earlier electrification','Fossil SO₂ and NOₓ','Similar low levels ~1 decade sooner'),(466,348,GOLD,'Avoid late overreliance','CDR · BECCS · water','Match deployment to land & storage'),(868,348,BLUE,'Regional safeguards','China groundwater','+18.7% vs carbon-tax benchmark')]:
            rr(d,x,222,w,8,col,r=3);txt(d,main,x,253,24,col,True);txt(d,sub,x,300,22,INK)
            # use text wrap with adequate space
            for j,row in enumerate(textwrap.wrap(detail,29)):txt(d,row,x,350+j*30,19,MUTED)
        crop(im,(446,293,1046,624),100,416,445,218)
        title(d,'Successive NDCs',642,453,37,PURPLE);txt(d,'Climate · affordability · food · water · CDR',642,510,20,INK)
        txt(d,'Reassess trade-offs as technologies',642,550,18,MUTED);txt(d,'and development needs change.',642,574,18,MUTED)
    return im

beats=[
("One budget, many pathways",[
("The one point five degree goal constrains cumulative carbon dioxide, not the timing of mitigation.","1.5°C 目标约束累积二氧化碳排放，而非减排节奏。"),
("Under a four hundred gigatonne budget, different reduction schedules reshape climate and development outcomes.","在 400 Gt CO₂ 的共同碳预算内，不同减排节奏重塑气候与发展结果。")]),
("Mitigation pacing",[
("Pathways vary by peak year, peak emissions, and end of century emissions.","路径在达峰年份、峰值排放和世纪末排放量上存在差异。"),
("The climate prioritized representative approaches net zero around twenty forty-nine.","气候优先代表路径约于 2049 年接近净零。"),
("The affordability prioritized pathway approaches net zero around twenty fifty-five, with deeper net negative emissions later.","可负担性优先路径约于 2055 年接近净零，随后净负排放更深。")]),
("Adaptive search",[
("Uniform sampling yields three hundred and fifty converged pathways.","均匀采样获得 350 条收敛路径。"),
("Bayesian optimization, guided by sustainability outcomes, adds eighty-two.","由可持续发展结果引导的贝叶斯优化新增 82 条。"),
("The large language model agent coordinates execution and diagnoses failures; deterministic modules perform the calculations.","大语言模型智能体协调运行和诊断失败；确定性模块负责数值计算。")]),
("Coupled model and ranking",[
("GCAM links energy, land, water, climate and economic activity across thirty-two regions.","GCAM 在 32 个区域耦合能源、土地、水、气候与经济活动。"),
("Twenty-four indicators spanning twelve goals guide the search.","涵盖 12 个目标的 24 项指标引导搜索。"),
("K-means clustering and TOPSIS ranking identify three representative pathway profiles.","K-means 聚类和 TOPSIS 排序识别三类代表路径。")]),
("Climate and affordability",[
("The climate prioritized pathway reduces overshoot intensity to ten point one degree-years, versus twelve point five five for the benchmark.","气候优先路径将超调强度降至 10.1°C·yr，碳税基准为 12.55°C·yr。"),
("The affordability prioritized pathway lowers mitigation costs to two point six nine percent of global GDP, but overshoot increases.","可负担性优先路径的减排成本降至全球 GDP 的 2.69%，但超调增加。"),
("Identical carbon budgets do not imply identical development outcomes.","相同碳预算不意味着相同的发展结果。")]),
("Land, water and capture",[
("Earlier mitigation brings biomass demand forward and reduces fossil fuel air pollutants sooner.","提前减排使生物质需求前移，化石燃料空气污染物更早减少。"),
("Delayed mitigation raises late century carbon capture and demand for biomass, land and water.","延迟减排增加世纪末碳捕集及生物质、土地和水资源需求。"),
("By twenty one hundred, all three pathways converge on deeply electrified energy systems.","到 2100 年，三条路径均走向高度电气化的能源系统。")]),
("Regional distribution",[
("Across six hundred and forty regional indicator comparisons, multi-balanced ranks strictly worst in only eighteen.","在 640 个区域—指标比较中，多目标平衡代表路径仅 18 项严格最差。"),
("The carbon-tax benchmark ranks strictly worst in two hundred and thirty-five.","碳税基准路径有 235 项严格最差。"),
("This is a relative ranking, not proof that all regional outcomes are satisfactory.","这是相对排名，并不意味着所有区域结果均达到满意水平。")]),
("Policy implications",[
("Development outcomes can complement climate milestones in national plans.","国家气候行动计划可在排放节点之外评估发展结果。"),
("In China, earlier mitigation raises groundwater extraction by eighteen point seven percent relative to the benchmark.","在中国，提前减排路径的地下水开采量比碳税基准高 18.7%。"),
("Track local affordability, food, water and storage constraints as technologies evolve.","随技术进步持续评估当地能源可负担性、粮食、水和碳封存约束。")])]
chapters=['Research question','Research method','Key findings','Discussion and application']
def ff(*args):subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,args)],check=True)
def ts(s):
    ms=round(s*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{sec:02}.{ms:03}'
def wrapen(s):return '\n'.join(textwrap.wrap(s,width=53))
def wrapzh(s):
    # max 26 CJK chars per line; cue remains readable
    n=29; return '\n'.join(s[i:i+n] for i in range(0,len(s),n))
# Split cue timing proportionally if long; both languages remain synchronized with each audio beat.
def split_cue(en,zh,start,end):
    # Captions use written numbers while the voice speaks them naturally.
    import re
    for a,b in [('one point five','1.5'),('four hundred','400'),('twenty forty-nine','2049'),('twenty fifty-five','2055'),('three hundred and fifty','350'),('eighty-two','82'),('thirty-two','32'),('Twenty-four','24'),('twelve goals','12 goals'),('ten point one','10.1'),('twelve point five five','12.55'),('two point six nine','2.69'),('twenty one hundred','2100'),('six hundred and forty','640'),('eighteen point seven','18.7'),('two hundred and thirty-five','235'),('eighteen','18')]:
        en=en.replace(a,b)
    en=en.replace('The large language model agent','The LLM agent').replace('end of century','end-century').replace('degree-years','°C·yr').replace('percent','%').replace(' %','%').replace('climate prioritized','climate-prioritized').replace('affordability prioritized','affordability-prioritized'); ew=textwrap.wrap(en,width=61,break_long_words=False,break_on_hyphens=False)
    if len(ew)>2:ew=textwrap.wrap(en,width=72,break_long_words=False,break_on_hyphens=False)
    # Split the Chinese at semantic punctuation or space, never inside a numeric token.
    if len(zh)<=32: zw=[zh]
    else:
        candidates=[i+1 for i,c in enumerate(zh) if c in '，；、。' and 12<=i<=len(zh)-10]
        cut=min(candidates,key=lambda i:abs(i-len(zh)/2)) if candidates else min(range(12,len(zh)-10),key=lambda i:(bool(re.match(r'[0-9A-Za-z.]',zh[i-1])) and bool(re.match(r'[0-9A-Za-z.]',zh[i])),abs(i-len(zh)/2)))
        zw=[zh[:cut],zh[cut:]]
    if len(ew)>2:raise ValueError(en)
    return [(start,end,'\n'.join(ew),'\n'.join(x.rstrip() for x in zw))]
opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
model=Kokoro.from_session(ort.InferenceSession(str(ROOT/'tts/kokoro-v1.0.onnx'),sess_options=opt,providers=['CPUExecutionProvider']),str(ROOT/'tts/voices-v1.0.bin'))
allcues=[];starts=[];ends=[];timeline=0; segments=[]
for k,(name,pairs) in enumerate(beats):
    starts.append(timeline);sounds=[];duration=0
    for j,(en,zh) in enumerate(pairs):
        wav=WORK/f'v3-{k}-{j}.wav'
        if not wav.exists():
            y,sr=model.create(en,voice='af_heart',speed=1.03,lang='en-us')
            sf.write(wav,y,sr,subtype='PCM_16')
        y,sr=sf.read(wav); assert sr==24000
        pad=np.zeros(round(sr*.28))
        allcues += split_cue(en,zh,timeline+duration,timeline+duration+len(y)/sr)
        sounds += [y,pad];duration+=(len(y)+len(pad))/sr
    # hold the final frame briefly, round to frame time
    audio=np.concatenate(sounds+[np.zeros(round(sr*.38))])
    n=math.ceil(len(audio)/sr*fps); dur=n/fps
    audio=np.pad(audio,(0,round(dur*sr)-len(audio)))
    wav=WORK/f'{k}.wav';sf.write(wav,audio,sr,subtype='PCM_16')
    frame=WORK/f'{k}.png';make(k).save(frame)
    # slow editorial focus rather than flashy motion. Fade in only; each scene has an independent scientific composition.
    seg=WORK/f'{k}.mp4'
    anim=min(24,n)
    if k in {0,1,4,5,6}:
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(fps),'-i','-','-i',str(wav),'-vf',f'tpad=stop_mode=clone:stop={n-anim}','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','112k','-ar','48000','-movflags','+faststart',str(seg)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for j in range(anim):
            progress=1-(1-(j+1)/anim)**2
            proc.stdin.write(make(k,progress).tobytes())
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('scene motion encoding failed')
    else:
        ff('-loop','1','-framerate',fps,'-i',frame,'-i',wav,'-t',f'{dur:.6f}','-vf','fade=t=in:st=0:d=0.22:color=white','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','112k','-ar','48000','-movflags','+faststart',seg)
    segments.append(seg);timeline+=dur;ends.append(timeline)
    print('Scene',k,round(dur,2),flush=True)
concat=WORK/'concat.txt';concat.write_text(''.join(f"file '{p}'\n" for p in segments))
# re-encode audio for accurate continuous timestamp and apply bounded normalization.
ff('-f','concat','-safe','0','-i',concat,'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart',OUT/'NCC2027.mp4')
for lang,idx in [('en',2),('zh',3)]:
    vtt=['WEBVTT','']
    for cue in allcues:
        s,e=cue[:2];vtt += [f'{ts(s)} --> {ts(e)}',cue[idx],'']
    (OUT/f'NCC2027.{lang}.vtt').write_text('\n'.join(vtt).rstrip()+'\n')
vtt=['WEBVTT','']
for i,name in enumerate(chapters):vtt += [f'{ts(starts[2*i])} --> {ts(ends[2*i+1])}',name,'']
(OUT/'NCC2027.chapters.vtt').write_text('\n'.join(vtt).rstrip()+'\n')
make(0).save(OUT/'NCC2027.poster.webp',quality=90)
meta={"title":"Why mitigation timing matters for sustainable development","variant":"ensemble","problem":"400 Gt CO₂ · 2020–2100","method":"LLM-coordinated GCAM · 432 pathways · 24 SDG indicators","result":"2.81% vs 36.72%","note":"Strictly worst among 640 region–indicator comparisons, Multi-Balanced vs carbon-tax benchmark","source":"https://zhang-shu.top/publications/#NCC2027","scenes":[{"chapter":chapters[i],"en":" ".join(en for _,pairs in beats[2*i:2*i+2] for en,_ in pairs),"zh":"".join(zh for _,pairs in beats[2*i:2*i+2] for _,zh in pairs)} for i in range(4)],"duration":f'{round(timeline)//60}:{round(timeline)%60:02}',"film_version":hashlib.sha256((OUT/'NCC2027.mp4').read_bytes()).hexdigest()[:12]}
(ROOT/'media-entry.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(ROOT/'beats.json').write_text(json.dumps(beats,ensure_ascii=False,indent=2))
print('Final',timeline,meta['film_version'],flush=True)
