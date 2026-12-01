"""python salon.py [samples] [width]: wide still of the reception, used as a section background."""
import sys
from props import *

RED2 = "#6E1026"


def salon():
    LW, LD, LH = 9.6, 5.0, 3.1
    wall = plaster("#F1EDE7")
    box(LW, LD, 0.04, plain("#B8966B", 0.6), 0, 0, -0.06, r=0)
    n = 26
    for i in range(n):
        y = -LD / 2 + (i + 0.5) * LD / n
        x = -LW / 2 - random.uniform(0, 1.4)
        while x < LW / 2:
            l = random.uniform(1.5, 2.6)
            box(l - 0.003, LD / n - 0.003, 0.02, oak(1.0), x + l / 2, y, -0.02, r=0.002, seg=1, grain=0)
            x += l
    box(LW, LD, 0.04, plaster("#FAF9F7"), 0, 0, LH, r=0)
    Yb = LD / 2
    # back wall with arched shelves on the right, slat panel in the middle
    bx = wall_with_niches(LW, LH, 0.34, [(2.35, 0.0, 1.5, 2.45), (4.0, 0.0, 1.1, 2.45), (0.75, 0.0, 1.1, 2.45)], wall, plaster(RED2), Yb - 0.17)
    box(LW, 0.02, LH, plaster(RED2), 0, Yb, 0, r=0)
    cols = ["#F6F3EE", "#9DD0C8", "#6E1026", "#F6F3EE", "#E7C9BE", "#C9A469", "#F6F3EE", "#26282B"]
    rnd = random.Random(5)
    for cx, w in ((2.35, 1.5), (4.0, 1.1), (0.75, 1.1)):
        for k, zz in enumerate((0.55, 1.0, 1.45, 1.9)):
            half = w / 2 - 0.01
            dz = zz + 0.05 - (2.45 - w / 2)
            if dz > 0:
                half = max(0.2, max(0, (w / 2) ** 2 - dz ** 2) ** 0.5 - 0.02)
            box(half * 2, 0.24, 0.028, pale_oak(1.0), cx, Yb - 0.15, zz, r=0.004, grain=0)
            box(half * 2 - 0.08, 0.01, 0.006, glow("#FFE2BC", 10), cx, Yb - 0.05, zz - 0.01, r=0)
            area(cx, Yb - 0.12, zz - 0.015, half * 2 - 0.08, 0.03, 4, "#FFE2BC", rot=(radians(12), 0, 0))
            x = cx - half + 0.09
            while x < cx + half - 0.07:
                t = rnd.random()
                c = rnd.choice(cols)
                if t < 0.3:
                    pump(x, Yb - 0.15, zz + 0.028, rnd.uniform(0.16, 0.22), 0.034, c)
                elif t < 0.55:
                    jar(x, Yb - 0.15, zz + 0.028, 0.045, rnd.uniform(0.05, 0.075), c)
                elif t < 0.8:
                    bottle(x, Yb - 0.15, zz + 0.028, rnd.uniform(0.14, 0.2), 0.032, rnd.choice(["#7A4A20", "#EAF0EE", "#6E1026"]), "#C9A469")
                else:
                    towel_roll(0.05, 0.2, terry(rnd.choice(["#F3F1EC", "#A9D2CC"])), x + 0.02, Yb - 0.15, zz + 0.08, rot=(0, 0, pi / 2), seed=int(x * 50))
                x += rnd.uniform(0.11, 0.17)
    # left: window wall with curtains and sofa
    window_light(-2.7, 0.06, 2.9, 2.7, Yb - 0.36, 110, "#F2F7FF", bars=4)
    for s in (-1, 1):
        curtain(0.75, 2.9, linen("#EFE9DF"), -2.7 + s * 1.5, Yb - 0.5, 0.02, folds=8, depth=0.055, seed=s + 3)
    tube([(-4.5, Yb - 0.5, 2.94), (-0.9, Yb - 0.5, 2.94)], 0.014, brass(), smooth_pts=0)
    bl = boucle("#F6F2EB")
    so = [upholstered(2.2, 0.92, 0.2, bl, 0, 0, 0.1, r=0.07, crown=0.0, seed=1)]
    for i in range(3):
        so.append(upholstered(0.69, 0.8, 0.17, bl, (i - 1) * 0.695, -0.05, 0.28, r=0.06, crown=0.03, seed=i + 2))
    so.append(upholstered(2.2, 0.2, 0.44, bl, 0, 0.4, 0.26, r=0.085, crown=0.0, seed=8))
    for s in (-1, 1):
        so.append(upholstered(0.2, 0.92, 0.32, bl, s * 1.05, 0, 0.22, r=0.085, crown=0.0, seed=9 + s))
    so.append(pillow(0.54, 0.5, 0.2, linen(RED2), -0.7, 0.16, 0.68, rot=(radians(72), 0, 0.12), seed=1))
    so.append(pillow(0.5, 0.46, 0.18, linen("#A9D2CC"), 0.66, 0.14, 0.66, rot=(radians(70), 0, -0.1), seed=2))
    group(so, (-2.75, 1.15, 0))
    rug(1.2, boucle("#F0EADF"), -2.6, -0.1, 1.2, 0.7)
    cyl(0.4, 0.04, stone("#F2EFEA"), -2.6, -0.1, 0.34, seg=80, bevel=0.012)
    fluted(0.22, 0.34, pale_oak(1.0), -2.6, -0.1, 0.0, n=24)
    model("ceramic_vase_01", (-2.5, -0.05, 0.38), 0.4, height=0.24)
    candle(-2.78, -0.16, 0.38, 0.1, 0.038, 0.6)
    barrel(-4.05, -0.35, radians(105), linen("#A9D2CC"), 0.42, 0.38, 0.1, 0.32)
    # right: reception desk with fluted front
    dx, dy = 2.4, 0.35
    for i in range(62):
        a = i / 61
        px = dx - 1.45 + a * 2.9
        cyl(0.026, 1.0, pale_oak(1.02), px, dy - 0.32, 0.04, seg=16)
    box(2.9, 0.6, 1.02, pale_oak(0.95), dx, dy, 0.02, r=0.01, grain=2)
    box(3.1, 0.78, 0.06, stone("#F5F2ED"), dx, dy - 0.02, 1.05, r=0.018, seg=4)
    box(2.9, 0.02, 0.01, glow("#FFE2BC", 8), dx, dy - 0.36, 1.03, r=0)
    area(dx, dy - 0.38, 1.02, 2.9, 0.04, 8, "#FFE2BC", rot=(radians(-10), 0, 0))
    plant_pot(0.75, 0.75, "pachira_aquatica_01", 1.45, 0.46, 0.22, "#F4F2EE", only=["bark_d", "leaves_d"], rot=0.4, dec=0.6)
    plant_pot(4.5, 0.3, "pachira_aquatica_01", 1.3, 0.44, 0.21, "#E9E4DC", only=["bark_c", "leaves_c"], rot=2.4, dec=0.7)
    plant_pot(-4.45, 1.5, "pachira_aquatica_01", 1.5, 0.44, 0.21, "#F4F2EE", only=["bark_d", "leaves_d"], rot=2.0, dec=0.6)
    model("ceramic_vase_04", (3.5, dy, 1.11), 0.2, height=0.22)
    for i in range(3):
        towel_roll(0.055, 0.26, terry(["#F3F1EC", RED2, "#F3F1EC"][i]), 1.35 + i * 0.12, dy, 1.17, rot=(0, 0, pi / 2), seed=i)
    polish(2.9, dy - 0.2, 1.11, RED2, 1.2)
    polish(3.0, dy - 0.16, 1.11, "#E48C98", 1.2)
    rattan(1.75, 0.1, 2.08, 0.34, 0.26, 0.76, 16)
    rattan(3.05, 0.1, 2.08, 0.34, 0.26, 0.76, 16)
    globe(-2.6, -0.1, 2.2, 0.16, 0.74, 14, "#FFF0DA")
    for s in (-1, 1):
        box(0.1, LD, LH, wall, s * LW / 2, 0, 0, r=0)
    area(0, -0.4, LH - 0.03, 7.5, 2.2, 150, "#FFF4E6")
    area(0, -5.5, 3.2, 9, 2.6, 190, "#FFFFFF", rot=(radians(64), 0, 0))
    world(0.32, "#FFFFFF")


if __name__ == "__main__":
    samples = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1100
    reset(11)
    salon()
    camera((0, -8.4, 1.62), (0, 0, 1.5), 48)
    setup(samples, w, int(w * 0.44))
    shot(os.path.join(os.environ["SPA_OUT"], "salon.png"))
