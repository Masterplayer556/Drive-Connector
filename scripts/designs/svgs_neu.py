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
    """Provence: Lavendelreihen laufen zum Horizont zusammen – dahinter Hügel im Dunst, ein Mas mit Zypressen, ein Olivenbaum."""
    r = rnd(3)
    vx, vy, h = 300, 96, 300
    out = [
        "<defs><linearGradient id='s' x2='0' y2='1'><stop offset='0' stop-color='#a893d6'/><stop offset='.45' stop-color='#8366ba'/><stop offset='1' stop-color='#5a3f8f'/></linearGradient>"
        "<linearGradient id='g' x2='0' y2='1'><stop offset='0' stop-color='#c4c79e'/><stop offset='.35' stop-color='#9c9a68'/><stop offset='1' stop-color='#6c6440'/></linearGradient>"
        "<linearGradient id='w' x2='0' y2='1'><stop offset='0' stop-color='#f3e7d2'/><stop offset='1' stop-color='#e2d2b6'/></linearGradient></defs>",
        # Hügel im Dunst, hinten blau-lila, davor salbeigrün
        "<path d='M0 90 C 50 76, 110 70, 180 80 S 290 64, 370 72 S 510 84, 600 68 V 112 H 0 Z' fill='#d9d0ec'/>",
        "<path d='M0 98 C 70 86, 150 90, 226 94 S 370 82, 452 90 S 556 96, 600 88 V 120 H 0 Z' fill='#c6ccb0'/>",
    ]
    # Baumreihe am Horizont
    trees = "".join(f"M{n0(x)} {f(95.5 - r.uniform(0, 1.2))}h0" for x in range(118, 330, 7) if r.random() > .25)
    out.append(f"<path d='{trees}' stroke='#8c9874' stroke-width='5' stroke-linecap='round' stroke-opacity='.75'/>")
    # Olivenbaum
    out.append("<g transform='translate(214 96)'><path d='M0 0 C 0 -3, -1 -5, 1 -8' stroke='#7a6a50' stroke-width='1.4' fill='none'/>"
               "<g fill='#a3ad86'><circle cx='-3' cy='-10' r='4.2'/><circle cx='3' cy='-11' r='4.6'/><circle cx='0' cy='-14' r='3.8'/></g>"
               "<g fill='#8a976e'><circle cx='-4' cy='-8.5' r='2.4'/><circle cx='4.5' cy='-9' r='2.6'/></g></g>")
    # Mas (Bauernhaus) mit Ziegeldach, Fensterläden und Kamin, daneben Zypressen
    cyp = "M0 0 C -2.6 -5, -2.4 -16, 0 -24 C 2.4 -16, 2.6 -5, 0 0 Z"
    for x, s in [(347, 1.0), (353, 1.3), (402, 0.95), (408, 1.15)]:
        out.append(f"<path d='{cyp}' fill='#3c5537' transform='translate({x} 98) scale({s})'/>")
        out.append(f"<path d='M0 -2 C -1 -7, -1 -15, 0 -21' stroke='#567250' stroke-width='.8' fill='none' transform='translate({x} 98) scale({s})'/>")
    out.append(
        "<g transform='translate(375 98)'>"
        "<rect x='-14' y='-12' width='21' height='12' fill='url(#w)'/><rect x='7' y='-9' width='10' height='9' fill='#d8c6a7'/>"
        "<path d='M-16 -11.4 L -3.5 -18 L 9 -11.4 Z' fill='#c56f47'/><path d='M-16 -11.4 L -3.5 -18 L -3.5 -16.6 L -14 -11.4 Z' fill='#e0916a'/>"
        "<path d='M6 -8.6 L 12 -12.4 L 18 -8.6 Z' fill='#ad5c39'/><rect x='2.5' y='-20' width='2' height='4' fill='#ad5c39'/>"
        "<g fill='#4e6496'><rect x='-11' y='-8.5' width='2.4' height='3'/><rect x='-5.5' y='-8.5' width='2.4' height='3'/><rect x='1' y='-8.5' width='2.4' height='3'/></g>"
        "<g fill='#8fa6cf'><rect x='-12.3' y='-8.5' width='1.1' height='3'/><rect x='-8.4' y='-8.5' width='1.1' height='3'/></g>"
        "<rect x='-2.4' y='-4.6' width='3' height='4.6' fill='#7b5a3a'/><rect x='10' y='-5' width='2.6' height='3' fill='#4e6496'/></g>"
    )
    out.append(f"<rect y='{vy}' width='600' height='{h - vy}' fill='url(#g)'/>")
    # Reihen: Hügelchen mit heller und schattiger Seite
    rows, shade, light = [], [], []
    spikes, tips = {}, []
    for k in range(-9, 10):
        bx = 300 + k * 74
        rows.append(f"M{vx - 1} {vy}h2L{n0(bx + 30)} {h}h-60z")
        shade.append(f"M{vx} {vy}L{n0(bx + 30)} {h}h-24z")
        light.append(f"M{vx} {vy}L{n0(bx - 30)} {h}h14z")
        for i in range(2, 26):
            t = (i / 25) ** 1.55
            x = vx + (bx - vx) * t + r.uniform(-1, 1) * 22 * t
            y = vy + (h - vy) * t
            b = min(3, int(t * 4))
            col = r.choice(["8d6cc4", "7a58b4", "a585d6", "6c4aa8"])
            if b == 0:
                bucket(spikes, (col, b), f"M{n0(x)} {n0(y)}h0")
            else:
                bucket(spikes, (col, b), f"M{n0(x)} {n0(y)}v{n0(-2.2 * b)}")
                if r.random() < .5:
                    tips.append(f"M{n0(x)} {n0(y - 2.6 * b)}h0")
    out.append(f"<path d='{''.join(rows)}' fill='url(#s)'/>")
    out.append(f"<path d='{''.join(shade)}' fill='#3a2668' fill-opacity='.3'/>")
    out.append(f"<path d='{''.join(light)}' fill='#d8c8f4' fill-opacity='.3'/>")
    for (col, b), segs in sorted(spikes.items()):
        out.append(f"<path d='{tight(''.join(segs))}' stroke='#{col}' stroke-width='{[2.4, 3.6, 5, 6.6][b]}' stroke-linecap='round'/>")
    out.append(f"<path d='{''.join(tips)}' stroke='#cdb9f2' stroke-width='3.4' stroke-linecap='round' stroke-opacity='.8'/>")
    return f"<svg {NS} viewBox='0 0 600 300' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


LAV_FIELD = lav_field()

# Ein Blütenstand: Quirle aus Röhrenblüten, oben schmal, unten voller
LAV_SPIKE = (
    "<g id='f'>"
    + "".join(
        f"<ellipse cx='{f(side * (2.4 - i * .14))}' cy='{f(-i * 4.3)}' rx='{f(2.3 - i * .1)}' ry='{f(3.1 - i * .1)}' fill='{c}' transform='rotate({side * 26} {f(side * 2.2)} {f(-i * 4.3)})'/>"
        for i in range(10) for side, c in ((-1, "#7a58b4"), (1, "#9b7fd6"))
    )
    + "<ellipse cx='0' cy='-44' rx='1.3' ry='2.4' fill='#b9a2e6'/></g>"
)


def lav_front():
    """Hohe Lavendelhalme im Vordergrund – links und rechts ein Büschel, die Mitte bleibt frei."""
    r = rnd(11)
    stems, uses, blades = [], [], []
    for side in (0, 1):
        for k in range(9):
            x0 = (12 + k * 9 + r.uniform(-4, 4)) if side == 0 else (378 - k * 9 + r.uniform(-4, 4))
            lean = (r.uniform(-14, 22) if side == 0 else r.uniform(-22, 14))
            top = r.uniform(56, 140)
            x1, y1 = x0 + lean, top
            stems.append(f"M{n0(x0)} 222Q{n0(x0 + lean * .2)} {n0((222 + y1) / 2)} {n0(x1)} {n0(y1)}")
            ang = math.degrees(math.atan2(lean * .8, 222 - y1))
            uses.append(f"<use href='#f' transform='translate({n0(x1)} {n0(y1 + 2)}) rotate({n0(ang)}) scale({r.uniform(.9, 1.25):.2f})'/>")
            if k % 2 == 0:
                bl = r.uniform(30, 60)
                blades.append(f"M{n0(x0)} 222q{n0(r.uniform(-10, 10))} {n0(-bl * .6)} {n0(r.uniform(-16, 16))} {n0(-bl)}")
    return (f"<svg {NS} viewBox='0 0 390 222' preserveAspectRatio='xMidYMax slice'><defs>{LAV_SPIKE}</defs>"
            f"<path d='{tight(''.join(blades))}' stroke='#8b9a62' stroke-width='2' fill='none' stroke-linecap='round'/>"
            f"<path d='{tight(''.join(stems))}' stroke='#6f7f4d' stroke-width='1.7' fill='none' stroke-linecap='round'/>{''.join(uses)}</svg>")


