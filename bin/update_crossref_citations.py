#!/usr/bin/env python3
"""Refresh separately labelled Crossref counts for DOI-matched publications."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

import bibtexparser
import yaml

BIBLIOGRAPHY = Path("_bibliography/papers.bib")
OUTPUT = Path("_data/crossref_citations.yml")


def normalize_doi(value):
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value.strip(), flags=re.I).lower()
    return value if re.fullmatch(r"10\.\d{4,9}/\S+", value) else None


def lookup(doi):
    url = "https://api.crossref.org/works/" + quote(doi, safe="/")
    req = Request(url, headers={"Accept": "application/json",
                               "User-Agent": "ShuZhangPublications/1.0 (+https://zhang-shu.top/publications/)"})
    try:
        with urlopen(req, timeout=15) as response:
            message = json.load(response)["message"]
    except HTTPError as error:
        if error.code == 404:
            return None
        raise
    count = message.get("is-referenced-by-count")
    if normalize_doi(message.get("DOI", "")) != doi or type(count) is not int or count < 0:
        raise ValueError(f"Invalid or mismatched Crossref result for {doi}")
    return count


def update(write=False):
    with BIBLIOGRAPHY.open(encoding="utf-8") as handle:
        entries = bibtexparser.load(handle).entries
    dois = sorted({doi for e in entries if (doi := normalize_doi(e.get("doi", "")))})
    if not dois:
        raise ValueError("No valid DOIs in bibliography; existing data kept.")
    old = yaml.safe_load(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    previous = old.get("papers", {})
    counts, missing = {}, []
    for doi in dois:
        n = lookup(doi)
        if n is None:
            missing.append(doi)
            if doi in previous:
                raise ValueError(f"Previously verified DOI now returns 404: {doi}; existing data kept.")
        else:
            counts[doi] = n
        time.sleep(0.4)
    if not counts:
        raise ValueError("Crossref returned no matched records; existing data kept.")
    print(f"Crossref verified {len(counts)}/{len(dois)} DOIs; {len(entries)} BibTeX entries.")
    if missing:
        print(f"Unindexed DOIs (no count displayed): {', '.join(missing)}")
    if write and counts != previous:
        snapshot = {"metadata": {"source": "Crossref", "last_updated": datetime.now(timezone.utc).date().isoformat()},
                    "papers": counts}
        temp = OUTPUT.with_suffix(".yml.tmp")
        temp.write_text(yaml.safe_dump(snapshot, sort_keys=True), encoding="utf-8")
        os.replace(temp, OUTPUT)
        print("Citation snapshot updated.")
    else:
        print("No files written.")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write snapshot (otherwise preview only)")
    update(parser.parse_args().write)
