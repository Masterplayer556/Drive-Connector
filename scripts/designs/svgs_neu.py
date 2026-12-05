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


# ====================================================================== Mehr Details (Runde 3)
# ---------------------------------------------------------------- Lavendel
def cumulus(cx, cy, w, seed, shade="#d3c6e8", light="#ffffff", rim="#fffdf6"):
    """Weiche Haufenwolke: Schattenseite unten, Licht oben, heller Saum zur Sonne."""
    r = rnd(seed)
    blobs = []
    n = 6
    for k in range(n):
        t = k / (n - 1)
        x = cx - w / 2 + t * w + r.uniform(-4, 4)
        rad = w * (0.1 + 0.15 * math.sin(math.pi * t)) * r.uniform(.85, 1.15)
        blobs.append((x, cy - rad * 0.45, rad))
    base = f"<ellipse cx='{n0(cx)}' cy='{n0(cy)}' rx='{n0(w / 2 + 6)}' ry='{f(w * .07)}'/>"
    circ = "".join(f"<circle cx='{n0(x)}' cy='{n0(y)}' r='{n0(rr)}'/>" for x, y, rr in blobs)
    hi = "".join(f"<circle cx='{n0(x - rr * .25)}' cy='{n0(y - rr * .3)}' r='{n0(rr * .62)}'/>" for x, y, rr in blobs[1:-1])
    return (f"<g fill='{shade}' transform='translate(0 4)'>{base}{circ}</g><g fill='{light}'>{base}{circ}</g>"
            f"<g fill='{rim}' fill-opacity='.45'>{hi}</g>")


def swallow(x, y, s, col):
    """Schwalbe im Gleitflug: zwei gebogene Flügel, gegabelter Schwanz."""
    return (f"<path transform='translate({n0(x)} {n0(y)}) scale({s})' fill='{col}' d='M0 0 C -3 -2, -7 -3, -12 -1 C -7 -2.6, -3 -.6, -.6 1.4 "
            "C -1.6 3, -2.6 4.6, -4.4 6.4 C -1.8 5.6, -.4 4.2, .4 2.6 C 1.4 4.2, 2.8 5.6, 5.2 6.4 C 3.4 4.6, 2.4 3, 1.4 1.4 "
            "C 3.8 -.6, 7.8 -2.6, 12.6 -1 C 7.6 -3, 3.4 -2, 0 0 Z'/>")


def lav_clouds():
    """Wolkenband mit Schwalben – nahtlos kachelbar nach rechts (Wolken nie über dem Rand)."""
    parts = [cumulus(70, 70, 110, 51), cumulus(250, 40, 70, 53), cumulus(330, 92, 52, 57)]
    birds = "".join(swallow(x, y, s, "#4a3d66") for x, y, s in ((170, 52, .9), (186, 62, .7), (200, 48, .55)))
    return f"<svg {NS} viewBox='0 0 400 130' preserveAspectRatio='none'><g opacity='.92'>{''.join(parts)}</g><g fill-opacity='.7'>{birds}</g></svg>"


LAV_CLOUDS = lav_clouds()


def lav_card():
    """Speicher-Karte: ein Sträusschen Lavendel mit Schleife und ein Zitronenfalter, wie gepresst."""
    spike = LAV_SPIKE
    return (f"<svg {NS} viewBox='0 0 120 150'><defs>{spike}</defs>"
            "<g transform='translate(26 8) rotate(-16 60 150) scale(.9)'>"
            "<path d='M60 150 L 60 104 Q 60 78, 44 44 M60 104 Q 60 72, 60 34 M60 104 Q 62 78, 76 46 M60 108 Q 52 84, 34 64' stroke='#7d8b62' stroke-width='2' fill='none' stroke-linecap='round'/>"
            "<path d='M60 120 C 50 112, 44 106, 40 96 M60 116 C 70 110, 76 102, 80 92' stroke='#93a179' stroke-width='3' fill='none' stroke-linecap='round'/>"
            "<use href='#f' transform='translate(44 48) rotate(-22) scale(.95)'/><use href='#f' transform='translate(60 38) scale(1.05)'/>"
            "<use href='#f' transform='translate(76 50) rotate(24) scale(.9)'/><use href='#f' transform='translate(35 67) rotate(-40) scale(.7)'/>"
            "<path d='M60 112 C 48 104, 40 114, 50 119 C 55 121, 59 116, 60 112 C 61 116, 65 121, 70 119 C 80 114, 72 104, 60 112 Z' fill='#b79ae6'/>"
            "<path d='M59 113 C 56 124, 50 132, 44 136 M61 113 C 64 124, 70 130, 76 133' stroke='#b79ae6' stroke-width='2.2' fill='none' stroke-linecap='round'/></g>"
            f"<g transform='translate(92 30) rotate(18) scale(.9)'>{LAV_BUTTERFLY_2.split('>', 1)[1].rsplit('</svg>', 1)[0]}</g></svg>")


LAV_CARD = lav_card()


def lav_toile():
    """Feines Muster für die Bereichskarten: kleine Zweige und Pünktchen (weiss, Kachel)."""
    r = rnd(61)
    out = []
    for x, y, a in ((20, 30, -20), (64, 74, 25)):
        buds = "".join(f"<ellipse cx='{f(side * 1.6)}' cy='{f(-6 - i * 3.2)}' rx='1.3' ry='2' transform='rotate({side * 24} {f(side * 1.6)} {f(-6 - i * 3.2)})'/>" for i in range(5) for side in (-1, 1))
        out.append(f"<g transform='translate({x} {y}) rotate({a})'><path d='M0 10 V -4' stroke='#fff' stroke-width='1'/>{buds}</g>")
    dots = "".join(f"M{n0(r.uniform(0, 90))} {n0(r.uniform(0, 90))}h0" for _ in range(7))
    return f"<svg {NS} width='90' height='90'><g fill='#fff'>{''.join(out)}</g><path d='{dots}' stroke='#fff' stroke-width='2' stroke-linecap='round'/></svg>"


LAV_TOILE = lav_toile()


# ---------------------------------------------------------------- Zitrone
def cit_lemonade():
    """Ein Glas Limonade: Eiswürfel, Zitronenscheibe, Minze, Strohhalm, Bläschen und beschlagenes Glas."""
    r = rnd(81)
    glass = "M14 26 L 86 26 L 80 152 Q 50 158, 20 152 Z"
    bubbles = "".join(f"<circle cx='{f(r.uniform(26, 74))}' cy='{f(r.uniform(70, 148))}' r='{f(r.uniform(.8, 2))}'/>" for _ in range(16))
    drops = "".join(f"<ellipse cx='{f(r.uniform(20, 80))}' cy='{f(r.uniform(40, 148))}' rx='{f(r.uniform(.8, 1.6))}' ry='{f(r.uniform(1.2, 2.4))}'/>" for _ in range(22))
    lemon = CIT_LEMON.split(">", 1)[1].rsplit("</svg>", 1)[0]
    ice = "".join(f"<rect x='{x}' y='{y}' width='{w}' height='{w}' rx='4' transform='rotate({a} {x + w / 2} {y + w / 2})'/>" for x, y, w, a in ((22, 42, 22, -14), (50, 50, 20, 18), (34, 70, 18, 8)))
    return (
        f"<svg {NS} viewBox='0 0 110 170'><defs>"
        "<linearGradient id='q' x2='0' y2='1'><stop offset='0' stop-color='#fff6a8'/><stop offset='1' stop-color='#ffd84a'/></linearGradient>"
        f"<clipPath id='k'><path d='{glass}'/></clipPath><symbol id='L' viewBox='0 0 100 100'>{lemon}</symbol></defs>"
        "<ellipse cx='52' cy='156' rx='44' ry='7' fill='#a08000' fill-opacity='.12'/>"
        "<g transform='rotate(12 60 40)'><rect x='56' y='4' width='6' height='100' rx='3' fill='#fff'/>"
        "<path d='M56 14 l6 -6 M56 26 l6 -6 M56 38 l6 -6 M56 50 l6 -6' stroke='#e94b5a' stroke-width='4'/></g>"
        f"<g clip-path='url(#k)'><rect x='0' y='38' width='110' height='130' fill='url(#q)' fill-opacity='.88'/>"
        f"<g fill='#fff' fill-opacity='.5' stroke='#fff' stroke-opacity='.9' stroke-width='1.2'>{ice}</g>"
        "<use href='#L' x='26' y='92' width='44' height='44'/>"
        f"<g fill='none' stroke='#fff' stroke-opacity='.8' stroke-width='.8'>{bubbles}</g>"
        "<rect x='0' y='36' width='110' height='4' fill='#fff' fill-opacity='.7'/></g>"
        f"<path d='{glass}' fill='#fff' fill-opacity='.18' stroke='#b39a3a' stroke-opacity='.35' stroke-width='1.4'/>"
        "<path d='M22 34 L 27 146' stroke='#fff' stroke-opacity='.75' stroke-width='4' stroke-linecap='round'/>"
        "<path d='M76 40 L 73 120' stroke='#fff' stroke-opacity='.4' stroke-width='2' stroke-linecap='round'/>"
        f"<g fill='#fff' fill-opacity='.6'>{drops}</g>"
        "<path d='M30 30 C 26 18, 34 8, 44 6 C 46 16, 40 26, 30 30 Z' fill='#4f9a2f'/><path d='M30 30 C 34 20, 38 14, 44 6' stroke='#2f6a1b' stroke-width='.9' fill='none'/>"
        "<path d='M34 30 C 40 22, 52 22, 58 28 C 52 34, 42 34, 34 30 Z' fill='#66b23c'/><path d='M34 30 C 42 28, 50 28, 58 28' stroke='#2f6a1b' stroke-width='.9' fill='none'/>"
        "<use href='#L' x='66' y='4' width='40' height='40'/>"
        "<path d='M86 24 L 86 30' stroke='#fffbe8' stroke-width='3'/></svg>"
    )


