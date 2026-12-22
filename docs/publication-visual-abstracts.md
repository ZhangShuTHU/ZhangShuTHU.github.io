# Publication media

The research archive owns 20 media entries, one per BibTeX key in the current
catalogue (18 articles, one report and one thesis). The existing bibliography
continues to provide author order, publication dates, journal details, PDF links
and citation snapshots. The accepted article keeps its existing publication
status; its brief uses only the abstract already on the public archive.

Each visual is native HTML and SVG. The three approved visual abstracts and
additional image-generated sketchboards informed the diagrams' shapes and flows;
neither the sketchboards nor raster covers are displayed in the interactive
archive. The illustrations are schematics, not datasets. Numerical results are
typeset with their scope, units, and comparison. The diagrams use transparent
backgrounds and site theme tokens. No video autoplays or preloads on the archive.

`_data/publication_media.json` pairs reviewed figure copy and bilingual scripts
with public evidence. The 2022 synthesis report uses the full report's Chapter 9;
the thesis uses the English abstract in the author's PDF. For journal articles,
the source is the work's DOI or the abstract already on the research archive.
The video brief uses synthetic English narration. Select English or Simplified
Chinese from the player's subtitle controls; transcripts are also provided.

To rebuild media with Playwright Chromium and FFmpeg (including libflite and
libx264):

```sh
python scripts/render-publication-media.py       # all entries
python scripts/render-publication-media.py AE2026 # one entry
python scripts/check-publication-media.py
```

Set `CHROMIUM_EXECUTABLE` to a local Chromium binary if using a system browser.
The native site code needs no generation tools, JavaScript build, or video
renderer to serve the checked-in media.
