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

# ====================================================================== Toskana (Terrakotta)
def tuscany():
    r = rnd(7)
    out = [
        "<path d='M0 120 C 80 90, 150 96, 230 112 S 420 84, 600 104 V 260 H 0 Z' fill='#d9caa0'/>",
        "<path d='M0 150 C 100 122, 190 130, 290 146 S 470 120, 600 136 V 260 H 0 Z' fill='#b7ad73'/>",
    ]
    # Weinreihen auf dem mittleren Hügel
    for i in range(14):
        y = 150 + i * 6
        out.append(f"<path d='M{300 + i * 4} {y} C {380 + i * 6} {y - 6}, {460 + i * 4} {y - 8}, 600 {y - 10}' stroke='#8a8a48' stroke-width='1.6' fill='none' stroke-opacity='.55'/>")
    # Bauernhaus
    out.append("<g transform='translate(410 104)'><rect x='0' y='10' width='44' height='24' fill='#f1e4c8'/><rect x='30' y='0' width='14' height='34' fill='#ead9b6'/>"
               "<polygon points='-4,12 22,2 48,12' fill='#c4603c'/><polygon points='28,2 37,-6 46,2' fill='#b5532f'/>"
               "<rect x='8' y='18' width='5' height='7' fill='#7a5a3a'/><rect x='18' y='18' width='5' height='7' fill='#7a5a3a'/></g>")
    out.append("<path d='M0 196 C 120 170, 220 180, 330 196 S 500 176, 600 188 V 260 H 0 Z' fill='#9fa35b'/>")
    out.append("<path d='M0 226 C 150 206, 260 218, 380 226 S 540 214, 600 222 V 260 H 0 Z' fill='#7d8a45'/>")
    # Zypressen
    for x, y, hgt in [(372, 112, 46), (386, 116, 38), (470, 108, 52), (488, 112, 40), (120, 120, 44), (134, 124, 34), (548, 132, 50), (62, 182, 62), (80, 188, 48), (250, 160, 40)]:
        out.append(f"<path d='M{x} {y + hgt} C {x - 7} {y + hgt * .6}, {x - 5} {y + hgt * .2}, {x} {y} C {x + 5} {y + hgt * .2}, {x + 7} {y + hgt * .6}, {x} {y + hgt} Z' fill='#{r.choice(['3e5a2f', '4a6634', '36502a'])}'/>")
    return f"<svg {NS} viewBox='0 0 600 260' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


TOS_HILLS = tuscany()


def olive_branch():
    r = rnd(11)
    leaves = []
    for i in range(16):
        t = i / 15
        x = 200 - t * 170
        y = 20 + t * 120 + math.sin(t * 4) * 8
        side = 1 if i % 2 else -1
        ang = -40 + side * 50 + r.uniform(-10, 10)
        leaves.append(f"<ellipse cx='{f(x + side * 10)}' cy='{f(y + side * 4)}' rx='16' ry='3.6' fill='#{r.choice(['7d8b5a', '8c9a67', '6f7d4e'])}' transform='rotate({f(ang)} {f(x + side * 10)} {f(y + side * 4)})'/>")
    olives = "".join(f"<ellipse cx='{x}' cy='{y}' rx='4.5' ry='6' fill='#2f3324'/><circle cx='{x - 1.5}' cy='{y - 2}' r='1.2' fill='#fff' fill-opacity='.35'/>" for x, y in [(150, 70), (118, 96), (90, 112), (170, 48)])
    return f"<svg {NS} viewBox='0 0 220 160'><path d='M220 10 C 170 40, 120 80, 30 140' stroke='#6b5a3e' stroke-width='3' fill='none' stroke-linecap='round'/>{''.join(leaves)}{olives}</svg>"


TOS_OLIVE = olive_branch()
TOS_TILE = f"<svg {NS} viewBox='0 0 20 16'><path d='M1 15 V8 A9 7 0 0 1 19 8 V15 Z' fill='#c4603c'/><path d='M4 15 V9 A6 5 0 0 1 16 9 V15' fill='none' stroke='#9e4628' stroke-width='1.2'/></svg>"
TOS_OLIVE_WHITE = f"<svg {NS} viewBox='0 0 120 120'><g fill='#fff'>" + "".join(
    f"<ellipse cx='{f(60 + 30 * math.cos(a))}' cy='{f(60 + 30 * math.sin(a))}' rx='14' ry='4' transform='rotate({f(math.degrees(a) + 60)} {f(60 + 30 * math.cos(a))} {f(60 + 30 * math.sin(a))})'/>"
    for a in [i * 0.62 for i in range(10)]
) + "</g></svg>"

# ====================================================================== Bauhaus
BAU_TRIANGLE = f"<svg {NS} viewBox='0 0 100 88'><polygon points='50,0 100,88 0,88' fill='#f2b705'/></svg>"
BAU_LINES = f"""<svg {NS} viewBox='0 0 400 200' preserveAspectRatio='xMidYMax slice'>
<path d='M0 150 A 150 150 0 0 1 300 150' fill='none' stroke='#151515' stroke-width='3'/>
<path d='M40 150 A 110 110 0 0 1 260 150' fill='none' stroke='#151515' stroke-width='1.2'/>
<rect x='0' y='150' width='400' height='6' fill='#151515'/>
<rect x='300' y='60' width='60' height='90' fill='#1d4e9e'/><circle cx='330' cy='60' r='30' fill='#e8402f'/></svg>"""
BAU_MARK = f"<svg {NS} viewBox='0 0 36 12'><circle cx='6' cy='6' r='5' fill='#e8402f'/><rect x='13' y='1' width='10' height='10' fill='#1d4e9e'/><polygon points='30,1 35,11 25,11' fill='#f2b705'/></svg>"

# ====================================================================== Comic
COMIC_FONT = "font-family='Marker Felt, Chalkboard SE, Comic Sans MS, sans-serif' font-weight='700'"
COM_BUBBLE = f"""<svg {NS} viewBox='0 0 160 120'>
<path d='M80 8 C 128 8, 152 30, 152 54 C 152 80, 124 98, 86 98 C 74 98, 64 96, 56 94 L 28 114 L 38 88 C 18 80, 8 68, 8 54 C 8 30, 34 8, 80 8 Z' fill='#fff' stroke='#141414' stroke-width='4' stroke-linejoin='round'/>
<text x='80' y='66' text-anchor='middle' font-size='34' {COMIC_FONT} fill='#141414'>WOW!</text></svg>"""


def burst(n, r1, r2, fill, text, size=34, seed=2):
    rr = rnd(seed)
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2
        rad = (r1 if i % 2 == 0 else r2) * rr.uniform(0.9, 1.08)
        pts.append(f"{f(80 + rad * math.cos(a))},{f(80 + rad * math.sin(a))}")
    return (
        f"<svg {NS} viewBox='0 0 160 160'><polygon points='{' '.join(pts)}' fill='{fill}' stroke='#141414' stroke-width='4' stroke-linejoin='round'/>"
        f"<text x='80' y='{80 + size * .35}' text-anchor='middle' font-size='{size}' {COMIC_FONT} fill='#141414' transform='rotate(-8 80 80)'>{text}</text></svg>"
    )