CIT_LEMONADE = cit_lemonade()


def cit_card():
    """Speicher-Karte: eine halbe Zitrone mit zwei Blättern und einer Blüte."""
    lemon = CIT_LEMON.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return (f"<svg {NS} viewBox='0 0 140 120'>"
            "<path d='M70 70 C 84 34, 116 20, 138 24 C 128 56, 100 74, 70 70 Z' fill='#5e9e34'/><path d='M70 70 C 94 54, 116 38, 138 24' stroke='#2a5a14' stroke-width='1.2' fill='none'/>"
            "<path d='M60 64 C 40 34, 14 30, 2 38 C 14 66, 40 76, 60 64 Z' fill='#6fae3c'/><path d='M60 64 C 42 52, 22 42, 2 38' stroke='#2a5a14' stroke-width='1.2' fill='none'/>"
            f"<svg x='30' y='40' width='80' height='80' viewBox='0 0 100 100'>{lemon}</svg>"
            + "".join(f"<ellipse cx='112' cy='74' rx='5' ry='8.4' fill='#fff' transform='rotate({a} 112 82)' stroke='#f3d9e6' stroke-width='.6'/>" for a in range(0, 360, 72))
            + "<circle cx='112' cy='82' r='3.2' fill='#f2c43a'/></svg>")


CIT_CARD = cit_card()


def cit_pulp():
    """Saftbläschen als feines Muster auf den Bereichskarten (weiss, Kachel)."""
    r = rnd(83)
    out = "".join(
        f"<ellipse cx='{n0(x)}' cy='{n0(y)}' rx='1.6' ry='{f(r.uniform(3.2, 5))}' transform='rotate({r.randint(0, 180)} {n0(x)} {n0(y)})'/>"
        for x, y in ((r.uniform(0, 70), r.uniform(0, 70)) for _ in range(12))
    )
    return f"<svg {NS} width='70' height='70'><g fill='none' stroke='#fff' stroke-width='1'>{out}</g></svg>"


CIT_PULP = cit_pulp()

LADYBUG = (f"<svg {NS} viewBox='-10 -10 20 20'><path d='M-2 -6 C -3 -9, -6 -9, -7 -8 M2 -6 C 3 -9, 6 -9, 7 -8' stroke='#1c1c1c' stroke-width='.7' fill='none'/>"
           "<g stroke='#1c1c1c' stroke-width='.8'><path d='M-6 -1 h-3 M-6 2 h-3 M-5 5 l-3 2 M6 -1 h3 M6 2 h3 M5 5 l3 2'/></g>"
           "<circle cy='-4' r='3.6' fill='#1c1c1c'/><ellipse cy='1.6' rx='6.4' ry='7' fill='#e0302a'/>"
           "<path d='M0 -5 V 8.6' stroke='#1c1c1c' stroke-width='.9'/>"
           "<g fill='#1c1c1c'><circle cx='-3.2' cy='-.4' r='1.4'/><circle cx='3.4' cy='.4' r='1.3'/><circle cx='-3' cy='4.6' r='1.1'/><circle cx='3' cy='5' r='1.2'/></g>"
           "<ellipse cx='-2.6' cy='-2.2' rx='1.6' ry='.9' fill='#fff' fill-opacity='.55'/>"
           "<circle cx='-1.4' cy='-5.4' r='.7' fill='#fff'/><circle cx='1.4' cy='-5.4' r='.7' fill='#fff'/></svg>")


# ---------------------------------------------------------------- Herbst (zurück, mit mehr Wald)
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
AUT_LEAF_WHITE = leaf_maple("#ffffff", "#ffffff")
OAK_PATH = "M20 4 C 26 6, 22 12, 28 14 C 34 16, 28 22, 32 26 C 36 30, 28 34, 30 40 C 32 46, 24 48, 22 54 L 20 62 L 18 54 C 16 48, 8 46, 10 40 C 12 34, 4 30, 8 26 C 12 22, 6 16, 12 14 C 18 12, 14 6, 20 4 Z"
AUT_OAK = (f"<svg {NS} viewBox='0 0 40 64'><defs><linearGradient id='l' x2='0' y2='1'><stop offset='0' stop-color='#d98c2b'/><stop offset='1' stop-color='#8f4a17'/></linearGradient></defs>"
           f"<path d='{OAK_PATH}' fill='url(#l)'/><path d='M20 8 V 62 M20 20 L 27 16 M20 30 L 29 26 M20 40 L 27 37 M20 20 L 13 16 M20 30 L 11 26 M20 40 L 13 37' stroke='#7a3c10' stroke-width='.9' fill='none'/></svg>")
AUT_BIRCH = (f"<svg {NS} viewBox='0 0 40 56'><path d='M20 2 C 34 14, 36 34, 20 48 C 4 34, 6 14, 20 2 Z' fill='#f0c419'/><path d='M20 4 V 56' stroke='#a07a10' stroke-width='1.2'/>"
             "<path d='M20 16 L 28 12 M20 24 L 30 20 M20 32 L 28 28 M20 16 L 12 12 M20 24 L 10 20 M20 32 L 12 28' stroke='#c59a12' stroke-width='.8'/></svg>")


