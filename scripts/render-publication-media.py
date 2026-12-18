#!/usr/bin/env python3
"""Render publication briefs from the reviewed English/Chinese source sheet.

Requires Python 3, Playwright and Chromium (set CHROMIUM_EXECUTABLE if needed),
and FFmpeg compiled with libflite/libx264. The brief never fetches any network input.
"""
import argparse
import html
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "_data/publication_media.json"
TEMPLATE = ROOT / "_includes/publication-graphic.liquid"
OUT = ROOT / "assets/media/publications"
FPS = 15


def call(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def media_duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True))


def timestamp(seconds):
    m = round(seconds * 1000)
    return f"{m // 3600000:02}:{m // 60000 % 60:02}:{m // 1000 % 60:02}.{m % 1000:03}"


def get_glyphs():
    src = TEMPLATE.read_text()
    svg = re.search(r"(<svg .*?>)(.*?)(</svg>)", src, re.S)
    prefix, parts, suffix = svg.groups()
    guide = parts.split("{% case")[0]
    tags = re.split(r"{%\s+(?:when ([^%]+)|else()|endcase())\s+%}", parts)
    glyphs = {}
    for i in range(1, len(tags), 4):
        group, other, _, body = tags[i:i + 4]
        names = re.findall(r"'([^']+)'", group or "") if other is None else ["fallback"]
        for name in names:
            glyphs[name] = prefix + guide + body + suffix
    return glyphs


def slide(details, stage, svg):
    esc = html.escape
    if stage == 0:
        label, title, note = "Research question", details["title"], details["problem"]
    elif stage == 1:
        label, title, note = "Approach", details["method"], details["problem"]
    else:
        label, title, note = "Key result", details["result"], details["note"]
    return f"""<!doctype html><meta charset="utf-8">
<style>
body{{margin:0;background:#f8f6ee;color:#233930;font:19px Arial,sans-serif}}
main{{box-sizing:border-box;height:486px;padding:35px 48px;display:flex;flex-direction:column;justify-content:center}}header{{position:absolute;top:31px;left:48px;right:48px;border-bottom:1px solid #adb9ae;padding-bottom:9px;color:#3b5f51;display:flex;justify-content:space-between;font-size:15px}}.scene{{display:grid;grid-template-columns:1.1fr 1fr;gap:36px;align-items:center;margin-top:9px}}h1{{font:42px/1.1 Georgia,'Liberation Serif',serif;margin:8px 0 12px;letter-spacing:-.025em}}p{{font-size:19px;line-height:1.42;margin:0;color:#3a564b}}small{{color:#315b6c;font-weight:650}}svg{{width:100%;stroke:#23634f;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}}.research-graphic__accent{{stroke:#2d697e}}.research-graphic__guide{{stroke:#8eaaa2;stroke-dasharray:3 4}}footer{{position:absolute;left:48px;right:48px;bottom:28px;font-size:14px;color:#4b675b}}
</style><main><header><span>Shu Zhang · Research briefs</span><span>{stage + 1} / 3</span></header>
<div class="scene"><div><small>{label}</small><h1>{esc(title)}</h1><p>{esc(note)}</p></div>{svg}</div>
<footer>{esc(details["title"])}</footer></main>"""


def one(page, key, details, glyphs):
    with tempfile.TemporaryDirectory(prefix="publication-brief-") as ws:
        root = Path(ws)
        elapsed = 0
        captions = {"en": "WEBVTT\n\n", "zh": "WEBVTT\n\n"}
        for stage, scene in enumerate(details["scenes"]):
            page.set_content(slide(details, stage, glyphs.get(details["variant"], glyphs["fallback"])))
            shot = root / f"frame{stage}.png"
            page.screenshot(path=str(shot))
            speech = root / f"line{stage}.txt"
            speech.write_text(scene["en"])
            voice = root / f"voice{stage}.wav"
            call("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"flite=textfile={speech}:voice=slt",
                 "-af", "loudnorm=I=-17:TP=-2:LRA=7,adelay=280,apad=pad_dur=0.62", "-ar", "24000", "-ac", "1", str(voice))
            dur = math.ceil(media_duration(voice) * FPS) / FPS
            for lang in ("en", "zh"):
                captions[lang] += f"{timestamp(elapsed + .24)} --> {timestamp(elapsed + dur - .20)}\n{scene[lang]}\n\n"
            call("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(shot), "-i", str(voice),
                 "-af", "apad", "-t", str(dur), "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "28",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "24000", "-ac", "1", "-b:a", "42k", str(root / f"part{stage}.mp4"))
            elapsed += dur
        junction = root / "concat.txt"
        junction.write_text("".join(f"file 'part{i}.mp4'\n" for i in range(len(details["scenes"]))))
        target = OUT / f"{key}.mp4"
        call("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(junction), "-c", "copy", "-movflags", "+faststart", str(target))
        for lang, cue in captions.items():
            (OUT / f"{key}.{lang}.vtt").write_text(cue.rstrip() + "\n")
        print(f"{key}: {media_duration(target):.1f} s · {target.stat().st_size:,} bytes", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    args = ap.parse_args()
    data = json.loads(DB.read_text())
    glyphs = get_glyphs()
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as browser:
        launch = dict(args=["--no-sandbox", "--disable-gpu"])
        if os.environ.get("CHROMIUM_EXECUTABLE"):
            launch["executable_path"] = os.environ["CHROMIUM_EXECUTABLE"]
        chromium = browser.chromium.launch(**launch)
        page = chromium.new_page(viewport={"width": 864, "height": 486})
        for key in args.keys or data:
            one(page, key, data[key], glyphs)
        chromium.close()


if __name__ == "__main__":
    main()