LAV_FRONT = lav_front()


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


def lav_bundle(col="#ffffff", col2="#f1eaff"):
    """Drei Zweige, mit einer Schleife gebunden (Motiv auf den Bereichskarten)."""
    spike = LAV_SPIKE.replace("#7a58b4", col).replace("#9b7fd6", col2).replace("#b9a2e6", col)
    return (f"<svg {NS} viewBox='0 0 60 130'><defs>{spike}</defs>"
            f"<path d='M30 128 L 30 92 Q 30 70, 18 40 M30 92 Q 30 66, 30 34 M30 92 Q 31 70, 43 42' stroke='{col}' stroke-width='1.6' fill='none' stroke-linecap='round'/>"
            "<use href='#f' transform='translate(18 44) rotate(-20) scale(.8)'/><use href='#f' transform='translate(30 38) scale(.9)'/><use href='#f' transform='translate(43 46) rotate(22) scale(.78)'/>"
            f"<path d='M30 98 C 20 92, 14 100, 22 104 C 26 106, 29 101, 30 98 C 31 101, 34 106, 38 104 C 46 100, 40 92, 30 98 Z' fill='{col}'/>"
            f"<path d='M29 99 C 26 108, 22 114, 18 118 M31 99 C 34 108, 38 113, 43 116' stroke='{col}' stroke-width='1.6' fill='none' stroke-linecap='round'/></svg>")


LAV_BUNDLE_WHITE = lav_bundle()


def butterfly(fore="#b79ae6", fore2="#e4d6fb", hind="#cdb8f2", edge="#4b3478", spot="#f2b632"):
    wing = (
        "<g id='w'>"
        f"<path d='M0 0 C -5 -13, -18 -15, -19 -6 C -19.5 0, -10 2.4, 0 1 Z' fill='url(#g)' stroke='{edge}' stroke-width='1.1'/>"
        f"<path d='M-1 -1 L -15 -9 M-1 -.5 L -17 -4 M-1 0 L -12 0.6' stroke='{edge}' stroke-width='.45' stroke-opacity='.55'/>"
        "<g fill='#fff'><circle cx='-16.6' cy='-8.4' r='.9'/><circle cx='-14' cy='-11.2' r='.8'/><circle cx='-17.8' cy='-4.4' r='.8'/></g>"
        f"<path d='M0 1.2 C -8 3, -15 10, -10.5 13.6 C -6.4 15.8, -2 9, 0 3 Z' fill='{hind}' stroke='{edge}' stroke-width='1'/>"
        f"<circle cx='-8' cy='9.4' r='1.7' fill='{spot}'/><circle cx='-8' cy='9.4' r='.7' fill='{edge}'/></g>"
    )
    return (f"<svg {NS} viewBox='-20 -16 40 32'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{fore2}'/><stop offset='1' stop-color='{fore}'/></linearGradient>{wing}</defs>"
            "<use href='#w'/><use href='#w' transform='scale(-1 1)'/>"
            f"<ellipse cx='0' cy='2.4' rx='1.3' ry='7.6' fill='#3e2f5a'/><circle cx='0' cy='-6.4' r='1.7' fill='#3e2f5a'/>"
            "<path d='M-.6 -7.6 C -2 -11, -4 -13, -5.4 -13.8 M.6 -7.6 C 2 -11, 4 -13, 5.4 -13.8' stroke='#3e2f5a' stroke-width='.6' fill='none'/>"
            "<circle cx='-5.4' cy='-13.8' r='.7' fill='#3e2f5a'/><circle cx='5.4' cy='-13.8' r='.7' fill='#3e2f5a'/></svg>")


LAV_BUTTERFLY = butterfly()
LAV_BUTTERFLY_2 = butterfly("#f0b860", "#fff1d6", "#f6d59a", "#6b4a1c", "#7a58b4")

LAV_BEE = f"""<svg {NS} viewBox='-16 -12 32 24'>
<path d='M12 2 L 16 2.6 L 12 3.6 Z' fill='#33240f'/>
<ellipse cx='3' cy='2.4' rx='9.4' ry='6.4' fill='#f2b632'/>
<path d='M0 -3.4 C 1.6 -.4, 1.6 5.2, 0 8.4 M5 -3.4 C 6.6 -.4, 6.6 5.2, 5 8.4 M9.6 -2 C 10.8 .4, 10.8 4.4, 9.6 6.8' stroke='#33240f' stroke-width='2.4' fill='none'/>
<ellipse cx='2' cy='0' rx='6' ry='2.2' fill='#fff' fill-opacity='.35'/>
<circle cx='-7.4' cy='2' r='4.4' fill='#33240f'/><circle cx='-9' cy='1' r='1' fill='#fff' fill-opacity='.6'/>
<path d='M-9 -1.8 C -11 -6, -12.6 -7.6, -14 -8 M-7 -2.2 C -8 -6.6, -9 -8.6, -10.4 -9.4' stroke='#33240f' stroke-width='.7' fill='none'/></svg>"""
LAV_BEE_WINGS = f"""<svg {NS} viewBox='-16 -12 32 24'>
<ellipse cx='0' cy='-6' rx='4.6' ry='7.2' transform='rotate(-28 0 -6)' fill='#fff' fill-opacity='.75' stroke='#9fb3c8' stroke-width='.5'/>
<ellipse cx='5' cy='-5.4' rx='3.6' ry='5.8' transform='rotate(-8 5 -5.4)' fill='#fff' fill-opacity='.6' stroke='#9fb3c8' stroke-width='.5'/></svg>"""


def lav_drift():
    r = rnd(19)
    out = []
    for _ in range(9):
        x, y = r.uniform(0, 300), r.uniform(0, 300)
        out.append(f"<ellipse cx='{n0(x)}' cy='{n0(y)}' rx='1.5' ry='2.6' fill='#9b7fd6' fill-opacity='.7' transform='rotate({r.randint(0, 180)} {n0(x)} {n0(y)})'/>")
    dots = "".join(f"M{n0(r.uniform(0, 300))} {n0(r.uniform(0, 300))}h0" for _ in range(14))
    return f"<svg {NS} width='300' height='300'>{''.join(out)}<path d='{dots}' stroke='#fff4d6' stroke-width='2.4' stroke-linecap='round' stroke-opacity='.8'/></svg>"


LAV_DRIFT = lav_drift()

# ====================================================================== Zitrone
CITRUS = {
    "lemon": dict(rind=("#ffe14d", "#f0b400"), gland="#c99200", pith="#fffbe8", membrane="#fff2b4", flesh=("#fff6b8", "#ffd21a"), seeds=True),
    "lime": dict(rind=("#7cbf31", "#3e7c12"), gland="#2d640b", pith="#f4f9e2", membrane="#e5f3bf", flesh=("#e8f8b2", "#a5d23a"), seeds=False),
    "orange": dict(rind=("#ffac3d", "#e56d00"), gland="#c25500", pith="#fff2de", membrane="#ffe2bb", flesh=("#ffd497", "#ff9617"), seeds=True),
    "grapefruit": dict(rind=("#ffc46b", "#ee8d3c"), gland="#d0712c", pith="#fff4ea", membrane="#ffdcd2", flesh=("#ffc2b6", "#f0606c"), seeds=False),
}