def autumn_branch():
    """Ast mit Ahorn- und Eichenlaub oben links, dazu zwei Eicheln."""
    r = rnd(13)
    cols = [("#e8572a", "#a8261b"), ("#f2b134", "#d06a1a"), ("#c9452a", "#7a1d12"), ("#e07a2a", "#9a3f12")]
    defs = "".join(
        f"<linearGradient id='l{k}' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{a}'/><stop offset='1' stop-color='{b}'/></linearGradient>"
        f"<g id='m{k}'>{maple_inner(f'url(#l{k})', b)}</g>"
        for k, (a, b) in enumerate(cols)
    )
    leaves = []
    for i in range(18):
        t = i / 17
        x = 10 + t * 250
        y = 30 + t * 60 + math.sin(t * 6) * 10
        k = r.randrange(4)
        leaves.append(f"<use href='#m{k}' transform='translate({n0(x)} {n0(y + r.uniform(-4, 22))}) rotate({r.randint(-60, 80)}) scale({r.uniform(.38, .62):.2f}) translate(-32 -32)'/>")
    acorn = ("<g id='a'><path d='M0 -2 C -6 -2, -7 6, -5 10 C -3 14, 3 14, 5 10 C 7 6, 6 -2, 0 -2 Z' fill='#b9822e'/>"
             "<path d='M-7 0 C -7 -6, 7 -6, 7 0 C 4 2, -4 2, -7 0 Z' fill='#6b4420'/><path d='M0 -5 V -9' stroke='#5a3a24' stroke-width='1.6'/>"
             "<path d='M-3 3 C -3 7, -2 9, 0 10' stroke='#fff' stroke-opacity='.4' stroke-width='1.2' fill='none'/></g>")
    return (f"<svg {NS} viewBox='0 0 280 170'><defs>{defs}{acorn}</defs>"
            "<path d='M-10 20 C 60 30, 140 60, 280 100 M90 44 C 110 70, 120 90, 118 120 M180 70 C 196 60, 214 40, 230 36' "
            "stroke='#5a3a24' stroke-width='5' fill='none' stroke-linecap='round'/>"
            "<path d='M-10 18 C 60 28, 140 58, 280 98' stroke='#8a5e3c' stroke-width='1.4' fill='none' stroke-opacity='.6'/>"
            f"{''.join(leaves)}<use href='#a' transform='translate(118 132)'/><use href='#a' transform='translate(130 128) rotate(18) scale(.85)'/></svg>")


AUT_BRANCH = autumn_branch()


def crown(x, y, rad, col, dark, r):
    """Laubkrone aus mehreren Kugeln, Schattenseite rechts unten."""
    out = [f"<circle cx='{n0(x + rad * .2)}' cy='{n0(y + rad * .2)}' r='{n0(rad)}' fill='{dark}'/>"]
    for _ in range(4):
        out.append(f"<circle cx='{n0(x + r.uniform(-.55, .4) * rad)}' cy='{n0(y + r.uniform(-.55, .3) * rad)}' r='{n0(rad * r.uniform(.55, .75))}' fill='{col}'/>")
    return "".join(out)


def autumn_woods():
    """Herbstwald: Hügel im Dunst, Baumreihen, Birken, Waldweg, Laub, Fliegenpilze und ein Igel."""
    r = rnd(91)
    out = []
    # Hügel im Dunst
    out.append("<path d='M0 96 C 80 70, 170 80, 250 74 S 420 60, 600 82 V 300 H 0 Z' fill='#ecc79a' fill-opacity='.55'/>")
    # ferne Baumreihe (klein, blass)
    far = "".join(f"<circle cx='{n0(x)}' cy='{n0(104 + r.uniform(-6, 4))}' r='{n0(r.uniform(9, 14))}'/>" for x in range(-10, 620, 13))
    out.append(f"<g fill='#e2ad74' fill-opacity='.8'>{far}</g><rect y='106' width='600' height='200' fill='#e9bf8c'/>")
    # mittlere Bäume mit Stämmen
    cols = [("#e0892c", "#b8611c"), ("#cf5a24", "#9e3a16"), ("#f0b23a", "#c8841c"), ("#b8471f", "#86300f"), ("#d99a3a", "#a8701c")]
    mid = []
    for i, x in enumerate(range(10, 600, 46)):
        x += r.uniform(-10, 10)
        top = r.uniform(108, 124)
        if i % 4 == 2:  # Tanne
            mid.append(f"<path d='M{n0(x)} {n0(top - 26)} L {n0(x - 14)} 150 H {n0(x + 14)} Z' fill='#5d6e3c'/><path d='M{n0(x)} {n0(top - 26)} L {n0(x + 14)} 150 H {n0(x + 3)} Z' fill='#4a5a2e'/>")
            continue
        c, d = r.choice(cols)
        mid.append(f"<path d='M{n0(x)} 152 V {n0(top + 8)}' stroke='#6b4428' stroke-width='3'/>" + crown(x, top, r.uniform(15, 21), c, d, r))
    out.append("".join(mid))
    out.append("<path d='M0 146 C 120 136, 260 142, 380 138 S 540 134, 600 140 V 300 H 0 Z' fill='#d39a5c'/>")
    # Waldweg
    out.append("<path d='M240 300 C 262 230, 290 180, 300 142 L 312 142 C 318 180, 356 230, 400 300 Z' fill='#e8c497'/>"
               "<path d='M254 300 C 272 236, 296 186, 304 146' stroke='#c9935a' stroke-width='2' fill='none' stroke-opacity='.5'/>")
    # vordere Bäume links und rechts
    front = []
    for x, top, rad in ((96, 136, 30), (196, 146, 24), (424, 140, 28), (520, 132, 34)):
        c, d = r.choice(cols)
        front.append(f"<path d='M{x} 186 V {top + 10}' stroke='#5a3820' stroke-width='6'/>" + crown(x, top, rad, c, d, r))
    out.append("".join(front))
    # Birken ganz vorne (verblassen nach oben über die Maske)
    birch = []
    for x, w in ((134, 11), (150, 8), (472, 12)):
        marks = "".join(f"<path d='M{n0(x - w / 2)} {n0(y)} h{n0(w * r.uniform(.3, .7))}' stroke='#2b2420' stroke-width='{f(r.uniform(1.2, 2.4))}'/>" for y in range(30, 260, 14))
        birch.append(f"<rect x='{x - w / 2}' y='0' width='{w}' height='270' fill='#f4efe6'/><rect x='{x + w / 6}' y='0' width='{w / 3}' height='270' fill='#d8cfc0'/>{marks}")
    out.append("".join(birch))
    # Boden mit Laub
    out.append("<path d='M0 178 C 120 168, 240 176, 360 172 S 540 166, 600 174 V 300 H 0 Z' fill='#b9743a'/>")
    leaves = {}
    for _ in range(140):
        x, y = r.uniform(0, 600), r.uniform(176, 300)
        if 250 < x < 390 and y > 200 and r.random() < .6:
            continue
        col = r.choice(["#e8572a", "#f2b134", "#c9452a", "#d98c2b", "#a8261b", "#e07a2a", "#8a5a2a"])
        rx, ry = r.uniform(4, 9), r.uniform(2, 4)
        a = math.radians(r.randint(-40, 40))
        half = max(.6, rx - ry)
        dx, dy = half * math.cos(a), half * math.sin(a)
        bucket(leaves, (col, 2 * round(ry)), f"M{n0(x - dx)} {n0(y - dy)}l{n0(2 * dx)} {n0(2 * dy)}")
    for (col, w), segs in leaves.items():
        out.append(f"<path d='{tight(''.join(segs))}' stroke='{col}' stroke-width='{w}' stroke-linecap='round' stroke-opacity='.9'/>")
    # Fliegenpilze und kleine Braune
    out.append("<defs><g id='p'><path d='M-4 0 C -5 8, -5 16, -4 22 H 4 C 5 16, 5 8, 4 0 Z' fill='#f4ead8'/><path d='M-6 9 C -2 11, 2 11, 6 9' stroke='#e2d4bc' stroke-width='2' fill='none'/>"
               "<path d='M-18 2 C -16 -16, 16 -16, 18 2 C 8 5, -8 5, -18 2 Z' fill='#c8321e'/><path d='M-14 -4 C -10 -11, -2 -13, 4 -12' stroke='#fff' stroke-opacity='.35' stroke-width='2.4' fill='none' stroke-linecap='round'/>"
               "<circle cx='-7' cy='-6' r='2.4' fill='#fff'/><circle cx='5' cy='-9' r='2' fill='#fff'/><circle cx='10' cy='-2' r='1.6' fill='#fff'/><circle cx='-12' cy='-1' r='1.3' fill='#fff'/><circle cx='0' cy='-3' r='1.4' fill='#fff'/></g>"
               "<g id='q'><path d='M-2.4 0 V 10 H 2.4 V 0 Z' fill='#efe2c8'/><path d='M-9 1 C -8 -8, 8 -8, 9 1 Z' fill='#8a5a2e'/></g></defs>")
    for x, y, s in ((168, 186, 1.0), (190, 194, .7), (446, 190, .9)):
        out.append(f"<use href='#p' transform='translate({x} {y}) scale({s})'/>")
    for x, y, s in ((206, 202, 1), (216, 206, .7), (462, 206, .8), (236, 212, .9)):
        out.append(f"<use href='#q' transform='translate({x} {y}) scale({s})'/>")
    # Igel mit Blatt auf dem Rücken
    spines = "".join(f"M{n0(-14 + k * 2.6)} {n0(-2 - 10 * math.sin(math.pi * (k + .5) / 12))}l{n0(-3 + k * .2)} -6" for k in range(12))
    out.append("<g transform='translate(318 214)'><ellipse cx='0' cy='0' rx='18' ry='11' fill='#6b4a30'/>"
               f"<path d='{spines}' stroke='#3e2a1a' stroke-width='2' stroke-linecap='round'/>"
               "<path d='M12 4 C 18 2, 24 4, 27 7 C 22 9, 16 9, 12 8 Z' fill='#d9b48a'/><circle cx='27' cy='7' r='1.6' fill='#2a1a10'/><circle cx='19' cy='4' r='1.2' fill='#1a100a'/>"
               "<path d='M-8 10 v4 M6 10 v4' stroke='#3e2a1a' stroke-width='2.4' stroke-linecap='round'/>"
               "<g transform='translate(-4 -12) rotate(-20) scale(.24) translate(-32 -32)'>" + maple_inner('#e8572a', '#a8261b') + "</g></g>")
    return f"<svg {NS} viewBox='0 0 600 300' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


