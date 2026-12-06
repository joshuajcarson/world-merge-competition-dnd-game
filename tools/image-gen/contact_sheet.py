#!/usr/bin/env python3
"""Put a batch of candidates side by side, lettered A, B, C..., so the DM can pick from one image.

    python contact_sheet.py moon-elf-netter                 # the 4 newest candidates
    python contact_sheet.py moon-elf-netter 532076371 12345 # these seeds, in this order
    python contact_sheet.py the-holdout/node-a --newest 8
    python contact_sheet.py moon-elf-hunter --first sketches/moon-elf-hunter.png

Reads tools/image-gen/candidates/<folder>/<seed>.png and writes
candidates/_sheets/<folder>.jpg (gitignored, like the candidates). Each tile is labelled
with its letter and seed, so the DM can answer "B" and you run --pick with that seed.
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from candidates import CANDIDATES_ROOT


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="Candidate folder under candidates/, e.g. 'gildrot' or 'the-holdout/node-a'")
    ap.add_argument("seeds", nargs="*", help="Seeds to show (default: the newest --newest candidates)")
    ap.add_argument("--newest", type=int, default=4)
    ap.add_argument("--first", type=Path, help="An extra image shown first, untagged by letter (a sketch or an earlier pick)")
    a = ap.parse_args()

    d = CANDIDATES_ROOT / a.folder
    paths = [d / f"{s}.png" for s in a.seeds] or sorted(d.glob("*.png"), key=lambda p: p.stat().st_mtime)[-a.newest:]
    if not paths:
        raise SystemExit(f"No candidates in {d}")
    cells = ([(a.first.stem, a.first)] if a.first else []) + [(f"{chr(65 + i)} {p.stem}", p) for i, p in enumerate(paths)]

    first = Image.open(cells[0][1])
    cols = 3 if len(cells) > 4 else 2
    w = 430 if cols == 3 else 640
    h = round(first.height * w / first.width)
    rows = math.ceil(len(cells) / cols)
    sheet = Image.new("RGB", (cols * (w + 10), rows * (h + 10)), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=26)
    for k, (label, p) in enumerate(cells):
        x, y = (k % cols) * (w + 10), (k // cols) * (h + 10)
        sheet.paste(Image.open(p).convert("RGB").resize((w, h)), (x, y))
        draw.rectangle([x, y, x + draw.textlength(label, font=font) + 16, y + 36], fill="black")
        draw.text((x + 8, y + 4), label, fill="white", font=font)
    out = CANDIDATES_ROOT / "_sheets" / f"{a.folder.replace('/', '__')}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    main()