def citrus(kind, n=10):
    """Zitrusscheibe: Schale mit Öldrüsen, weisse Haut, Segmente mit Saftbläschen, Kerne, nasser Glanz."""
    c = CITRUS[kind]
    r = rnd(len(kind))
    half = math.pi / n - 0.055
    p = lambda a, rr: f"{f(50 + rr * math.cos(a))} {f(50 + rr * math.sin(a))}"
    a0, a1 = -math.pi / 2 - half, -math.pi / 2 + half
    seg = f"<path d='M50 44.6 L{p(a0, 38.6)} A38.6 38.6 0 0 1 {p(a1, 38.6)} Z' fill='url(#j)' stroke='url(#j)' stroke-width='1.4' stroke-linejoin='round'/>"
    ves = []
    for rr in (13, 19, 25, 31, 36):
        for k in range(-2, 3):
            if abs(k) == 2 and rr < 20:
                continue
            a = -math.pi / 2 + k * half * 0.36 + r.uniform(-.03, .03)
            x, y = 50 + rr * math.cos(a), 50 + rr * math.sin(a)
            ves.append(f"<ellipse cx='{f(x)}' cy='{f(y)}' rx='.75' ry='{f(1.6 + rr / 22)}' transform='rotate({f(math.degrees(a) + 90)} {f(x)} {f(y)})'/>")
    glands = "".join(f"M{p(t, r.uniform(45.4, 47.2)).replace(' ', ' ')}h0" for t in [i * 2 * math.pi / 64 + r.uniform(-.03, .03) for i in range(64)])
    seeds = ""
    if c["seeds"]:
        for k, rr in ((1, 11), (4, 12.5), (7, 10.5)):
            a = -math.pi / 2 + k * 2 * math.pi / n
            x, y = 50 + rr * math.cos(a), 50 + rr * math.sin(a)
            seeds += f"<path d='M0 -3.2 C 1.7 -1, 1.7 2, 0 3.6 C -1.7 2, -1.7 -1, 0 -3.2 Z' fill='#fffae6' stroke='#d8c48a' stroke-width='.45' transform='translate({f(x)} {f(y)}) rotate({f(math.degrees(a) + 90)})'/>"
    return (
        f"<svg {NS} viewBox='0 0 100 100'><defs>"
        f"<radialGradient id='r' cx='.36' cy='.3' r='.8'><stop offset='0' stop-color='{c['rind'][0]}'/><stop offset='1' stop-color='{c['rind'][1]}'/></radialGradient>"
        f"<radialGradient id='j' gradientUnits='userSpaceOnUse' cx='50' cy='50' r='40'><stop offset='.12' stop-color='{c['flesh'][0]}'/><stop offset='1' stop-color='{c['flesh'][1]}'/></radialGradient>"
        f"<g id='s'>{seg}<g fill='#fff' fill-opacity='.42'>{''.join(ves)}</g></g></defs>"
        f"<circle cx='50' cy='50' r='48.6' fill='url(#r)'/>"
        f"<path d='{glands}' stroke='{c['gland']}' stroke-width='1.1' stroke-linecap='round' stroke-opacity='.35'/>"
        f"<circle cx='50' cy='50' r='44.2' fill='{c['pith']}'/><circle cx='50' cy='50' r='41' fill='{c['membrane']}'/>"
        + "".join(f"<use href='#s' transform='rotate({f(i * 360 / n)} 50 50)'/>" for i in range(n))
        + f"{seeds}<circle cx='50' cy='50' r='4.4' fill='{c['pith']}'/>"
        "<path d='M17 34 A 36 36 0 0 1 40 14.6' stroke='#fff' stroke-opacity='.6' stroke-width='2.6' fill='none' stroke-linecap='round'/>"
        "<circle cx='30' cy='22' r='1.4' fill='#fff' fill-opacity='.7'/></svg>"
    )


CIT_LEMON = citrus("lemon")
CIT_LIME = citrus("lime")
CIT_ORANGE = citrus("orange")
CIT_GRAPEFRUIT = citrus("grapefruit")


def citrus_branch():
    """Ganze Zitrone am Zweig mit zwei Blättern, einer Blüte und einer Knospe."""
    r = rnd(7)
    dimples = "".join(f"M{n0(78 + r.uniform(-30, 30))} {n0(92 + r.uniform(-20, 20))}h0" for _ in range(40))
    leaf = lambda d, mid, gid: (f"<path d='{d}' fill='url(#{gid})'/><path d='{mid}' stroke='#2a5a14' stroke-width='1.3' fill='none' stroke-opacity='.8'/>")
    return (
        f"<svg {NS} viewBox='0 0 160 130'><defs>"
        "<linearGradient id='a' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#6fae3c'/><stop offset='1' stop-color='#2f6a1b'/></linearGradient>"
        "<linearGradient id='b' x1='1' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#5e9e34'/><stop offset='1' stop-color='#285a16'/></linearGradient>"
        "<radialGradient id='l' cx='.38' cy='.32' r='.75'><stop offset='0' stop-color='#fff27e'/><stop offset='.55' stop-color='#f7cc0c'/><stop offset='1' stop-color='#d99a00'/></radialGradient>"
        "<clipPath id='c'><ellipse cx='78' cy='92' rx='40' ry='29' transform='rotate(-16 78 92)'/></clipPath></defs>"
        + leaf("M62 44 C 82 12, 122 4, 152 14 C 130 40, 98 54, 62 44 Z", "M62 44 C 92 32, 122 22, 152 14", "a")
        + leaf("M58 46 C 40 16, 14 8, 2 14 C 10 40, 34 54, 58 46 Z", "M58 46 C 40 32, 20 20, 2 14", "b")
        + "<path d='M80 30 L 92 22 M100 26 L 112 16 M120 22 L 130 12 M40 34 L 30 24 M24 26 L 16 18' stroke='#2a5a14' stroke-width='.8' stroke-opacity='.45'/>"
        "<path d='M60 46 C 62 54, 64 58, 68 64' stroke='#5b6b2a' stroke-width='2.6' fill='none' stroke-linecap='round'/>"
        "<ellipse cx='78' cy='92' rx='40' ry='29' transform='rotate(-16 78 92)' fill='url(#l)'/>"
        "<path d='M40 104 C 34 106, 33 110, 36 112 C 39 112, 41 108, 41 104 Z M115 81 C 121 77, 125 79, 123 83 C 121 85, 117 84, 115 81 Z' fill='#e7b100'/>"
        f"<g clip-path='url(#c)'><path d='{dimples}' stroke='#c98f00' stroke-width='1.4' stroke-linecap='round' stroke-opacity='.25'/>"
        "<ellipse cx='64' cy='80' rx='16' ry='7' transform='rotate(-22 64 80)' fill='#fff' fill-opacity='.45'/></g>"
        + "".join(f"<ellipse cx='30' cy='60' rx='5.4' ry='9' fill='#fff' transform='rotate({a} 30 69)' stroke='#f3d9e6' stroke-width='.6'/>" for a in range(0, 360, 72))
        + "<circle cx='30' cy='69' r='3.6' fill='#e9f2c4'/>"
        + "".join(f"<path d='M30 69 l{f(6 * math.cos(math.radians(a)))} {f(6 * math.sin(math.radians(a)))}' stroke='#e7c23a' stroke-width='.7'/><circle cx='{f(30 + 6.4 * math.cos(math.radians(a)))}' cy='{f(69 + 6.4 * math.sin(math.radians(a)))}' r='.9' fill='#f2b316'/>" for a in range(0, 360, 36))
        + "<path d='M12 40 C 16 44, 20 48, 26 56' stroke='#5b6b2a' stroke-width='1.2' fill='none'/>"
        "<ellipse cx='12' cy='38' rx='4' ry='6' transform='rotate(-30 12 38)' fill='#fff' stroke='#f0c9dc' stroke-width='.6'/>"
        "<path d='M10 33 C 12 31, 15 32, 15 35' stroke='#e7a3c4' stroke-width='1.2' fill='none'/></svg>"
    )


CIT_BRANCH = citrus_branch()