COM_POW = burst(12, 74, 44, "#ffde3b", "POW!", 36, 2)
COM_ZAP = burst(9, 60, 36, "#ff5d8f", "ZAP", 28, 5)
COM_STAR = f"<svg {NS} viewBox='0 0 24 24'><polygon points='12,1 15,9 23,9 16.5,14 19,22 12,17 5,22 7.5,14 1,9 9,9' fill='#ffde3b' stroke='#141414' stroke-width='2' stroke-linejoin='round'/></svg>"

# ====================================================================== Seifenblasen
def bubble(seed=1):
    return f"""<svg {NS} viewBox='0 0 100 100'><defs>
<radialGradient id='b' cx='.42' cy='.38' r='.62'><stop offset='0' stop-color='#fff' stop-opacity='0'/><stop offset='.78' stop-color='#fff' stop-opacity='.06'/><stop offset='.93' stop-color='#cfe8ff' stop-opacity='.35'/><stop offset='1' stop-color='#fff' stop-opacity='.7'/></radialGradient>
<linearGradient id='r' x1='0' y1='0' x2='1' y2='1' gradientTransform='rotate({seed * 40} .5 .5)'><stop offset='0' stop-color='#ff8fd0'/><stop offset='.3' stop-color='#8fd8ff'/><stop offset='.55' stop-color='#fff59a'/><stop offset='.8' stop-color='#b99cff'/><stop offset='1' stop-color='#7fe8d0'/></linearGradient></defs>
<circle cx='50' cy='50' r='47' fill='url(#b)'/><circle cx='50' cy='50' r='46' fill='none' stroke='url(#r)' stroke-width='2.4' stroke-opacity='.8'/>
<path d='M24 34 A 30 30 0 0 1 44 16' stroke='#fff' stroke-width='5' stroke-linecap='round' fill='none' stroke-opacity='.85'/>
<circle cx='30' cy='46' r='2.6' fill='#fff' fill-opacity='.8'/><path d='M70 82 A 34 34 0 0 0 84 64' stroke='#fff' stroke-width='2.4' stroke-linecap='round' fill='none' stroke-opacity='.5'/></svg>"""


BUB_A = bubble(1)
BUB_B = bubble(3)
BUB_C = bubble(6)

# ====================================================================== Mohnfeld
def poppy_svg(x, y, s, rot=0, open_=1.0):
    petals = "".join(
        f"<ellipse cx='{f(x + 7 * s * math.cos(a))}' cy='{f(y + 7 * s * math.sin(a))}' rx='{f(8.5 * s * open_)}' ry='{f(7 * s)}' fill='#e0262f' transform='rotate({f(math.degrees(a))} {f(x + 7 * s * math.cos(a))} {f(y + 7 * s * math.sin(a))})'/>"
        for a in [math.radians(rot + k * 90) for k in range(4)]
    )
    inner = "".join(
        f"<ellipse cx='{f(x + 4 * s * math.cos(a))}' cy='{f(y + 4 * s * math.sin(a))}' rx='{f(6 * s)}' ry='{f(5 * s)}' fill='#f2444b' transform='rotate({f(math.degrees(a))} {f(x + 4 * s * math.cos(a))} {f(y + 4 * s * math.sin(a))})'/>"
        for a in [math.radians(rot + 45 + k * 90) for k in range(4)]
    )
    return f"{petals}{inner}<circle cx='{f(x)}' cy='{f(y)}' r='{f(3.2 * s)}' fill='#231a1a'/><circle cx='{f(x)}' cy='{f(y)}' r='{f(1.4 * s)}' fill='#5b4a3a'/>"


def wheat_field():
    r = rnd(5)
    out = [
        "<defs><linearGradient id='f' x2='0' y2='1'><stop offset='0' stop-color='#ecd291'/><stop offset='1' stop-color='#c99a3e'/></linearGradient>"
        f"<g id='p'>{poppy_svg(0, 0, 1, 0)}</g></defs>",
        "<path d='M0 70 C 120 52, 260 62, 380 58 S 560 52, 600 60 V 240 H 0 Z' fill='#b9c48d' fill-opacity='.6'/>",
        "<rect y='76' width='600' height='164' fill='url(#f)'/>",
    ]
    stalks, ears = {}, {}
    for i in range(115):
        x = r.uniform(0, 600)
        t = r.uniform(0, 1) ** 0.8
        y = 82 + t * 150
        hgt = 10 + t * 46
        lean = r.uniform(-6, 6)
        col = r.choice(["#b8862c", "#d4a64a", "#a7772a", "#e2bb62"])
        wb = min(2, int(t * 3))
        bucket(stalks, (col, wb), f"M{n0(x)} {n0(y)}q{f(lean * .4)} {n0(-hgt * .5)} {f(lean)} {n0(-hgt)}")
        a = math.radians(lean * 2)
        el = 1.5 + t * 2.6
        dx, dy = el * math.sin(a), -el * math.cos(a)
        bucket(ears, (col, wb), f"M{f(x + lean - dx)} {f(y - hgt - dy)}l{f(2 * dx)} {f(2 * dy)}")
    for (col, wb), segs in stalks.items():
        out.append(f"<path d='{tight(''.join(segs))}' stroke='{col}' stroke-width='{[.8, 1.2, 1.6][wb]}' fill='none'/>")
    for (col, wb), segs in ears.items():
        out.append(f"<path d='{tight(''.join(segs))}' stroke='{col}' stroke-width='{[2.4, 3.4, 4.6][wb]}' stroke-linecap='round'/>")
    # Mohn: hinten klein, vorne gross
    poppies, stems = [], {}
    for i in range(36):
        t = r.uniform(0, 1) ** 1.3
        x = r.uniform(0, 600)
        y = 86 + t * 140
        bucket(stems, min(1, int(t * 2)), f"M{n0(x)} {n0(y)}v{n0(8 + t * 30)}")
        poppies.append((y, f"<use href='#p' transform='translate({n0(x)} {n0(y)}) rotate({r.randint(0, 90)}) scale({t * 1.25 + .35:.2f})'/>"))
    for wb, segs in stems.items():
        out.append(f"<path d='{''.join(segs)}' stroke='#5c7a2e' stroke-width='{[.9, 1.5][wb]}'/>")
    out += [u for _, u in sorted(poppies)]
    return f"<svg {NS} viewBox='0 0 600 240' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


POP_FIELD = wheat_field()
POP_FRONT = f"""<svg {NS} viewBox='0 0 160 260'>
<path d='M40 260 C 44 200, 30 150, 46 96' stroke='#4f6f26' stroke-width='3' fill='none'/>
<path d='M96 260 C 92 210, 104 170, 98 132' stroke='#4f6f26' stroke-width='2.6' fill='none'/>
<path d='M128 260 C 132 230, 122 200, 130 176' stroke='#4f6f26' stroke-width='2' fill='none'/>
<path d='M70 260 C 66 230, 74 214, 68 200' stroke='#4f6f26' stroke-width='2' fill='none'/>
<ellipse cx='68' cy='194' rx='5' ry='8' fill='#6b8a36'/>
{poppy_svg(46, 92, 2.4, 10)}{poppy_svg(98, 128, 1.9, 40)}{poppy_svg(130, 172, 1.4, 70)}</svg>"""
POP_ICON = f"<svg {NS} viewBox='0 0 40 40'>{poppy_svg(20, 20, 1.55, 20)}</svg>"
POP_PETAL = f"<svg {NS} viewBox='0 0 20 16'><path d='M2 8 C 2 2, 12 -1, 18 4 C 19 10, 12 15, 6 14 C 3 13, 2 11, 2 8 Z' fill='#e0262f'/><path d='M4 9 C 8 7, 12 6, 16 5' stroke='#a8121b' stroke-width='.6' fill='none' stroke-opacity='.6'/></svg>"
POP_BEE = f"""<svg {NS} viewBox='0 0 40 30'>
<ellipse cx='16' cy='8' rx='8' ry='6' fill='#fff' fill-opacity='.75' stroke='#8aa' stroke-width='.6' transform='rotate(-20 16 8)'/>
<ellipse cx='24' cy='8' rx='7' ry='5' fill='#fff' fill-opacity='.65' stroke='#8aa' stroke-width='.6' transform='rotate(20 24 8)'/>
<ellipse cx='20' cy='18' rx='11' ry='8' fill='#f2b705'/>
<path d='M14 11 V25 M20 10 V26 M26 11 V25' stroke='#231a10' stroke-width='3'/>
<circle cx='31' cy='17' r='4' fill='#231a10'/></svg>"""

