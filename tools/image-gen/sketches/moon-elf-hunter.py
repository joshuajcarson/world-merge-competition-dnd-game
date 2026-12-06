"""Moon Elf Hunter base sketch: hunched, bow drawn to the side, arrow nocked, quiver.
Quirk: a white dinner napkin tucked into his collar like a bib, fork and knife in his belt.
    python tools/image-gen/sketches/moon-elf-hunter.py
"""
from sketchlib import canvas, face, figure, glitch, save, SILVER

K = {"nose": (500, 235), "neck": (505, 300),
     "r_sho": (432, 312), "r_elb": (330, 306), "r_wri": (232, 300),      # bow arm, out to image left
     "l_sho": (582, 312), "l_elb": (660, 300), "l_wri": (556, 268),      # string hand pulled to the chin
     "r_hip": (468, 545), "r_kne": (430, 735), "r_ank": (448, 935),      # knees bent, stalking
     "l_hip": (552, 545), "l_kne": (596, 735), "l_ank": (580, 935)}
K.update(face(K["nose"]))

im, d = canvas()
d.rounded_rectangle([590, 190, 640, 420], 12, fill="#5a3a22")              # quiver behind the shoulder
for x in (598, 612, 626):
    d.line([(x, 190), (x + 6, 150)], fill="#8a7a6a", width=5)
figure(d, K, top="#2c2836")
# longbow: a tall arc held at the left hand, string to the drawing hand, arrow across
bx, by = K["r_wri"]
d.arc([bx - 90, by - 230, bx + 50, by + 230], 100, 260, fill="#6b4a2a", width=14)
top_tip, bot_tip = (bx - 8, by - 226), (bx - 8, by + 226)
d.line([top_tip, K["l_wri"], bot_tip], fill="#d8d8d8", width=3)
d.line([K["l_wri"], (bx - 120, by + 6)], fill="#8a6a4a", width=6)
d.polygon([(bx - 120, by - 6), (bx - 150, by + 6), (bx - 120, by + 18)], fill=SILVER)
# the quirk: napkin bib at the collar, fork and knife through the belt
nx, ny = K["neck"]
d.polygon([(nx - 48, ny - 4), (nx + 48, ny - 4), (nx, ny + 110)], fill="#f6f6f2")
d.rectangle([440, 520, 584, 540], fill="#4a3a2a")                         # belt
d.line([(460, 470), (460, 600)], fill=SILVER, width=7)                    # fork handle
for dx in (-10, 0, 10):
    d.line([(460 + dx, 470), (460 + dx, 440)], fill=SILVER, width=4)       # tines
d.line([(490, 450), (490, 600)], fill=SILVER, width=9)                    # knife
glitch(d, [(620, 120, 300), (660, 700, 880), (720, 580, 760)])
save("moon-elf-hunter", im, K)
