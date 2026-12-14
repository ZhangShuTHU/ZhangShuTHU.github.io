#!/usr/bin/env python3
"""Import counts from locally saved Google Scholar profile HTML without network access."""
import argparse
import os
from datetime import datetime, timezone
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup
import yaml


def read_pages(paths, user_id):
    papers = {}
    for path in paths:
        page = BeautifulSoup(path.read_bytes(), "html.parser")
        if not page.select_one("#gsc_prf_in") or not page.select("tr.gsc_a_tr"):
            raise ValueError(f"{path.name}: no Scholar profile publication table")
        for row in page.select("tr.gsc_a_tr"):
            title = row.select_one("a.gsc_a_at[href]")
            cited = row.select_one("td.gsc_a_c")
            year = row.select_one("td.gsc_a_y")
            if title is None or cited is None or year is None:
                raise ValueError(f"{path.name}: incomplete publication row")
            url = urlsplit(title["href"])
            keys = parse_qs(url.query).get("citation_for_view", [])
            cid = keys[0] if len(keys) == 1 else ""
            if (url.hostname not in (None, "scholar.google.com")
                    or url.path != "/citations"
                    or not re.fullmatch(re.escape(user_id) + r":[A-Za-z0-9_-]+", cid)):
                raise ValueError(f"{path.name}: publication does not match the configured profile")
            label = title.get_text(" ", strip=True)
            count = cited.get_text("", strip=True)
            if not label or not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:[,\u202f\xa0 ][0-9]{3})+)?", count):
                raise ValueError(f"{path.name}: unreadable title or citation count")
            n = int(re.sub(r"\D", "", count) or "0")
            record = {"title": label, "year": year.get_text("", strip=True) or "Unknown Year", "citations": n}
            if cid in papers and papers[cid] != record:
                raise ValueError(f"{path.name}: conflicting copies of a publication")
            papers[cid] = record
    return papers


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("html", type=Path, nargs="+", help="HTML files saved from the Scholar profile")
    p.add_argument("--apply", action="store_true", help="save validated counts; default is preview only")
    args = p.parse_args()
    config = Path("_data/socials.yml")
    output = Path("_data/citations.yml")
    saved = yaml.safe_load(output.read_text(encoding="utf-8"))
    user_id = yaml.safe_load(config.read_text(encoding="utf-8"))["scholar_userid"]
    try:
        imported = read_pages(args.html, user_id)
    except (OSError, ValueError) as e:
        p.error(str(e))
    if not isinstance(saved, dict) or not isinstance(saved.get("papers"), dict):
        p.error("expected an existing citations.yml with a papers mapping")
    previous = saved["papers"]
    merged = {**previous, **imported}
    changed = sum(previous.get(key) != item for key,item in imported.items())
    print(f"Validated {len(imported)} publication rows; {changed} changed; {len(previous.keys() - imported.keys())} prior rows retained.")
    if args.apply and changed:
        metadata = saved.setdefault("metadata", {})
        metadata["last_updated"] = datetime.now(timezone.utc).date().isoformat()
        metadata["update_method"] = "saved Google Scholar profile HTML"
        metadata["papers_refreshed"] = len(imported)
        saved["papers"] = merged
        temp = output.with_suffix(".yml.tmp")
        temp.write_text(yaml.safe_dump(saved, sort_keys=True, width=1000, allow_unicode=True), encoding="utf-8")
        os.replace(temp, output)
        print(f"Updated {output}. Review the diff before committing.")
    elif not args.apply:
        print("Preview only. No files changed.")


if __name__ == "__main__":
    main()
