# SVG-Grafiken der neuen Designs zur Auswahl (designs-neu.css) – lesbar geschrieben, beim Erzeugen kodiert.
import math
import random

from svgs import NS, f, uri  # noqa: F401  (uri wird von neu.py über dieses Modul benutzt)


def rnd(seed):
    return random.Random(seed)


def n0(v):
    s = f"{v:.0f}"
    return "0" if s == "-0" else s


def tight(d):
    """Pfaddaten kürzen: vor einem Minus braucht es kein Leerzeichen."""
    return d.replace(" -", "-")


def bucket(store, key, seg):
    store.setdefault(key, []).append(seg)


def smooth_closed(pts):
    """Geschlossene Catmull-Rom-Kurve durch pts – als kurzer relativer Pfad (c, danach nur noch s)."""
    p = [(round(x), round(y)) for x, y in pts]
    n = len(p)

    def c2(i):  # Kontrollpunkt vor p[i+1]
        a, b, q = p[i % n], p[(i + 2) % n], p[(i + 1) % n]
        return (q[0] - (b[0] - a[0]) / 6, q[1] - (b[1] - a[1]) / 6)

    x0, y0 = p[0]
    a = (x0 + (p[1][0] - p[-1][0]) / 6, y0 + (p[1][1] - p[-1][1]) / 6)
    b = c2(0)
    out = [f"M{x0} {y0}c{n0(a[0] - x0)} {n0(a[1] - y0)} {n0(b[0] - x0)} {n0(b[1] - y0)} {p[1][0] - x0} {p[1][1] - y0}"]
    for i in range(1, n):
        cx, cy = p[i]
        b = c2(i)
        q = p[(i + 1) % n]
        out.append(f"s{n0(b[0] - cx)} {n0(b[1] - cy)} {q[0] - cx} {q[1] - cy}")
    return tight(" ".join(out).replace(" s", "s")) + "z"



# ====================================================================== Lavendel
def lav_field():
    """Lavendelreihen laufen zum Horizont zusammen, dahinter blasse Hügel."""
    r = rnd(3)
    vx, vy, h = 300, 96, 300
    out = [
        "<defs><linearGradient id='s' x2='0' y2='1'><stop offset='0' stop-color='#9c86c9'/><stop offset='1' stop-color='#6a4f9e'/></linearGradient>"
        "<linearGradient id='g' x2='0' y2='1'><stop offset='0' stop-color='#b9c29a'/><stop offset='1' stop-color='#7e8f5c'/></linearGradient></defs>",
        "<path d='M0 104 C 90 70, 170 84, 250 96 S 430 64, 600 92 V 130 H 0 Z' fill='#d8cfe9'/>",
        "<path d='M0 112 C 120 92, 220 106, 330 104 S 520 90, 600 104 V 140 H 0 Z' fill='#c9cfae' fill-opacity='.8'/>",
        f"<rect y='{vy}' width='600' height='{h - vy}' fill='url(#g)'/>",
    ]
    rows, dots = [], {}
    for k in range(-9, 10):
        bx = 300 + k * 74
        rows.append(f"M{vx - 1} {vy}h2L{n0(bx + 30)} {h}h-60z")
        for i in range(2, 22):
            t = (i / 21) ** 1.6
            x = vx + (bx - vx) * t + r.uniform(-1, 1) * 22 * t
            y = vy + (h - vy) * t
            bucket(dots, (r.choice(["8d6cc4", "7a58b4", "a585d6"]), min(3, int(t * 4))), f"M{n0(x)} {n0(y)}h0")
    out.append(f"<path d='{''.join(rows)}' fill='url(#s)'/>")
    for (col, b), segs in sorted(dots.items()):
        out.append(f"<path d='{''.join(segs)}' stroke='#{col}' stroke-width='{[2.4, 4.4, 6.4, 8.6][b]}' stroke-linecap='round' stroke-opacity='.85'/>")
    return f"<svg {NS} viewBox='0 0 600 300' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


LAV_FIELD = lav_field()


def lav_sprig(stem="#6f7f4d", flower="#8a68c2", dark="#6a4ea6"):
    buds = []
    for i in range(9):
        y = 6 + i * 5.2
        for side in (-1, 1):
            buds.append(f"<ellipse cx='{f(20 + side * (2.8 - i * 0.12))}' cy='{f(y)}' rx='2.6' ry='3.4' fill='{flower if (i + side) % 2 else dark}' transform='rotate({side * 24} {f(20 + side * 2.6)} {f(y)})'/>")
    return (
        f"<svg {NS} viewBox='0 0 40 100'><path d='M20 100 C 20 80, 21 60, 20 46' stroke='{stem}' stroke-width='2' fill='none' stroke-linecap='round'/>"
        f"<path d='M20 78 C 12 72, 9 66, 8 60 M20 70 C 28 64, 31 58, 31 52' stroke='{stem}' stroke-width='1.4' fill='none' stroke-linecap='round'/>{''.join(buds)}</svg>"
    )


