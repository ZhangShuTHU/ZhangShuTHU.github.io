# Graphical abstracts: source icons and review

All device and domain glyphs in the 20 publication figures come from
[Energy Icons](https://github.com/Sam-r-passmore/energy-icons) by Sam Passmore
(ItsSam), at commit `3278ae9cc224d3880c056d0cf614b02eb19cb0ec`.
The upstream MIT notice is in [the vendor directory](../assets/vendor/energy-icons/LICENSE.txt).
Pylon, wind turbine, carbon dioxide pipeline, electric car and battery container
are specialist glyphs from that collection, not custom geometry. The original
48-unit paths and viewBoxes are retained. Only positioning, sizing and theme
ink are applied. The vendored index records each upstream path and its source
file SHA-256. The site does not fetch icon assets from a third-party CDN.

Flow connectors, curves, axes and quantitative marks remain paper-specific.
`_data/publication_science_notes.json` records the scope of claims. Icons are
decorative within the labelled abstract and do not replace quantitative marks.

## Regeneration and review

- `python scripts/draw-publication-diagrams.py` regenerates the 17 inline figures.
- For the three stand-alone light/dark pairs, run
  `python scripts/refresh-standalone-plates.py assets/img/research-abstracts /tmp/review-plates`.
  Compare or copy the six outputs before publishing.
- `python scripts/check-library-glyphs.py` verifies path identity and coverage.
- To update the catalogue, review new upstream glyphs and the licence, then use
  `python scripts/import-energy-icons.py /path/to/downloaded/masters`.
- Inspect visible glyphs and labels in both themes at full size. Check the
  archive card and accessible figure viewer on phone, tablet and desktop.
  Verify that each connection is traceable and that axes, baselines and units
  match the source. Keep schematic marks distinct from reported values.