# ====================================================================== Heft
HEFT_FONT = "font-family='Bradley Hand, Noteworthy, Segoe Print, cursive' font-weight='700'"
HEFT_DOODLES = f"""<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'>
<g fill='none' stroke='#2148b8' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round' stroke-opacity='.55'>
<path d='M330 70 l 7 16 l 17 1 l -13 11 l 5 17 l -15 -10 l -15 10 l 5 -17 l -13 -11 l 17 -1 Z'/>
<path d='M300 150 c 10 -8 22 -2 20 8 c -2 12 -20 12 -24 0 c -5 -16 14 -28 30 -22 c 20 8 18 34 -2 40'/>
<path d='M36 560 h 40 v 40 h -40 Z M52 546 h 40 v 40 M36 560 l 16 -14 M76 560 l 16 -14 M76 600 l 16 -14'/>
<path d='M44 650 c 20 20 40 20 60 0 M58 630 v 4 M90 630 v 4'/><circle cx='74' cy='640' r='34'/>
<path d='M300 600 q 20 -30 50 -10 M342 584 l 10 6 l -8 8'/>
<path d='M24 240 c 6 -6 12 6 18 0 c 6 -6 12 6 18 0 c 6 -6 12 6 18 0'/>
</g>
<g fill='#2148b8' fill-opacity='.5' {HEFT_FONT}><text x='290' y='690' font-size='22' transform='rotate(-6 290 690)'>a² + b² = c²</text>
<text x='30' y='470' font-size='18' transform='rotate(4 30 470)'>x = 42 ✓</text></g></svg>"""
HEFT_PLANE = f"""<svg {NS} viewBox='0 0 60 40'>
<polygon points='2,20 58,4 22,26' fill='#fff' stroke='#2148b8' stroke-width='1.4' stroke-linejoin='round'/>
<polygon points='22,26 58,4 30,36' fill='#e8eefc' stroke='#2148b8' stroke-width='1.4' stroke-linejoin='round'/>
<path d='M22 26 L 26 34 L 30 36' fill='none' stroke='#2148b8' stroke-width='1.2'/></svg>"""
HEFT_TRAIL = f"<svg {NS} viewBox='0 0 300 120'><path d='M2 110 C 60 100, 90 40, 150 60 S 240 90, 298 6' fill='none' stroke='#2148b8' stroke-width='1.6' stroke-dasharray='6 7' stroke-linecap='round' stroke-opacity='.45'/></svg>"
HEFT_RINGS = f"<svg {NS} width='22' height='34'><ellipse cx='5' cy='17' rx='4' ry='4.5' fill='#e9e9e4' stroke='#b8b8b0' stroke-width='1'/><path d='M3 17 C 3 8, 20 6, 21 14' fill='none' stroke='#8f949c' stroke-width='2.6' stroke-linecap='round'/><path d='M3 17 C 3 8, 20 6, 21 14' fill='none' stroke='#e3e6ea' stroke-width='1' stroke-linecap='round'/></svg>"
HEFT_CHECK = f"<svg {NS} viewBox='0 0 20 20'><path d='M3 11 C 6 13, 7 15, 8 17 C 10 11, 14 6, 18 3' fill='none' stroke='#2148b8' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'/></svg>"
HEFT_STAR_WHITE = f"<svg {NS} viewBox='0 0 60 60'><path d='M30 6 l 7 16 l 17 1 l -13 11 l 5 17 l -16 -10 l -15 10 l 5 -17 l -13 -11 l 17 -1 Z' fill='none' stroke='#fff' stroke-width='2.4' stroke-linejoin='round' stroke-linecap='round'/></svg>"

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

# ====================================================================== Herbst
def maple_inner(fill, vein):
    pts = []
    for a, rr in [(-90, 30), (-62, 14), (-45, 26), (-20, 12), (0, 22), (20, 10), (40, 8), (90, 4), (140, 8), (160, 10), (180, 22), (200, 12), (225, 26), (242, 14)]:
        ra = math.radians(a)
        pts.append(f"{f(32 + rr * math.cos(ra))},{f(32 + rr * math.sin(ra))}")
    return (f"<polygon points='{' '.join(pts)}' fill='{fill}' stroke-linejoin='round'/>"
            f"<path d='M32 36V6M32 34 12 22M32 34 52 22M32 36 18 50M32 36 46 50M32 36V60' stroke='{vein}' stroke-width='1' stroke-opacity='.7' fill='none'/>")


def leaf_maple(c1, c2):
    return (
        f"<svg {NS} viewBox='0 0 64 64'><defs><linearGradient id='l' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{c1}'/><stop offset='1' stop-color='{c2}'/></linearGradient></defs>"
        f"{maple_inner('url(#l)', c2)}</svg>"
    )


AUT_MAPLE = leaf_maple("#e8572a", "#a8261b")
AUT_MAPLE_Y = leaf_maple("#f2b134", "#d06a1a")
AUT_OAK = f"""<svg {NS} viewBox='0 0 40 64'><defs><linearGradient id='l' x2='0' y2='1'><stop offset='0' stop-color='#d98c2b'/><stop offset='1' stop-color='#8f4a17'/></linearGradient></defs>
<path d='M20 4 C 26 6, 22 12, 28 14 C 34 16, 28 22, 32 26 C 36 30, 28 34, 30 40 C 32 46, 24 48, 22 54 L 20 62 L 18 54 C 16 48, 8 46, 10 40 C 12 34, 4 30, 8 26 C 12 22, 6 16, 12 14 C 18 12, 14 6, 20 4 Z' fill='url(#l)'/>
<path d='M20 8 V 62' stroke='#7a3c10' stroke-width='1'/></svg>"""
AUT_BIRCH = f"<svg {NS} viewBox='0 0 40 56'><path d='M20 2 C 34 14, 36 34, 20 48 C 4 34, 6 14, 20 2 Z' fill='#f0c419'/><path d='M20 4 V 56' stroke='#a07a10' stroke-width='1.2'/><path d='M20 16 L 28 12 M20 24 L 30 20 M20 32 L 28 28 M20 16 L 12 12 M20 24 L 10 20 M20 32 L 12 28' stroke='#c59a12' stroke-width='.8'/></svg>"


