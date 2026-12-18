# Graphical abstract drawing and review

The archive uses transparent SVGs with selectable text. The equipment elevation library in
`scripts/technical_devices.py` uses opaque object faces; the canvas remains transparent.
Wheels, housings and panels are front/side elevations rather than transparent wireframes.
Flow, comparison and uncertainty links are distinguished by form or direct labelling, not by colour alone.

## Sources and regeneration

- `_data/publication_science_notes.json` records the source and scope of the claims.
- `python scripts/draw-publication-diagrams.py` redraws and validates the 17 inline figures.
- For the three stand-alone pairs, run `python scripts/refresh-standalone-plates.py assets/img/research-abstracts /tmp/review-plates`. Compare or copy the six outputs. This tool updates equipment groups without rebuilding the paper-specific layout.

## Release checks

1. Inspect each plate in both themes at full size; then test the publication card and expandable figure on a phone, tablet and desktop. In particular, inspect line endings at silhouettes, complete axis and range labels, and any visual overlap obscured by a low-resolution thumbnail.
2. Trace each pathway or comparison from its input to its result. Check units, years, baselines and denominators against the source. Label schematic curves and categorical periods; do not use data-like encodings without support.
3. Keep labels selectable and the SVG background transparent. Verify the compact list, zoom/close behaviour and the existing subtitle tracks after changes.

Editorial reference: [Nature Reviews artwork guide](https://www.nature.com/documents/natrev-artworkguide_PS.pdf). These figures are bespoke web abstracts, not statements of journal approval.
