#!/usr/bin/env python3
"""Resize each battlemap to a whole number of Roll20 grid squares.

Roll20 draws a 5-foot square on a 70 px grid, so a map that is a multiple of 70 px
in both directions lines up with the grid without nudging. The generated maps are
about 2353x1610, resized (about a 2% stretch) to 33x23 squares = 2310x1610 px. The DM
asked for maps 1.5x larger per side on 2026-12-05 because fights were too tight.
Encounters in LEGACY keep the old 22x15 (1540x1050) size they were built in Roll20 at.

    python tools/roll20/build_maps.py
Writes tools/roll20/maps/<encounter>__<node>.png and prints the page size to enter
in Roll20 (width x height in squares, at 70 px per square).
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "maps"
SQUARE = 70
COLS, ROWS = 33, 23
LEGACY_SIZE = (22, 15)
LEGACY = {"open-season", "sweethearts-of-sears", "the-blue-wave", "the-demerit-comes-due",
          "the-dust-flats", "the-golden-goose-chase", "the-underspill", "the-verdigris-clearing"}
# Theater-of-the-mind scenes: 16:9 backdrops, not gridded maps. Resized to the page
# width of 1540 px keeping aspect, so no stretch and no grid fit.
BACKDROPS = {"the-underspill/node-a", "the-underspill/node-b", "the-underspill/node-j",
             "open-season/node-a", "open-season/node-b", "open-season/node-c", "open-season/node-d", "open-season/node-e", "open-season/node-f",
             "the-holdout/node-a", "the-holdout/node-d", "the-holdout/hunger-bell", "the-holdout/ending"}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for src in sorted((ROOT / "assets/images/encounters").glob("*/*.png")):
        im = Image.open(src).convert("RGB")
        dst = OUT / f"{src.parent.name}__{src.stem}.png"
        if f"{src.parent.name}/{src.stem}" in BACKDROPS:
            w = 22 * SQUARE
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            im.save(dst, optimize=True)
            print(f"{dst.name}: {im.size[0]}x{im.size[1]} px BACKDROP (no grid; page 22 x {im.size[1] / SQUARE:.1f} units)")
            continue
        cols, rows = LEGACY_SIZE if src.parent.name in LEGACY else (COLS, ROWS)
        im = im.resize((cols * SQUARE, rows * SQUARE), Image.LANCZOS)
        im.save(dst, optimize=True)
        print(f"{dst.name}: {im.size[0]}x{im.size[1]} px = {cols}x{rows} squares")