AUT_WOODS = autumn_woods()


def autumn_rays():
    """Sonnenstrahlen fallen schräg durchs Laub (weich, von oben rechts)."""
    rays = "".join(f"<path d='M400 -20 L {n0(x)} 700 L {n0(x + w)} 700 Z'/>" for x, w in ((-160, 70), (-20, 50), (90, 90), (230, 40)))
    return (f"<svg {NS} viewBox='0 0 400 700' preserveAspectRatio='none'><defs><linearGradient id='g' x1='1' y1='0' x2='0' y2='1'>"
            "<stop offset='0' stop-color='#fff6dc' stop-opacity='.75'/><stop offset='.7' stop-color='#fff6dc' stop-opacity='0'/></linearGradient>"
            f"<filter id='b'><feGaussianBlur stdDeviation='6'/></filter></defs><g fill='url(#g)' filter='url(#b)'>{rays}</g></svg>")


AUT_RAYS = autumn_rays()


def autumn_fog():
    """Nebelband, nahtlos kachelbar."""
    r = rnd(95)
    blobs = "".join(f"<ellipse cx='{n0(x)}' cy='{n0(60 + r.uniform(-14, 14))}' rx='{n0(r.uniform(60, 110))}' ry='{n0(r.uniform(14, 24))}'/>" for x in range(60, 560, 90))
    return (f"<svg {NS} viewBox='0 0 600 120' preserveAspectRatio='none'><filter id='b' x='-20%' y='-50%' width='140%' height='200%'><feGaussianBlur stdDeviation='12'/></filter>"
            f"<g fill='#fff8ec' fill-opacity='.55' filter='url(#b)'>{blobs}</g></svg>")


AUT_FOG = autumn_fog()

AUT_SQUIRREL = (
    f"<svg {NS} viewBox='0 0 120 130'>"
    "<path d='M14 128 C 14 112, 16 104, 20 100 H 92 C 96 104, 98 112, 98 128 Z' fill='#7a4e2c'/>"
    "<ellipse cx='56' cy='100' rx='36' ry='8' fill='#c69a64'/><ellipse cx='56' cy='100' rx='26' ry='5' fill='none' stroke='#a87c48' stroke-width='1.2'/>"
    "<ellipse cx='56' cy='100' rx='14' ry='2.6' fill='none' stroke='#a87c48' stroke-width='1'/>"
    "<path d='M30 112 V 126 M50 110 V 126 M78 112 V 126' stroke='#5e3a1e' stroke-width='1.4'/>"
    "<path d='M72 96 C 92 92, 108 74, 104 52 C 100 32, 82 26, 76 40 C 72 50, 84 54, 86 62 C 88 72, 80 82, 70 86 Z' fill='#c4622a'/>"
    "<path d='M80 40 C 86 34, 96 38, 98 50 M86 62 C 90 70, 88 80, 80 86' stroke='#e89a5a' stroke-width='2' fill='none' stroke-linecap='round'/>"
    "<path d='M46 98 C 40 84, 44 70, 54 64 C 64 60, 72 66, 72 78 C 72 90, 66 98, 58 98 Z' fill='#b85a24'/>"
    "<path d='M54 72 C 50 78, 50 88, 54 96' stroke='#f2d2a8' stroke-width='5' fill='none' stroke-linecap='round'/>"
    "<path d='M42 62 C 40 50, 48 42, 56 44 C 62 46, 64 54, 60 60 C 56 66, 46 68, 42 62 Z' fill='#c4622a'/>"
    "<path d='M46 46 L 44 34 L 52 44 Z' fill='#b85a24'/><path d='M45 44 L 44 38' stroke='#e89a5a' stroke-width='1.4'/>"
    "<circle cx='47' cy='52' r='2' fill='#1d120a'/><circle cx='46.4' cy='51.4' r='.6' fill='#fff'/><circle cx='40' cy='58' r='1.4' fill='#2a1a10'/>"
    "<path d='M44 70 C 40 72, 38 76, 40 78 M52 72 C 50 76, 48 78, 46 78' stroke='#a84e1e' stroke-width='3' fill='none' stroke-linecap='round'/>"
    "<path d='M40 76 C 36 70, 38 66, 42 66 C 46 66, 48 70, 46 76 C 44 80, 42 80, 40 76 Z' fill='#9a6a30'/><path d='M38 68 C 40 66, 44 66, 46 68 C 44 64, 40 64, 38 68 Z' fill='#5e3a1e'/>"
    "</svg>"
)


def aut_card():
    """Speicher-Karte: gepresste Blätter – Ahorn, Eiche, Birke – und eine Eichel."""
    return (f"<svg {NS} viewBox='0 0 140 130'>"
            f"<g transform='translate(72 64) rotate(-18) scale(1.25) translate(-32 -32)'>{maple_inner('#e8572a', '#a8261b')}</g>"
            f"<g transform='translate(28 78) rotate(32) scale(1.1) translate(-20 -32)'><path d='{OAK_PATH}' fill='#d98c2b'/><path d='M20 8 V 62' stroke='#7a3c10' stroke-width='1'/></g>"
            "<g transform='translate(112 92) rotate(-40) scale(.9) translate(-20 -28)'><path d='M20 2 C 34 14, 36 34, 20 48 C 4 34, 6 14, 20 2 Z' fill='#f0c419'/><path d='M20 4 V 56' stroke='#a07a10' stroke-width='1.2'/></g>"
            "<g transform='translate(92 112) rotate(20)'><path d='M0 -2 C -6 -2, -7 6, -5 10 C -3 14, 3 14, 5 10 C 7 6, 6 -2, 0 -2 Z' fill='#b9822e'/>"
            "<path d='M-7 0 C -7 -6, 7 -6, 7 0 C 4 2, -4 2, -7 0 Z' fill='#6b4420'/><path d='M0 -5 V -9' stroke='#5a3a24' stroke-width='1.6'/></g></svg>")


AUT_CARD = aut_card()


def aut_veins():
    """Blattadern als feines Muster auf den Bereichskarten (weiss, Kachel)."""
    return (f"<svg {NS} width='80' height='80' fill='none' stroke='#fff' stroke-width='1' stroke-linecap='round'>"
            "<path d='M0 80 C 20 60, 40 46, 80 0 M20 60 C 14 50, 12 42, 14 30 M20 60 C 30 62, 40 60, 50 54 M40 40 C 34 30, 34 22, 38 12 M40 40 C 50 42, 60 40, 70 32 M60 20 C 58 14, 60 8, 64 2'/>"
            "<path d='M-40 80 L 0 40 M80 120 L 120 80' stroke-opacity='.5'/></svg>")


