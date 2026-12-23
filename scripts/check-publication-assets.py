#!/usr/bin/env python3
"""Verify that published media references use existing bibliography keys and tracked assets."""
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
bib = (ROOT / "_bibliography/papers.bib").read_text(encoding="utf-8")
keys = re.findall(r"^@\w+\{([^,]+),", bib, re.M)
media = json.loads((ROOT / "_data/publication_media.json").read_text(encoding="utf-8"))
science = json.loads((ROOT / "_data/publication_science_notes.json").read_text(encoding="utf-8"))
# Use the index, rather than just the working directory, so this check also
# works in a sparse checkout and catches media that were never committed.
tracked = set(subprocess.check_output(
    ["git", "-C", str(ROOT), "ls-files", "-z"]
).decode("utf-8").split("\0"))
errors = []
if len(keys) != len(set(keys)):
    errors.append("Duplicate bibliography keys")
for key in set(media) - set(keys):
    errors.append(f"Stale media key: {key}")
for key in set(science) - set(media):
    errors.append(f"Science note without media: {key}")
for key, entry in media.items():
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", key):
        errors.append(f"Unexpected media key: {key}")
        continue
    for ext in ("mp4", "poster.webp", "en.vtt", "zh.vtt", "chapters.vtt"):
        expected = f"assets/media/publications/{key}.{ext}"
        if expected not in tracked:
            errors.append(f"Missing tracked media: {expected}")
    if key in science:
        for theme in ("light", "dark"):
            expected = f"assets/img/research-abstracts/{key}-mechanism-{theme}.svg"
            if expected not in tracked:
                errors.append(f"Missing tracked graphical abstract: {expected}")
    # A newly added bibliography entry can be published before its film is
    # ready; however, an existing media record must never be silently orphaned.
    source = entry.get("source", "")
    local_prefix = "https://zhang-shu.top/publications/#"
    if source.startswith(local_prefix) and source != local_prefix + key:
        errors.append(f"Outdated local publication source anchor: {key}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Verified {len(media)} film records, {len(science)} graphical abstracts, and {len(keys)} bibliography entries.")
