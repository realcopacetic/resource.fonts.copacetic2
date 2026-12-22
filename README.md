# Copacetic 2 Fonts [![License](https://img.shields.io/badge/License-SIL_OFLv1.1-green)](https://openfontlicense.org)

Fonts that let the Kodi skin [Copacetic 2](https://github.com/realcopacetic/skin.copacetic2) show Simplified Chinese, Japanese and Korean. Each file is one of the skin's own Latin fonts merged with [Noto Sans](https://github.com/notofonts/noto-cjk) SC, JP or KR at the matching weight. There are three sets of five files: `xx` below is `SC` (Chinese), `JP` (Japanese) or `KR` (Korean).

| File | Latin half | Noto Sans weight |
| --- | --- | --- |
| `CopaceticOnestxx-Bold.ttf` | [Onest](https://github.com/googlefonts/onest) Bold | 700 |
| `CopaceticOnestxx-SemiBold.ttf` | Onest SemiBold | 600 |
| `CopaceticOnestxx-Medium.ttf` | Onest Medium | 500 |
| `CopaceticSofiaxx-Bold.ttf` | [Sofia Sans Extra Condensed](https://github.com/lettersoup/Sofia-Sans) Bold | 700 |
| `CopaceticMonoxx-Medium.ttf` | [DM Mono](https://github.com/googlefonts/dm-mono) Medium | 500 |

With this add-on installed, the skin's *Noto Sans SC*, *Noto Sans JP* and *Noto Sans KR* fontsets (Settings → Interface → Skin → Fonts) use these files. Without it the skin still works and draws those fontsets with Kodi's built-in `arial.ttf`.

### What's in the files
- Chinese: the characters of GB2312, the everyday simplified set.
- Japanese: the characters of Windows-31J (which has variants common in names, such as 髙 and 﨑) and JIS X 0213 plane 1 (which has everyday ones such as 頰 and 剝), in their Japanese shapes.
- Korean: all 11,172 Hangul syllables, plus 4,885 of the 4,888 hanja of KS X 1001 (Noto lacks 隙 and two duplicates).
- All three: full-width punctuation (U+3000–303F, U+FF00–FFEF). A few rare symbols that Noto lacks are missing.
- Latin glyphs, metrics and line heights are byte-for-byte the skin's own fonts, so Latin text lays out exactly as in the Default fontset. Kodi sizes each glyph cell from the font's bounding box, so the few Noto glyphs taller than the Latin font's box are left out rather than letting them shift Latin text.
- No hinting or layout tables: Kodi renders with FreeType's light hinting, which doesn't use them.
- The merged families are renamed (*Copacetic Onest SC* and so on), as the OFL asks for modified fonts.

### Building
[`tools/build_addon.py`](tools/build_addon.py) rebuilds the fonts, `addon.xml` and `LICENSE.txt` (`icon.png` and `fanart.jpg` are made by hand). It needs Python 3 and [fontTools](https://github.com/fonttools/fonttools):

```
pip install fonttools
python3 tools/build_addon.py SKIN_DIR NOTO_DIR OUT_DIR
```

`SKIN_DIR` is a `skin.copacetic2` checkout (its `fonts/` folder holds the Latin halves), `NOTO_DIR` holds `NotoSansSC[wght].ttf`, `NotoSansJP[wght].ttf` and `NotoSansKR[wght].ttf` from google/fonts ([SC](https://github.com/google/fonts/tree/main/ofl/notosanssc), [JP](https://github.com/google/fonts/tree/main/ofl/notosansjp), [KR](https://github.com/google/fonts/tree/main/ofl/notosanskr)), and the add-on is written to `OUT_DIR/resource.fonts.copacetic2/`. The `tools/` folder is left out of release zips made with `git archive`.

### Licence
All fonts are under the [SIL Open Font License 1.1](LICENSE.txt), with the copyright lines of Onest, Noto Sans (Latin, Greek and Cyrillic), Sofia Sans, DM Mono, Noto Sans (Adobe, Reserved Font Name "Source") and Geist Mono (some of DM Mono's Cyrillic letters).

### Changelog
**1.1.0**
- Japanese and Korean: the same five fonts merged with Noto Sans JP and Noto Sans KR.
- DM Mono's Russian and Ukrainian letters are now the skin's own.

**1.0.0**
- First release: Onest Bold, SemiBold and Medium, Sofia Sans Extra Condensed Bold and DM Mono Medium, each merged with Noto Sans SC.
