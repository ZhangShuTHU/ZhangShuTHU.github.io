#!/usr/bin/env python3
"""Verify all bibliography keys have source-grounded media and matched caption tracks."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "_data/publication_media.json").read_text())
BIB = (ROOT / "_bibliography/papers.bib").read_text()
KEYS = re.findall(r"^@\w+\{([^,]+),", BIB, re.M)
MEDIA = ROOT / "assets/media/publications"


def sec(s):
    h, m, s = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def inspect(key):
    item = DATA[key]
    mp4 = MEDIA / f"{key}.mp4"
    meta = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)
    ]))
    assert {s["codec_name"] for s in meta["streams"]} == {"h264", "aac"}, key
    duration = float(meta["format"]["duration"])
    assert 12 < duration < 50, (key, duration)
    ts = None
    for lang in ["en", "zh"]:
        text = (MEDIA / f"{key}.{lang}.vtt").read_text()
        cues = re.findall(r"(\d\d:\d\d:\d\d\.\d+) --> (\d\d:\d\d:\d\d\.\d+)\n([^\n]+)", text)
        assert text.startswith("WEBVTT") and len(cues) == len(item["scenes"]) == 3, key
        times = [(a, b) for a, b, _ in cues]
        assert ts is None or times == ts, (key, lang)
        ts = times
        last = 0
        for (start, end, content), scene in zip(cues, item["scenes"]):
            assert last <= sec(start) < sec(end) < duration, (key, start, end)
            assert content == scene[lang], (key, lang)
            last = sec(end)
    subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", str(mp4), "-f", "null", "-"], check=True)
    return duration, mp4.stat().st_size


assert len(KEYS) == len(set(KEYS)) == len(DATA) and set(KEYS) == set(DATA)
assert sorted(p.name for p in MEDIA.iterdir()) == sorted(f"{key}.{ext}" for key in KEYS for ext in ("mp4", "en.vtt", "zh.vtt"))
assert all(d["source"].startswith("https://") and d["note"] for d in DATA.values())
with ThreadPoolExecutor(max_workers=4) as pool:
    values = list(pool.map(inspect, KEYS))
print(f"{len(KEYS)} videos decoded; {2 * len(KEYS)} subtitle files synchronized; "
      f"duration {min(v[0] for v in values):.1f}–{max(v[0] for v in values):.1f} s; "
      f"{sum(v[1] for v in values) / 1024**2:.2f} MiB total video payload.")