def cit_dapple():
    """Blattschatten eines Zitronenbaums, weich – wandern langsam über das Tischtuch."""
    r = rnd(23)
    leaves = []
    for cx, cy, n in ((330, 80, 9), (40, 330, 6), (350, 520, 7), (60, 720, 6)):
        for _ in range(n):
            x, y = cx + r.uniform(-70, 70), cy + r.uniform(-60, 60)
            leaves.append(f"<ellipse cx='{n0(x)}' cy='{n0(y)}' rx='{n0(r.uniform(16, 30))}' ry='{n0(r.uniform(7, 12))}' transform='rotate({r.randint(-80, 80)} {n0(x)} {n0(y)})'/>")
    return (f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'><filter id='b' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='7'/></filter>"
            f"<g fill='#4f5a12' fill-opacity='.1' filter='url(#b)'>{''.join(leaves)}</g></svg>")


CIT_DAPPLE = cit_dapple()


def cit_drops():
    r = rnd(29)
    out = []
    for _ in range(7):
        x, y, s = r.uniform(10, 250), r.uniform(10, 250), r.uniform(2.2, 4.6)
        out.append(f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(s)}' fill='#fff' fill-opacity='.45' stroke='#c9a300' stroke-opacity='.22' stroke-width='.8'/>"
                   f"<circle cx='{f(x - s * .35)}' cy='{f(y - s * .35)}' r='{f(s * .3)}' fill='#fff' fill-opacity='.9'/>")
    return f"<svg {NS} width='260' height='260'>{''.join(out)}</svg>"


CIT_DROPS = cit_drops()


def cit_petals():
    r = rnd(31)
    out = []
    for _ in range(6):
        x, y, a = r.uniform(0, 300), r.uniform(0, 300), r.randint(0, 180)
        out.append(f"<ellipse cx='{n0(x)}' cy='{n0(y)}' rx='3.2' ry='5.4' fill='#fff' stroke='#f2cfe0' stroke-width='.6' transform='rotate({a} {n0(x)} {n0(y)})'/>")
    return f"<svg {NS} width='300' height='300'>{''.join(out)}</svg>"


CIT_PETALS = cit_petals()

# ====================================================================== Marmor
def marble(base, layers, w=400, h=800):
    """Marmor aus Rauschen: weiche Wolken und mehrere Aderschichten (Farbe, Deckkraft, Frequenz, Seed, Weichheit)."""
    defs, rects = [], [f"<rect width='{w}' height='{h}' fill='{base}'/>"]
    for i, (col, op, freq, seed, blur, table) in enumerate(layers):
        defs.append(
            f"<filter id='v{i}' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='{freq}' numOctaves='5' seed='{seed}' stitchTiles='stitch'/>"
            "<feColorMatrix type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 0 0 0 0'/>"
            f"<feComponentTransfer><feFuncA type='table' tableValues='{table}'/></feComponentTransfer>"
            f"<feGaussianBlur stdDeviation='{blur}' result='a'/><feFlood flood-color='{col}' flood-opacity='{op}'/><feComposite in2='a' operator='in'/></filter>"
        )
        rects.append(f"<rect x='{-w}' y='{-h // 2}' width='{w * 3}' height='{h * 2}' filter='url(#v{i})'/>")
    # schräg gelegt: die Adern ziehen diagonal durchs Bild statt ein Netz zu bilden
    return (f"<svg {NS} width='{w}' height='{h}' viewBox='0 0 {w} {h}' preserveAspectRatio='xMidYMid slice'>{''.join(defs)}{rects[0]}"
            f"<g transform='rotate(-32 {w // 2} {h // 2})'>{''.join(rects[1:])}</g></svg>")


VEIN = "0 0 0 0 0 .25 1 .25 0 0 0 0"
VEIN_FINE = "0 0 0 0 0 0 .7 0 0 0 0 0"
CLOUD = "0 .2 .5 .8 1"
# Calacatta: warmes Weiss, graue Wolken, breite weiche und feine dunkle Adern
MAR_WHITE = marble("#f9f7f2", [("#c9c2b6", ".1", ".0016 .003", 3, 10, CLOUD), ("#aaa398", ".34", ".0012 .007", 7, 2.2, "0 0 0 0 0 0 .2 1 .2 0 0 0 0 0"), ("#77716a", ".6", ".0022 .012", 4, .5, "0 0 0 0 0 0 0 .8 0 0 0 0 0 0")])
# Karten: helle Adern, je Karte anders gelegt (Position über --i)
MAR_VEINS_WHITE = marble("transparent", [("#ffffff", ".35", ".003 .014", 12, 1.4, VEIN), ("#ffffff", ".75", ".004 .02", 9, .5, VEIN_FINE)], 300, 300)


def gold_veins():
    """Goldadern: weich geschwungen, zur Mitte dicker, mit Verästelungen und kleinen Goldflecken."""
    r = rnd(5)
    veins = [
        [(-10, 120), (60, 140), (110, 200), (160, 226), (230, 262), (290, 330), (340, 400), (400, 438)],
        [(-10, 640), (40, 614), (100, 628), (150, 596), (210, 548), (262, 560), (320, 630), (400, 616)],
        [(160, 226), (172, 262), (166, 300), (198, 324)],
        [(290, 330), (330, 326), (360, 300), (400, 292)],
        [(150, 596), (158, 640), (132, 690), (150, 734)],
        [(262, 560), (276, 528), (300, 508), (314, 478)],
        [(-10, 380), (30, 396), (70, 386), (96, 412)],
    ]
    segs, flecks = [], []
    for vi, pts in enumerate(veins):
        main = vi < 2
        # Catmull-Rom → Bézier, Abschnitt für Abschnitt mit eigener Breite (dick in der Mitte)
        n = len(pts)
        for i in range(n - 1):
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            t = (i + .5) / (n - 1)
            w = (2.8 if main else 1.3) * (0.35 + 0.65 * math.sin(math.pi * t))
            segs.append(f"<path d='M{n0(p1[0])} {n0(p1[1])}C{n0(c1[0])} {n0(c1[1])} {n0(c2[0])} {n0(c2[1])} {n0(p2[0])} {n0(p2[1])}' stroke-width='{f(w)}'/>")
            if main:
                for _ in range(2):
                    q = r.uniform(0, 1)
                    x = p1[0] + (p2[0] - p1[0]) * q + r.uniform(-9, 9)
                    y = p1[1] + (p2[1] - p1[1]) * q + r.uniform(-9, 9)
                    flecks.append(f"M{n0(x)} {n0(y)}h0")
    return (f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'><defs>"
            "<linearGradient id='g' gradientUnits='userSpaceOnUse' x1='0' y1='0' x2='390' y2='844'><stop offset='0' stop-color='#a8781f'/><stop offset='.18' stop-color='#f3d27a'/>"
            "<stop offset='.3' stop-color='#b8892d'/><stop offset='.5' stop-color='#f6dc94'/><stop offset='.66' stop-color='#a8781f'/><stop offset='.82' stop-color='#efcd72'/><stop offset='1' stop-color='#8a6214'/></linearGradient></defs>"
            f"<g fill='none' stroke='url(#g)' stroke-linecap='round'>{''.join(segs)}<path d='{''.join(flecks)}' stroke-width='1.8'/></g></svg>")


MAR_GOLD = gold_veins()
MAR_GOLD_MASK = MAR_GOLD.replace("url(#g)", "#000")
MAR_DIAMOND = f"<svg {NS} viewBox='0 0 12 12'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f3d27a'/><stop offset='1' stop-color='#a8781f'/></linearGradient></defs><polygon points='6,0 12,6 6,12 0,6' fill='url(#g)'/></svg>"