def autumn_branch():
    r = rnd(13)
    cols = [("#e8572a", "#a8261b"), ("#f2b134", "#d06a1a"), ("#c9452a", "#7a1d12"), ("#e07a2a", "#9a3f12")]
    defs = "".join(
        f"<linearGradient id='l{k}' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{a}'/><stop offset='1' stop-color='{b}'/></linearGradient>"
        f"<g id='m{k}'>{maple_inner(f'url(#l{k})', b)}</g>"
        for k, (a, b) in enumerate(cols)
    )
    leaves = []
    for i in range(16):
        t = i / 15
        x = 10 + t * 250
        y = 30 + t * 60 + math.sin(t * 6) * 10
        k = r.randrange(4)
        leaves.append(f"<use href='#m{k}' transform='translate({n0(x)} {n0(y + r.uniform(-4, 22))}) rotate({r.randint(-60, 80)}) scale({r.uniform(.38, .62):.2f}) translate(-32 -32)'/>")
    return (f"<svg {NS} viewBox='0 0 280 160'><defs>{defs}</defs><path d='M-10 20 C 60 30, 140 60, 280 100 M90 44 C 110 70, 120 90, 118 120 M180 70 C 196 60, 214 40, 230 36' "
            f"stroke='#5a3a24' stroke-width='5' fill='none' stroke-linecap='round'/>{''.join(leaves)}</svg>")


AUT_BRANCH = autumn_branch()


def leaf_litter():
    r = rnd(21)
    out = ["<path d='M0 70 C 100 50, 200 64, 300 58 S 500 50, 600 62 V 140 H 0 Z' fill='#c98a4a' fill-opacity='.35'/>",
           "<path d='M0 96 C 120 80, 240 90, 360 86 S 540 80, 600 90 V 140 H 0 Z' fill='#b0682e' fill-opacity='.4'/>"]
    leaves = {}
    for i in range(80):
        x, y = r.uniform(0, 600), r.uniform(70, 140)
        col = r.choice(["#e8572a", "#f2b134", "#c9452a", "#d98c2b", "#a8261b", "#e07a2a"])
        rx, ry = r.uniform(4, 9), r.uniform(2, 4)
        a = math.radians(r.randint(-40, 40))
        half = max(.6, rx - ry)
        dx, dy = half * math.cos(a), half * math.sin(a)
        bucket(leaves, (col, 2 * round(ry)), f"M{n0(x - dx)} {n0(y - dy)}l{n0(2 * dx)} {n0(2 * dy)}")
    for (col, w), segs in leaves.items():
        out.append(f"<path d='{tight(''.join(segs))}' stroke='{col}' stroke-width='{w}' stroke-linecap='round' stroke-opacity='.85'/>")
    # Pilze
    out.append("<defs><g id='p'><rect x='-4' y='0' width='8' height='22' rx='3' fill='#f4ead8'/><path d='M-18 2 C -16 -16, 16 -16, 18 2 Z' fill='#b83a24'/>"
               "<circle cx='-7' cy='-6' r='2.4' fill='#fff'/><circle cx='5' cy='-9' r='2' fill='#fff'/><circle cx='10' cy='-2' r='1.6' fill='#fff'/></g></defs>")
    for x, s in [(80, 1.0), (104, 0.7), (520, 0.9)]:
        out.append(f"<use href='#p' transform='translate({x} 104) scale({s})'/>")
    return f"<svg {NS} viewBox='0 0 600 140' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


AUT_FLOOR = leaf_litter()
AUT_LEAF_WHITE = leaf_maple("#ffffff", "#ffffff")

# ====================================================================== Koralle / Freibad: Lichtnetz im Wasser
def caustics(seed, w=320, h=320, color="#ffffff", op=0.5, width=2.2):
    r = rnd(seed)
    # Voronoi-ähnliches Netz: Punkte im Raster gejittert, Kanten zu Nachbarn als weiche Kurven
    n = 5
    step = w / n
    pts = {}
    for i in range(-1, n + 2):
        for j in range(-1, n + 2):
            pts[(i, j)] = (i * step + r.uniform(-.3, .3) * step, j * step + r.uniform(-.3, .3) * step)
    # damit die Kachel nahtlos ist: Punkte am Rand wiederholen
    for i in range(-1, n + 2):
        for j in range(-1, n + 2):
            pts[(i, j)] = (pts[(i % n, j % n)][0] + (i - i % n) * step, pts[(i % n, j % n)][1] + (j - j % n) * step)
    paths = []
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            x0, y0 = pts[(i, j)]
            for di, dj in [(1, 0), (0, 1), (1, 1)]:
                x1, y1 = pts[(i + di, j + dj)]
                mx, my = (x0 + x1) / 2 + r.uniform(-8, 8), (y0 + y1) / 2 + r.uniform(-8, 8)
                paths.append(f"M{n0(x0)} {n0(y0)}q{n0(mx - x0)} {n0(my - y0)} {n0(x1 - x0)} {n0(y1 - y0)}")
    return (f"<svg {NS} width='{w}' height='{h}'><filter id='b'><feGaussianBlur stdDeviation='1.2'/></filter>"
            f"<path d='{tight(''.join(paths))}' fill='none' stroke='{color}' stroke-opacity='{op}' stroke-width='{width}' stroke-linecap='round' filter='url(#b)'/></svg>")


CAU_A = caustics(4)
CAU_B = caustics(9, 260, 260, "#ffffff", 0.35, 3)


def reef():
    r = rnd(17)
    out = ["<path d='M0 150 C 100 136, 220 146, 330 140 S 520 132, 600 142 V 200 H 0 Z' fill='#e9d3a6'/>"]
    grass = []
    for i in range(24):
        x = r.uniform(0, 600)
        hgt = r.uniform(40, 90)
        grass.append(f"M{n0(x)} 150c-8 {n0(-hgt * .4)} 10 {n0(-hgt * .7)} {n0(r.uniform(-6, 6))} {n0(-hgt)}")
    out.append(f"<path d='{tight(''.join(grass))}' stroke='#3c9a7a' stroke-width='3' fill='none' stroke-linecap='round' stroke-opacity='.7'/>")
    parts = {}

    def branch(x, y, ang, length, w, col, depth):
        if depth == 0 or length < 6:
            bucket(parts, (col, f(w * 1.4)), f"M{n0(x)} {n0(y)}h0")
            return
        x1 = x + length * math.cos(ang)
        y1 = y + length * math.sin(ang)
        bucket(parts, (col, f(w)), f"M{n0(x)} {n0(y)}l{n0(x1 - x)} {n0(y1 - y)}")
        for d in (-0.45, 0.42):
            branch(x1, y1, ang + d + r.uniform(-.15, .15), length * r.uniform(.62, .78), w * .78, col, depth - 1)

    for x, col in [(70, "#ff7a6b"), (190, "#ff9f7a"), (300, "#f2607e"), (430, "#ff8a65"), (540, "#f47a9a")]:
        branch(x, 152, -math.pi / 2 + r.uniform(-.2, .2), r.uniform(26, 36), 7, col, 4)
    for (col, w), segs in parts.items():
        out.append(f"<path d='{tight(''.join(segs))}' stroke='{col}' stroke-width='{w}' stroke-linecap='round'/>")
    # Hirnkorallen
    for x, s, col in [(130, 1.0, "#e9a3c0"), (360, 1.2, "#f6c07a"), (500, 0.8, "#c8a2e8")]:
        out.append(f"<ellipse cx='{x}' cy='{f(148 - 6 * s)}' rx='{f(26 * s)}' ry='{f(16 * s)}' fill='{col}'/>")
        out.append(f"<path d='M{f(x - 18 * s)} {f(146 - 6 * s)}q6-8 12 0t12 0 12 0' stroke='#fff' stroke-opacity='.45' stroke-width='1.6' fill='none'/>")
    # Fächerkoralle
    fan = "".join(f"M250 150l{n0(60 * math.cos(math.radians(a)))} {n0(-60 * math.sin(math.radians(a)))}" for a in range(30, 151, 10))
    out.append(f"<path d='{tight(fan)}' stroke='#b86bd6' stroke-width='1.4' stroke-opacity='.8'/>"
               "<path d='M198 120a60 60 0 0 1 104 0' stroke='#b86bd6' stroke-width='1.2' fill='none' stroke-opacity='.6'/>")
    return f"<svg {NS} viewBox='0 0 600 200' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


