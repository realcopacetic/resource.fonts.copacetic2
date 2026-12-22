"""Build resource.fonts.copacetic2: C2's Latin fonts merged with Noto Sans SC, JP
and KR (N243).

usage: build_addon.py SKIN_DIR NOTO_DIR OUT_DIR

SKIN_DIR is a skin.copacetic2 checkout (its fonts/ are the Latin halves); NOTO_DIR
holds NotoSansSC[wght].ttf, NotoSansJP[wght].ttf and NotoSansKR[wght].ttf from
google/fonts ofl/notosans{sc,jp,kr}/. Writes OUT_DIR/resource.fonts.copacetic2/
(add-on folder) and prints each file's size.
Needs fontTools. Plan: coding-notes briefs/2026-11-28-cjk-font-addon.md.
"""

import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

VERSION = "1.1.0"
ADDON_ID = "resource.fonts.copacetic2"

# Noto script: (codecs of its everyday characters, OS/2 Unicode range 2 bits, code page bit)
# Range 2 bits: 16 CJK punctuation, 17 hiragana, 18 katakana, 20 and 24 Hangul, 27 Han.
SCRIPTS = {
    "SC": (("gb2312",), (16, 27), 18),
    "JP": (("cp932", "euc_jis_2004"), (16, 17, 18, 27), 17),
    "KR": (("cp949",), (16, 20, 24, 27), 19),
}

# (Latin file in the skin's fonts/, Noto weight, merged family less its script, style)
TARGETS = [
    ("Onest-Bold.ttf", 700, "Copacetic Onest", "Bold"),
    ("Onest-SemiBold.ttf", 600, "Copacetic Onest", "SemiBold"),
    ("Onest-Medium.ttf", 500, "Copacetic Onest", "Medium"),
    ("SofiaSansExtraCondensed-Bold.ttf", 700, "Copacetic Sofia", "Bold"),
    ("DMMono-Medium.ttf", 500, "Copacetic Mono", "Medium"),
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
        <summary lang="en_GB">Chinese, Japanese and Korean fonts for the Copacetic 2 skin</summary>
        <description lang="en_GB">Onest, Sofia Sans Extra Condensed and DM Mono, each merged with Noto Sans, so Copacetic 2 can show Simplified Chinese, Japanese and Korean.</description>
        <summary lang="zh_CN">Copacetic 2 皮肤的中文、日文和韩文字体</summary>
        <description lang="zh_CN">Onest、Sofia Sans Extra Condensed 和 DM Mono 分别与思源黑体（Noto Sans）合并，让 Copacetic 2 能显示简体中文、日文和韩文。</description>
        <summary lang="ja_JP">Copacetic 2 スキン用の中国語・日本語・韓国語フォント</summary>
        <description lang="ja_JP">Onest、Sofia Sans Extra Condensed、DM Mono をそれぞれ Noto Sans と統合し、Copacetic 2 で簡体字中国語、日本語、韓国語を表示できるようにします。</description>
        <summary lang="ko_KR">Copacetic 2 스킨용 중국어, 일본어, 한국어 글꼴</summary>
        <description lang="ko_KR">Onest, Sofia Sans Extra Condensed, DM Mono를 각각 Noto Sans와 합쳐 Copacetic 2에서 중국어 간체, 일본어, 한국어를 표시할 수 있게 합니다.</description>
    </extension>
</addon>
"""


def charset(codecs: tuple[str, ...]) -> set[int]:
    """The codecs' double-byte characters plus punctuation and full-width forms
    (U+3000–303F, U+FF00–FFEF), up to U+FFFF: Kodi draws none above it.

    :param codecs: Python names of the character sets.
    :return: Code points to keep from Noto.
    """
    chars = set(range(0x3000, 0x3040)) | set(range(0xFF00, 0xFFF0))
    for codec, *pair in product(codecs, range(0x81, 0xFF), range(0x40, 0xFF)):
        text = bytes(pair).decode(codec, "ignore")
        if len(text) == 1 and text <= "\uffff":
            chars.add(ord(text))
    return chars


def noto_half(
    noto: Path, codecs: tuple[str, ...], weight: int, latin: TTFont, out: Path
) -> list[str]:
    """Noto at one weight, cut to the charset less the Latin font's code points and
    any glyph taller than the Latin font's cell, with no hinting or layout tables.

    :param noto: Variable Noto Sans SC, JP or KR.
    :param codecs: Character sets to keep.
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
    unicodes = charset(codecs) - set(latin.getBestCmap())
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
    :param family: New family, e.g. "Copacetic Onest JP".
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
        f"{copyright_}. Noto Sans {family[-2:]}: Copyright 2014-2021 Adobe "
        "(http://www.adobe.com/), with Reserved Font Name 'Source'.",
        0,
        3,
        1,
        0x409,
    )