def deco_corner(flip_x=False, flip_y=False):
    """Art-déco-Ecke in Gold: Fächer, Viertelbögen und Stufenlinien."""
    tr = f"translate({60 if flip_x else 0} {60 if flip_y else 0}) scale({-1 if flip_x else 1} {-1 if flip_y else 1})"
    rays = "".join(f"M4 4 L{f(4 + 30 * math.cos(math.radians(a)))} {f(4 + 30 * math.sin(math.radians(a)))}" for a in (15, 30, 45, 60, 75))
    return (f"<svg {NS} viewBox='0 0 60 60'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f3d27a'/><stop offset='.5' stop-color='#b8892d'/><stop offset='1' stop-color='#e6c46a'/></linearGradient></defs>"
            f"<g transform='{tr}' fill='none' stroke='url(#g)' stroke-linecap='round'>"
            "<path d='M4 4 H 58 M4 4 V 58' stroke-width='1.4'/><path d='M9 9 H 44 M9 9 V 44' stroke-width='.7'/>"
            f"<path d='{rays}' stroke-width='.7'/><path d='M4 34 A 30 30 0 0 0 34 4 M4 24 A 20 20 0 0 0 24 4' stroke-width='.9'/>"
            "<path d='M14 4 V 9 M4 14 H 9' stroke-width='.7'/></g>"
            f"<g transform='{tr}'><polygon points='4,0.5 7.5,4 4,7.5 0.5,4' fill='url(#g)'/></g></svg>")


MAR_CORNER_TL = deco_corner()
MAR_CORNER_TR = deco_corner(flip_x=True)
MAR_CORNER_BL = deco_corner(flip_y=True)
MAR_CORNER_BR = deco_corner(True, True)

# ====================================================================== Tropen
def monstera(c1="#3a9a66", c2="#145236", vein="#7cc79c", holes=True, flat=None):
    """Monstera: Herzblatt mit tiefen Schlitzen bis nahe an die Mittelrippe und Löchern entlang der Rippe."""
    cut = []
    for side in (-1, 1):
        for y, inner in ((60, 20), (88, 15), (116, 14), (144, 16), (170, 24)):
            x0 = 100 + side * inner
            cut.append(f"<path d='M{x0} {y} Q{100 + side * 50} {y - 14} {100 + side * 130} {y - 52} L{100 + side * 130} {y - 42} Q{100 + side * 54} {y - 6} {x0 + side * 2} {y + 2} Z' fill='#000'/>")
        if holes:
            for y in (78, 106, 134):
                cut.append(f"<ellipse cx='{100 + side * 30}' cy='{y}' rx='3.2' ry='6.4' transform='rotate({side * 55} {100 + side * 30} {y})' fill='#000'/>")
    veins = "".join(f"M100 {y + 14}Q{100 + s * 40} {y + 2} {100 + s * 84} {y - 28}" for s in (-1, 1) for y in (60, 88, 116, 144))
    fill = flat or "url(#lg)"
    return (f"<svg {NS} viewBox='0 0 200 200'><defs><radialGradient id='lg' cx='.5' cy='.45' r='.6'><stop offset='0' stop-color='{c1}'/><stop offset='1' stop-color='{c2}'/></radialGradient>"
            f"<mask id='m'><rect width='200' height='200' fill='#fff'/>{''.join(cut)}</mask></defs>"
            f"<g mask='url(#m)'><path d='M100 188 C 36 172, 4 122, 10 76 C 16 32, 60 10, 100 30 C 140 10, 184 32, 190 76 C 196 122, 164 172, 100 188 Z' fill='{fill}'/>"
            f"<path d='{veins}' stroke='{vein}' stroke-opacity='.45' stroke-width='1.4' fill='none'/>"
            f"<path d='M100 30 C 97 80, 97 140, 100 188' stroke='{vein}' stroke-width='3' fill='none' stroke-opacity='.8'/></g></svg>")


TRO_MONSTERA = monstera()
TRO_MONSTERA_WHITE = monstera(holes=True, flat="#ffffff", vein="rgba(255,255,255,.35)")


def banana_leaf():
    """Bananenblatt: lang, mit Mittelrippe, feinen schrägen Adern und zwei Rissen."""
    r = rnd(9)
    veins = "".join(f"M60 {y}q{s * 22} {-6} {s * 44} {-18}" for y in range(40, 380, 9) for s in (-1, 1))
    tears = "".join(f"<path d='M{60 + s * 6} {y} L{60 + s * 70} {y - 22} L{60 + s * 70} {y - 18} Z' fill='#000'/>" for s, y in ((-1, 150), (1, 230), (-1, 300)))
    _ = r
    return (f"<svg {NS} viewBox='0 0 120 400'><defs><linearGradient id='b' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#2f8a52'/><stop offset='.5' stop-color='#5bb877'/><stop offset='1' stop-color='#226b3e'/></linearGradient>"
            f"<mask id='m'><rect width='120' height='400' fill='#fff'/>{tears}</mask></defs>"
            "<g mask='url(#m)'><path d='M60 396 C 20 330, 8 200, 18 110 C 26 50, 46 14, 60 2 C 74 14, 94 50, 102 110 C 112 200, 100 330, 60 396 Z' fill='url(#b)'/>"
            f"<path d='{veins}' stroke='#1d5a34' stroke-opacity='.25' stroke-width='.8' fill='none'/></g>"
            "<path d='M60 4 C 59 120, 59 260, 60 400' stroke='#d6e8a8' stroke-width='3' fill='none' stroke-opacity='.85'/></svg>")


TRO_BANANA = banana_leaf()


def palm_frond(c1="#2f8a58", c2="#1f6b46"):
    """Palmwedel: schmale, zugespitzte Fiederblätter in zwei Grüntönen."""
    leaflets = {c1: [], c2: []}
    for i in range(22):
        t = i / 21
        x = 10 + t * 260
        y = 200 - t * 150 - math.sin(t * 3) * 20
        for side in (-1, 1):
            ang = math.radians(-60 + side * 70 - t * 30)
            l = 62 * (1 - t * 0.55)
            w = 5.5 * (1 - t * .5)
            ex, ey = x + l * math.cos(ang), y + l * math.sin(ang)
            nx, ny = -math.sin(ang) * w, math.cos(ang) * w
            mx, my = x + l * .45 * math.cos(ang) + side * 5, y + l * .45 * math.sin(ang) - 5
            d = f"M{n0(x)} {n0(y)}Q{n0(mx + nx)} {n0(my + ny)} {n0(ex)} {n0(ey)}Q{n0(mx - nx)} {n0(my - ny)} {n0(x)} {n0(y)}Z"
            leaflets[c1 if (i + (side > 0)) % 2 else c2].append(d)
    paths = "".join(f"<path d='{tight(''.join(v))}' fill='{k}'/>" for k, v in leaflets.items())
    return f"<svg {NS} viewBox='0 0 300 220'><path d='M10 200 C 100 160, 200 90, 280 40' stroke='#6b7a3e' stroke-width='4' fill='none' stroke-linecap='round'/>{paths}</svg>"


TRO_PALM = palm_frond()


def hibiscus(dark="#a8123c", mid="#f0476c", light="#ff9db0", seed=1):
    petal = "M0 0 C -20 -10, -30 -34, -12 -45 C -6 -48, -2 -45, 0 -47 C 2 -45, 6 -48, 12 -45 C 30 -34, 20 -10, 0 0 Z"
    veins = "".join(f"M0 -4 Q{a} -24 {a * 1.6} -40" for a in (-8, -3, 3, 8))
    pollen = "".join(f"<circle cx='{f(30 + 4 * math.cos(a))}' cy='{f(-30 + 4 * math.sin(a))}' r='1.4' fill='#ffd23f'/>" for a in [k * 1.2 for k in range(6)])
    return (f"<svg {NS} viewBox='-50 -50 100 100'><defs><radialGradient id='p' gradientUnits='userSpaceOnUse' cx='0' cy='0' r='46'>"
            f"<stop offset='.1' stop-color='{dark}'/><stop offset='.35' stop-color='{mid}'/><stop offset='1' stop-color='{light}'/></radialGradient>"
            f"<g id='q'><path d='{petal}' fill='url(#p)'/><path d='{veins}' stroke='{dark}' stroke-opacity='.35' stroke-width='.7' fill='none'/></g></defs>"
            + "".join(f"<use href='#q' transform='rotate({a + seed * 7})'/>" for a in range(0, 360, 72))
            + f"<circle r='6' fill='{dark}'/><path d='M0 0 C 10 -8, 20 -18, 28 -28' stroke='#f7d6a0' stroke-width='2.2' fill='none' stroke-linecap='round'/>{pollen}"
            + "".join(f"<circle cx='{f(28 + 3 * math.cos(a))}' cy='{f(-28 + 3 * math.sin(a))}' r='1.3' fill='#c8102e'/>" for a in (0, 2.1, 4.2))
            + "</svg>")


