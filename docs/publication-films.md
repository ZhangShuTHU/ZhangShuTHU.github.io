# Research film series

The 20 films use four chapters: research question, research method, key findings, discussion and application. They include synthetic English narration, selectable English and Simplified Chinese WebVTT, and timed chapters. The narration, translation and copy are kept in `scripts/publication_film_scripts.tsv` and the published transcript in `_data/publication_media.json`. Each transcript links to the corresponding research source.

`scripts/produce-film-series.py` renders from the archive SVGs, with FFmpeg, Pillow, Playwright/Chromium, NumPy and locally supplied Kokoro ONNX checkpoints. The Kokoro-82M model is Apache-2.0; neither model weights nor voice data are included in the website. The English narration uses the stock `af_heart` voice. No real person's voice is cloned or attributed. Videos are 1280×720 H.264/AAC and serve from the same website; playback is user-initiated.

Example after installing the script dependencies:

```sh
python scripts/produce-film-series.py --model ./kokoro-v1.0.int8.onnx \
  --voices ./voices-v1.0.bin --chromium /path/to/chromium
```

Keep source qualifications and denominators. When revising a script or voice, clear that paper’s generated `work/production/<paper>` cache before rerendering. Check picture frames and voice timings, all three tracks, browser playback, and the on-page transcript before publishing. Do not treat automatic transcription scores as a substitute for editorial review.