LAV_SPRIG = lav_sprig()
LAV_SPRIG_WHITE = lav_sprig("#ffffff", "#ffffff", "#f1eaff")

LAV_BUTTERFLY = f"""<svg {NS} viewBox='-20 -16 40 32'>
<path d='M0 0 C -6 -14, -19 -14, -18 -4 C -17 3, -8 3, 0 1 Z' fill='#b79ae6' stroke='#6a4ea6' stroke-width='.8'/>
<path d='M0 1 C -8 4, -14 12, -9 14 C -5 15, -2 8, 0 3 Z' fill='#d7c4f4' stroke='#6a4ea6' stroke-width='.8'/>
<path d='M0 0 C 6 -14, 19 -14, 18 -4 C 17 3, 8 3, 0 1 Z' fill='#b79ae6' stroke='#6a4ea6' stroke-width='.8'/>
<path d='M0 1 C 8 4, 14 12, 9 14 C 5 15, 2 8, 0 3 Z' fill='#d7c4f4' stroke='#6a4ea6' stroke-width='.8'/>
<circle cx='-11' cy='-6' r='2' fill='#fff' fill-opacity='.7'/><circle cx='11' cy='-6' r='2' fill='#fff' fill-opacity='.7'/>
<rect x='-1' y='-6' width='2' height='14' rx='1' fill='#3e2f5a'/></svg>"""

# ====================================================================== Zitrone
def citrus(rind, flesh, pith, seg_line, n=10):
    segs = []
    for i in range(n):
        a0 = 2 * math.pi * i / n + 0.06
        a1 = 2 * math.pi * (i + 1) / n - 0.06
        am = (a0 + a1) / 2
        p = lambda a, rr: f"{f(50 + rr * math.cos(a))} {f(50 + rr * math.sin(a))}"
        segs.append(f"<path d='M{p(am, 6)} L{p(a0, 38)} A38 38 0 0 1 {p(a1, 38)} Z' fill='{flesh}'/>")
        segs.append(f"<ellipse cx='{f(50 + 24 * math.cos(am))}' cy='{f(50 + 24 * math.sin(am))}' rx='1.4' ry='4' fill='#fff' fill-opacity='.45' transform='rotate({f(math.degrees(am) + 90)} {f(50 + 24 * math.cos(am))} {f(50 + 24 * math.sin(am))})'/>")
    return (
        f"<svg {NS} viewBox='0 0 100 100'><circle cx='50' cy='50' r='48' fill='{rind}'/><circle cx='50' cy='50' r='43' fill='{pith}'/>"
        f"<circle cx='50' cy='50' r='40' fill='{seg_line}'/>{''.join(segs)}<circle cx='50' cy='50' r='5' fill='{pith}'/></svg>"
    )


CIT_LEMON = citrus("#f2c300", "#ffe873", "#fffbe0", "#fff3b8")
CIT_LIME = citrus("#5f9e1c", "#bfe36b", "#f4fbe3", "#e2f3bb")
CIT_ORANGE = citrus("#f08c00", "#ffb347", "#fff2dc", "#ffe0b0")
CIT_LEAF = f"""<svg {NS} viewBox='0 0 80 50'>
<path d='M4 40 C 20 8, 52 2, 76 10 C 60 34, 34 46, 4 40 Z' fill='#4f8a2b'/>
<path d='M4 40 C 30 30, 52 18, 76 10' stroke='#2f5e17' stroke-width='1.5' fill='none'/>
<path d='M24 32 L 30 22 M36 27 L 42 16 M48 22 L 54 12' stroke='#2f5e17' stroke-width='1' fill='none' stroke-opacity='.6'/></svg>"""
CIT_WHITE = citrus("#ffffff", "#ffffff", "rgba(255,255,255,.4)", "rgba(255,255,255,.55)")

# ====================================================================== Marmor
def marble(base, vein, vein_op, seed, freq=".006 .018", w=400, h=800):
    return f"""<svg {NS} width='{w}' height='{h}' viewBox='0 0 {w} {h}' preserveAspectRatio='xMidYMid slice'>
<filter id='v' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='{freq}' numOctaves='5' seed='{seed}' stitchTiles='stitch'/>
<feColorMatrix type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 0 0 0 0'/>
<feComponentTransfer><feFuncA type='table' tableValues='0 0 0 0 0 .2 1 .2 0 0 0 0'/></feComponentTransfer>
<feGaussianBlur stdDeviation='.6' result='a'/><feFlood flood-color='{vein}' flood-opacity='{vein_op}'/><feComposite in2='a' operator='in'/></filter>
<rect width='{w}' height='{h}' fill='{base}'/><rect width='{w}' height='{h}' filter='url(#v)'/></svg>"""