TRO_HIBISCUS = hibiscus()
TRO_HIBISCUS_GOLD = hibiscus("#c2410c", "#f59e0b", "#fde68a", 3)

TRO_STRELITZIA = f"""<svg {NS} viewBox='0 0 120 170'>
<path d='M62 170 C 60 130, 58 100, 56 78' stroke='#3d7a4a' stroke-width='4' fill='none' stroke-linecap='round'/>
<path d='M56 80 C 70 70, 96 66, 116 72 C 98 82, 72 86, 56 80 Z' fill='#3f6f4f'/><path d='M58 79 C 74 74, 96 72, 114 72' stroke='#c46a8a' stroke-width='1.4' fill='none'/>
<path d='M70 74 C 66 50, 58 30, 44 10 C 62 26, 76 46, 80 72 Z' fill='#ff8a1f'/>
<path d='M80 72 C 82 46, 84 26, 92 4 C 96 28, 92 50, 88 72 Z' fill='#ffa53a'/>
<path d='M88 72 C 96 52, 106 38, 118 28 C 112 46, 102 62, 94 74 Z' fill='#f97316'/>
<path d='M76 74 C 72 58, 70 44, 64 30 C 74 44, 80 58, 82 72 Z' fill='#2563eb'/>
<path d='M56 80 C 40 70, 26 74, 14 84' stroke='#3d7a4a' stroke-width='3' fill='none' stroke-linecap='round'/></svg>"""


TRO_FLAMINGO = f"""<svg {NS} viewBox='0 0 90 180'><defs>
<linearGradient id='b' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#ffb3c4'/><stop offset='1' stop-color='#ec6a8c'/></linearGradient>
<linearGradient id='n' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ff9fb6'/><stop offset='1' stop-color='#f27a98'/></linearGradient></defs>
<ellipse cx='46' cy='172' rx='26' ry='3.4' fill='#fff' fill-opacity='.5'/><ellipse cx='46' cy='172' rx='16' ry='2' fill='#ec6a8c' fill-opacity='.25'/>
<path d='M44 104 L 44 170' stroke='#e2577a' stroke-width='2.4' stroke-linecap='round'/>
<path d='M48 104 L 50 128 L 36 120 L 34 108' stroke='#e2577a' stroke-width='2.2' fill='none' stroke-linejoin='round' stroke-linecap='round'/>
<path d='M16 82 C 12 62, 34 50, 56 56 C 74 62, 80 84, 64 98 C 50 108, 24 104, 16 82 Z' fill='url(#b)'/>
<path d='M28 70 C 40 62, 56 64, 66 78 M30 80 C 42 74, 56 76, 64 88 M24 74 C 20 84, 26 94, 36 98' stroke='#e2577a' stroke-width='1.6' fill='none' stroke-linecap='round'/>
<path d='M64 92 C 72 96, 78 100, 82 106 C 74 104, 68 100, 62 98' fill='#d94a70'/>
<path d='M52 58 C 56 38, 46 28, 42 18 C 38 8, 48 1, 57 5' stroke='url(#n)' stroke-width='6.4' fill='none' stroke-linecap='round'/>
<path d='M57 5 C 63 7, 67 11, 65 17 C 64 20, 62 21, 60 19' stroke='#fff2e6' stroke-width='4.4' fill='none' stroke-linecap='round'/>
<path d='M64 14 C 66 18, 63 22, 60 20' stroke='#1d1d1d' stroke-width='4.4' fill='none' stroke-linecap='round'/>
<circle cx='54' cy='6.6' r='1.3' fill='#1d1d1d'/></svg>"""


def tro_print():
    """Bananenblatt-Tapete, Ton in Ton (wie im alten Kolonialhotel)."""
    leaf = "M0 0 C -14 -30, -12 -80, 0 -110 C 12 -80, 14 -30, 0 0 Z"
    ribs = "".join(f"M0 {-y}l{s * 9} -8" for y in range(14, 100, 10) for s in (-1, 1))
    g = (f"<g id='l'><path d='{leaf}' fill='none' stroke='#f2c4b6' stroke-width='1.4'/><path d='M0 0 V -108' stroke='#f2c4b6' stroke-width='1'/>"
         f"<path d='{tight(ribs)}' stroke='#f2c4b6' stroke-width='.8'/></g>")
    return (f"<svg {NS} width='240' height='240'><defs>{g}</defs><use href='#l' transform='translate(60 130) rotate(-24)'/><use href='#l' transform='translate(84 140) rotate(14)'/>"
            "<use href='#l' transform='translate(190 250) rotate(-8)'/><use href='#l' transform='translate(200 120) rotate(40) scale(.7)'/><use href='#l' transform='translate(-50 250) rotate(-8)'/></svg>")


TRO_PRINT = tro_print()
TRO_LEAF_ICON = f"<svg {NS} viewBox='0 0 20 20'><path d='M10 19 C 3 16, 1 10, 3 6 C 5 2, 9 2, 10 4 C 11 2, 15 2, 17 6 C 19 10, 17 16, 10 19 Z' fill='#1f6b46'/><path d='M10 4 V 19 M10 9 L 5 7 M10 13 L 15 10' stroke='#fbe9e4' stroke-width='1.2'/></svg>"

# ====================================================================== Kintsugi (dunkel)
def jag(pts, r, amp=6, sub=3):
    """Polylinie mit kleinen Zacken – wie ein echter Bruch."""
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        for k in range(1, sub):
            t = k / sub
            j = r.uniform(-amp, amp)
            out.append((x0 + dx * t + nx * j, y0 + dy * t + ny * j))
        out.append((x1, y1))
    return "M" + " ".join(f"{n0(x)} {n0(y)}" for x, y in out)


KS_LINES = [
    ([(-10, 150), (40, 168), (70, 150), (110, 190), (150, 184), (190, 230), (240, 226), (270, 270), (320, 280), (360, 330), (400, 336)], 2.4),
    ([(110, 190), (100, 240), (120, 280), (104, 330)], 1.3),
    ([(240, 226), (268, 196), (300, 200), (330, 160), (360, 150), (400, 120)], 1.5),
    ([(-10, 560), (30, 548), (64, 580), (110, 570), (150, 610), (200, 600), (230, 640), (280, 630), (320, 680), (360, 676), (400, 700)], 2.2),
    ([(150, 610), (160, 660), (140, 700), (156, 750)], 1.2),
    ([(280, 630), (300, 590), (340, 584), (360, 550)], 1.3),
    ([(64, 580), (56, 520), (74, 470), (60, 420)], .8),
    ([(320, 280), (330, 330), (310, 380)], .8),
]


def cracks(stroke, glow=True, mask=False):
    r = rnd(33)
    paths = [(jag(p, r, 5 if w > 1 else 3), w) for p, w in KS_LINES]
    # Kleine Goldflecken an Kreuzungen (fehlende Splitter mit Gold ersetzt)
    chips = "".join(f"<polygon points='{' '.join(f'{n0(x + dx)},{n0(y + dy)}' for dx, dy in pts)}'/>" for x, y, pts in (
        (110, 190, [(-4, -3), (5, -4), (6, 3), (-2, 5)]), (240, 226, [(-5, -2), (3, -5), (6, 2), (0, 6), (-4, 3)]),
        (150, 610, [(-4, -4), (5, -2), (3, 5), (-5, 3)]), (280, 630, [(-3, -5), (5, -3), (4, 4), (-4, 4)])))
    if mask:
        return (f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'><g fill='none' stroke='#000' stroke-linejoin='round' stroke-linecap='round'>"
                + "".join(f"<path d='{d}' stroke-width='{f(max(4, w * 2.4))}'/>" for d, w in paths) + f"</g><g fill='#000'>{chips}</g></svg>")
    g = "<filter id='g' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='3'/></filter>" if glow else ""
    glow_paths = "".join(f"<path d='{d}' stroke='#d4a84b' stroke-opacity='.4' stroke-width='{f(w * 4)}' fill='none' filter='url(#g)'/>" for d, w in paths if w > 1) if glow else ""
    lines = "".join(f"<path d='{d}' stroke-width='{w}'/>" for d, w in paths)
    defs = ("<defs><linearGradient id='k' gradientUnits='userSpaceOnUse' x1='0' y1='0' x2='390' y2='844'><stop offset='0' stop-color='#a6762a'/><stop offset='.2' stop-color='#f3d38a'/>"
            "<stop offset='.35' stop-color='#c8963e'/><stop offset='.55' stop-color='#f6dc9a'/><stop offset='.75' stop-color='#b5832f'/><stop offset='1' stop-color='#8a6214'/></linearGradient>" + g + "</defs>")
    return (f"<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'>{defs}{glow_paths}"
            f"<g fill='none' stroke='{stroke}' stroke-linejoin='round' stroke-linecap='round'>{lines}</g><g fill='{stroke}'>{chips}</g></svg>")


