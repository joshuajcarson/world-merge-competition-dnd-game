"""Shared pieces for token base sketches (img2img input for generate_npc_portrait.py --init).

A sketch only places things: pose, silhouette, props and palette. Forge repaints it at
--denoise 0.7, which keeps those and replaces the flat shapes with detail (0.6 stays too
close to the sketch). Each character script defines its OpenPose keypoints K, draws its
body with figure() and its props, and writes <slug>.png and <slug>.pose.png.
"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
W = H = 1024
ORDER = ["nose", "neck", "r_sho", "r_elb", "r_wri", "l_sho", "l_elb", "l_wri", "r_hip", "r_kne",
         "r_ank", "l_hip", "l_kne", "l_ank", "r_eye", "l_eye", "r_ear", "l_ear"]
PALE, SILVER, VIOLET, VOID = "#d8dff0", "#c9cfe0", "#7d5cc6", "#0d0d14"


def face(nose):
    """Eye and ear keypoints around a nose point, for a figure facing the viewer."""
    x, y = nose
    return {"r_eye": (x - 18, y - 14), "l_eye": (x + 18, y - 14), "r_ear": (x - 44, y - 4), "l_ear": (x + 44, y - 4)}


def pose_image(K):
    """OpenPose COCO-18 skeleton on black, the format the ControlNet expects (module None)."""
    im = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(im)
    colors = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0),
              (0, 255, 0), (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255),
              (0, 0, 255), (85, 0, 255), (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]
    limbs = [(2, 3), (2, 6), (3, 4), (4, 5), (6, 7), (7, 8), (2, 9), (9, 10), (10, 11), (2, 12),
             (12, 13), (13, 14), (2, 1), (1, 15), (15, 17), (1, 16), (16, 18)]
    for i, (a, b) in enumerate(limbs):
        d.line([K[ORDER[a - 1]], K[ORDER[b - 1]]], fill=tuple(int(v * 0.6) for v in colors[i]), width=16)
    for i, name in enumerate(ORDER):
        x, y = K[name]
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=colors[i])
    return im


def canvas():
    im = Image.new("RGB", (W, H), VOID)
    return im, ImageDraw.Draw(im)


def limb(d, pts, color, width):
    d.line(pts, fill=color, width=width, joint="curve")


def figure(d, K, top, legs="#2c2836", boots="#1b1922", sleeves=None, shoulders_w=None, hair=True):
    """Moon elf body: legs, torso (colour `top`), arms, hands, head. Props go before or after."""
    sleeves = sleeves or top
    for hip, kne, ank in (("r_hip", "r_kne", "r_ank"), ("l_hip", "l_kne", "l_ank")):
        limb(d, [K[hip], K[kne], K[ank]], legs, 62)
        x, y = K[ank]
        d.rounded_rectangle([x - 36, y - 28, x + 40, y + 22], 10, fill=boots)
    (sx1, sy), (sx2, _) = K["r_sho"], K["l_sho"]
    (hx1, hy), (hx2, _) = K["r_hip"], K["l_hip"]
    pad = shoulders_w or 14
    d.polygon([(sx1 - pad, sy - 14), (sx2 + pad, sy - 14), (hx2 + 22, hy + 15), (hx1 - 22, hy + 15)], fill=top)
    for sho, elb, wri in (("r_sho", "r_elb", "r_wri"), ("l_sho", "l_elb", "l_wri")):
        limb(d, [K[sho], K[elb], K[wri]], sleeves, 44)
        x, y = K[wri]
        d.ellipse([x - 21, y - 21, x + 21, y + 21], fill=PALE)
    head(d, K["nose"], hair)


def head(d, nose, hair=True):
    """Gaunt moon elf head with the set's unhinged look: glowing staring eyes, too-wide grin."""
    x, y = nose
    if hair:  # long white strands falling either side of the face, not over it
        for s in (-1, 1):
            d.polygon([(x + s * 30, y - 70), (x + s * 62, y - 40), (x + s * 74, y + 150), (x + s * 40, y + 140)], fill="#eef0ff")
    for s in (-1, 1):  # long pointed ears
        d.polygon([(x + s * 40, y - 10), (x + s * 98, y - 62), (x + s * 44, y + 18)], fill=PALE)
    d.ellipse([x - 46, y - 72, x + 46, y + 62], fill=PALE)                     # face
    d.chord([x - 50, y - 84, x + 50, y - 20], 180, 360, fill="#eef0ff") if hair else None
    for s in (-1, 1):
        d.ellipse([x + s * 30 - 8, y + 8, x + s * 30 + 8, y + 40], fill="#aab3c8")  # hollow cheeks
        ex = x + s * 19
        d.ellipse([ex - 15, y - 30, ex + 15, y], fill="#bfe8ff", outline="#5fc8ff", width=4)  # glowing eyes
        d.ellipse([ex - 3, y - 18, ex + 3, y - 12], fill="#000000")                   # pinprick pupils
    d.chord([x - 30, y + 14, x + 30, y + 46], 0, 180, fill="#f4f4f4", outline="#3a2030", width=3)  # grin
    for tx in range(x - 22, x + 24, 9):
        d.line([(tx, y + 30), (tx, y + 44)], fill="#3a2030", width=2)


def glitch(d, rows):
    """Horizontal violet/silver streaks: the Glitch-Corrupted Render accent."""
    for i, (y, x0, x1) in enumerate(rows):
        d.rectangle([x0, y, x1, y + 6], fill=(VIOLET, SILVER)[i % 2])


def save(slug, im, K):
    im.save(HERE / f"{slug}.png")
    pose_image(K).save(HERE / f"{slug}.pose.png")
    print("wrote", HERE / f"{slug}.png", "and", HERE / f"{slug}.pose.png")