MAR_WHITE = marble("#f7f5f1", "#7d7a74", ".55", 4)
MAR_GOLD = f"""<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'><defs>
<linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#a8781f'/><stop offset='.45' stop-color='#f3d27a'/><stop offset='.6' stop-color='#c6962f'/><stop offset='1' stop-color='#8a6214'/></linearGradient></defs>
<g fill='none' stroke='url(#g)' stroke-linecap='round'>
<path d='M-10 120 C 60 140, 90 200, 150 230 S 250 260, 300 340 S 360 420, 400 440' stroke-width='2.2'/>
<path d='M150 230 C 170 260, 168 300, 200 320' stroke-width='1.1'/>
<path d='M300 340 C 330 330, 360 300, 400 296' stroke-width='1.2'/>
<path d='M-10 640 C 50 610, 100 630, 140 600 S 220 540, 260 560 S 330 640, 400 620' stroke-width='1.8'/>
<path d='M140 600 C 150 640, 130 690, 150 730' stroke-width='1'/>
<path d='M260 560 C 270 530, 300 510, 310 480' stroke-width='.9'/></g></svg>"""
MAR_GOLD_MASK = MAR_GOLD.replace("url(#g)", "#000")
MAR_VEINS_WHITE = marble("transparent", "#ffffff", ".7", 9, ".008 .02", 300, 300)
MAR_DIAMOND = f"<svg {NS} viewBox='0 0 12 12'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f3d27a'/><stop offset='1' stop-color='#a8781f'/></linearGradient></defs><polygon points='6,0 12,6 6,12 0,6' fill='url(#g)'/></svg>"

# ====================================================================== Tropen
def monstera(col="#1f6b46", vein="#2f8a5e"):
    # Herzförmiges Blatt mit Schlitzen und Löchern
    slits = []
    for side in (-1, 1):
        for k, (y, l) in enumerate([(56, 40), (86, 46), (116, 44), (146, 36)]):
            x0 = 100 + side * 14
            slits.append(f"<path d='M{f(x0 + side * l)} {f(y - 14)} L {f(x0 + side * 10)} {f(y + 4)} L {f(x0 + side * (l + 30))} {f(y + 2)} Z' fill='#000'/>")
        for y in (70, 104, 136):
            slits.append(f"<ellipse cx='{100 + side * 26}' cy='{y}' rx='4' ry='7' fill='#000'/>")
    cut = "".join(slits)
    return (f"<svg {NS} viewBox='0 0 200 200'><defs><mask id='m'><rect width='200' height='200' fill='#fff'/>{cut}</mask></defs>"
            f"<path d='M100 186 C 40 170, 6 120, 12 76 C 18 34, 60 12, 100 30 C 140 12, 182 34, 188 76 C 194 120, 160 170, 100 186 Z' fill='{col}' mask='url(#m)'/>"
            f"<path d='M100 30 C 98 80, 98 140, 100 186' stroke='{vein}' stroke-width='3' fill='none'/></svg>")


TRO_MONSTERA = monstera()
TRO_MONSTERA_DARK = monstera("#164f35", "#226b48")


def palm_frond(col="#2a7d52"):
    groups = {}
    for i in range(22):
        t = i / 21
        x = 10 + t * 260
        y = 200 - t * 150 - math.sin(t * 3) * 20
        for side in (-1, 1):
            ang = math.radians(-60 + side * 70 - t * 30)
            l = 60 * (1 - t * 0.6)
            bucket(groups, round(7 * (1 - t * .6)),
                   f"M{n0(x)} {n0(y)}q{n0(l * .5 * math.cos(ang) + side * 6)} {n0(l * .5 * math.sin(ang) - 6)} {n0(l * math.cos(ang))} {n0(l * math.sin(ang))}")
    paths = "".join(f"<path d='{tight(''.join(segs))}' stroke-width='{w}'/>" for w, segs in groups.items())
    return (f"<svg {NS} viewBox='0 0 300 220'><path d='M10 200 C 100 160, 200 90, 280 40' stroke='#5f6b3a' stroke-width='4' fill='none'/>"
            f"<g stroke='{col}' fill='none' stroke-linecap='round'>{paths}</g></svg>")