KOR_REEF = reef()


def fish(body, fin, stripe):
    return f"""<svg {NS} viewBox='0 0 60 34'>
<path d='M8 17 C 16 4, 38 2, 48 17 C 38 32, 16 30, 8 17 Z' fill='{body}'/>
<path d='M46 17 L 58 6 L 56 17 L 58 28 Z' fill='{fin}'/><path d='M24 6 C 28 0, 36 1, 38 6 Z' fill='{fin}'/>
<path d='M22 6 C 18 12, 18 22, 22 28' stroke='{stripe}' stroke-width='3' fill='none'/><path d='M34 5 C 31 12, 31 22, 34 29' stroke='{stripe}' stroke-width='2.4' fill='none'/>
<circle cx='14' cy='15' r='2.2' fill='#1a1a1a'/><circle cx='13.4' cy='14.4' r='.7' fill='#fff'/></svg>"""


KOR_FISH_A = fish("#ffb020", "#ff7a00", "#ffffff")
KOR_FISH_B = fish("#3aa0ff", "#1b5fd6", "#ffe066")
KOR_BUBBLES = f"<svg {NS} viewBox='0 0 30 120'><g fill='none' stroke='#fff' stroke-opacity='.8' stroke-width='1.2'><circle cx='15' cy='110' r='5'/><circle cx='10' cy='80' r='3.5'/><circle cx='18' cy='52' r='4'/><circle cx='12' cy='24' r='2.6'/><circle cx='16' cy='6' r='2'/></g></svg>"
KOR_ICON = f"<svg {NS} viewBox='0 0 20 20'><path d='M10 19 V 9 M10 13 L 5 8 M10 11 L 15 6 M5 8 V 4 M15 6 V 2 M10 9 V 5' stroke='#ff6b5b' stroke-width='2.4' stroke-linecap='round' fill='none'/></svg>"

# ====================================================================== Azulejo
def azulejo(blue="#1d4fa3", light="#6f9be0", bg="#fdfdfb", size=96):
    s = size
    h = s / 2
    petals = "".join(
        f"<path d='M{h} {h} C {f(h + 10 * math.cos(a - .5))} {f(h + 10 * math.sin(a - .5))}, {f(h + 26 * math.cos(a - .25))} {f(h + 26 * math.sin(a - .25))}, {f(h + 30 * math.cos(a))} {f(h + 30 * math.sin(a))} "
        f"C {f(h + 26 * math.cos(a + .25))} {f(h + 26 * math.sin(a + .25))}, {f(h + 10 * math.cos(a + .5))} {f(h + 10 * math.sin(a + .5))}, {h} {h} Z' fill='{blue}'/>"
        for a in [k * math.pi / 2 + math.pi / 4 for k in range(4)]
    )
    small = "".join(
        f"<path d='M{h} {h} C {f(h + 6 * math.cos(a - .5))} {f(h + 6 * math.sin(a - .5))}, {f(h + 16 * math.cos(a - .3))} {f(h + 16 * math.sin(a - .3))}, {f(h + 20 * math.cos(a))} {f(h + 20 * math.sin(a))} "
        f"C {f(h + 16 * math.cos(a + .3))} {f(h + 16 * math.sin(a + .3))}, {f(h + 6 * math.cos(a + .5))} {f(h + 6 * math.sin(a + .5))}, {h} {h} Z' fill='{light}'/>"
        for a in [k * math.pi / 2 for k in range(4)]
    )
    corners = "".join(f"<path d='M{x} {y} m {-16 if x else 16} 0 a 16 16 0 0 {1 if (x == 0) == (y == 0) else 0} {16 if x == 0 else -16} {16 if y == 0 else -16}' fill='none' stroke='{blue}' stroke-width='3'/>"
                      f"<circle cx='{x}' cy='{y}' r='8' fill='{light}'/>" for x in (0, s) for y in (0, s))
    return (f"<svg {NS} width='{s}' height='{s}' viewBox='0 0 {s} {s}'><rect width='{s}' height='{s}' fill='{bg}'/>{corners}{petals}{small}"
            f"<circle cx='{h}' cy='{h}' r='6' fill='{bg}' stroke='{blue}' stroke-width='2'/><circle cx='{h}' cy='{h}' r='2.4' fill='{blue}'/>"
            f"<rect width='{s}' height='{s}' fill='none' stroke='#c9d3e6' stroke-width='1'/></svg>")


AZ_TILE = azulejo()
AZ_TILE_WHITE = azulejo("rgba(255,255,255,.55)", "rgba(255,255,255,.3)", "transparent", 72)
AZ_BORDER = f"""<svg {NS} width='48' height='48' viewBox='0 0 48 48'><rect width='48' height='48' fill='#1d4fa3'/>
<path d='M0 24 C 8 10, 16 10, 24 24 S 40 38, 48 24' fill='none' stroke='#fff' stroke-width='3'/><circle cx='12' cy='14' r='3' fill='#fff'/><circle cx='36' cy='34' r='3' fill='#fff'/>
<rect y='0' width='48' height='3' fill='#f2c14e'/><rect y='45' width='48' height='3' fill='#f2c14e'/></svg>"""
AZ_ICON = azulejo("#1d4fa3", "#6f9be0", "#fff", 48).replace("stroke='#c9d3e6'", "stroke='#1d4fa3'")

# ====================================================================== Memphis
MEM_SQUIGGLE = f"<svg {NS} viewBox='0 0 200 60'><path d='M6 30 C 20 6, 34 6, 46 30 S 72 54, 86 30 S 112 6, 126 30 S 152 54, 166 30 S 188 10, 196 24' fill='none' stroke='#141414' stroke-width='7' stroke-linecap='round'/></svg>"
MEM_ZIGZAG = f"<svg {NS} viewBox='0 0 200 50'><path d='M4 40 L 28 10 L 52 40 L 76 10 L 100 40 L 124 10 L 148 40 L 172 10 L 196 40' fill='none' stroke='#19c2b2' stroke-width='9' stroke-linejoin='round' stroke-linecap='round'/></svg>"
MEM_TRI = f"<svg {NS} viewBox='0 0 100 90'><polygon points='50,6 94,84 6,84' fill='none' stroke='#ffb400' stroke-width='9' stroke-linejoin='round'/></svg>"
MEM_STRIPE_CIRCLE = f"""<svg {NS} viewBox='0 0 100 100'><defs><clipPath id='c'><circle cx='50' cy='50' r='46'/></clipPath></defs>
<g clip-path='url(#c)'><rect width='100' height='100' fill='#fff'/>{''.join(f"<rect x='{x}' y='0' width='6' height='100' fill='#141414'/>" for x in range(2, 100, 12))}</g>
<circle cx='50' cy='50' r='46' fill='none' stroke='#141414' stroke-width='3'/></svg>"""
MEM_HALF = f"<svg {NS} viewBox='0 0 100 50'><path d='M0 50 A 50 50 0 0 1 100 50 Z' fill='#ff6f91'/></svg>"