KS_CRACKS = cracks("url(#k)")
KS_MASK = cracks("#000", mask=True)
KS_NOISE = f"""<svg {NS} width='200' height='200'><filter id='n' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/>
<feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .05 0'/></filter><rect width='200' height='200' filter='url(#n)'/></svg>"""


def ks_speck():
    """Eisenflecken in der Glasur: dunkle und helle Pünktchen."""
    r = rnd(37)
    dark = "".join(f"M{n0(r.uniform(0, 180))} {n0(r.uniform(0, 180))}h0" for _ in range(18))
    light = "".join(f"M{n0(r.uniform(0, 180))} {n0(r.uniform(0, 180))}h0" for _ in range(10))
    return (f"<svg {NS} width='180' height='180'><path d='{dark}' stroke='#000' stroke-opacity='.35' stroke-width='2' stroke-linecap='round'/>"
            f"<path d='{light}' stroke='#f3e6c8' stroke-opacity='.12' stroke-width='1.6' stroke-linecap='round'/></svg>")


KS_SPECK = ks_speck()


def ks_dust(seed):
    r = rnd(seed)
    dots = "".join(f"M{n0(r.uniform(0, 220))} {n0(r.uniform(0, 220))}h0" for _ in range(10))
    stars = "".join(
        f"<path d='M{n0(x)} {n0(y - 3.4)}L{f(x + .7)} {f(y - .7)} {f(x + 3.4)} {n0(y)} {f(x + .7)} {f(y + .7)} {n0(x)} {f(y + 3.4)} {f(x - .7)} {f(y + .7)} {f(x - 3.4)} {n0(y)} {f(x - .7)} {f(y - .7)}Z'/>"
        for x, y in [(r.uniform(10, 210), r.uniform(10, 210)) for _ in range(3)])
    return (f"<svg {NS} width='220' height='220'><path d='{dots}' stroke='#f3d38a' stroke-width='1.6' stroke-linecap='round'/>"
            f"<g fill='#f6dc9a'>{stars}</g></svg>")


KS_DUST_A = ks_dust(41)
KS_DUST_B = ks_dust(43)

KS_CARD_CRACK = f"""<svg {NS} viewBox='0 0 120 120'><defs><linearGradient id='k' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#a6762a'/><stop offset='.45' stop-color='#f6dc9a'/><stop offset='1' stop-color='#a6762a'/></linearGradient></defs>
<g stroke='url(#k)' fill='none' stroke-linejoin='round' stroke-linecap='round'>
<path d='M120 16 L 108 20 L 98 30 L 95 41 L 90 52 L 78 55 L 64 60 L 61 72 L 58 84 L 46 90 L 34 96 L 30 108 L 26 120' stroke-width='2.2'/>
<path d='M90 52 L 100 60 L 112 70 M58 84 L 66 94 L 76 104' stroke-width='1.2'/><path d='M98 30 L 104 22' stroke-width='.8'/></g>
<polygon points='86,49 94,48 95,55 88,57' fill='url(#k)'/><polygon points='55,81 62,80 63,87 56,88' fill='url(#k)'/></svg>"""
KS_MARK = f"<svg {NS} viewBox='0 0 14 12'><path d='M1 10 L 4 4 L 7 8 L 10 2 L 13 6' stroke='#d4a84b' stroke-width='2' fill='none' stroke-linejoin='round' stroke-linecap='round'/></svg>"


# ====================================================================== Jahreszeiten (Szene selbst in SeasonScene.tsx)
def sz_mark(kind, col=None):
    """Kleines Zeichen je Jahreszeit: Blüte, Sonne, Blatt, Schneeflocke (col = eine Farbe für Karten)."""
    if kind == "fruehling":
        c1, c2 = (col, col) if col else ("#f49ac0", "#f7c531")
        petals = "".join(f"<ellipse cx='12' cy='6.4' rx='3.6' ry='5' fill='{c1}' transform='rotate({a} 12 12)'/>" for a in range(0, 360, 72))
        return f"<svg {NS} viewBox='0 0 24 24'>{petals}<circle cx='12' cy='12' r='2.8' fill='{c2 if not col else 'none'}' stroke='{col or 'none'}'/></svg>"
    if kind == "sommer":
        c = col or "#f5a524"
        rays = "".join(f"<path d='M12 1.5v4' stroke='{c}' stroke-width='2' stroke-linecap='round' transform='rotate({a} 12 12)'/>" for a in range(0, 360, 45))
        return f"<svg {NS} viewBox='0 0 24 24'>{rays}<circle cx='12' cy='12' r='5.4' fill='{c}'/></svg>"
    if kind == "herbst":
        c = col or "#d8572a"
        return (f"<svg {NS} viewBox='0 0 24 24'><path fill='{c}' d='M12 1.5l2 4.6 3.4-1.6-.6 4.4 4.6-.4-2.6 3.4 2.8 2.4-4.8.8.6 3.4-4.6-2-.8 5.5-.8-5.5-4.6 2 .6-3.4-4.8-.8 2.8-2.4L2.6 8.5l4.6.4-.6-4.4L10 6.1z'/>"
                f"<path d='M12 12v10' stroke='{col or '#8a3a1a'}' stroke-width='1.2'/></svg>")
    c = col or "#5a8ac6"
    arm = "<path d='M12 2v20M12 5.5l-2.4-2.4M12 5.5l2.4-2.4M12 18.5l-2.4 2.4M12 18.5l2.4 2.4'/>"
    arms = "".join(f"<g transform='rotate({a} 12 12)'>{arm}</g>" for a in (0, 60, 120))
    return f"<svg {NS} viewBox='0 0 24 24' fill='none' stroke='{c}' stroke-width='1.6' stroke-linecap='round'>{arms}</svg>"


for _k in ("fruehling", "sommer", "herbst", "winter"):
    globals()[f"SZ_MARK_{_k.upper()}"] = sz_mark(_k)
    globals()[f"SZ_CARD_{_k.upper()}"] = sz_mark(_k, "#ffffff")


