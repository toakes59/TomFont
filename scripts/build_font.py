"""
Step 2 of the font build. Run with FontForge's bundled Python:
  "C:\\Program Files\\FontForgeBuilds\\bin\\ffpython.exe" scripts\\build_font.py

Reads build/metrics.json (produced by align_and_trace.py), imports each
traced EPS outline into the right Unicode slot, and rescales/repositions
every glyph with one shared affine transform -- since every aligned canvas
has the same height and the same baseline row (metrics.json's ascent_px),
one shared transform is enough to bring every glyph into a consistent
font coordinate system (baseline at y=0, y increasing upward).
"""
import json
from pathlib import Path

import fontforge

ROOT = Path(__file__).parent.parent
BUILD = ROOT / "build"

EM = 1000
TARGET_ASCENT = 800          # font units; cap/ascender height target
SIDE_BEARING = 60            # font units of blank space on each side of ink

FONT_NAME = "TomFont"
FAMILY_NAME = "Tom Font"


def main():
    metrics = json.loads((BUILD / "metrics.json").read_text())
    ascent_px = metrics["ascent_px"]
    descent_px = metrics["descent_px"]
    canvas_height = metrics["canvas_height"]

    scale = TARGET_ASCENT / ascent_px
    descent_units = round(descent_px * scale)
    baseline_from_bottom_px = canvas_height - ascent_px

    font = fontforge.font()
    font.encoding = "UnicodeFull"
    font.em = EM
    font.ascent = TARGET_ASCENT
    font.descent = descent_units
    font.fontname = FONT_NAME
    font.familyname = FAMILY_NAME
    font.fullname = FAMILY_NAME
    font.weight = "Regular"
    font.copyright = ""

    space = font.createChar(0x20, "space")
    space.width = round(EM * 0.32)

    count = 0
    for entry in metrics["glyphs"]:
        g = font.createChar(entry["codepoint"], entry["glyphname"])
        g.importOutlines(str(ROOT / entry["eps"]))
        g.transform((
            scale, 0,
            0, scale,
            SIDE_BEARING,
            -baseline_from_bottom_px * scale,
        ))
        g.removeOverlap()
        g.correctDirection()
        g.width = round(entry["width"] * scale) + 2 * SIDE_BEARING
        count += 1

    font.selection.all()
    font.round()

    OUT = BUILD / "TomFont.ttf"
    font.generate(str(OUT))
    font.save(str(BUILD / "TomFont.sfd"))
    print(f"Built {count} glyphs -> {OUT}")
    print(f"ascent={TARGET_ASCENT} descent={descent_units} em={EM}")


if __name__ == "__main__":
    main()