# Copacetic 2 Fonts [![License](https://img.shields.io/badge/License-SIL_OFLv1.1-green)](https://openfontlicense.org)

Fonts that let the Kodi skin [Copacetic 2](https://github.com/realcopacetic/skin.copacetic2) show Simplified Chinese. Each file is one of the skin's own Latin fonts merged with [Noto Sans SC](https://github.com/notofonts/noto-cjk) at the matching weight:

| File | Latin half | Noto Sans SC weight |
| --- | --- | --- |
| `CopaceticOnestSC-Bold.ttf` | [Onest](https://github.com/googlefonts/onest) Bold | 700 |
| `CopaceticOnestSC-SemiBold.ttf` | Onest SemiBold | 600 |
| `CopaceticOnestSC-Medium.ttf` | Onest Medium | 500 |
| `CopaceticSofiaSC-Bold.ttf` | [Sofia Sans Extra Condensed](https://github.com/lettersoup/Sofia-Sans) Bold | 700 |
| `CopaceticMonoSC-Medium.ttf` | [DM Mono](https://github.com/googlefonts/dm-mono) Medium | 500 |

With this add-on installed, the skin's *Noto Sans SC* fontset (Settings → Interface → Skin → Fonts) uses these files. Without it the skin still works and draws that fontset with Kodi's built-in `arial.ttf`.

### What's in the files
- The Chinese characters of GB2312 (the everyday simplified set) plus full-width punctuation (U+3000–303F, U+FF00–FFEF): 7,631 characters.
- Latin glyphs, metrics and line heights are byte-for-byte the skin's own fonts, so Latin text lays out exactly as in the Default fontset. Kodi sizes each glyph cell from the font's bounding box, so the few Noto glyphs taller than the Latin font's box are left out rather than letting them shift Latin text.
- No hinting or layout tables: Kodi renders with FreeType's light hinting, which doesn't use them.
- The merged families are renamed (*Copacetic Onest SC* and so on), as the OFL asks for modified fonts.

### Building
[`tools/build_addon.py`](tools/build_addon.py) rebuilds the fonts, `addon.xml` and `LICENSE.txt` (`icon.png` and `fanart.jpg` are made by hand). It needs Python 3 and [fontTools](https://github.com/fonttools/fonttools):

```
pip install fonttools
python3 tools/build_addon.py SKIN_DIR NotoSansSC[wght].ttf OUT_DIR
```

`SKIN_DIR` is a `skin.copacetic2` checkout (its `fonts/` folder holds the Latin halves), the Noto file is [`ofl/notosanssc/NotoSansSC[wght].ttf`](https://github.com/google/fonts/tree/main/ofl/notosanssc) from google/fonts, and the add-on is written to `OUT_DIR/resource.fonts.copacetic2/`. The `tools/` folder is left out of release zips made with `git archive`.

### Licence
All fonts are under the [SIL Open Font License 1.1](LICENSE.txt), with the copyright lines of Onest, Sofia Sans, DM Mono and Noto Sans SC (Adobe, Reserved Font Name "Source").

### Changelog
**1.0.0**
- First release: Onest Bold, SemiBold and Medium, Sofia Sans Extra Condensed Bold and DM Mono Medium, each merged with Noto Sans SC.