AUT_VEINS = aut_veins()


# ---------------------------------------------------------------- Glühwürmchen (Sommernacht am Weiher)
def gw_stars(seed, n, w=300, big=3):
    """Sternenfeld als Kachel: viele kleine, ein paar helle mit Strahlen."""
    r = rnd(seed)
    dots = "".join(f"<circle cx='{n0(r.uniform(0, w))}' cy='{n0(r.uniform(0, w))}' r='{f(r.uniform(.4, 1.1))}' fill-opacity='{f(r.uniform(.35, .9))}'/>" for _ in range(n))
    glints = ""
    for _ in range(big):
        x, y = r.uniform(10, w - 10), r.uniform(10, w - 10)
        glints += (f"<circle cx='{n0(x)}' cy='{n0(y)}' r='1.6'/><path d='M{n0(x - 5)} {n0(y)}h10M{n0(x)} {n0(y - 5)}v10' stroke='#fff' stroke-width='.6' stroke-opacity='.7'/>")
    return f"<svg {NS} width='{w}' height='{w}'><g fill='#fff'>{dots}{glints}</g></svg>"


GW_STARS_A = gw_stars(101, 40)
GW_STARS_B = gw_stars(103, 26, big=2)

GW_MOON = (
    f"<svg {NS} viewBox='0 0 200 200'><defs>"
    "<radialGradient id='h' cx='.5' cy='.5' r='.5'><stop offset='.28' stop-color='#fffbe6' stop-opacity='.55'/><stop offset='.5' stop-color='#cfe0ff' stop-opacity='.16'/><stop offset='1' stop-color='#cfe0ff' stop-opacity='0'/></radialGradient>"
    "<radialGradient id='m' cx='.4' cy='.38' r='.7'><stop offset='0' stop-color='#fffdf0'/><stop offset='.7' stop-color='#f3ecd0'/><stop offset='1' stop-color='#d9d0b0'/></radialGradient></defs>"
    "<circle cx='100' cy='100' r='100' fill='url(#h)'/><circle cx='100' cy='100' r='34' fill='url(#m)'/>"
    "<g fill='#cfc4a0' fill-opacity='.55'><circle cx='88' cy='90' r='7'/><circle cx='110' cy='112' r='9'/><circle cx='112' cy='86' r='4'/><circle cx='90' cy='114' r='3.4'/><circle cx='122' cy='100' r='2.6'/></g>"
    "<g fill='none' stroke='#fffdf0' stroke-opacity='.5' stroke-width='1'><circle cx='88' cy='90' r='7'/><circle cx='110' cy='112' r='9'/></g></svg>"
)


def gw_land():
    """Nachtlandschaft: Hügel, Waldrand, ein Häuschen mit Licht, Weiher mit Mondspiegel, Schilf, Rohrkolben und hohe Gräser."""
    r = rnd(107)
    out = ["<defs><linearGradient id='w' x2='0' y2='1'><stop offset='0' stop-color='#2c4a76'/><stop offset='1' stop-color='#162a48'/></linearGradient>"
           "<radialGradient id='l' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#ffd37a' stop-opacity='.7'/><stop offset='1' stop-color='#ffd37a' stop-opacity='0'/></radialGradient></defs>"]
    out.append("<path d='M0 80 C 90 50, 170 60, 260 58 S 440 40, 600 66 V 300 H 0 Z' fill='#22385c'/>")
    # Waldrand: spitze Tannen und runde Kronen
    trees = []
    x = -6
    while x < 610:
        h = r.uniform(26, 52)
        if r.random() < .55:
            trees.append(f"M{n0(x - 9)} 112L{n0(x)} {n0(112 - h)}L{n0(x + 9)} 112Z")
        else:
            trees.append(f"M{n0(x - 11)} 112a11 {n0(h * .45)} 0 0 1 22 0Z")
        x += r.uniform(10, 18)
    out.append(f"<path d='{''.join(trees)}' fill='#15263f'/>")
    # Häuschen mit warmem Fenster
    out.append("<circle cx='236' cy='100' r='30' fill='url(#l)'/>"
               "<g transform='translate(236 112)'><rect x='-16' y='-16' width='32' height='16' fill='#1a1a26'/><path d='M-20 -15 L 0 -30 L 20 -15 Z' fill='#151520'/>"
               "<rect x='8' y='-34' width='4' height='10' fill='#151520'/><rect x='-11' y='-11' width='7' height='6' fill='#ffd37a'/><rect x='4' y='-11' width='7' height='6' fill='#ffc35a'/>"
               "<path d='M-7.5 -11 V -5 M-11 -8 h7' stroke='#1a1a26' stroke-width='.8'/></g>")
    out.append("<path d='M0 110 C 140 100, 300 108, 420 104 S 560 100, 600 106 V 300 H 0 Z' fill='#12203a'/>")
    # Weiher mit Mondspiegelung
    out.append("<ellipse cx='330' cy='160' rx='176' ry='30' fill='url(#w)'/>"
               "<g fill='#fffbe6'><rect x='378' y='138' width='26' height='2.4' rx='1.2' fill-opacity='.7'/><rect x='382' y='146' width='18' height='2' rx='1' fill-opacity='.55'/>"
               "<rect x='372' y='154' width='34' height='2' rx='1' fill-opacity='.4'/><rect x='386' y='162' width='12' height='1.6' rx='.8' fill-opacity='.35'/><rect x='376' y='170' width='24' height='1.6' rx='.8' fill-opacity='.25'/></g>"
               "<path d='M190 152 C 230 148, 260 150, 290 152 M420 166 C 450 164, 480 166, 500 162' stroke='#8fb0d8' stroke-opacity='.25' stroke-width='1.2' fill='none'/>")
    # Seerosenblätter
    out.append("<g fill='#2a5a48'><ellipse cx='250' cy='170' rx='10' ry='3.6'/><ellipse cx='268' cy='164' rx='7' ry='2.6'/><ellipse cx='440' cy='152' rx='8' ry='3'/></g><circle cx='251' cy='168' r='2.2' fill='#f7d6e6'/>")
    out.append("<path d='M0 176 C 120 170, 240 184, 360 178 S 540 170, 600 176 V 300 H 0 Z' fill='#0d182b'/>")
    # Schilf und Rohrkolben am Ufer
    reeds = "".join(f"M{n0(x)} 200q{n0(r.uniform(-4, 4))} -30 {n0(r.uniform(-8, 8))} {n0(-r.uniform(40, 70))}" for x in [r.uniform(150, 230) for _ in range(12)] + [r.uniform(470, 530) for _ in range(10)])
    out.append(f"<path d='{tight(reeds)}' stroke='#0b1424' stroke-width='2' fill='none' stroke-linecap='round'/>")
    for x, top in ((168, 142), (182, 150), (204, 138), (486, 146), (504, 140)):
        out.append(f"<path d='M{x} 200 V {top}' stroke='#0b1424' stroke-width='2'/><rect x='{x - 2.6}' y='{top - 4}' width='5.2' height='16' rx='2.6' fill='#2a1a14'/><path d='M{x} {top - 4} v-6' stroke='#0b1424' stroke-width='1.2'/>")
    # hohe Gräser ganz vorne
    grass = {}
    for _ in range(130):
        x = r.uniform(0, 600)
        h = r.uniform(24, 90)
        lean = r.uniform(-16, 16)
        bucket(grass, round(r.uniform(1.2, 2.6) * 2) / 2, f"M{n0(x)} 300q{n0(lean * .3)} {n0(-h * .6)} {n0(lean)} {n0(-h)}")
    out.append("<path d='M0 236 C 140 226, 280 238, 420 232 S 560 226, 600 232 V 300 H 0 Z' fill='#08111f'/>")
    out.append("<g stroke='#060d18' fill='none' stroke-linecap='round'>" + "".join(f"<path d='{tight(''.join(segs))}' stroke-width='{f(w)}'/>" for w, segs in sorted(grass.items())) + "</g>")
    # ein paar Blüten (Mondlicht)
    out.append("<g fill='#c9d6f0' fill-opacity='.5'>" + "".join(f"<circle cx='{n0(r.uniform(0, 600))}' cy='{n0(r.uniform(236, 290))}' r='{f(r.uniform(1.2, 2.2))}'/>" for _ in range(18)) + "</g>")
    return f"<svg {NS} viewBox='0 0 600 300' preserveAspectRatio='xMidYMax slice'>{''.join(out)}</svg>"