def confetti():
    r = rnd(31)
    cols = ["#19c2b2", "#ffb400", "#ff6f91", "#141414", "#7b61ff"]
    out = []
    for _ in range(36):
        x, y, c = r.uniform(0, 390), r.uniform(0, 844), r.choice(cols)
        k = r.randint(0, 3)
        rot = r.randint(0, 180)
        if k == 0:
            out.append(f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(r.uniform(3, 6))}' fill='{c}'/>")
        elif k == 1:
            out.append(f"<rect x='{f(x)}' y='{f(y)}' width='14' height='5' rx='1' fill='{c}' transform='rotate({rot} {f(x)} {f(y)})'/>")
        elif k == 2:
            out.append(f"<polygon points='{f(x)},{f(y - 6)} {f(x + 6)},{f(y + 5)} {f(x - 6)},{f(y + 5)}' fill='{c}' transform='rotate({rot} {f(x)} {f(y)})'/>")
        else:
            out.append(f"<path d='M{f(x)} {f(y)} q 4 -6 8 0 t 8 0' fill='none' stroke='{c}' stroke-width='2.6' stroke-linecap='round' transform='rotate({rot} {f(x)} {f(y)})'/>")
    return f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'>{''.join(out)}</svg>"


MEM_CONFETTI = confetti()
MEM_TRI_SMALL = f"<svg {NS} viewBox='0 0 12 11'><polygon points='6,0 12,11 0,11' fill='#ff6f91'/></svg>"
MEM_SQUIGGLE_WHITE = MEM_SQUIGGLE.replace("#141414", "#ffffff")

# ====================================================================== Wanderkarte (Topografie)
def contours():
    r = rnd(8)
    peaks = [(300, 150, 9, 1.0), (70, 520, 8, 0.9), (330, 720, 6, 0.8), (150, 300, 4, 0.6)]
    minor, major, tops = [], [], []
    for px, py, n, s in peaks:
        phase = [r.uniform(0, 6.28) for _ in range(4)]
        amp = [r.uniform(.05, .14) for _ in range(4)]
        for k in range(1, n + 1):
            rad = k * 25 * s
            m = max(10, int(rad / 9))
            pts = []
            for i in range(m):
                a = i / m * 2 * math.pi
                q = 1 + sum(amp[j] * math.sin((j + 2) * a + phase[j]) for j in range(4))
                pts.append((px + rad * q * math.cos(a) * 1.25, py + rad * q * math.sin(a)))
            (major if k % 5 == 0 else minor).append(smooth_closed(pts))
        tops.append(f"M{px} {py - 6}l6 10h-12z")
    lake = "<path d='M210 430 C 250 400, 320 410, 340 440 C 360 470, 320 500, 270 492 C 230 486, 190 460, 210 430 Z' fill='#a9d3ea' stroke='#4f8fbf' stroke-width='1.4'/>"
    forest = "<path d='M0 360 C 40 340, 90 350, 110 380 C 130 410, 90 450, 40 440 C 10 434, 0 420, 0 400 Z' fill='#bcd9a6' fill-opacity='.7'/>"
    trail = "<path d='M60 800 C 90 720, 140 690, 160 620 S 150 520, 200 470 S 290 380, 300 260 S 310 190, 300 160' fill='none' stroke='#d6402c' stroke-width='2.4' stroke-dasharray='7 6' stroke-linecap='round'/>"
    lines = (f"<g fill='none' stroke='#9a6b3c'><path d='{''.join(minor)}' stroke-opacity='.32' stroke-width='.9'/>"
             f"<path d='{''.join(major)}' stroke-opacity='.55' stroke-width='1.6'/></g>"
             f"<path d='{''.join(tops)}' fill='#7a4e26' fill-opacity='.6'/>")
    return f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'>{forest}{lake}{lines}{trail}</svg>"


TOP_MAP = contours()
TOP_PIN = f"<svg {NS} viewBox='0 0 30 40'><path d='M15 39 C 8 28, 2 22, 2 14 A 13 13 0 0 1 28 14 C 28 22, 22 28, 15 39 Z' fill='#d6402c' stroke='#8f2416' stroke-width='1.2'/><circle cx='15' cy='14' r='5' fill='#fff'/></svg>"
TOP_COMPASS = f"""<svg {NS} viewBox='0 0 100 100'><g fill='none' stroke='#7a4e26' stroke-opacity='.6'><circle cx='50' cy='50' r='44' stroke-width='1.4'/><circle cx='50' cy='50' r='36' stroke-width='.8'/></g>
<polygon points='50,8 56,50 50,92 44,50' fill='#7a4e26' fill-opacity='.35'/><polygon points='8,50 50,44 92,50 50,56' fill='#7a4e26' fill-opacity='.25'/>
<polygon points='50,12 55,50 45,50' fill='#d6402c'/><polygon points='50,88 55,50 45,50' fill='#4a3a2a'/>
<text x='50' y='7' text-anchor='middle' font-size='9' font-family='DIN Alternate, Arial, sans-serif' font-weight='700' fill='#7a4e26'>N</text></svg>"""
TOP_RINGS_WHITE = f"<svg {NS} viewBox='0 0 120 120'><g fill='none' stroke='#fff' stroke-opacity='.4'>" + "".join(
    f"<ellipse cx='60' cy='60' rx='{k * 9 * 1.2}' ry='{k * 9}' stroke-width='{1.4 if k % 3 == 0 else .8}' transform='rotate(-14 60 60)'/>" for k in range(1, 7)
) + "</g><polygon points='60,52 66,62 54,62' fill='#fff' fill-opacity='.7'/></svg>"
TOP_SUMMIT = f"<svg {NS} viewBox='0 0 14 12'><polygon points='7,0 14,12 0,12' fill='#2f6b3a'/><polygon points='7,0 9.4,4 4.6,4' fill='#fff'/></svg>"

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

# ====================================================================== Freibad
FRB_ROPE = f"<svg {NS} width='44' height='16'><rect x='1' y='3' width='20' height='10' rx='5' fill='#e5484d'/><rect x='23' y='3' width='20' height='10' rx='5' fill='#fff'/><rect x='1' y='4' width='20' height='3' rx='1.5' fill='#fff' fill-opacity='.35'/><rect x='23' y='4' width='20' height='3' rx='1.5' fill='#fff' fill-opacity='.8'/><path d='M0 8 H44' stroke='#0b4a96' stroke-opacity='.3'/></svg>"
FRB_LANE = f"<svg {NS} viewBox='0 0 60 400' preserveAspectRatio='xMidYMax meet'><rect x='22' y='0' width='16' height='370' fill='#1f4e9e' fill-opacity='.75'/><rect x='0' y='370' width='60' height='16' fill='#1f4e9e' fill-opacity='.75'/></svg>"
FRB_FLOAT = f"<svg {NS} viewBox='0 0 20 12'><rect x='1' y='1' width='9' height='10' rx='4' fill='#e5484d'/><rect x='10' y='1' width='9' height='10' rx='4' fill='#fff' stroke='#9fb4c8' stroke-width='.6'/></svg>"
FRB_DUCK = f"""<svg {NS} viewBox='0 0 60 50'><path d='M6 30 C 6 44, 50 48, 54 32 C 56 24, 46 22, 40 26 C 42 16, 36 6, 26 6 C 16 6, 12 16, 16 24 C 10 22, 6 24, 6 30 Z' fill='#ffd43b'/>
<path d='M14 18 L 4 20 L 14 24 Z' fill='#f76707'/><circle cx='22' cy='14' r='2.4' fill='#1a1a1a'/><path d='M26 32 C 32 38, 42 36, 46 30' stroke='#f59f00' stroke-width='2' fill='none'/></svg>"""