def sz_preview(kind):
    """Kleine Landschaft für die Vorschau-Karte im Design-Wähler."""
    w, h = 200, 120
    if kind == "vier":
        cols = [("#b9dc9c", "#8cc76f", "#f49ac0"), ("#97c675", "#6cab4e", "#f5b82a"), ("#d9bd78", "#c2914b", "#d8572a"), ("#f5f8fc", "#e4ecf5", "#5a8ac6")]
        parts = []
        for i, (a, b, c) in enumerate(cols):
            x = i * 50
            parts.append(f"<path fill='{a}' d='M{x} 70 q25 -14 50 -4 V120 H{x}Z'/><path fill='{b}' d='M{x} 92 q25 -10 50 0 V120 H{x}Z'/><circle cx='{x + 25}' cy='74' r='9' fill='{c}'/><path d='M{x + 25} 83v12' stroke='#6d4b33' stroke-width='2'/>")
        return f"<svg {NS} viewBox='0 0 {w} {h}' preserveAspectRatio='xMidYMax slice'>{''.join(parts)}</svg>"
    night = kind == "nacht"
    mtn, hill, near, crown = ("#2a3658", "#1d3a3a", "#132a29", "#1a3a2c") if night else ("#eef3f9", "#edf2f8", "#f8fafd", None)
    flies = "".join(f"<circle cx='{x}' cy='{y}' r='1.6' fill='#e8ff8a'/>" for x, y in ((30, 92), (70, 84), (120, 100), (160, 90), (182, 104), (96, 108))) if night else ""
    tree = (f"<path d='M40 112c2-10-1-18 2-28' stroke='{'#1d1a16' if night else '#6d4b33'}' stroke-width='4' fill='none'/>"
            + (f"<circle cx='40' cy='76' r='18' fill='{crown}'/>" if crown else "<path d='M42 86l-12-14M42 84l12-16M41 80l1-16' stroke='#6d4b33' stroke-width='2' fill='none'/><path d='M30 72l-2-2M54 68l2-2' stroke='#fff' stroke-width='2'/>"))
    house = f"<rect x='128' y='74' width='30' height='16' fill='#a8693d'/><path d='M124 76l19-12 19 12z' fill='{'#5d3b2b' if night else '#fbfdff'}'/><rect x='133' y='78' width='6' height='6' fill='#ffd37a'/><rect x='147' y='78' width='6' height='6' fill='#ffd37a'/>"
    return (f"<svg {NS} viewBox='0 0 {w} {h}' preserveAspectRatio='xMidYMax slice'>"
            f"<path fill='{mtn}' d='M0 70 L30 44 50 58 90 26 130 56 160 36 200 54 V80 H0Z'/>"
            + ("" if night else "<path fill='#fff' d='M90 26l9 9-5 0-4 4-3-4-6 1z M160 36l8 8-6 0-2 3-3-3-5 0z'/>")
            + f"<path fill='{hill}' d='M0 80 q60 -14 120 -4 t80 -2 V120 H0Z'/>{house}<path fill='{near}' d='M0 98 q80 -14 200 -4 V120 H0Z'/>{tree}{flies}</svg>")


SZ_PREVIEW_ORT = sz_preview("ort")
SZ_PREVIEW_VIER = sz_preview("vier")
SZ_PREVIEW_NACHT = sz_preview("nacht")


# ====================================================================== Pool (Konzept nach dem App-Symbol)
def pool_rings():
    """Der Pool von schräg oben: leuchtendes Wasser, Wellenringe, goldener Innenring (wie im App-Symbol)."""
    return (
        f"<svg {NS} viewBox='0 0 1000 400' preserveAspectRatio='xMidYMid meet'><defs>"
        "<radialGradient id='p' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#4dffd2' stop-opacity='.5'/><stop offset='.55' stop-color='#1fd6a8' stop-opacity='.2'/><stop offset='1' stop-color='#1fd6a8' stop-opacity='0'/></radialGradient>"
        "<linearGradient id='r' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#d8fff1' stop-opacity='.2'/><stop offset='.55' stop-color='#d8fff1' stop-opacity='.65'/><stop offset='1' stop-color='#fff'/></linearGradient>"
        "<linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#e0901c'/><stop offset='.5' stop-color='#ffc840'/><stop offset='1' stop-color='#fff0b0'/></linearGradient>"
        "<radialGradient id='s' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#fff6cf' stop-opacity='.95'/><stop offset='.5' stop-color='#ffd36b' stop-opacity='.4'/><stop offset='1' stop-color='#ffd36b' stop-opacity='0'/></radialGradient>"
        "<filter id='b' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='14'/></filter></defs>"
        "<ellipse cx='500' cy='200' rx='500' ry='190' fill='url(#p)'/>"
        "<ellipse cx='500' cy='200' rx='450' ry='158' fill='none' stroke='url(#r)' stroke-width='6' opacity='.35'/>"
        "<ellipse cx='500' cy='200' rx='340' ry='118' fill='none' stroke='url(#r)' stroke-width='12' opacity='.55'/>"
        "<ellipse cx='500' cy='200' rx='236' ry='80' fill='none' stroke='url(#r)' stroke-width='16' opacity='.85'/>"
        "<ellipse cx='500' cy='200' rx='134' ry='44' fill='none' stroke='#ffc840' stroke-width='34' opacity='.5' filter='url(#b)'/>"
        "<ellipse cx='500' cy='200' rx='134' ry='44' fill='none' stroke='url(#g)' stroke-width='22'/>"
        "<ellipse cx='500' cy='200' rx='96' ry='26' fill='url(#s)'/></svg>"
    )


POOL_RINGS = pool_rings()

POOL_DROP = (
    f"<svg {NS} viewBox='370 140 290 460'><defs>"
    "<linearGradient id='d' x1='.3' y1='0' x2='.6' y2='1'><stop offset='0' stop-color='#fff'/><stop offset='.5' stop-color='#fff5e0'/><stop offset='1' stop-color='#f1d29a'/></linearGradient>"
    "<radialGradient id='c' cx='.56' cy='.8' r='.32'><stop offset='0' stop-color='#fffbe6' stop-opacity='.95'/><stop offset='1' stop-color='#fffbe6' stop-opacity='0'/></radialGradient>"
    "<linearGradient id='e' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#fff3d6'/><stop offset='1' stop-color='#d9a24a'/></linearGradient></defs>"
    "<path d='M512 150C512 150 378 334 378 452A134 134 0 0 0 646 452C646 334 512 150 512 150Z' fill='url(#d)'/>"
    "<path d='M512 150C512 150 378 334 378 452A134 134 0 0 0 646 452C646 334 512 150 512 150Z' fill='url(#c)'/>"
    "<path d='M512 150C512 150 378 334 378 452A134 134 0 0 0 646 452C646 334 512 150 512 150Z' fill='none' stroke='url(#e)' stroke-width='6'/>"
    "<path d='M446 436C446 392 468 348 490 314' fill='none' stroke='#fff' stroke-width='20' stroke-linecap='round'/>"
    "<circle cx='586' cy='500' r='11' fill='#fff' opacity='.85'/></svg>"
)


def pool_caustics():
    """Lichtnetz auf dem Wasser (Kachel)."""
    r = rnd(71)
    d = ""
    for _ in range(14):
        x, y = r.uniform(0, 300), r.uniform(0, 300)
        d += f"M{x:.0f} {y:.0f}q{r.uniform(10, 30):.0f} {r.uniform(-14, 14):.0f} {r.uniform(30, 60):.0f} {r.uniform(-6, 6):.0f}"
    return f"<svg {NS} width='300' height='300'><path d='{d}' fill='none' stroke='#bffff0' stroke-width='2.4' stroke-linecap='round' opacity='.5'/></svg>"


POOL_CAUSTIC = pool_caustics()


def pool_motes():
    r = rnd(73)
    dots = "".join(f"<circle cx='{r.uniform(0, 300):.0f}' cy='{r.uniform(0, 300):.0f}' r='{r.uniform(1, 2.6):.1f}' fill='{r.choice(['#bffff0', '#ffe9a8'])}' opacity='{r.uniform(.35, .85):.2f}'/>" for _ in range(18))
    return f"<svg {NS} width='300' height='300'>{dots}</svg>"


POOL_MOTES = pool_motes()
POOL_MARK = (f"<svg {NS} viewBox='0 0 24 32'><path d='M12 2C12 2 3 14 3 21a9 9 0 0 0 18 0C21 14 12 2 12 2Z' fill='#ffc840'/>"
             "<path d='M8 21c0-3 1.4-6 3-8' fill='none' stroke='#fff6cf' stroke-width='1.8' stroke-linecap='round'/></svg>")
POOL_CARD = (f"<svg {NS} viewBox='0 0 120 90' fill='none' stroke='#ffffff'>"
             "<ellipse cx='60' cy='70' rx='56' ry='16' stroke-width='2.4' opacity='.45'/><ellipse cx='60' cy='70' rx='36' ry='10' stroke-width='3' opacity='.75'/>"
             "<ellipse cx='60' cy='70' rx='17' ry='5' stroke-width='3.4'/>"
             "<path d='M60 6C60 6 46 26 46 37a14 14 0 0 0 28 0C74 26 60 6 60 6Z' fill='#ffffff' stroke='none' opacity='.9'/></svg>")
