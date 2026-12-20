"""Build resource.fonts.copacetic2: C2's Latin fonts merged with Noto Sans SC (N243).

usage: build_addon.py SKIN_DIR NOTO_SC_VARIABLE_TTF OUT_DIR

SKIN_DIR is a skin.copacetic2 checkout (its fonts/ are the Latin halves);
the Noto file is google/fonts ofl/notosanssc/NotoSansSC[wght].ttf. Writes
OUT_DIR/resource.fonts.copacetic2/ (add-on folder) and prints each file's size.
Needs fontTools. Plan: coding-notes briefs/2026-11-28-cjk-font-addon.md.
"""

import shutil
import sys
import tempfile
from pathlib import Path

from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

VERSION = "1.0.0"
ADDON_ID = "resource.fonts.copacetic2"

# (Latin file in the skin's fonts/, Noto weight, merged family, style)
TARGETS = [
    ("Onest-Bold.ttf", 700, "Copacetic Onest SC", "Bold"),
    ("Onest-SemiBold.ttf", 600, "Copacetic Onest SC", "SemiBold"),
    ("Onest-Medium.ttf", 500, "Copacetic Onest SC", "Medium"),
    ("SofiaSansExtraCondensed-Bold.ttf", 700, "Copacetic Sofia SC", "Bold"),
    ("DMMono-Medium.ttf", 500, "Copacetic Mono SC", "Medium"),
]

# Kodi sizes a line from hhea and a cell from head's bbox (GUIFontTTF.cpp:292-322):
# the Latin font's values stay, so Latin text lays out exactly as in Default.
HHEA = ("ascent", "descent", "lineGap")
OS2 = (
    "sTypoAscender",
    "sTypoDescender",
    "sTypoLineGap",
    "usWinAscent",
    "usWinDescent",
    "sxHeight",
    "sCapHeight",
)

ADDON_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="{id}" name="Copacetic 2 Fonts" version="{version}" provider-name="realcopacetic">
    <requires>
        <import addon="kodi.resource" version="1.0.0" />
    </requires>
    <extension point="kodi.resource.font" />
    <extension point="xbmc.addon.metadata">
        <platform>all</platform>
        <license>OFL-1.1</license>
        <source>https://github.com/realcopacetic/resource.fonts.copacetic2</source>
        <assets>
            <icon>resources/icon.png</icon>
            <fanart>resources/fanart.jpg</fanart>
        </assets>
        <summary lang="en_GB">Chinese fonts for the Copacetic 2 skin</summary>
        <description lang="en_GB">Onest, Sofia Sans Extra Condensed and DM Mono, each merged with Noto Sans SC, so Copacetic 2 can show Simplified Chinese.</description>
        <summary lang="zh_CN">Copacetic 2 皮肤的中文字体</summary>
        <description lang="zh_CN">Onest、Sofia Sans Extra Condensed 和 DM Mono 分别与思源黑体（Noto Sans SC）合并，让 Copacetic 2 能显示简体中文。</description>
    </extension>
