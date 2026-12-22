# Site typography and open layouts

The site uses one editorial sans-serif stack for navigation, headlines, captions and body copy. Relative scale, weight and spacing differentiate content. Code blocks, formula renderers, symbol fonts and embedded PDFs are not forced into the text font.

The site-served WOFF2 files in `assets/fonts/site-ui/` are weight-limited subsets of [Noto Sans](https://github.com/google/fonts/tree/main/ofl/notosans) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc). They use the distinct family names Academic Latin Greek and Academic CJK. The upstream SIL Open Font License 1.1 notices are distributed with the fonts; the modified faces do not use the reserved name “Source”. Upstream font inputs:

- Noto Sans variable: SHA-256 `bfb7bb691513f12e734dc346c03a03f784912432d7e3fa8e56efcf906fe86b3d`
- Noto Sans SC variable: SHA-256 `a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da`

Latin, Greek and scientific characters are shared across the site. The CJK subset covers the public content used for the preview. For Chinese characters added later, CSS falls back to locally installed OS fonts, or the site subset can be regenerated. No commercial fonts are redistributed. The site font CSS requests local, same-origin resources and uses `font-display: swap`. The browser's PDF viewer and math fonts remain responsible for non-text scientific glyphs and embedding.

Only decorative rules are removed: grouping, input boundaries, interactive focus and scientific diagram connectors retain their functions.