GW_LAND = gw_land()


def gw_field(seed=109):
    r = rnd(seed)
    dots = "".join(f"<circle cx='{f(r.uniform(0, 300))}' cy='{f(r.uniform(0, 300))}' r='{f(r.uniform(.8, 1.8))}' fill='#e6ff8a' fill-opacity='{f(r.uniform(.3, .8))}'/>" for _ in range(20))
    return f"<svg {NS} width='300' height='300'>{dots}</svg>"


GW_FIELD = gw_field()

GW_FLY = (f"<svg {NS} viewBox='-20 -20 40 40'><defs><radialGradient id='g'><stop offset='0' stop-color='#fbffd0'/><stop offset='.2' stop-color='#e2ff7a' stop-opacity='.9'/><stop offset='.45' stop-color='#c8f44a' stop-opacity='.35'/>"
          "<stop offset='1' stop-color='#b8f040' stop-opacity='0'/></radialGradient></defs><circle r='20' fill='url(#g)'/><circle r='3.2' fill='#fdfff0'/></svg>")

GW_JAR = (
    f"<svg {NS} viewBox='0 0 120 150'><defs><radialGradient id='g' cx='.5' cy='.6' r='.6'><stop offset='0' stop-color='#e8ff8a' stop-opacity='.45'/><stop offset='1' stop-color='#e8ff8a' stop-opacity='0'/></radialGradient></defs>"
    "<path d='M30 30 H 90 V 40 C 102 46, 104 56, 104 70 V 130 C 104 142, 96 148, 84 148 H 36 C 24 148, 16 142, 16 130 V 70 C 16 56, 18 46, 30 40 Z' fill='url(#g)' stroke='#cfe0ff' stroke-opacity='.6' stroke-width='2'/>"
    "<rect x='26' y='18' width='68' height='14' rx='3' fill='#8a94a8'/><path d='M30 22 H 90 M30 28 H 90' stroke='#5a6478' stroke-width='1.2'/>"
    "<path d='M60 18 C 40 4, 30 6, 24 12' stroke='#c9b48a' stroke-width='2' fill='none'/>"
    "<path d='M26 56 C 24 80, 24 110, 28 136' stroke='#fff' stroke-opacity='.35' stroke-width='4' fill='none' stroke-linecap='round'/>"
    + "".join(f"<circle cx='{x}' cy='{y}' r='9' fill='#e8ff8a' fill-opacity='.22'/><circle cx='{x}' cy='{y}' r='2.6' fill='#fbffe0'/>" for x, y in ((46, 84), (72, 70), (64, 112), (86, 104), (40, 124)))
    + "</svg>"
)
GW_MARK = (f"<svg {NS} viewBox='-10 -10 20 20'><circle r='9' fill='#e8ff8a' fill-opacity='.25'/><circle r='3.4' fill='#f4ffb0'/></svg>")


def gw_branch():
    """Eichenast als Silhouette von oben links, darauf eine Eule mit leuchtenden Augen."""
    r = rnd(111)
    leaves = "".join(
        f"<path d='{OAK_PATH}' transform='translate({n0(x)} {n0(y)}) rotate({r.randint(-70, 70)}) scale({r.uniform(.42, .7):.2f}) translate(-20 -32)'/>"
        for x, y in ((20, 30), (44, 18), (70, 34), (96, 26), (120, 46), (146, 40), (170, 58), (60, 54), (30, 60), (110, 70), (196, 70), (84, 8))
    )
    return (f"<svg {NS} viewBox='0 0 260 170'><g fill='#070c18'>"
            "<path d='M-10 26 C 40 30, 110 48, 230 92 L 226 98 C 110 58, 40 40, -10 36 Z'/><path d='M110 52 C 116 70, 112 86, 104 98 L 100 96 C 106 84, 108 70, 104 56 Z'/>"
            f"{leaves}"
            "<g transform='translate(168 74)'><path d='M-14 0 C -16 -20, -10 -34, 0 -36 C 10 -34, 16 -20, 14 0 C 10 8, -10 8, -14 0 Z'/>"
            "<path d='M-12 -30 L -10 -42 L -4 -34 Z M12 -30 L 10 -42 L 4 -34 Z'/><path d='M-6 6 L -6 10 M6 6 L 6 10' stroke='#070c18' stroke-width='2'/></g></g>"
            "<g transform='translate(168 74)'><circle cx='-5' cy='-26' r='4.6' fill='#1a2238'/><circle cx='5' cy='-26' r='4.6' fill='#1a2238'/>"
            "<circle cx='-5' cy='-26' r='2.6' fill='#f2c84a'/><circle cx='5' cy='-26' r='2.6' fill='#f2c84a'/><circle cx='-5' cy='-26' r='1.1' fill='#070c18'/><circle cx='5' cy='-26' r='1.1' fill='#070c18'/>"
            "<path d='M-1.4 -22 L 0 -19 L 1.4 -22 Z' fill='#c9963a'/><path d='M-8 -14 C -4 -10, 4 -10, 8 -14' stroke='#1a2238' stroke-width='1' fill='none'/></g></svg>")


GW_BRANCH = gw_branch()


def aut_geese():
    """Wildgänse ziehen in V-Formation (Silhouetten)."""
    birds = "".join(f"<path transform='translate({x} {y}) scale(.9)' d='M-9 -2 C -5 -4, -2 -2, 0 0 C 2 -2, 5 -4, 9 -2 C 5 -2, 2 0, 0 2 C -2 0, -5 -2, -9 -2 Z'/>"
                    for x, y in ((20, 40), (34, 32), (48, 24), (62, 16), (34, 50), (48, 58), (62, 66), (76, 74)))
    return f"<svg {NS} viewBox='0 0 90 90'><g fill='#6e4a30' fill-opacity='.7'>{birds}</g></svg>"


AUT_GEESE = aut_geese()


# ---------------------------------------------------------------- Marmor: Art déco
def mar_sunburst():
    """Art-déco-Strahlenkranz von oben: lange und kurze Strahlen, drei Bögen, gestufte Linien."""
    cx, cy = 200, -6
    rays = []
    for k in range(0, 37):
        a = math.radians(8 + k * 4.55)
        long = k % 2 == 0
        r0, r1 = (34, 190) if long else (52, 140)
        rays.append(f"M{f(cx + r0 * math.cos(a))} {f(cy + r0 * math.sin(a))}L{f(cx + r1 * math.cos(a))} {f(cy + r1 * math.sin(a))}")
    arcs = "".join(f"<path d='M{cx - rr} {cy} A{rr} {rr} 0 0 0 {cx + rr} {cy}' stroke-width='{w}'/>" for rr, w in ((34, 2.4), (58, 1), (150, 1.2), (158, .6)))
    steps = "".join(f"<path d='M{cx - w} {y}h{2 * w}' stroke-width='.8'/>" for w, y in ((14, 44), (10, 50), (6, 56)))
    return (f"<svg {NS} viewBox='0 0 400 200'><defs><linearGradient id='g' x2='0' y2='1'><stop offset='0' stop-color='#c8962f'/><stop offset='1' stop-color='#c8962f' stop-opacity='0'/></linearGradient></defs>"
            f"<g fill='none' stroke='url(#g)' stroke-linecap='round'><path d='{''.join(rays)}' stroke-width='1'/>{arcs}{steps}</g>"
            f"<polygon points='{cx},62 {cx + 4},68 {cx},74 {cx - 4},68' fill='#c8962f' fill-opacity='.7'/></svg>")


MAR_SUNBURST = mar_sunburst()