TRO_PALM = palm_frond()
TRO_FLAMINGO = f"""<svg {NS} viewBox='0 0 80 160'>
<path d='M40 96 L 40 156 M40 120 L 52 112 L 50 98' stroke='#e2577a' stroke-width='2.4' fill='none' stroke-linejoin='round'/>
<path d='M18 74 C 14 56, 34 46, 52 52 C 68 58, 72 78, 58 90 C 46 100, 26 96, 18 74 Z' fill='#f48aa6'/>
<path d='M30 62 C 40 56, 54 60, 60 72' stroke='#e2577a' stroke-width='2' fill='none'/>
<path d='M50 54 C 52 36, 44 26, 40 16 C 36 6, 46 0, 54 4' stroke='#f48aa6' stroke-width='6' fill='none' stroke-linecap='round'/>
<path d='M54 4 C 60 6, 64 10, 62 16 L 58 14' stroke='#1d1d1d' stroke-width='4' fill='none' stroke-linecap='round'/>
<circle cx='52' cy='6' r='1.2' fill='#1d1d1d'/></svg>"""
TRO_LEAF_ICON = f"<svg {NS} viewBox='0 0 20 20'><path d='M10 19 C 3 16, 1 10, 3 6 C 5 2, 9 2, 10 4 C 11 2, 15 2, 17 6 C 19 10, 17 16, 10 19 Z' fill='#1f6b46'/><path d='M10 4 V 19 M10 9 L 5 7 M10 13 L 15 10' stroke='#fbe9e4' stroke-width='1.2'/></svg>"
TRO_MONSTERA_WHITE = monstera("#ffffff", "rgba(255,255,255,.4)")

# ====================================================================== Kintsugi (dunkel)
def cracks(stroke, glow=True):
    paths = [
        ("M-10 150 L 40 168 L 70 150 L 110 190 L 150 184 L 190 230 L 240 226 L 270 270 L 320 280 L 360 330 L 400 336", 2.2),
        ("M110 190 L 100 240 L 120 280 L 104 330", 1.2),
        ("M240 226 L 268 196 L 300 200 L 330 160 L 360 150 L 400 120", 1.4),
        ("M-10 560 L 30 548 L 64 580 L 110 570 L 150 610 L 200 600 L 230 640 L 280 630 L 320 680 L 360 676 L 400 700", 2),
        ("M150 610 L 160 660 L 140 700 L 156 750", 1.1),
        ("M280 630 L 300 590 L 340 584 L 360 550", 1.2),
    ]
    g = "<filter id='g' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='3'/></filter>" if glow else ""
    glow_paths = "".join(f"<path d='{d}' stroke='#d4a84b' stroke-opacity='.45' stroke-width='{w * 4}' fill='none' filter='url(#g)'/>" for d, w in paths) if glow else ""
    lines = "".join(f"<path d='{d}' stroke='{stroke}' stroke-width='{w}' fill='none' stroke-linejoin='round' stroke-linecap='round'/>" for d, w in paths)
    defs = ("<defs><linearGradient id='k' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#a6762a'/><stop offset='.4' stop-color='#f3d38a'/>"
            "<stop offset='.6' stop-color='#c8963e'/><stop offset='1' stop-color='#8a6214'/></linearGradient>" + g + "</defs>")
    return f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'>{defs}{glow_paths}{lines}</svg>"


KS_CRACKS = cracks("url(#k)")
KS_MASK = cracks("#000", glow=False).replace("stroke-width='2.2'", "stroke-width='5'").replace("stroke-width='2'", "stroke-width='5'").replace("stroke-width='1.4'", "stroke-width='4'").replace("stroke-width='1.2'", "stroke-width='4'").replace("stroke-width='1.1'", "stroke-width='4'")
KS_NOISE = f"""<svg {NS} width='200' height='200'><filter id='n' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/>
<feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .05 0'/></filter><rect width='200' height='200' filter='url(#n)'/></svg>"""
KS_CARD_CRACK = f"""<svg {NS} viewBox='0 0 120 120'><defs><linearGradient id='k' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#a6762a'/><stop offset='.45' stop-color='#f3d38a'/><stop offset='1' stop-color='#a6762a'/></linearGradient></defs>
<path d='M120 18 L 96 30 L 90 52 L 64 60 L 58 84 L 34 96 L 26 120 M90 52 L 112 70 M58 84 L 76 104' stroke='url(#k)' stroke-width='2' fill='none' stroke-linejoin='round' stroke-linecap='round'/></svg>"""
KS_MARK = f"<svg {NS} viewBox='0 0 14 12'><path d='M1 10 L 4 4 L 7 8 L 10 2 L 13 6' stroke='#d4a84b' stroke-width='2' fill='none' stroke-linejoin='round' stroke-linecap='round'/></svg>"