</addon>
"""


def charset() -> set[int]:
    """GB2312 plus full-width punctuation (U+3000–303F, U+FF00–FFEF): 7,631 characters.

    :return: Code points to keep from Noto.
    """
    chars = set(range(0x3000, 0x3040)) | set(range(0xFF00, 0xFFF0))
    for lead in range(0xA1, 0xF8):
        for trail in range(0xA1, 0xFF):
            try:
                chars.add(ord(bytes([lead, trail]).decode("gb2312")))
            except UnicodeDecodeError:
                pass
    return chars


def noto_half(noto: Path, weight: int, latin: TTFont, out: Path) -> list[str]:
    """Noto at one weight, cut to the charset less the Latin font's code points and
    any glyph taller than the Latin font's cell, with no hinting or layout tables.

    :param noto: Variable Noto Sans SC.
    :param weight: wght axis value.
    :param latin: The Latin font it joins.
    :param out: Where to save it.
    :return: Characters dropped for overflowing the Latin cell.
    """
    font = TTFont(noto)
    opts = subset.Options()
    opts.layout_features = []
    opts.hinting = False
    opts.glyph_names = False
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    unicodes = charset() - set(latin.getBestCmap())
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    for tag in ("GSUB", "GPOS", "GDEF", "BASE", "vhea", "vmtx", "STAT"):
        if tag in font:
            del font[tag]
    instantiateVariableFont(font, {"wght": weight}, inplace=True)
    # Kodi's glyph cell is head's bbox (GUIFontTTF.cpp:292-320): keep the Latin one.
    head, glyf = latin["head"], font["glyf"]
    tall = {
        code
        for code, name in font.getBestCmap().items()
        if glyf[name].numberOfContours
        and (glyf[name].yMax > head.yMax or glyf[name].yMin < head.yMin)
    }
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes - tall)
    sub.subset(font)
    font.save(out)
    return sorted(map(chr, tall))


def rename(font: TTFont, family: str, style: str) -> None:
    """Give the merged font its own names: the OFL reserves the originals.

    :param font: Merged font.
    :param family: New family, e.g. "Copacetic Onest SC".
    :param style: Weight name, e.g. "SemiBold".
    """
    full = f"{family} {style}"
    ps = f"{family.replace(' ', '')}-{style}"
    ribbi = style in ("Regular", "Bold")
    names = {
        1: family if ribbi else full,
        2: style if ribbi else "Regular",
        3: f"{VERSION};{ps}",
        4: full,
        5: f"Version {VERSION}",
        6: ps,
        16: family,
        17: style,
    }
    table = font["name"]
    table.names = [n for n in table.names if n.nameID not in (*names, 25)]
    for name_id, value in names.items():
        table.setName(value, name_id, 3, 1, 0x409)
    copyright_ = table.getDebugName(0)
    table.setName(
        f"{copyright_}. Noto Sans SC: Copyright 2014-2021 Adobe "
        "(http://www.adobe.com/), with Reserved Font Name 'Source'.",
        0,
        3,
        1,
        0x409,
    )


def build(latin_path: Path, noto: Path, weight: int, family: str, style: str, out: Path) -> None:
    """Merge one Latin font with Noto at its weight and save it as out.

    :param latin_path: The skin's Latin font.
    :param noto: Variable Noto Sans SC.
    :param weight: Noto's wght for it.
    :param family: Merged family name.
    :param style: Weight name.
    :param out: The merged .ttf.
    """
    latin = TTFont(latin_path)
    with tempfile.TemporaryDirectory() as tmp:
        half = Path(tmp, "noto.ttf")
        dropped = noto_half(noto, weight, latin, half)
        merged = Merger().merge([latin_path, half])
    for tag, attrs in (("hhea", HHEA), ("OS/2", OS2)):
        for attr in attrs:
            setattr(merged[tag], attr, getattr(latin[tag], attr))
    # CJK Symbols and Punctuation, CJK Unified Ideographs, Halfwidth and Fullwidth Forms
    os2 = merged["OS/2"]
    os2.ulUnicodeRange2 |= 1 << 16 | 1 << 27
    os2.ulUnicodeRange3 |= 1 << 4
    os2.ulCodePageRange1 |= 1 << 18  # GB2312
    rename(merged, family, style)
    merged.save(out)
    print(f"  {out.name}: dropped as taller than the Latin cell: {''.join(dropped)}")


def main() -> None:
    skin, noto, out = map(Path, sys.argv[1:])
    addon = out / ADDON_ID
    res = addon / "resources"
    res.mkdir(parents=True, exist_ok=True)
    for latin, weight, family, style in TARGETS:
        path = res / f"{family.replace(' ', '')}-{style}.ttf"
        build(skin / "fonts" / latin, noto, weight, family, style, path)
        print(path.name, round(path.stat().st_size / 1e6, 2), "MB")
    (addon / "addon.xml").write_text(ADDON_XML.format(id=ADDON_ID, version=VERSION))
    licences = [
        (skin / "fonts" / d / "OFL.txt").read_text() for d in ("Onest", "SofiaSans", "DMMono")
    ]
    heads = [text.split("This Font Software")[0].strip() for text in licences]
    noto_head = "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'"
    body = "This Font Software" + licences[0].split("This Font Software", 1)[1]
    (addon / "LICENSE.txt").write_text("\n".join([*heads, noto_head, "", body]))
    print("wrote", addon)


if __name__ == "__main__":
    main()