def mar_card():
    """Speicher-Karte: goldener Art-déco-Fächer in der Ecke unten rechts."""
    cx, cy = 130, 130
    rays = "".join(f"M{f(cx - 30 * math.cos(math.radians(a)))} {f(cy - 30 * math.sin(math.radians(a)))}L{f(cx - 118 * math.cos(math.radians(a)))} {f(cy - 118 * math.sin(math.radians(a)))}" for a in range(5, 90, 10))
    arcs = "".join(f"<path d='M{cx - rr} {cy} A{rr} {rr} 0 0 1 {cx} {cy - rr}' stroke-width='{w}'/>" for rr, w in ((30, 3), (40, 1), (80, 1.6), (88, .8), (118, 2)))
    dots = "".join(f"<polygon points='{f(cx - 100 * math.cos(math.radians(a)))},{f(cy - 100 * math.sin(math.radians(a)) - 3)} {f(cx - 100 * math.cos(math.radians(a)) + 3)},{f(cy - 100 * math.sin(math.radians(a)))} {f(cx - 100 * math.cos(math.radians(a)))},{f(cy - 100 * math.sin(math.radians(a)) + 3)} {f(cx - 100 * math.cos(math.radians(a)) - 3)},{f(cy - 100 * math.sin(math.radians(a)))}'/>" for a in range(10, 90, 20))
    return (f"<svg {NS} viewBox='0 0 130 130'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f3d27a'/><stop offset='1' stop-color='#a8781f'/></linearGradient></defs>"
            f"<g fill='none' stroke='url(#g)'><path d='{rays}' stroke-width='1.2'/>{arcs}</g><g fill='url(#g)'>{dots}</g></svg>")


MAR_CARD = mar_card()


def mar_glitter():
    """Goldstaub im Marmor (Kachel): kleine Rauten und ein paar Sternchen."""
    r = rnd(121)
    out = []
    for _ in range(14):
        x, y, s = r.uniform(4, 236), r.uniform(4, 236), r.uniform(1, 2.4)
        out.append(f"<polygon points='{f(x)},{f(y - s)} {f(x + s * .7)},{f(y)} {f(x)},{f(y + s)} {f(x - s * .7)},{f(y)}'/>")
    for _ in range(3):
        x, y = r.uniform(10, 230), r.uniform(10, 230)
        out.append(f"<path d='M{f(x)} {f(y - 5)}Q{f(x)} {f(y)} {f(x + 5)} {f(y)}Q{f(x)} {f(y)} {f(x)} {f(y + 5)}Q{f(x)} {f(y)} {f(x - 5)} {f(y)}Q{f(x)} {f(y)} {f(x)} {f(y - 5)}Z'/>")
    return f"<svg {NS} width='240' height='240'><g fill='#d8a83a'>{''.join(out)}</g></svg>"


MAR_GLITTER = mar_glitter()


# ---------------------------------------------------------------- Tropen: Kolibri, Tukan
TRO_HUMMINGBIRD = (
    f"<svg {NS} viewBox='-34 -24 68 48'><defs>"
    "<linearGradient id='b' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#2fc48c'/><stop offset='1' stop-color='#0f6e8c'/></linearGradient>"
    "<radialGradient id='w' cx='.2' cy='.9' r='1'><stop offset='0' stop-color='#d6f5ea' stop-opacity='.85'/><stop offset='1' stop-color='#d6f5ea' stop-opacity='0'/></radialGradient></defs>"
    "<path d='M-2 -2 C -14 -22, -4 -26, 8 -20 C 4 -14, 2 -8, -2 -2 Z' fill='url(#w)'/><path d='M-2 -2 C -18 -14, -18 -22, -8 -24 C -6 -16, -4 -8, -2 -2 Z' fill='url(#w)' fill-opacity='.6'/>"
    "<path d='M-6 2 L -26 12 L -22 4 L -28 4 Z' fill='#0b5a70'/>"
    "<path d='M-8 2 C -6 -6, 4 -8, 10 -5 C 14 -3, 14 4, 8 7 C 2 10, -6 8, -8 2 Z' fill='url(#b)'/>"
    "<path d='M4 2 C 8 4, 11 3, 13 0 C 12 5, 8 8, 4 7 Z' fill='#e0245e'/>"
    "<circle cx='12' cy='-4' r='4.6' fill='url(#b)'/><circle cx='13.4' cy='-5' r='1.2' fill='#111'/><circle cx='13.8' cy='-5.4' r='.4' fill='#fff'/>"
    "<path d='M16 -3.6 L 33 -1.4 L 16 -2.2 Z' fill='#2a2a2a'/>"
    "<path d='M-1 -2 C -10 -16, -2 -20, 6 -16 C 3 -10, 1 -6, -1 -2 Z' fill='#9fe0c8' fill-opacity='.5'/></svg>"
)

TRO_TOUCAN = (
    f"<svg {NS} viewBox='0 0 170 130'><defs>"
    "<linearGradient id='k' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#ffd23a'/><stop offset='.55' stop-color='#ff9a1a'/><stop offset='1' stop-color='#e8432a'/></linearGradient></defs>"
    "<path d='M-6 104 C 40 98, 90 100, 150 92' stroke='#6b4a2c' stroke-width='7' fill='none' stroke-linecap='round'/>"
    "<path d='M60 100 C 52 112, 40 118, 30 118 C 38 110, 48 104, 60 100 Z M120 96 C 128 108, 140 112, 150 110 C 142 102, 132 98, 120 96 Z' fill='#2a8a58'/>"
    "<path d='M120 96 C 130 104, 140 108, 150 110' stroke='#1f6b46' stroke-width='1' fill='none'/>"
    "<path d='M58 98 C 50 108, 52 124, 56 128 C 62 120, 66 108, 66 98 Z' fill='#141414'/>"
    "<path d='M46 50 C 40 66, 44 88, 60 100 C 74 104, 82 94, 82 78 C 82 60, 72 44, 60 42 C 54 42, 49 45, 46 50 Z' fill='#151515'/>"
    "<path d='M56 64 C 50 72, 52 84, 60 90 C 54 80, 54 72, 56 64 Z' fill='#2a2a2a'/>"
    "<path d='M64 92 C 70 96, 76 96, 80 92 C 80 98, 72 102, 64 98 Z' fill='#d62a3a'/>"
    "<path d='M68 50 C 76 50, 82 58, 82 68 C 82 74, 78 78, 72 76 C 66 72, 64 60, 68 50 Z' fill='#fff3c4'/>"
    "<circle cx='70' cy='44' r='14' fill='#151515'/>"
    "<path d='M78 36 C 96 30, 128 34, 144 44 C 130 50, 100 54, 80 52 Z' fill='url(#k)'/>"
    "<path d='M80 46 C 100 46, 124 46, 142 44' stroke='#151515' stroke-width='1.2' stroke-opacity='.6' fill='none'/>"
    "<path d='M138 42 L 146 44 L 140 48 Z' fill='#151515'/><path d='M82 36 C 86 34, 90 34, 94 34' stroke='#3a6aa8' stroke-width='3' stroke-linecap='round'/>"
    "<circle cx='72' cy='42' r='5.4' fill='#4a9ad8'/><circle cx='72' cy='42' r='2.6' fill='#111'/><circle cx='73' cy='41' r='.9' fill='#fff'/>"
    "<path d='M82 38 C 98 34, 120 36, 136 42' stroke='#fff' stroke-opacity='.45' stroke-width='2' fill='none' stroke-linecap='round'/>"
    "<path d='M60 100 L 58 106 M66 100 L 66 106' stroke='#4a5a70' stroke-width='2.4' stroke-linecap='round'/></svg>"
)
TRO_PRINT_WHITE = TRO_PRINT.replace("#f2c4b6", "#ffffff")