# ====================================================================== Glühwürmchen (dunkel)
def night_forest():
    r = rnd(41)
    out = []
    # hintere Baumreihe
    x = -10
    pts = ["-10,200"]
    while x < 610:
        hgt = r.uniform(70, 130)
        pts.append(f"{n0(x)},{n0(200 - hgt * .55)} {n0(x + 9)},{n0(200 - hgt)} {n0(x + 18)},{n0(200 - hgt * .55)}")
        x += r.uniform(14, 26)
    pts.append("610,200")
    out.append(f"<polygon points='{' '.join(pts)}' fill='#13281d'/>")
    out.append("<path d='M0 170 C 120 150, 240 166, 360 160 S 540 150, 600 162 V 260 H 0 Z' fill='#0e1f16'/>")
    # Gräser vorne
    grass = {}
    for i in range(110):
        x = r.uniform(0, 600)
        hgt = r.uniform(16, 60)
        lean = r.uniform(-14, 14)
        bucket(grass, round(r.uniform(1.2, 2.6) * 2) / 2, f"M{n0(x)} 262q{n0(lean * .3)} {n0(-hgt * .6)} {n0(lean)} {n0(-hgt)}")
    for w, segs in sorted(grass.items()):
        out.append(f"<path d='{tight(''.join(segs))}' stroke-width='{f(w)}'/>")
    # Farne
    fern = "".join(
        f"M{fx} 262q{n0(40 * math.cos(a) * .6)} {n0(60 * math.sin(a) * .9)} {n0(70 * math.cos(a))} {n0(54 * math.sin(a))}"
        for fx in (80, 470) for a in [math.radians(-160 + k * 22) for k in range(7)]
    )
    out.append(f"<path d='{tight(fern)}' stroke='#0a1a12' stroke-width='5'/>")
    return (f"<svg {NS} viewBox='0 0 600 262' preserveAspectRatio='xMidYMax slice'>{out[0]}{out[1]}"
            f"<g stroke='#081510' fill='none' stroke-linecap='round'>{''.join(out[2:])}</g></svg>")


GW_FOREST = night_forest()


def firefly_field():
    r = rnd(43)
    dots = "".join(f"<circle cx='{f(r.uniform(0, 300))}' cy='{f(r.uniform(0, 300))}' r='{f(r.uniform(.6, 1.4))}' fill='#e6ff8a' fill-opacity='{f(r.uniform(.25, .7))}'/>" for _ in range(22))
    return f"<svg {NS} width='300' height='300'>{dots}</svg>"


GW_FIELD = firefly_field()

# ====================================================================== Mondnacht (dunkel)
def moon():
    r = rnd(51)
    craters = "".join(
        f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(rr)}' fill='#c9c4e6' fill-opacity='{f(r.uniform(.25, .5))}'/>"
        for x, y, rr in [(80, 70, 12), (120, 110, 8), (70, 120, 6), (110, 60, 5), (140, 80, 9), (95, 140, 7), (60, 95, 4)]
    )
    return (f"<svg {NS} viewBox='0 0 200 200'><defs><radialGradient id='m' cx='.4' cy='.38' r='.7'><stop offset='0' stop-color='#fffdf2'/><stop offset='.7' stop-color='#ece8ff'/><stop offset='1' stop-color='#cfc9f0'/></radialGradient></defs>"
            f"<circle cx='100' cy='100' r='70' fill='url(#m)'/>{craters}</svg>")


MN_MOON = moon()
MN_CLOUDS = f"""<svg {NS} viewBox='0 0 600 200'><defs><linearGradient id='c' x2='0' y2='1'><stop offset='0' stop-color='#4a4685'/><stop offset='1' stop-color='#2a2760'/></linearGradient></defs>
<g fill='url(#c)' fill-opacity='.85'><path d='M40 120 C 40 96, 70 86, 90 96 C 100 70, 140 66, 158 88 C 176 76, 206 84, 208 106 C 228 106, 238 120, 230 132 H 50 C 40 132, 36 126, 40 120 Z'/>
<path d='M330 70 C 330 52, 352 44, 368 52 C 378 32, 410 30, 424 48 C 440 40, 462 48, 462 64 C 478 64, 486 76, 478 84 H 340 C 330 84, 326 78, 330 70 Z'/></g>
<g fill='none' stroke='#cfc9f0' stroke-opacity='.35' stroke-width='1.6'><path d='M90 96 C 100 76, 136 72, 154 92'/><path d='M368 52 C 380 36, 408 34, 420 50'/></g></svg>"""


def stars(seed, w=300, h=300, n=40):
    r = rnd(seed)
    s = "".join(f"<circle cx='{f(r.uniform(0, w))}' cy='{f(r.uniform(0, h))}' r='{f(r.uniform(.4, 1.3))}' fill='#fff' fill-opacity='{f(r.uniform(.3, .9))}'/>" for _ in range(n))
    return f"<svg {NS} width='{w}' height='{h}'>{s}</svg>"


MN_STARS_A = stars(53)
MN_STARS_B = stars(57, 260, 260, 26)
MN_HILL = f"""<svg {NS} viewBox='0 0 600 200' preserveAspectRatio='xMidYMax slice'>
<path d='M0 120 C 120 90, 220 110, 320 96 S 520 70, 600 92 V 200 H 0 Z' fill='#16133a'/>
<path d='M0 150 C 140 130, 260 146, 380 140 S 540 130, 600 142 V 200 H 0 Z' fill='#0d0b26'/>
<g fill='#0d0b26' stroke='#0d0b26' stroke-linecap='round'><path d='M452 140 C 450 110, 454 86, 448 64' stroke-width='6' fill='none'/>
<path d='M450 96 C 430 86, 416 74, 408 62 M452 84 C 470 74, 484 62, 490 50 M449 72 C 440 60, 438 48, 440 38' stroke-width='3' fill='none'/>
<circle cx='412' cy='58' r='16'/><circle cx='440' cy='40' r='20'/><circle cx='470' cy='50' r='18'/><circle cx='490' cy='44' r='12'/><circle cx='456' cy='62' r='16'/></g>
<g fill='#0d0b26'><ellipse cx='474' cy='80' rx='6' ry='8'/><path d='M470 72 L 471 68 L 473 72 M475 72 L 477 68 L 478 72'/></g>
<circle cx='472' cy='77' r='1.3' fill='#f6d36b'/><circle cx='476' cy='77' r='1.3' fill='#f6d36b'/></svg>"""
MN_CRESCENT = f"<svg {NS} viewBox='0 0 20 20'><path d='M13 2 A 8 8 0 1 0 18 14 A 7 7 0 1 1 13 2 Z' fill='#ece8ff'/></svg>"
MN_CRESCENT_WHITE = MN_CRESCENT.replace("#ece8ff", "#ffffff")

