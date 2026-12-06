"""Moon Elf Butcher base sketch: broad, a huge blood-smeared leather apron from chest to
shins, a meat cleaver hanging from each hand, butcher's hooks at the hip.
    python tools/image-gen/sketches/moon-elf-butcher.py
"""
from sketchlib import canvas, face, figure, glitch, save, SILVER

K = {"nose": (512, 215), "neck": (512, 285),
     "r_sho": (408, 300), "r_elb": (366, 440), "r_wri": (350, 580),
     "l_sho": (616, 300), "l_elb": (658, 440), "l_wri": (674, 580),
     "r_hip": (462, 545), "r_kne": (452, 740), "r_ank": (446, 940),
     "l_hip": (562, 545), "l_kne": (572, 740), "l_ank": (578, 940)}
K.update(face(K["nose"]))

im, d = canvas()
figure(d, K, top="#2c2836", shoulders_w=24)
# the apron: neck strap, bib, wide skirt to the shins, blood smears
apron, dark_blood, blood = "#7a5232", "#3a0d0d", "#6b1a1a"
nx, ny = K["neck"]
d.line([(nx - 40, ny + 30), (nx, ny - 10), (nx + 40, ny + 30)], fill=apron, width=12)
d.polygon([(nx - 62, ny + 30), (nx + 62, ny + 30), (nx + 70, 520), (nx + 120, 545), (nx + 105, 870),
           (nx - 105, 870), (nx - 120, 545), (nx - 70, 520)], fill=apron, outline="#3b2a15")
d.rectangle([nx - 122, 522, nx + 122, 546], fill="#4a3220")                 # waist tie
for (x, y, w, h) in ((470, 400, 60, 90), (548, 620, 70, 120), (452, 700, 50, 70), (530, 330, 30, 40)):
    d.ellipse([x, y, x + w, y + h], fill=blood)
    d.ellipse([x + 8, y + 10, x + w - 14, y + h - 20], fill=dark_blood)
# cleavers hanging from each hand
for (hx, hy), s in ((K["r_wri"], -1), (K["l_wri"], 1)):
    d.rectangle([hx - 8, hy, hx + 8, hy + 50], fill="#3b2a15")
    blade = [hx - 6 + min(0, s) * 70, hy + 45, hx + 6 + max(0, s) * 70, hy + 150]
    d.rectangle(blade, fill=SILVER, outline="#6a707a", width=3)
    d.rectangle([blade[0] + 10, blade[3] - 30, blade[2] - 10, blade[3] - 10], fill=blood)
# butcher's hooks on a chain at the left hip
for i, x in enumerate((372, 392, 412)):
    d.line([(x, 545), (x, 600 + i * 12)], fill="#5a5f6a", width=4)
    d.arc([x - 14, 590 + i * 12, x + 14, 625 + i * 12], 0, 200, fill=SILVER, width=5)
glitch(d, [(640, 150, 320), (700, 720, 900), (300, 640, 780)])
save("moon-elf-butcher", im, K)
