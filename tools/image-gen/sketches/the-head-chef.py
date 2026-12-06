"""The Head Chef base sketch: an absurdly huge puffy white toque (about three heads tall),
white double-breasted chef's jacket with silver crescent buttons, carving knife raised,
carving fork in the other hand, moonlight glow at the hands.
    python tools/image-gen/sketches/the-head-chef.py
"""
from sketchlib import canvas, face, figure, glitch, save, SILVER

K = {"nose": (512, 372), "neck": (512, 438),
     "r_sho": (436, 450), "r_elb": (392, 570), "r_wri": (376, 680),     # fork hand, down
     "l_sho": (588, 450), "l_elb": (690, 400), "l_wri": (716, 290),     # knife hand, raised
     "r_hip": (470, 670), "r_kne": (462, 825), "r_ank": (458, 975),
     "l_hip": (554, 670), "l_kne": (562, 825), "l_ank": (566, 975)}
K.update(face(K["nose"]))

im, d = canvas()
# moonlight glow at the hands (behind them)
for (x, y) in (K["r_wri"], K["l_wri"]):
    d.ellipse([x - 60, y - 60, x + 60, y + 60], fill="#2a3150")
figure(d, K, top="#f2f2f2", legs="#33333a", sleeves="#e8e8e8")
# double-breasted jacket: two rows of silver crescent buttons, collar
for x in (488, 536):
    for y in (490, 550, 610):
        d.arc([x - 10, y - 10, x + 10, y + 10], 200, 340, fill=SILVER, width=5)
d.rectangle([470, 432, 554, 452], fill="#ffffff", outline="#b8b8c0")
# the toque: band on the head, then a huge puffy top three heads tall
hx, hy = K["nose"]
d.rectangle([hx - 52, hy - 110, hx + 52, hy - 60], fill="#ffffff", outline="#c8c8d0", width=3)
for cx, cy, r in ((hx, hy - 200, 110), (hx - 76, hy - 235, 74), (hx + 76, hy - 235, 74),
                  (hx - 38, hy - 272, 80), (hx + 38, hy - 272, 80)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#fbfbfb", outline="#d0d0d8", width=3)
for x in range(hx - 40, hx + 41, 20):
    d.line([(x, hy - 112), (x, hy - 170)], fill="#d8d8e0", width=3)             # pleats
# long carving knife raised; carving fork down
kx, ky = K["l_wri"]
d.rectangle([kx - 8, ky - 10, kx + 8, ky + 40], fill="#3b2a15")
d.polygon([(kx - 10, ky - 10), (kx + 10, ky - 10), (kx + 4, ky - 230), (kx - 4, ky - 215)], fill=SILVER)
fx, fy = K["r_wri"]
d.line([(fx, fy), (fx - 6, fy + 170)], fill=SILVER, width=7)
for dx in (-10, 8):
    d.line([(fx - 6 + dx, fy + 170), (fx - 6 + dx, fy + 220)], fill=SILVER, width=5)
glitch(d, [(720, 140, 330), (780, 690, 880), (280, 230, 380)])
save("the-head-chef", im, K)
