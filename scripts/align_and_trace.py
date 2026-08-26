"""
Step 1 of the font build.

Your cropped glyph PNGs (imgs/*.png) are each tightly bound to their own
ink, so they have no shared baseline. This script recovers that shared
baseline by finding each cropped glyph's exact location inside the original
full scan (imgs/All.png) via template matching, then repaints every glyph
onto a common-height canvas so the baseline lands on the same pixel row
everywhere. It then thresholds each aligned glyph to black/white and traces
it to an SVG outline with potrace.

Output:
  build/aligned/<uid>.png   -- debug: aligned bilevel raster
  build/traced/<uid>.eps    -- vector outline, ready for FontForge
  build/metrics.json        -- per-glyph width + shared ascent/descent (px)

<uid> is "u" + the 4-digit hex codepoint (e.g. u0041), not the glyph name,
because Windows filesystems are case-insensitive and would collide "A" vs "a".
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from manifest import ROWS, ALL_SCAN

ROOT = Path(__file__).parent.parent
IMGS = ROOT / "imgs"
BUILD = ROOT / "build"
ALIGNED = BUILD / "aligned"
TRACED = BUILD / "traced"
POTRACE = Path(r"C:\Program Files\FontForgeBuilds\bin\potrace.exe")

INK_THRESHOLD = 200        # grayscale value below which a pixel counts as ink
MATCH_CONFIDENCE_MIN = 0.85
MAX_COMPONENT_GAP = 15     # px; ink further than this from the main stroke
                            # cluster is stray (not part of the glyph) and
                            # gets dropped. Calibrated so it keeps legitimate
                            # multi-part glyphs (i, j, :, ;, =, % -- max ~13px
                            # gap) but drops unrelated marks (~19px+ away).


def drop_stray_ink(gray: np.ndarray) -> np.ndarray:
    """Removes ink blobs that aren't connected (within MAX_COMPONENT_GAP) to
    the glyph's main stroke cluster -- e.g. a neighboring character's mark
    that a generous crop box happened to catch."""
    mask = (gray < INK_THRESHOLD).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 2:  # just background + at most one component
        return gray
    pts = {i: np.column_stack(np.where(labels == i)) for i in range(1, n)}
    areas = {i: stats[i][4] for i in range(1, n)}
    keep = {max(areas, key=areas.get)}
    changed = True
    while changed:
        changed = False
        for i in range(1, n):
            if i in keep:
                continue
            for j in keep:
                d = np.min(np.linalg.norm(pts[i][:, None, :] - pts[j][None, :, :], axis=2))
                if d <= MAX_COMPONENT_GAP:
                    keep.add(i)
                    changed = True
                    break
    if len(keep) == n - 1:
        return gray
    out = gray.copy()
    for i in range(1, n):
        if i not in keep:
            out[labels == i] = 255
    return out


def detect_line_centers(scan_gray: np.ndarray) -> list[tuple[float, int]]:
    """Returns (center_y, thickness_px) for each ruled line band."""
    h, w = scan_gray.shape
    row_avg = scan_gray.mean(axis=1)
    dark = row_avg < 230
    lines = []
    y = 0
    while y < h:
        if dark[y]:
            start = y
            while y < h and dark[y]:
                y += 1
            lines.append(((start + y - 1) / 2, y - start))
        else:
            y += 1
    return lines


def main():
    ALIGNED.mkdir(parents=True, exist_ok=True)
    TRACED.mkdir(parents=True, exist_ok=True)

    scan_gray = cv2.imread(str(IMGS / ALL_SCAN), cv2.IMREAD_GRAYSCALE)
    if scan_gray is None:
        sys.exit(f"Could not read {IMGS / ALL_SCAN}")

    line_centers = detect_line_centers(scan_gray)
    # line_centers[0] is the blank rule at the very top of the page, above
    # row 0's writing -- each row's baseline is the *next* line down.
    if len(line_centers) < len(ROWS) + 1:
        sys.exit(
            f"Only detected {len(line_centers)} ruled lines in {ALL_SCAN}, "
            f"need at least {len(ROWS) + 1} for the rows in manifest.py"
        )
    print(f"Detected {len(line_centers)} ruled lines; using lines 1..{len(ROWS)}.")
    line_thickness = max(t for _, t in line_centers[1:len(ROWS) + 1])

    records = []  # dict per glyph: name, codepoint, width, height, baseline_offset, gray
    for row_idx, row in enumerate(ROWS):
        line_y, _ = line_centers[row_idx + 1]
        for filename, glyphname, codepoint in row:
            path = IMGS / filename
            tmpl = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
            if tmpl is None:
                sys.exit(f"Missing/unreadable source image: {path}")
            res = cv2.matchTemplate(scan_gray, tmpl, cv2.TM_CCOEFF_NORMED)
            _, maxval, _, maxloc = cv2.minMaxLoc(res)
            if maxval < MATCH_CONFIDENCE_MIN:
                print(f"  WARNING low match confidence for {filename}: {maxval:.3f}")
            match_x, match_y = maxloc
            height, width = tmpl.shape
            baseline_offset = line_y - match_y  # px from top of crop down to baseline
            cleaned = drop_stray_ink(tmpl)
            records.append({
                "filename": filename,
                "glyphname": glyphname,
                "codepoint": codepoint,
                "width": width,
                "height": height,
                "baseline_offset": baseline_offset,
                "match_y": match_y,
                "match_confidence": float(maxval),
                "gray": cleaned,
            })

    ascent_px = max(r["baseline_offset"] for r in records)
    descent_px = max(r["height"] - r["baseline_offset"] for r in records)
    canvas_height = int(round(ascent_px + descent_px)) + 2  # +2px safety margin

    print(f"Shared canvas: ascent={ascent_px:.1f}px descent={descent_px:.1f}px "
          f"height={canvas_height}px")

    metrics = {"ascent_px": ascent_px, "descent_px": descent_px,
               "canvas_height": canvas_height, "glyphs": []}

    # Windows filesystems are case-insensitive, so "A.png" and "a.png" would
    # collide -- key every build artifact off the codepoint instead.
    mask_half = line_thickness // 2 + 1
    all_line_ys = [c for c, _ in line_centers]

    for r in records:
        canvas = np.full((canvas_height, r["width"]), 255, dtype=np.uint8)
        y_offset = int(round(ascent_px - r["baseline_offset"]))
        y_offset = max(0, min(y_offset, canvas_height - r["height"]))
        canvas[y_offset:y_offset + r["height"], :] = r["gray"]

        # Strip any fragment of the source scan's ruled lines that this
        # crop happened to catch -- not just the glyph's own baseline, but
        # any line a tall ascender or long descender (e.g. g, y) crosses
        # into. Every ruled line's position in this glyph's own crop is
        # known exactly (match_y), so map each one into canvas space.
        for line_y in all_line_ys:
            canvas_y = int(round(line_y - r["match_y"] + y_offset))
            lo = max(0, canvas_y - mask_half)
            hi = min(canvas_height, canvas_y + mask_half + 1)
            if lo < hi:
                canvas[lo:hi, :] = 255

        bilevel = (canvas < INK_THRESHOLD).astype(np.uint8) * 255
        uid = f"u{r['codepoint']:04X}"

        # PBM wants 1=black; PIL's mode "1" treats nonzero as white, so invert.
        pbm_img = Image.fromarray(255 - bilevel).convert("1")

        aligned_png = ALIGNED / f"{uid}.png"
        Image.fromarray(bilevel).save(aligned_png)

        pbm_path = ALIGNED / f"{uid}.pbm"
        pbm_img.save(pbm_path)

        eps_path = TRACED / f"{uid}.eps"
        subprocess.run(
            [str(POTRACE), "-e", "-c", "-o", str(eps_path), str(pbm_path)],
            check=True,
        )

        metrics["glyphs"].append({
            "glyphname": r["glyphname"],
            "codepoint": r["codepoint"],
            "width": r["width"],
            "eps": str(eps_path.relative_to(ROOT)).replace("\\", "/"),
            "match_confidence": r["match_confidence"],
        })

    (BUILD / "metrics.json").write_text(json.dumps(metrics, indent=2))
    low_conf = [g for g in metrics["glyphs"] if g["match_confidence"] < MATCH_CONFIDENCE_MIN]
    print(f"Traced {len(metrics['glyphs'])} glyphs -> build/traced/*.svg")
    if low_conf:
        print(f"{len(low_conf)} glyph(s) had low match confidence, check them:")
        for g in low_conf:
            print(f"  {g['glyphname']}: {g['match_confidence']:.3f}")


if __name__ == "__main__":
    main()