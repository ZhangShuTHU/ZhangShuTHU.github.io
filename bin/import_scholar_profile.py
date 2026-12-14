#!/usr/bin/env python3
"""Import counts from locally saved Google Scholar profile HTML, without network access.

Expand all publications in your public profile and save the page as HTML.
Install beautifulsoup4 and PyYAML. From the repository root, preview with:
    python bin/import_scholar_profile.py profile.html --snapshot-date YYYY-MM-DD
Repeat with --apply only after confirming coverage of the website's papers.
Review _data/citations.yml before committing. Do not commit the saved HTML.
"""
import argparse
import os
import re
from datetime import date, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from zoneinfo import ZoneInfo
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


def displayed_ids(path, user_id):
    # The site's BibTeX uses one literal braced or quoted Scholar ID per line.
    ids = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"\s*google_scholar_id\s*=", line, re.I):
            continue
        match = re.fullmatch(r'\s*google_scholar_id\s*=\s*(?:\{([\w-]*)\}|"([\w-]*)")\s*,?\s*', line, re.I | re.ASCII)
        if not match:
            raise ValueError(f"{path.name}: unexpected Google Scholar ID format")
        paper_id = match.group(1) or match.group(2)
        if paper_id:
            ids.add(f"{user_id}:{paper_id}")
    if not ids:
        raise ValueError(f"{path.name}: no displayed Google Scholar IDs")
    return ids


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("html", type=Path, nargs="+", help="HTML files saved from the Scholar profile")
    p.add_argument("--apply", action="store_true", help="save validated counts; default is preview only")
    p.add_argument("--snapshot-date", type=date.fromisoformat, help="date the HTML was saved (YYYY-MM-DD; default is today in Beijing)")
    args = p.parse_args()
    today = datetime.now(ZoneInfo("Asia/Shanghai")).date()
    snapshot_date = args.snapshot_date or today
    if snapshot_date > today:
        p.error("snapshot date cannot be in the future")
    config = Path("_data/socials.yml")
    output = Path("_data/citations.yml")
    saved = yaml.safe_load(output.read_text(encoding="utf-8"))
    user_id = yaml.safe_load(config.read_text(encoding="utf-8"))["scholar_userid"]
    try:
        imported = read_pages(args.html, user_id)
        expected = displayed_ids(Path("_bibliography/papers.bib"), user_id)
    except (OSError, ValueError) as e:
        p.error(str(e))
    if not isinstance(saved, dict) or not isinstance(saved.get("papers"), dict):
        p.error("expected an existing citations.yml with a papers mapping")
    previous = saved["papers"]
    missing = expected - imported.keys()
    matched = {}
    for key in sorted(expected & imported.keys()):
        if key in previous:
            matched[key] = {**previous[key], "citations": imported[key]["citations"]}
        else:
            matched[key] = imported[key]
    changed = sum(previous.get(key) != item for key, item in matched.items())
    print(f"Matched {len(matched)}/{len(expected)} displayed publications; {changed} updates.")
    if missing:
        print("Missing IDs:", ", ".join(sorted(missing)))
        if args.apply:
            p.error("incomplete snapshot; show all publications and save the page again")
    if not args.apply:
        print("Preview only. No files changed.")
        return

    metadata = saved.setdefault("metadata", {})
    old_date = metadata.get("last_updated")
    if old_date and date.fromisoformat(str(old_date)) > snapshot_date:
        p.error("snapshot is older than the data already on the website")
    metadata.update(
        last_updated=snapshot_date.isoformat(),
        update_method="saved Google Scholar profile HTML",
        papers_refreshed=len(matched),
    )
    saved["papers"] = {**previous, **matched}
    serialized = yaml.safe_dump(saved, sort_keys=True, width=1000, allow_unicode=True)
    if serialized == output.read_text(encoding="utf-8"):
        print("The snapshot has not changed.")
        return
    temp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, prefix=".citations-", delete=False) as handle:
            temp = Path(handle.name)
            handle.write(serialized)
        os.replace(temp, output)
    finally:
        if temp:
            temp.unlink(missing_ok=True)
    print(f"Updated {output}. Review the diff before committing.")


if __name__ == "__main__":
    main()