# ====================================================================== Leuchtturm (dunkel)
LT_TOWER = f"""<svg {NS} viewBox='0 0 120 300'><defs><linearGradient id='t' x1='0' x2='1'><stop offset='0' stop-color='#cfd8dc'/><stop offset='.5' stop-color='#f4f7f8'/><stop offset='1' stop-color='#9aa8ae'/></linearGradient>
<linearGradient id='r' x1='0' x2='1'><stop offset='0' stop-color='#8e2a22'/><stop offset='.5' stop-color='#c0392b'/><stop offset='1' stop-color='#6e1d17'/></linearGradient>
<radialGradient id='g'><stop offset='0' stop-color='#fff6c8'/><stop offset='.4' stop-color='#ffd25e' stop-opacity='.7'/><stop offset='1' stop-color='#ffd25e' stop-opacity='0'/></radialGradient></defs>
<circle cx='60' cy='52' r='46' fill='url(#g)'/>
<path d='M0 300 C 10 262, 30 250, 52 254 C 66 240, 96 244, 108 262 C 118 270, 120 286, 120 300 Z' fill='#0b1a22'/>
<polygon points='42,250 78,250 72,86 48,86' fill='url(#t)'/>
<polygon points='46,210 74,210 73,180 47,180' fill='url(#r)'/><polygon points='48,148 72,148 71,118 49,118' fill='url(#r)'/>
<rect x='44' y='78' width='32' height='8' fill='#22313a'/><rect x='50' y='54' width='20' height='24' fill='#ffe58a'/>
<path d='M50 54 V 78 M60 54 V 78 M70 54 V 78' stroke='#22313a' stroke-width='1.4'/>
<polygon points='46,54 74,54 60,40' fill='#22313a'/><rect x='58' y='34' width='4' height='7' fill='#22313a'/>
<rect x='56' y='222' width='8' height='14' rx='4' fill='#22313a'/></svg>"""


def waves(col, foam, seed, amp=8):
    r = rnd(seed)
    d = "M0 40 " + " ".join(f"Q {f(x + 25)} {f(40 - amp * r.uniform(.6, 1.2))} {x + 50} 40" for x in range(0, 600, 50)) + " V 120 H 0 Z"
    crest = "M0 40 " + " ".join(f"Q {f(x + 25)} {f(40 - amp * .9)} {x + 50} 40" for x in range(0, 600, 50))
    return f"<svg {NS} viewBox='0 0 600 120' preserveAspectRatio='none'><path d='{d}' fill='{col}'/><path d='{crest}' fill='none' stroke='{foam}' stroke-width='1.4' stroke-opacity='.5'/></svg>"


LT_WAVE_A = waves("#0d3445", "#8fd3e0", 61, 10)
LT_WAVE_B = waves("#09293a", "#6fbccc", 63, 12)
LT_WAVE_C = waves("#061c28", "#5aa8b8", 65, 14)
LT_STARS = stars(67, 300, 300, 30)
LT_ICON = f"<svg {NS} viewBox='0 0 12 20'><polygon points='3,20 9,20 8,6 4,6' fill='#f4f7f8'/><rect x='3.6' y='12' width='4.8' height='3' fill='#c0392b'/><rect x='4' y='2' width='4' height='4' fill='#ffd25e'/><polygon points='3,2 9,2 6,0' fill='#cfd8dc'/></svg>"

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

# ====================================================================== Vinyl (dunkel)
def record():
    grooves = "".join(f"<circle cx='100' cy='100' r='{rr}' fill='none' stroke='#fff' stroke-opacity='{.05 if rr % 6 else .09}' stroke-width='.6'/>" for rr in range(40, 97, 3))
    return (f"<svg {NS} viewBox='0 0 200 200'><circle cx='100' cy='100' r='98' fill='#0d0b0c'/>{grooves}"
            f"<circle cx='100' cy='100' r='34' fill='#c8203f'/><circle cx='100' cy='100' r='30' fill='none' stroke='#f4d6a0' stroke-opacity='.6' stroke-width='.8'/>"
            f"<path d='M80 92 H 120 M84 100 H 116' stroke='#f4d6a0' stroke-opacity='.7' stroke-width='2.2' stroke-linecap='round'/>"
            f"<path d='M86 112 A 16 16 0 0 0 114 112' stroke='#f4d6a0' stroke-opacity='.5' stroke-width='1.4' fill='none'/>"
            f"<circle cx='100' cy='100' r='3.2' fill='#1a0d10'/></svg>")


VY_RECORD = record()
VY_SHEEN = f"""<svg {NS} viewBox='0 0 200 200'><defs><linearGradient id='s' x1='0' y1='0' x2='1' y2='1'><stop offset='.3' stop-color='#fff' stop-opacity='0'/><stop offset='.48' stop-color='#ffd9e4' stop-opacity='.22'/><stop offset='.52' stop-color='#fff' stop-opacity='.05'/><stop offset='.7' stop-color='#fff' stop-opacity='0'/></linearGradient>
<mask id='m'><circle cx='100' cy='100' r='96' fill='#fff'/><circle cx='100' cy='100' r='36' fill='#000'/></mask></defs>
<rect width='200' height='200' fill='url(#s)' mask='url(#m)'/><rect width='200' height='200' fill='url(#s)' mask='url(#m)' transform='rotate(180 100 100)'/></svg>"""
VY_ARM = f"""<svg {NS} viewBox='0 0 120 220'><circle cx='90' cy='26' r='18' fill='#2a2226' stroke='#b8893a' stroke-width='2'/><circle cx='90' cy='26' r='6' fill='#b8893a'/>
<path d='M90 26 L 84 150 L 60 196' stroke='#d8b46a' stroke-width='5' fill='none' stroke-linecap='round' stroke-linejoin='round'/>
<rect x='44' y='190' width='26' height='14' rx='3' fill='#2a2226' stroke='#b8893a' stroke-width='1.4' transform='rotate(28 57 197)'/></svg>"""
VY_NOTE_A = f"<svg {NS} viewBox='0 0 24 32'><path d='M8 26 V 4 L 22 1 V 22' stroke='#ff8fab' stroke-width='2.4' fill='none'/><ellipse cx='5' cy='26' rx='5' ry='4' fill='#ff8fab'/><ellipse cx='19' cy='22' rx='5' ry='4' fill='#ff8fab'/></svg>"
VY_NOTE_B = f"<svg {NS} viewBox='0 0 18 32'><path d='M10 26 V 2 C 12 8, 18 10, 16 18' stroke='#f4d6a0' stroke-width='2.4' fill='none' stroke-linecap='round'/><ellipse cx='6' cy='26' rx='6' ry='4.4' fill='#f4d6a0'/></svg>"
VY_MARK = f"<svg {NS} viewBox='0 0 12 12'><circle cx='6' cy='6' r='6' fill='#0d0b0c' stroke='#ff4f7b' stroke-width='.8'/><circle cx='6' cy='6' r='2.2' fill='#ff4f7b'/></svg>"
VY_RECORD_SMALL = VY_RECORD