def build(
    latin_path: Path,
    noto_dir: Path,
    script: str,
    weight: int,
    family: str,
    style: str,
    res: Path,
) -> str:
    """Merge one Latin font with one script's Noto at its weight.

    :param latin_path: The skin's Latin font.
    :param noto_dir: Folder of the variable Noto files.
    :param script: Key of SCRIPTS.
    :param weight: Noto's wght for it.
    :param family: Merged family name.
    :param style: Weight name.
    :param res: Folder for the merged .ttf.
    :return: The file's name, size and the characters left out.
    """
    codecs, ranges, code_page = SCRIPTS[script]
    noto = noto_dir / f"NotoSans{script}[wght].ttf"
    out = res / f"{family.replace(' ', '')}-{style}.ttf"
    latin = TTFont(latin_path)
    with tempfile.TemporaryDirectory() as tmp:
        half = Path(tmp, "noto.ttf")
        dropped = noto_half(noto, codecs, weight, latin, half)
        merged = Merger().merge([latin_path, half])
    for tag, attrs in (("hhea", HHEA), ("OS/2", OS2)):
        for attr in attrs:
            setattr(merged[tag], attr, getattr(latin[tag], attr))
    os2 = merged["OS/2"]
    os2.ulUnicodeRange2 |= sum(1 << bit for bit in ranges)
    os2.ulUnicodeRange3 |= 1 << 4  # Halfwidth and Fullwidth Forms
    os2.ulCodePageRange1 |= 1 << code_page
    rename(merged, family, style)
    merged.save(out)
    size = out.stat().st_size / 1e6
    return f"{out.name} {size:.2f} MB, too tall for the Latin cell: {''.join(dropped)}"


def main() -> None:
    skin, noto_dir, out = map(Path, sys.argv[1:])
    addon = out / ADDON_ID
    res = addon / "resources"
    res.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        jobs = [
            pool.submit(
                build,
                skin / "fonts" / latin,
                noto_dir,
                script,
                weight,
                f"{family} {script}",
                style,
                res,
            )
            for script, (latin, weight, family, style) in product(SCRIPTS, TARGETS)
        ]
        for job in jobs:
            print(job.result())
    (addon / "addon.xml").write_text(ADDON_XML.format(id=ADDON_ID, version=VERSION))
    licences = [
        (skin / "fonts" / d / "OFL.txt").read_text()
        for d in ("Onest", "SofiaSans", "DMMono")
    ]
    heads = [text.split("This Font Software")[0].strip() for text in licences]
    noto_head = "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'"
    # The skin's DM Mono takes some of its Cyrillic letters from Geist Mono.
    geist = "Copyright 2024 The Geist Project Authors (https://github.com/vercel/geist-font)"
    body = "This Font Software" + licences[0].split("This Font Software", 1)[1]
    (addon / "LICENSE.txt").write_text("\n".join([*heads, noto_head, geist, "", body]))
    print("wrote", addon)


if __name__ == "__main__":
    main()