# ---------------------------------------------------------------- Kintsugi: Teeschale, Dampf, Blattgold, Ensō
KS_BOWL = (
    f"<svg {NS} viewBox='0 0 200 150'><defs>"
    "<linearGradient id='b' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#1c1916'/><stop offset='.35' stop-color='#3a332d'/><stop offset='.6' stop-color='#2a2521'/><stop offset='1' stop-color='#141210'/></linearGradient>"
    "<linearGradient id='d' x2='0' y2='1'><stop offset='0' stop-color='#6a5646'/><stop offset='1' stop-color='#6a5646' stop-opacity='0'/></linearGradient>"
    "<radialGradient id='t' cx='.45' cy='.4' r='.7'><stop offset='0' stop-color='#a8c46a'/><stop offset='.6' stop-color='#6f8f3a'/><stop offset='1' stop-color='#4a6626'/></radialGradient>"
    "<linearGradient id='k' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#a6762a'/><stop offset='.45' stop-color='#f6dc9a'/><stop offset='1' stop-color='#a6762a'/></linearGradient></defs>"
    "<ellipse cx='100' cy='142' rx='70' ry='6' fill='#000' fill-opacity='.35'/>"
    "<path d='M70 128 H 130 L 126 140 H 74 Z' fill='#221e1b'/>"
    "<path d='M10 30 C 14 90, 50 128, 100 130 C 150 128, 186 90, 190 30 Z' fill='url(#b)'/>"
    "<path d='M10 30 C 11 44, 14 52, 18 58 C 26 50, 34 62, 44 54 C 56 64, 66 52, 80 60 C 96 52, 108 64, 122 56 C 136 64, 148 52, 160 60 C 172 52, 180 58, 184 52 C 187 46, 189 40, 190 30 Z' fill='url(#d)'/>"
    "<ellipse cx='100' cy='30' rx='90' ry='14' fill='#2e2925'/><ellipse cx='100' cy='31' rx='84' ry='11' fill='url(#t)'/>"
    "<path d='M40 30 C 60 24, 90 26, 112 30 C 130 34, 150 30, 162 28' stroke='#d6e8a8' stroke-opacity='.5' stroke-width='2' fill='none'/>"
    "<ellipse cx='100' cy='30' rx='90' ry='14' fill='none' stroke='#5a4a3e' stroke-width='2'/>"
    "<g stroke='url(#k)' fill='none' stroke-linejoin='round' stroke-linecap='round'>"
    "<path d='M62 40 L 66 56 L 60 70 L 68 86 L 64 100 L 72 118' stroke-width='2.6'/><path d='M60 70 L 48 80 L 44 94' stroke-width='1.6'/>"
    "<path d='M150 36 L 142 52 L 148 66 L 140 80' stroke-width='2.2'/><path d='M148 66 L 160 72' stroke-width='1.2'/></g>"
    "<polygon points='64,98 72,96 74,104 66,106' fill='url(#k)'/>"
    "<path d='M30 46 C 34 70, 44 90, 58 104' stroke='#fff' stroke-opacity='.14' stroke-width='5' fill='none' stroke-linecap='round'/></svg>"
)

KS_STEAM = (f"<svg {NS} viewBox='0 0 100 160'><filter id='b'><feGaussianBlur stdDeviation='2.4'/></filter>"
            "<g fill='none' stroke='#f3ece0' stroke-linecap='round' filter='url(#b)'>"
            "<path d='M40 156 C 26 130, 54 110, 40 84 C 28 62, 50 44, 42 20' stroke-width='5' stroke-opacity='.35'/>"
            "<path d='M62 156 C 74 128, 50 112, 64 88 C 76 66, 56 50, 66 26' stroke-width='4' stroke-opacity='.25'/></g></svg>")


def ks_flakes():
    """Blattgold-Flocken (Kachel), unregelmässige Vierecke."""
    r = rnd(131)
    out = []
    for _ in range(9):
        x, y, s = r.uniform(10, 250), r.uniform(10, 250), r.uniform(2.4, 5)
        pts = " ".join(f"{f(x + s * math.cos(a) * r.uniform(.6, 1.2))},{f(y + s * math.sin(a) * r.uniform(.6, 1.2))}" for a in (0.3, 1.9, 3.4, 5))
        out.append(f"<polygon points='{pts}' fill-opacity='{f(r.uniform(.5, .95))}'/>")
    return f"<svg {NS} width='260' height='260'><g fill='#e6c06a'>{''.join(out)}</g></svg>"


KS_FLAKES = ks_flakes()


def ks_enso():
    """Ensō: ein offener Pinselkreis in Gold – dick begonnen, dünn auslaufend."""
    segs = []
    n = 26
    for i in range(n):
        a0 = math.radians(-60 + i * 12)
        a1 = math.radians(-60 + (i + 1) * 12 + 2)
        w = 9 * (1 - i / n) + 1.2
        rr = 46 + math.sin(i * .7) * 1.2
        segs.append(f"<path d='M{f(60 + rr * math.cos(a0))} {f(60 + rr * math.sin(a0))}A{rr} {rr} 0 0 1 {f(60 + rr * math.cos(a1))} {f(60 + rr * math.sin(a1))}' stroke-width='{f(w)}'/>")
    return (f"<svg {NS} viewBox='0 0 120 120'><defs><linearGradient id='k' gradientUnits='userSpaceOnUse' x1='10' y1='10' x2='110' y2='110'><stop offset='0' stop-color='#f6dc9a'/><stop offset='1' stop-color='#a6762a'/></linearGradient></defs>"
            f"<g fill='none' stroke='url(#k)'>{''.join(segs)}</g><circle cx='{f(60 + 46 * math.cos(math.radians(-60)))}' cy='{f(60 + 46 * math.sin(math.radians(-60)))}' r='5' fill='url(#k)'/></svg>")


KS_ENSO = ks_enso()


# ---------------------------------------------------------------- Pool: Lichtstrahlen, Spritzer, feines Lichtnetz
POOL_RAYS = (f"<svg {NS} viewBox='0 0 400 800' preserveAspectRatio='none'><defs><linearGradient id='g' x1='0' y1='0' x2='.6' y2='1'>"
             "<stop offset='0' stop-color='#d8fff1' stop-opacity='.5'/><stop offset='.75' stop-color='#d8fff1' stop-opacity='0'/></linearGradient>"
             "<filter id='b'><feGaussianBlur stdDeviation='8'/></filter></defs><g fill='url(#g)' filter='url(#b)'>"
             + "".join(f"<path d='M{x} -20 L {x + 30} -20 L {x + 200 + w} 820 L {x + 200} 820 Z'/>" for x, w in ((-60, 60), (40, 30), (120, 80), (230, 40)))
             + "</g></svg>")
POOL_SPLASH = (f"<svg {NS} viewBox='-60 -40 120 50'><g fill='#e8fff7'>"
               + "".join(f"<path transform='translate({x} {y}) rotate({a})' d='M0 -4 C 2 -1, 2 2, 0 3 C -2 2, -2 -1, 0 -4 Z'/>" for x, y, a in ((-40, 0, -50), (-26, -18, -30), (-10, -30, -10), (8, -32, 12), (24, -20, 30), (40, -4, 52), (-50, 8, -70), (50, 6, 70)))
               + "</g><g fill='#ffc840'><circle cx='-16' cy='-14' r='2'/><circle cx='18' cy='-12' r='1.8'/></g></svg>")
POOL_CAUSTIC_FAINT = POOL_CAUSTIC.replace("opacity='.5'", "opacity='.09'")
POOL_CAUSTIC_WHITE = POOL_CAUSTIC.replace("#bffff0", "#ffffff").replace("opacity='.5'", "opacity='.9'")
POOL_CARD_GOLD = (f"<svg {NS} viewBox='0 0 140 100' fill='none' stroke='#ffc840'>"
                  "<ellipse cx='84' cy='70' rx='56' ry='18' stroke-width='2' opacity='.5'/><ellipse cx='84' cy='70' rx='38' ry='12' stroke-width='2.6' opacity='.75'/>"
                  "<ellipse cx='84' cy='70' rx='20' ry='6' stroke-width='4'/><path d='M84 14C84 14 74 28 74 36a10 10 0 0 0 20 0C94 28 84 14 84 14Z' fill='#ffc840' stroke='none' opacity='.85'/></svg>")
