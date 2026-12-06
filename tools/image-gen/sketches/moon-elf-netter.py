"""Base sketch + OpenPose skeleton for the Moon Elf Netter token (img2img input).

Prompts alone never put the net in his hands, so this places it: arms spread at shoulder
height, a weighted rope net hanging between the hands, glaive across the back.
    python tools/image-gen/sketches/moon-elf-netter.py
writes moon-elf-netter.png and moon-elf-netter.pose.png next to this file.
"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
W = H = 1024

# OpenPose COCO-18 keypoints, image coords (person faces the viewer: their right is image left)
K = {
    "nose": (512, 200), "neck": (512, 268),
    "r_sho": (432, 278), "r_elb": (318, 300), "r_wri": (204, 330),
    "l_sho": (592, 278), "l_elb": (706, 300), "l_wri": (820, 330),
    "r_hip": (468, 530), "r_kne": (458, 730), "r_ank": (452, 935),
    "l_hip": (556, 530), "l_kne": (566, 730), "l_ank": (572, 935),
    "r_eye": (494, 186), "l_eye": (530, 186), "r_ear": (468, 196), "l_ear": (556, 196),
}


def sketch():
    im = Image.new("RGB", (W, H), "#0d0d14")
    d = ImageDraw.Draw(im)
    pale, leather, dark, rope, silver, violet = "#d8dff0", "#2c2836", "#1b1922", "#c8b28a", "#c9cfe0", "#7d5cc6"
    # glaive across the back (behind everything)
    d.line([(330, 840), (715, 120)], fill="#5a4a3a", width=14)
    d.polygon([(715, 120), (770, 70), (760, 150), (735, 140)], fill=silver)
    # hair behind the head
    d.polygon([(450, 160), (574, 160), (600, 330), (424, 330)], fill="#eef0ff")
    # legs and boots
    for hip, kne, ank in (("r_hip", "r_kne", "r_ank"), ("l_hip", "l_kne", "l_ank")):
        d.line([K[hip], K[kne], K[ank]], fill=leather, width=64, joint="curve")
        x, y = K[ank]
        d.rounded_rectangle([x - 36, y - 30, x + 40, y + 20], 10, fill=dark)
    # torso: leather armor with crescent studs, belt
    d.polygon([(420, 262), (604, 262), (580, 545), (444, 545)], fill=leather)
    d.rectangle([444, 500, 580, 525], fill="#4a3a2a")
    for x, y in ((470, 320), (554, 320), (470, 400), (554, 400), (512, 450)):
        d.arc([x - 14, y - 14, x + 14, y + 14], 200, 340, fill=silver, width=5)
    # arms (sleeves) and hands
    for sho, elb, wri in (("r_sho", "r_elb", "r_wri"), ("l_sho", "l_elb", "l_wri")):
        d.line([K[sho], K[elb], K[wri]], fill=leather, width=44, joint="curve")
        x, y = K[wri]
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=pale)
    # head, pointed ears, hollow cheeks, eyes
    d.polygon([(470, 190), (420, 150), (478, 215)], fill=pale)
    d.polygon([(554, 190), (604, 150), (546, 215)], fill=pale)
    d.ellipse([462, 140, 562, 250], fill=pale)
    d.ellipse([474, 205, 490, 235], fill="#aab3c8"); d.ellipse([534, 205, 550, 235], fill="#aab3c8")
    d.ellipse([484, 180, 502, 190], fill=violet); d.ellipse([522, 180, 540, 190], fill=violet)
    # the net: top rope hand to hand (slight sag), bottom edge hangs lower in the middle
    lx, ly = K["r_wri"]; rx, ry = K["l_wri"]
    top = lambda t: (lx + (rx - lx) * t, ly + 40 * 4 * t * (1 - t))
    bot = lambda t: (lx + 30 + (rx - lx - 60) * t, 560 + 110 * 4 * t * (1 - t))
    for i in range(15):                                   # strands top to bottom
        t = i / 14
        d.line([top(t), bot(t)], fill=rope, width=6)
    for j in range(1, 8):                                 # cross strands
        s = j / 7
        pts = [tuple(a + (b - a) * s for a, b in zip(top(i / 30), bot(i / 30))) for i in range(31)]
        d.line(pts, fill=rope, width=6)
    d.line([top(i / 30) for i in range(31)], fill=rope, width=12)
    for i in range(9):                                    # lead weights on the bottom edge
        x, y = bot(i / 8)
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill="#55585f", outline="#2a2a30", width=3)
    # glitch accents: violet / silver streaks off the net
    for y, x0, x1, c in ((610, 140, 330, violet), (640, 700, 900, silver), (700, 600, 760, violet)):
        d.rectangle([x0, y, x1, y + 6], fill=c)
    return im


def pose():
    im = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(im)
    order = ["nose", "neck", "r_sho", "r_elb", "r_wri", "l_sho", "l_elb", "l_wri", "r_hip", "r_kne",
             "r_ank", "l_hip", "l_kne", "l_ank", "r_eye", "l_eye", "r_ear", "l_ear"]
    colors = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0),
              (0, 255, 0), (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255),
              (0, 0, 255), (85, 0, 255), (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]
    limbs = [(2, 3), (2, 6), (3, 4), (4, 5), (6, 7), (7, 8), (2, 9), (9, 10), (10, 11), (2, 12),
             (12, 13), (13, 14), (2, 1), (1, 15), (15, 17), (1, 16), (16, 18)]
    for i, (a, b) in enumerate(limbs):
        c = tuple(int(v * 0.6) for v in colors[i])
        d.line([K[order[a - 1]], K[order[b - 1]]], fill=c, width=16)
    for i, name in enumerate(order):
        x, y = K[name]
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=colors[i])
    return im


if __name__ == "__main__":
    sketch().save(HERE / "moon-elf-netter.png")
    pose().save(HERE / "moon-elf-netter.pose.png")
    print("wrote", HERE / "moon-elf-netter.png", "and", HERE / "moon-elf-netter.pose.png")
