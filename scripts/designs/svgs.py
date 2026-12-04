# SVG-Grafiken für designs.css (lesbar geschrieben, beim Erzeugen kodiert)
import math
import random
import re
from urllib.parse import quote

NS = "xmlns='http://www.w3.org/2000/svg'"


def uri(svg: str) -> str:
    s = re.sub(r"\s+", " ", svg.strip()).replace("> <", "><")
    s = s.replace("%", "%25").replace('"', "'").replace("<", "%3C").replace(">", "%3E").replace("#", "%23")
    s = "".join(c if ord(c) < 128 else quote(c) for c in s)
    return 'url("data:image/svg+xml,' + s + '")'


def f(n: float) -> str:
    return f"{n:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- Aquarell
AQ_PAPER = f"""<svg {NS} width='220' height='220'><filter id='n' x='0' y='0' width='100%' height='100%'>
<feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/>
<feColorMatrix values='0 0 0 0 .42 0 0 0 0 .36 0 0 0 0 .3 0 0 0 .09 0'/></filter>
<rect width='220' height='220' filter='url(#n)'/></svg>"""


def aq_blob(c, seed):
    return f"""<svg {NS} viewBox='0 0 200 200'><filter id='w' x='-25%' y='-25%' width='150%' height='150%'>
<feTurbulence type='fractalNoise' baseFrequency='.022' numOctaves='3' seed='{seed}'/>
<feDisplacementMap in='SourceGraphic' scale='42' xChannelSelector='R' yChannelSelector='G'/></filter>
<g filter='url(#w)'><circle cx='100' cy='100' r='60' fill='{c}' fill-opacity='.36' stroke='{c}' stroke-opacity='.6' stroke-width='3.5'/>
<circle cx='86' cy='88' r='34' fill='{c}' fill-opacity='.22'/><circle cx='124' cy='120' r='22' fill='{c}' fill-opacity='.2'/></g></svg>"""


AQ_BLUE = aq_blob("#6fa6e3", 3)
AQ_PINK = aq_blob("#ec93b6", 8)
AQ_GOLD = aq_blob("#f2c561", 13)

AQ_SPLATTER = f"""<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'>
<g fill='#5b8fd6' fill-opacity='.42'><circle cx='318' cy='118' r='4.2'/><circle cx='336' cy='138' r='1.8'/><circle cx='301' cy='146' r='1.4'/><circle cx='52' cy='606' r='3'/><circle cx='34' cy='630' r='1.5'/></g>
<g fill='#e27aa3' fill-opacity='.42'><circle cx='356' cy='104' r='1.6'/><circle cx='364' cy='170' r='3.2'/><circle cx='78' cy='588' r='1.8'/><circle cx='120' cy='640' r='2.6'/></g>
<g fill='#e9b440' fill-opacity='.5'><circle cx='282' cy='96' r='2.2'/><circle cx='330' cy='190' r='1.4'/><circle cx='64' cy='650' r='1.3'/></g></svg>"""

AQ_HILLS = f"""<svg {NS} viewBox='0 0 600 180' preserveAspectRatio='none'><filter id='w' x='-5%' y='-20%' width='110%' height='140%'>
<feTurbulence type='fractalNoise' baseFrequency='.012 .05' numOctaves='3' seed='5'/><feDisplacementMap in='SourceGraphic' scale='26'/></filter>
<g filter='url(#w)'><path d='M-20 120 C 80 60, 160 70, 260 100 S 460 50, 620 90 V 200 H -20 Z' fill='#a9a3e0' fill-opacity='.3' stroke='#8e86d6' stroke-opacity='.35' stroke-width='2'/>
<path d='M-20 150 C 100 110, 200 140, 330 125 S 520 110, 620 135 V 200 H -20 Z' fill='#86c0d8' fill-opacity='.32' stroke='#5ea6c8' stroke-opacity='.4' stroke-width='2'/></g></svg>"""

AQ_BRUSH = f"""<svg {NS} viewBox='0 0 120 12' preserveAspectRatio='none'><filter id='b'>
<feTurbulence type='fractalNoise' baseFrequency='.08 .6' numOctaves='2' seed='2'/><feDisplacementMap in='SourceGraphic' scale='4'/></filter>
<linearGradient id='g'><stop offset='0' stop-color='#5b8fd6' stop-opacity='.6'/><stop offset='.55' stop-color='#b48ad6' stop-opacity='.5'/><stop offset='1' stop-color='#e27aa3' stop-opacity='.4'/></linearGradient>
<path d='M3 7 C 30 3, 80 3, 117 6 C 90 9, 40 10, 3 7 Z' fill='url(#g)' filter='url(#b)'/></svg>"""

AQ_WASH = f"""<svg {NS} viewBox='0 0 160 160'><filter id='w' x='-20%' y='-20%' width='140%' height='140%'>
<feTurbulence type='fractalNoise' baseFrequency='.03' numOctaves='3' seed='6'/><feDisplacementMap in='SourceGraphic' scale='24'/></filter>
<g filter='url(#w)'><circle cx='80' cy='80' r='50' fill='#fff' fill-opacity='.2' stroke='#fff' stroke-opacity='.45' stroke-width='2.5'/><circle cx='66' cy='70' r='24' fill='#fff' fill-opacity='.14'/></g></svg>"""

# ---------------------------------------------------------------- Origami
ORI_SHEET = f"""<svg {NS} viewBox='0 0 100 100' preserveAspectRatio='none'>
<polygon points='0,0 100,0 50,50' fill='#e6f3ee'/><polygon points='100,0 100,100 50,50' fill='#d3e7df'/>
<polygon points='0,100 100,100 50,50' fill='#dcede6'/><polygon points='0,0 0,100 50,50' fill='#cfe3da'/>
<path d='M0 0 L100 100 M100 0 L0 100 M50 0 V100 M0 50 H100' stroke='#1f4a3e' stroke-opacity='.07' stroke-width='1' vector-effect='non-scaling-stroke'/></svg>"""


def crane(light, dark, back):
    return f"""<svg {NS} viewBox='0 0 100 64'>
<polygon points='54,41 80,6 62,45' fill='{back}'/>
<polygon points='62,46 98,20 60,50' fill='{light}'/><polygon points='62,46 98,20 72,44' fill='{dark}'/>
<polygon points='36,46 50,40 64,46' fill='{light}'/><polygon points='36,46 64,46 50,56' fill='{dark}'/>
<polygon points='38,46 6,18 42,50' fill='{light}'/><polygon points='6,18 0,26 10,22' fill='{dark}'/>
<polygon points='44,44 24,2 50,40' fill='{light}'/><polygon points='44,44 24,2 34,38' fill='{dark}'/></svg>"""


ORI_CRANE_CORAL = crane("#f3a58f", "#d67a62", "#c46a54")
ORI_CRANE_BLUE = crane("#9cc0e6", "#6e98c9", "#5a84b8")


def ori_peaks():
    peaks = [
        (0, 90, 180, 40, "#d3cdea", "#b9b1dc"),
        (130, 230, 330, 18, "#c7e4d7", "#a6cfbd"),
        (280, 370, 460, 52, "#f7d3c2", "#ecb8a1"),
        (420, 520, 620, 28, "#cbd9ef", "#aec3e5"),
    ]
    out = []
    for x0, ax, x1, ay, light, dark in peaks:
        out.append(f"<polygon points='{x0},120 {ax},{ay} {ax},120' fill='{light}'/>")
        out.append(f"<polygon points='{ax},{ay} {x1},120 {ax},120' fill='{dark}'/>")
    return f"<svg {NS} viewBox='0 0 600 120' preserveAspectRatio='none'>{''.join(out)}</svg>"


ORI_PEAKS = ori_peaks()

# ---------------------------------------------------------------- Kirschblüte
PETAL = "M0 0 C -6 -5 -6.5 -12 -2.4 -15 L 0 -13 L 2.4 -15 C 6.5 -12 6 -5 0 0 Z"


def sakura_defs(fill="#f9c6d4", stroke="#ef9ab4", center="#e0567f"):
    petals = "".join(f"<use href='#p' transform='rotate({a})'/>" for a in (0, 72, 144, 216, 288))
    stamens = "".join(
        f"<circle cx='{f(4.6 * math.sin(math.radians(a)))}' cy='{f(-4.6 * math.cos(math.radians(a)))}' r='.9'/>"
        for a in range(0, 360, 45)
    )
    return (
        f"<defs><path id='p' d='{PETAL}'/><g id='f'><g fill='{fill}' stroke='{stroke}' stroke-width='.6'>{petals}</g>"
        f"<circle r='3' fill='{center}'/><g fill='#c2385f'>{stamens}</g></g></defs>"
    )


def sakura_branch(flip=False):
    flowers = [
        (180, 90, 1.1, 10), (205, 62, 0.9, 40), (150, 112, 1.0, -20), (112, 146, 0.85, 15), (80, 165, 0.8, 50),
        (240, 46, 0.8, -10), (256, 104, 0.9, 25), (262, 80, 0.7, -35), (128, 70, 0.75, 5), (118, 94, 0.7, 60),
        (58, 172, 0.7, -15), (222, 30, 0.6, 30),
    ]
    buds = [(196, 112), (98, 150), (272, 128), (138, 56), (36, 180), (250, 22)]
    uses = "".join(f"<use href='#f' transform='translate({x} {y}) scale({s}) rotate({r})'/>" for x, y, s, r in flowers)
    bud = "".join(f"<circle cx='{x}' cy='{y}' r='3.2' fill='#f39ab6' stroke='#d9668c' stroke-width='.6'/>" for x, y in buds)
    body = (
        "<g stroke='#5a3a3a' fill='none' stroke-linecap='round'>"
        "<path d='M310 -10 C 250 30, 220 40, 180 90 S 110 150, 40 178' stroke-width='7'/>"
        "<path d='M235 42 C 250 70, 262 92, 270 130' stroke-width='3.5'/>"
        "<path d='M150 116 C 130 100, 118 84, 122 56' stroke-width='3'/>"
        "<path d='M205 66 C 214 50, 226 36, 246 20' stroke-width='2.5'/></g>"
    )
    g = f"<g transform='translate(300 260) rotate(180)'>" if flip else "<g>"
    return f"<svg {NS} viewBox='0 0 300 260'>{sakura_defs()}{g}{body}{uses}{bud}</g></svg>"


SAK_BRANCH = sakura_branch()
SAK_BRANCH_FLIP = sakura_branch(flip=True)


def petal_tile(w, h, n, seed, scale):
    rnd = random.Random(seed)
    cols = ["#f6b3c6", "#f9c6d4", "#f2a0b9", "#fbd5df"]
    uses = []
    for _ in range(n):
        x, y = rnd.uniform(8, w - 8), rnd.uniform(8, h - 8)
        uses.append(
            f"<use href='#p' fill='{rnd.choice(cols)}' transform='translate({f(x)} {f(y)}) rotate({rnd.randint(0, 359)}) scale({f(scale * rnd.uniform(.7, 1.1))} {f(scale * rnd.uniform(.55, 1))})'/>"
        )
    return f"<svg {NS} width='{w}' height='{h}'><defs><path id='p' d='{PETAL}'/></defs>{''.join(uses)}</svg>"


SAK_PETALS = petal_tile(320, 420, 9, 4, 0.85)
SAK_PETALS_BIG = petal_tile(420, 560, 6, 9, 1.35)

SAK_FLOWER_WHITE = f"""<svg {NS} viewBox='-20 -20 40 40'>{sakura_defs('#fff', '#fff', '#fff')}<use href='#f' transform='scale(1.15)'/></svg>"""
SAK_FLOWER_SMALL = f"""<svg {NS} viewBox='-17 -17 34 34'>{sakura_defs('#f4a7bf', '#e07a9c', '#c2385f')}<use href='#f'/></svg>"""

# ---------------------------------------------------------------- Sepia
SEP_FIBERS = f"""<svg {NS} width='300' height='300'><filter id='n' x='0' y='0' width='100%' height='100%'>
<feTurbulence type='fractalNoise' baseFrequency='.55 .035' numOctaves='3' seed='4' stitchTiles='stitch'/>
<feColorMatrix values='0 0 0 0 .38 0 0 0 0 .26 0 0 0 0 .14 0 0 0 .14 0'/></filter><rect width='300' height='300' filter='url(#n)'/></svg>"""


def sep_dust():
    rnd = random.Random(11)
    specks = "".join(
        f"<circle cx='{rnd.randint(4, 396)}' cy='{rnd.randint(4, 596)}' r='{f(rnd.uniform(.5, 1.6))}' fill-opacity='{f(rnd.uniform(.25, .6))}'/>"
        for _ in range(26)
    )
    scratches = (
        "<path d='M92 70 C 93 110, 91 150, 92 196' stroke-width='.6'/>"
        "<path d='M281 330 C 280 360, 282 392, 281 430' stroke-width='.45'/>"
        "<path d='M196 500 C 197 520, 195 540, 196 566' stroke-width='.4'/>"
    )
    return f"<svg {NS} width='400' height='600'><g fill='#3b2a1e'>{specks}</g><g fill='none' stroke='#3b2a1e' stroke-opacity='.35'>{scratches}</g></svg>"


SEP_DUST = sep_dust()


def sep_film():
    perf = "".join(f"<rect x='{x + 4}' y='4' width='9' height='6' rx='1.5'/><rect x='{x + 4}' y='54' width='9' height='6' rx='1.5'/>" for x in range(0, 240, 20))
    frames = (
        "<rect x='8' y='15' width='104' height='34' rx='2' fill='url(#a)'/>"
        "<path d='M8 40 Q 40 28 70 38 T 112 34 V 49 H 8 Z' fill='#6b4a2e' fill-opacity='.55'/>"
        "<circle cx='92' cy='24' r='5' fill='#f6e7c8' fill-opacity='.7'/>"
        "<rect x='128' y='15' width='104' height='34' rx='2' fill='url(#b)'/>"
        "<path d='M150 49 V 30 L 160 22 L 170 30 V 49 Z M184 49 V 34 h 22 V 49 Z' fill='#5a3d26' fill-opacity='.55'/>"
    )
    return (
        f"<svg {NS} width='240' height='64'><defs>"
        "<linearGradient id='a' x2='0' y2='1'><stop offset='0' stop-color='#d9c29a'/><stop offset='1' stop-color='#a5805a'/></linearGradient>"
        "<linearGradient id='b' x2='0' y2='1'><stop offset='0' stop-color='#cdb48c'/><stop offset='1' stop-color='#8f6a46'/></linearGradient></defs>"
        f"<rect width='240' height='64' fill='#2e2016'/><g fill='#efe3cc' fill-opacity='.9'>{perf}</g>{frames}</svg>"
    )


SEP_FILM = sep_film()

SEP_CORNERS = f"""<svg {NS} viewBox='0 0 100 100' preserveAspectRatio='none'><g fill='#3b2a1e' fill-opacity='.85'>
<polygon points='0,0 14,0 0,14'/><polygon points='100,0 86,0 100,14'/><polygon points='0,100 14,100 0,86'/><polygon points='100,100 86,100 100,86'/></g></svg>"""

# ---------------------------------------------------------------- Morgenrot
MR_CLOUDS = f"""<svg {NS} width='640' height='220'><defs><linearGradient id='c' x2='0' y2='1'>
<stop offset='0' stop-color='#fff'/><stop offset='.6' stop-color='#fff4ee'/><stop offset='1' stop-color='#ffc9b0'/></linearGradient>
<filter id='s'><feGaussianBlur stdDeviation='1.2'/></filter></defs>
<g fill='url(#c)' filter='url(#s)' fill-opacity='.85'>
<path d='M40 120 a 26 26 0 0 1 40 -22 a 34 34 0 0 1 62 6 a 22 22 0 0 1 30 20 Z'/>
<path d='M300 70 a 20 20 0 0 1 30 -16 a 28 28 0 0 1 52 4 a 18 18 0 0 1 24 16 Z'/>
<path d='M470 170 a 30 30 0 0 1 46 -24 a 38 38 0 0 1 70 8 a 24 24 0 0 1 34 22 Z'/></g></svg>"""

MR_CLOUDS_FAR = f"""<svg {NS} width='520' height='160'><defs><linearGradient id='c' x2='0' y2='1'>
<stop offset='0' stop-color='#fff' stop-opacity='.9'/><stop offset='1' stop-color='#ffd6c4' stop-opacity='.9'/></linearGradient></defs>
<g fill='url(#c)' fill-opacity='.55'><ellipse cx='90' cy='80' rx='70' ry='9'/><ellipse cx='120' cy='72' rx='40' ry='8'/>
<ellipse cx='360' cy='40' rx='90' ry='7'/><ellipse cx='400' cy='34' rx='46' ry='7'/><ellipse cx='250' cy='130' rx='60' ry='6'/></g></svg>"""

MR_HILLS = f"""<svg {NS} viewBox='0 0 600 120' preserveAspectRatio='none'>
<path d='M0 70 C 80 40, 150 50, 230 66 S 400 40, 480 58 S 570 60, 600 50 V 120 H 0 Z' fill='#d9b8cf' fill-opacity='.75'/>
<path d='M0 92 C 100 70, 210 84, 300 90 S 480 74, 600 84 V 120 H 0 Z' fill='#c39cbb' fill-opacity='.85'/></svg>"""

MR_BIRDS = f"""<svg {NS} viewBox='0 0 80 40'><g fill='none' stroke='#6b3a4a' stroke-opacity='.55' stroke-width='1.6' stroke-linecap='round'>
<path d='M4 16 q 5 -6 10 0 q 5 -6 10 0'/><path d='M30 8 q 4 -5 8 0 q 4 -5 8 0'/><path d='M34 26 q 3.5 -4.5 7 0 q 3.5 -4.5 7 0'/>
<path d='M56 18 q 3 -4 6 0 q 3 -4 6 0'/></g></svg>"""

# ---------------------------------------------------------------- Nebel


def pines(w, h, base, n, hmin, hmax, wmin, wmax, seed, top, bottom, op):
    rnd = random.Random(seed)
    polys = []
    x = -20
    while x < w + 20:
        th = rnd.uniform(hmin, hmax)
        tw = rnd.uniform(wmin, wmax)
        pts = [
            (x - tw / 2, base), (x - tw * .18, base - th * .45), (x - tw * .34, base - th * .45), (x - tw * .1, base - th * .75),
            (x - tw * .22, base - th * .75), (x, base - th), (x + tw * .22, base - th * .75), (x + tw * .1, base - th * .75),
            (x + tw * .34, base - th * .45), (x + tw * .18, base - th * .45), (x + tw / 2, base),
        ]
        polys.append("<polygon points='" + " ".join(f"{f(px)},{f(py)}" for px, py in pts) + "'/>")
        x += rnd.uniform(w / n * .5, w / n * 1.1)
    return (
        f"<svg {NS} viewBox='0 0 {w} {h}' preserveAspectRatio='xMidYMax slice'><defs><linearGradient id='g' gradientUnits='userSpaceOnUse' x1='0' y1='{base - hmax}' x2='0' y2='{h}'>"
        f"<stop offset='0' stop-color='{top}'/><stop offset='1' stop-color='{bottom}'/></linearGradient></defs>"
        f"<g fill='url(#g)' fill-opacity='{op}'>{''.join(polys)}<rect x='0' y='{base - 1}' width='{w}' height='{h - base + 1}'/></g></svg>"
    )


NB_FAR = pines(600, 220, 200, 22, 60, 110, 26, 40, 2, "#b9c6ca", "#e2e8ea", ".8")
NB_MID = pines(600, 200, 186, 16, 70, 130, 30, 48, 5, "#8ea2a6", "#dce3e5", ".85")
NB_NEAR = pines(600, 180, 172, 11, 90, 160, 40, 62, 9, "#5f7477", "#cfd8da", ".92")
NB_PINE_ICON = f"""<svg {NS} viewBox='0 0 12 14'><polygon points='6,0 11,6 8.5,6 12,11 7,11 7,14 5,14 5,11 0,11 3.5,6 1,6' fill='#5f7477'/></svg>"""

# ---------------------------------------------------------------- Zen


def zen_garden():
    rings1 = "".join(f"<circle cx='300' cy='150' r='{r}'/>" for r in range(28, 80, 9))
    rings2 = "".join(f"<circle cx='88' cy='196' r='{r}'/>" for r in range(22, 56, 8))
    moss = "".join(
        f"<circle cx='{f(60 + 40 * math.cos(a) * random.Random(i).uniform(.4, 1))}' cy='{f(214 + 18 * math.sin(a) * random.Random(i + 9).uniform(.3, 1))}' r='{f(random.Random(i + 3).uniform(1.5, 3.4))}'/>"
        for i, a in enumerate([k * .37 for k in range(34)])
    )
    return f"""<svg {NS} viewBox='0 0 400 260' preserveAspectRatio='xMidYMax slice'><defs>
<pattern id='r' width='40' height='10' patternUnits='userSpaceOnUse'><rect width='40' height='10' fill='#e8e8e3'/>
<path d='M0 8 H40' stroke='#d2d2ca' stroke-width='1.4'/><path d='M0 9.3 H40' stroke='#f8f8f4' stroke-width='.7'/></pattern>
<radialGradient id='s' cx='.38' cy='.3' r='.8'><stop offset='0' stop-color='#a3a39c'/><stop offset='.6' stop-color='#6c6c66'/><stop offset='1' stop-color='#4b4b46'/></radialGradient></defs>
<rect width='400' height='260' fill='url(#r)'/>
<circle cx='300' cy='150' r='84' fill='#e8e8e3'/><circle cx='88' cy='196' r='60' fill='#e8e8e3'/>
<g fill='none' stroke='#d2d2ca' stroke-width='1.4'>{rings1}{rings2}</g>
<g fill='none' stroke='#f8f8f4' stroke-width='.7' transform='translate(0 1.2)'>{rings1}{rings2}</g>
<g fill='#768a52' fill-opacity='.85'>{moss}</g>
<ellipse cx='304' cy='160' rx='24' ry='8' fill='#3c3e38' fill-opacity='.22'/><ellipse cx='300' cy='150' rx='21' ry='14' fill='url(#s)'/>
<ellipse cx='292' cy='145' rx='7' ry='3.5' fill='#fff' fill-opacity='.25'/>
<ellipse cx='92' cy='204' rx='17' ry='6' fill='#3c3e38' fill-opacity='.22'/><ellipse cx='88' cy='196' rx='15' ry='10' fill='url(#s)'/>
<ellipse cx='83' cy='192' rx='5' ry='2.5' fill='#fff' fill-opacity='.25'/></svg>"""


ZEN_GARDEN = zen_garden()

ZEN_BAMBOO = f"""<svg {NS} viewBox='0 0 300 300'><filter id='b' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='3.2'/></filter>
<g filter='url(#b)' fill='#3f3a33' fill-opacity='.13'><rect x='-10' y='-10' width='9' height='252' rx='4.5' transform='rotate(-14)'/>
<path d='M40 30 q 50 -6 90 14 q -50 4 -90 -14 Z'/><path d='M52 70 q 40 10 70 40 q -44 -12 -70 -40 Z'/><path d='M36 110 q 60 0 100 24 q -56 0 -100 -24 Z'/>
<path d='M60 160 q 36 18 52 52 q -38 -22 -52 -52 Z'/><path d='M20 200 q 50 6 86 32 q -50 -8 -86 -32 Z'/></g></svg>"""

ZEN_LEAF = f"""<svg {NS} viewBox='-12 -12 24 24'><path d='M0 -11 L2.4 -5 L7 -8 L5.6 -2.6 L11 -2 L6.4 1.6 L8 6 L2.2 4.6 L0.8 10 L-0.8 10 L-2.2 4.6 L-8 6 L-6.4 1.6 L-11 -2 L-5.6 -2.6 L-7 -8 L-2.4 -5 Z' fill='#c8553d'/>
<path d='M0 -9 V 10' stroke='#8f3426' stroke-width='.7'/></svg>"""

# ---------------------------------------------------------------- Blaupause


def gear_path(cx, cy, n, ro, ri, tw=0.26):
    step = 2 * math.pi / n
    pts = []
    for i in range(n):
        a = i * step
        w = step * tw
        for ang, r in ((a - w * 1.25, ri), (a - w * .75, ro), (a + w * .75, ro), (a + w * 1.25, ri)):
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + " Z"


def bp_gear():
    spokes = "".join(
        f"<path d='M{f(120 + 26 * math.cos(a))} {f(120 + 26 * math.sin(a))} L{f(120 + 60 * math.cos(a))} {f(120 + 60 * math.sin(a))}'/>"
        for a in [k * 2 * math.pi / 5 for k in range(5)]
    )
    return f"""<svg {NS} viewBox='0 0 240 240'><g fill='none' stroke='#eaf2ff' stroke-opacity='.3' stroke-width='1.4'>
<path d='{gear_path(120, 120, 18, 100, 88)}'/><circle cx='120' cy='120' r='66'/><circle cx='120' cy='120' r='22'/><circle cx='120' cy='120' r='9'/>{spokes}</g>
<g fill='none' stroke='#eaf2ff' stroke-opacity='.22' stroke-width='.8' stroke-dasharray='8 3 2 3'><circle cx='120' cy='120' r='94'/>
<path d='M120 2 V238 M2 120 H238'/></g></svg>"""


BP_GEAR = bp_gear()

BP_CUBE = f"""<svg {NS} viewBox='0 0 160 160'><g fill='none' stroke='#eaf2ff' stroke-opacity='.5' stroke-width='1.2' stroke-linejoin='round'>
<path d='M80 30 L130 56 L80 82 L30 56 Z M30 56 V112 L80 138 V82 M130 56 V112 L80 138'/></g>
<g fill='none' stroke='#eaf2ff' stroke-opacity='.35' stroke-width='1' stroke-dasharray='4 3'><path d='M80 30 V86 M30 112 L80 86 L130 112'/></g>
<g stroke='#eaf2ff' stroke-opacity='.45' stroke-width='.8' fill='none'><path d='M22 60 V116 M18 60 H26 M18 116 H26'/><path d='M22 60 l-2.5 6 h5 Z M22 116 l-2.5 -6 h5 Z' fill='#eaf2ff' fill-opacity='.45'/>
<path d='M30 150 L80 150 M30 146 V154 M80 146 V154'/></g>
<g font-family='ui-monospace,Menlo,monospace' font-size='8' fill='#eaf2ff' fill-opacity='.55'><text x='4' y='92'>56</text><text x='48' y='158'>50</text></g></svg>"""

BP_TITLEBLOCK = f"""<svg {NS} viewBox='0 0 220 84'><g fill='none' stroke='#eaf2ff' stroke-opacity='.5' stroke-width='1'>
<rect x='1' y='1' width='218' height='82'/><path d='M1 30 H219 M1 56 H219 M120 30 V83 M170 56 V83'/></g>
<g font-family='ui-monospace,Menlo,monospace' fill='#eaf2ff' fill-opacity='.62' font-size='10'>
<text x='10' y='21' font-size='13' letter-spacing='2'>DRIVE POOL</text><text x='10' y='47'>SPEICHER-PLAN</text><text x='128' y='47'>NR. 001</text>
<text x='10' y='73'>MASSSTAB 1:1</text><text x='128' y='73'>BLATT</text><text x='178' y='73'>1/1</text></g></svg>"""

BP_CROSS = f"""<svg {NS} viewBox='0 0 44 44'><g fill='none' stroke='#eaf2ff' stroke-opacity='.75' stroke-width='1'>
<circle cx='22' cy='22' r='7'/><path d='M22 2 V16 M22 28 V42 M2 22 H16 M28 22 H42'/></g><circle cx='22' cy='22' r='1.3' fill='#eaf2ff'/></svg>"""

BP_DIM = f"""<svg {NS} viewBox='0 0 150 10'><g stroke='#eaf2ff' stroke-opacity='.6' stroke-width='1' fill='none'>
<path d='M1 1 V9 M149 1 V9 M1 5 H149'/></g><g fill='#eaf2ff' fill-opacity='.6'><path d='M1 5 L8 2.6 V7.4 Z M149 5 L142 2.6 V7.4 Z'/></g></svg>"""

BP_MARK = f"""<svg {NS} viewBox='0 0 12 12'><g fill='none' stroke='#9cc3f5' stroke-width='1.2'><circle cx='6' cy='6' r='3.6'/><path d='M6 0 V12 M0 6 H12'/></g></svg>"""

# ---------------------------------------------------------------- Kreide
CHALK_FILTER = """<filter id='c' x='-5%' y='-5%' width='110%' height='110%'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='1' seed='3' result='n'/>
<feColorMatrix in='n' type='matrix' values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 -2.2 1.7' result='h'/><feComposite in='SourceGraphic' in2='h' operator='in'/></filter>"""

CHALK_FONT = "Chalkboard SE, Marker Felt, Comic Sans MS, cursive"

KR_DOODLES = f"""<svg {NS} viewBox='0 0 390 844' preserveAspectRatio='xMidYMid slice'><defs>{CHALK_FILTER}</defs>
<g filter='url(#c)' fill='#f4f1e8' fill-opacity='.11' font-family='{CHALK_FONT}'>
<text x='238' y='176' font-size='26' transform='rotate(-6 238 176)'>E = mc²</text>
<text x='18' y='452' font-size='19' transform='rotate(4 18 452)'>a² + b² = c²</text>
<text x='34' y='786' font-size='18' transform='rotate(-3 34 786)'>π ≈ 3,14</text>
<text x='268' y='726' font-size='16' transform='rotate(5 268 726)'>√2 · x</text></g>
<g filter='url(#c)' fill='none' stroke='#f4f1e8' stroke-opacity='.12' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'>
<circle cx='62' cy='262' r='14'/><path d='M62 238 V 230 M62 286 V 294 M38 262 H 30 M86 262 H 94 M45 245 L 40 240 M79 279 L 84 284 M79 245 L 84 240 M45 279 L 40 284'/>
<path d='M258 600 L 338 600 L 258 540 Z M258 588 H 270 V 600'/><path d='M300 612 q 6 -2 10 2'/>
<path d='M150 690 C 175 672, 200 668, 228 672 M218 664 L 228 672 L 218 680'/>
<path d='M330 318 l 5 12 l 13 1 l -10 8 l 4 13 l -12 -7 l -11 7 l 4 -13 l -10 -8 l 13 -1 Z'/>
<path d='M200 400 V 470 H 290 M200 470 Q 230 380 280 410'/></g></svg>"""

KR_UNDERLINE = f"""<svg {NS} viewBox='0 0 130 12'><defs>{CHALK_FILTER}</defs><path d='M3 8 C 25 3, 45 10, 66 6 S 108 3, 127 7' fill='none' stroke='#f6d776' stroke-width='3' stroke-linecap='round' filter='url(#c)'/></svg>"""


def kr_outline(color):
    return f"""<svg {NS} viewBox='0 0 200 130' preserveAspectRatio='none'><defs>{CHALK_FILTER}
<filter id='w'><feTurbulence type='fractalNoise' baseFrequency='.05' numOctaves='2' seed='7'/><feDisplacementMap in='SourceGraphic' scale='2.6'/></filter></defs>
<g filter='url(#c)'><rect x='4' y='4' width='192' height='122' rx='14' fill='none' stroke='{color}' stroke-width='2.4' vector-effect='non-scaling-stroke' filter='url(#w)'/></g></svg>"""


KR_OUT_WHITE = kr_outline("#f4f1e8")
KR_OUT_YELLOW = kr_outline("#f6d776")
KR_OUT_PEACH = kr_outline("#f6c4a0")


def kr_doodle(path, color):
    return f"""<svg {NS} viewBox='0 0 40 40'><defs>{CHALK_FILTER}</defs><path d='{path}' fill='none' stroke='{color}' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round' filter='url(#c)'/></svg>"""


KR_STAR = kr_doodle("M20 4 l 4.5 10 l 11 1 l -8.5 7.5 l 2.8 11 l -9.8 -6 l -9.8 6 l 2.8 -11 l -8.5 -7.5 l 11 -1 Z", "#f4f1e8")
KR_HEART = kr_doodle("M20 33 C 6 23, 4 14, 10 9 C 15 5, 19 9, 20 12 C 21 9, 25 5, 30 9 C 36 14, 34 23, 20 33 Z", "#f6d776")
KR_SPARK = kr_doodle("M20 4 V 36 M4 20 H 36 M9 9 L 31 31 M31 9 L 9 31", "#f6c4a0")
KR_CHECK = f"""<svg {NS} viewBox='0 0 14 14'><path d='M2 7.5 L5.5 11 L12 3' fill='none' stroke='#f6d776' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'/></svg>"""


def dust_tile(w, h, n, seed, color, rmin, rmax, omin, omax):
    rnd = random.Random(seed)
    dots = "".join(
        f"<circle cx='{f(rnd.uniform(0, w))}' cy='{f(rnd.uniform(0, h))}' r='{f(rnd.uniform(rmin, rmax))}' fill-opacity='{f(rnd.uniform(omin, omax))}'/>"
        for _ in range(n)
    )
    return f"<svg {NS} width='{w}' height='{h}'><g fill='{color}'>{dots}</g></svg>"


KR_DUST = dust_tile(300, 400, 22, 5, "#f4f1e8", .6, 1.5, .25, .6)

# ---------------------------------------------------------------- Kerze
CANDLE = f"""<svg {NS} viewBox='0 0 80 220'><defs><linearGradient id='w' x1='0' x2='1'>
<stop offset='0' stop-color='#cdb68e'/><stop offset='.35' stop-color='#fff2d6'/><stop offset='.7' stop-color='#f0dcb4'/><stop offset='1' stop-color='#a88d62'/></linearGradient>
<linearGradient id='t' x2='0' y2='1'><stop offset='0' stop-color='#ffd98a' stop-opacity='.9'/><stop offset='1' stop-color='#ffd98a' stop-opacity='0'/></linearGradient></defs>
<path d='M10 40 Q10 30 22 30 L58 30 Q70 30 70 40 L70 220 L10 220 Z' fill='url(#w)'/>
<rect x='10' y='30' width='60' height='90' fill='url(#t)' fill-opacity='.55'/>
<path d='M10 40 Q22 34 40 36 Q58 34 70 40 L70 54 Q67 62 64 52 Q61 76 57 54 L51 46 Q46 68 40 48 Q32 44 28 50 Q24 66 19 48 L10 54 Z' fill='#fff8e6' fill-opacity='.9'/>
<path d='M40 34 Q41 25 39 17' stroke='#2b1d14' stroke-width='2.2' fill='none' stroke-linecap='round'/></svg>"""

FLAME = f"""<svg {NS} viewBox='0 0 40 80'><defs><radialGradient id='f' cx='.5' cy='.76' r='.64'>
<stop offset='0' stop-color='#fff'/><stop offset='.22' stop-color='#fff6c8'/><stop offset='.5' stop-color='#ffd045'/><stop offset='.82' stop-color='#ff9a1e' stop-opacity='.8'/><stop offset='1' stop-color='#ff6a00' stop-opacity='0'/></radialGradient></defs>
<path d='M20 2 C 27 22, 36 38, 34 54 C 32 70, 26 78, 20 78 C 14 78, 8 70, 6 54 C 4 38, 13 22, 20 2 Z' fill='url(#f)'/>
<ellipse cx='20' cy='66' rx='4.2' ry='7.5' fill='#5a7bff' fill-opacity='.35'/></svg>"""


def bokeh_tile(w, h, n, seed, colors, rmin, rmax):
    rnd = random.Random(seed)
    grads = "".join(
        f"<radialGradient id='g{i}'><stop offset='0' stop-color='{c}' stop-opacity='.9'/><stop offset='.6' stop-color='{c}' stop-opacity='.45'/><stop offset='1' stop-color='{c}' stop-opacity='0'/></radialGradient>"
        for i, c in enumerate(colors)
    )
    dots = "".join(
        f"<circle cx='{f(rnd.uniform(0, w))}' cy='{f(rnd.uniform(0, h))}' r='{f(rnd.uniform(rmin, rmax))}' fill='url(#g{rnd.randrange(len(colors))})' fill-opacity='{f(rnd.uniform(.35, .9))}'/>"
        for _ in range(n)
    )
    return f"<svg {NS} width='{w}' height='{h}'><defs>{grads}</defs>{dots}</svg>"


KZ_BOKEH = bokeh_tile(380, 520, 11, 7, ["#ffd27a", "#ffb84d", "#fff0c2"], 4, 18)
KZ_FLAME_ICON = f"""<svg {NS} viewBox='0 0 12 16'><defs><radialGradient id='f' cx='.5' cy='.75' r='.7'><stop offset='0' stop-color='#fff'/><stop offset='.4' stop-color='#ffd045'/><stop offset='1' stop-color='#ff8a1e'/></radialGradient></defs>
<path d='M6 0 C 8 4, 11 7, 11 10.5 C 11 13.5, 8.8 16, 6 16 C 3.2 16, 1 13.5, 1 10.5 C 1 7, 4 4, 6 0 Z' fill='url(#f)'/></svg>"""

# ---------------------------------------------------------------- Glut


def lava():
    rnd = random.Random(21)
    w, h, cols, rows = 600, 190, 9, 4
    pts = []
    for r in range(rows + 1):
        row = []
        t = r / rows
        y = h * (t ** 1.4)
        for c in range(cols + 1):
            x = c * w / cols
            if 0 < c < cols:
                x += rnd.uniform(-.38, .38) * w / cols
            yy = y
            if 0 < r < rows:
                yy += rnd.uniform(-.28, .28) * h / rows * (0.4 + t)
            row.append((x, yy))
        pts.append(row)
    polys = []
    for r in range(rows):
        gap = 0.93 + 0.025 * r / rows
        for c in range(cols):
            quad = [pts[r][c], pts[r][c + 1], pts[r + 1][c + 1], pts[r + 1][c]]
            pieces = [quad]
            if rnd.random() < 0.45:
                pieces = [[quad[0], quad[1], quad[2]], [quad[0], quad[2], quad[3]]] if rnd.random() < .5 else [[quad[0], quad[1], quad[3]], [quad[1], quad[2], quad[3]]]
            for poly in pieces:
                cx = sum(p[0] for p in poly) / len(poly)
                cy = sum(p[1] for p in poly) / len(poly)
                shrunk = [(cx + (px - cx) * gap, cy + (py - cy) * gap) for px, py in poly]
                polys.append(f"<polygon points='{' '.join(f'{f(px)},{f(py)}' for px, py in shrunk)}' fill='url(#k)'/>")
    return f"""<svg {NS} viewBox='0 0 {w} {h}' preserveAspectRatio='none'><defs>
<linearGradient id='l' x2='0' y2='1'><stop offset='0' stop-color='#ff3a14'/><stop offset='.55' stop-color='#ff6a1e'/><stop offset='1' stop-color='#ffc35a'/></linearGradient>
<radialGradient id='k' cx='.5' cy='.45' r='.72'><stop offset='0' stop-color='#120807'/><stop offset='.62' stop-color='#1d0c09'/><stop offset='1' stop-color='#5a1a0a'/></radialGradient></defs>
<rect width='{w}' height='{h}' fill='url(#l)'/>{''.join(polys)}</svg>"""


GL_LAVA = lava()
GL_EMBERS = (
    f"<svg {NS} width='260' height='420'><defs><radialGradient id='e'><stop offset='0' stop-color='#fff3c4'/><stop offset='.35' stop-color='#ffb347'/>"
    "<stop offset='.7' stop-color='#ff4a1c' stop-opacity='.6'/><stop offset='1' stop-color='#ff4a1c' stop-opacity='0'/></radialGradient></defs>"
    + "".join(
        f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(r)}' fill='url(#e)'/>"
        for x, y, r in [(random.Random(i).uniform(0, 260), random.Random(i + 50).uniform(0, 420), random.Random(i + 99).uniform(1.6, 4)) for i in range(16)]
    )
    + "</svg>"
)
GL_SMOKE = f"""<svg {NS} width='700' height='260'><filter id='b' x='-20%' y='-40%' width='140%' height='180%'><feGaussianBlur stdDeviation='14'/></filter>
<g filter='url(#b)' fill='#3a2a26' fill-opacity='.5'><ellipse cx='120' cy='90' rx='130' ry='36'/><ellipse cx='380' cy='60' rx='160' ry='30'/><ellipse cx='600' cy='120' rx='120' ry='34'/></g></svg>"""
GL_CRACKS = f"""<svg {NS} viewBox='0 0 140 140'><defs><filter id='g' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='2.4'/></filter></defs>
<g fill='none' stroke-linecap='round' stroke-linejoin='round'>
<g stroke='#ff6a2a' stroke-width='5' stroke-opacity='.7' filter='url(#g)'><path d='M140 18 L104 40 L92 70 L60 84 L46 120 M104 40 L118 76 L140 90 M92 70 L70 58 L54 30'/></g>
<g stroke='#ffd27a' stroke-width='1.6'><path d='M140 18 L104 40 L92 70 L60 84 L46 120 M104 40 L118 76 L140 90 M92 70 L70 58 L54 30'/></g></g></svg>"""
GL_EMBER_ICON = f"""<svg {NS} viewBox='0 0 12 12'><defs><radialGradient id='e'><stop offset='0' stop-color='#fff3c4'/><stop offset='.5' stop-color='#ff7a2a'/><stop offset='1' stop-color='#c21807'/></radialGradient></defs>
<path d='M6 0 L12 6 L6 12 L0 6 Z' fill='url(#e)'/></svg>"""

# ---------------------------------------------------------------- Regen


def rain_tile(w, h, n, seed, lmin, lmax, omin, omax, width):
    rnd = random.Random(seed)
    lines = "".join(
        f"<path d='M{f(x)} {f(y)} v{f(rnd.uniform(lmin, lmax))}' stroke-opacity='{f(rnd.uniform(omin, omax))}'/>"
        for x, y in [(rnd.uniform(0, w), rnd.uniform(0, h)) for _ in range(n)]
    )
    return (
        f"<svg {NS} width='{w}' height='{h}'><g stroke='#cfe3ff' stroke-width='{width}' stroke-linecap='round'>{lines}</g></svg>"
    )


RG_RAIN = rain_tile(220, 320, 16, 3, 24, 56, .35, .75, 1.3)
RG_RAIN_FINE = rain_tile(180, 260, 18, 8, 12, 30, .2, .5, .9)


def drops_tile(w, h, n, seed, rmin, rmax):
    rnd = random.Random(seed)
    drops = "".join(
        f"<circle cx='{f(rnd.uniform(0, w))}' cy='{f(rnd.uniform(0, h))}' r='{f(rnd.uniform(rmin, rmax))}' fill='url(#d)'/>"
        for _ in range(n)
    )
    return (
        f"<svg {NS} width='{w}' height='{h}'><defs><radialGradient id='d' cx='.38' cy='.32' r='.7'>"
        "<stop offset='0' stop-color='#fff' stop-opacity='.55'/><stop offset='.3' stop-color='#fff' stop-opacity='.08'/>"
        "<stop offset='.78' stop-color='#071222' stop-opacity='.3'/><stop offset='1' stop-color='#cfe3ff' stop-opacity='.45'/></radialGradient></defs>"
        f"{drops}</svg>"
    )


RG_DROPS = drops_tile(260, 260, 26, 4, 1.2, 4.6)
RG_DROPS_CARD = drops_tile(160, 140, 14, 12, 1.2, 3.6)
RG_TRAILS = f"""<svg {NS} width='300' height='900'><defs><linearGradient id='t' x2='0' y2='1'><stop offset='0' stop-color='#cfe3ff' stop-opacity='0'/><stop offset='1' stop-color='#cfe3ff' stop-opacity='.35'/></linearGradient>
<radialGradient id='d' cx='.38' cy='.32' r='.7'><stop offset='0' stop-color='#fff' stop-opacity='.7'/><stop offset='.4' stop-color='#fff' stop-opacity='.1'/><stop offset='1' stop-color='#cfe3ff' stop-opacity='.5'/></radialGradient></defs>
<g stroke='url(#t)' stroke-width='2.2' stroke-linecap='round' fill='none'><path d='M60 120 C 61 200, 58 280, 60 360'/><path d='M210 520 C 212 600, 209 680, 211 760'/></g>
<circle cx='60' cy='364' r='4.2' fill='url(#d)'/><circle cx='211' cy='764' r='4.6' fill='url(#d)'/></svg>"""
RG_DROP_ICON = f"""<svg {NS} viewBox='0 0 10 14'><path d='M5 0 C 7 4, 10 7, 10 9.5 C 10 12, 7.8 14, 5 14 C 2.2 14, 0 12, 0 9.5 C 0 7, 3 4, 5 0 Z' fill='#8fc2ff'/></svg>"""

# ---------------------------------------------------------------- Espresso
ES_CUP = f"""<svg {NS} viewBox='0 0 260 150'><defs>
<linearGradient id='p' x1='0' x2='1'><stop offset='0' stop-color='#cdbba0'/><stop offset='.35' stop-color='#fbf3e4'/><stop offset='.75' stop-color='#efe2cc'/><stop offset='1' stop-color='#b9a586'/></linearGradient>
<radialGradient id='c' cx='.5' cy='.5' r='.6'><stop offset='0' stop-color='#6b3e22'/><stop offset='.7' stop-color='#a8723f'/><stop offset='1' stop-color='#d9a66a'/></radialGradient></defs>
<ellipse cx='130' cy='132' rx='118' ry='16' fill='#000' fill-opacity='.35'/>
<ellipse cx='130' cy='124' rx='112' ry='20' fill='url(#p)'/><ellipse cx='130' cy='121' rx='80' ry='12' fill='#d9c7aa' fill-opacity='.7'/>
<path d='M70 46 Q 70 118, 130 122 Q 190 118, 190 46 Z' fill='url(#p)'/>
<path d='M188 58 C 228 52, 230 98, 184 98' fill='none' stroke='url(#p)' stroke-width='11'/>
<ellipse cx='130' cy='46' rx='60' ry='13' fill='#efe2cc'/><ellipse cx='130' cy='47' rx='55' ry='10.5' fill='url(#c)'/>
<path d='M118 45 C 112 40, 120 36, 130 42 C 140 36, 148 40, 142 45 C 138 49, 132 51, 130 52 C 128 51, 122 49, 118 45 Z' fill='#f6e7cf' fill-opacity='.85'/></svg>"""

ES_STEAM = f"""<svg {NS} viewBox='0 0 120 160'><filter id='b' x='-50%' y='-20%' width='200%' height='140%'><feGaussianBlur stdDeviation='2.6'/></filter>
<g filter='url(#b)' fill='none' stroke='#fff4e4' stroke-opacity='.5' stroke-width='6' stroke-linecap='round'>
<path d='M40 150 C 26 120, 56 100, 40 70 S 46 30, 38 8'/><path d='M78 150 C 92 122, 66 98, 82 66 S 76 28, 86 6'/></g></svg>"""

ES_BEANS = (
    f"<svg {NS} width='420' height='520'><defs><g id='b'><ellipse rx='9' ry='12.5' fill='#3b2418'/><path d='M-1.5 -11 C 4 -5, -5 4, 1 11' stroke='#1a0f09' stroke-width='1.6' fill='none'/></g></defs>"
    + "".join(f"<use href='#b' transform='translate({x} {y}) rotate({r})' opacity='.55'/>" for x, y, r in [(60, 70, 20), (300, 140, -35), (180, 330, 60), (380, 420, 10), (40, 460, -20)])
    + "</svg>"
)
ES_STAIN = f"""<svg {NS} viewBox='0 0 200 200'><g fill='none' stroke='#b0743f'><circle cx='100' cy='100' r='80' stroke-width='5' stroke-opacity='.2' stroke-dasharray='380 40 70 30'/>
<circle cx='102' cy='98' r='76' stroke-width='1.6' stroke-opacity='.14'/></g></svg>"""
ES_LATTE = f"""<svg {NS} viewBox='0 0 100 100'><g fill='none' stroke='#f6e7cf' stroke-linecap='round'>
<path d='M50 84 C 22 64, 14 44, 26 30 C 36 20, 46 26, 50 34 C 54 26, 64 20, 74 30 C 86 44, 78 64, 50 84 Z' stroke-width='3' stroke-opacity='.5'/>
<path d='M50 72 C 32 58, 28 46, 35 38 C 41 33, 47 36, 50 42 C 53 36, 59 33, 65 38 C 72 46, 68 58, 50 72 Z' stroke-width='2.4' stroke-opacity='.38'/>
<path d='M50 60 C 42 53, 40 47, 44 44 C 47 42, 49 44, 50 47 C 51 44, 53 42, 56 44 C 60 47, 58 53, 50 60 Z' stroke-width='2' stroke-opacity='.3'/>
<path d='M50 86 V 16' stroke-width='1.6' stroke-opacity='.35'/></g></svg>"""
ES_BEAN_ICON = f"""<svg {NS} viewBox='0 0 10 13'><ellipse cx='5' cy='6.5' rx='4.6' ry='6.2' fill='#c8925e'/><path d='M4.2 1 C 7 4, 2.4 8, 5.6 12' stroke='#3b2418' stroke-width='1.1' fill='none'/></svg>"""

# ---------------------------------------------------------------- Kupfer


def gear_svg(n, ro, ri, size, stroke, fill, spokes=5, hub=.22):
    c = size / 2
    sp = "".join(
        f"<path d='M{f(c + ri * hub * math.cos(a))} {f(c + ri * hub * math.sin(a))} L{f(c + ri * .7 * math.cos(a))} {f(c + ri * .7 * math.sin(a))}'/>"
        for a in [k * 2 * math.pi / spokes for k in range(spokes)]
    )
    return f"""<svg {NS} viewBox='0 0 {size} {size}'><defs><linearGradient id='m' x1='0' y1='0' x2='1' y2='1'>
<stop offset='0' stop-color='{stroke}' stop-opacity='.9'/><stop offset='.5' stop-color='{stroke}' stop-opacity='.35'/><stop offset='1' stop-color='{stroke}' stop-opacity='.75'/></linearGradient></defs>
<g fill='{fill}' stroke='url(#m)' stroke-width='2'><path d='{gear_path(c, c, n, ro, ri)}'/></g>
<g fill='none' stroke='url(#m)' stroke-width='2'><circle cx='{c}' cy='{c}' r='{f(ri * .78)}'/><circle cx='{c}' cy='{c}' r='{f(ri * hub)}'/></g>
<g stroke='url(#m)' stroke-width='5' stroke-linecap='round'>{sp}</g><circle cx='{c}' cy='{c}' r='{f(ri * .1)}' fill='{stroke}' fill-opacity='.7'/></svg>"""


KU_GEAR_BIG = gear_svg(24, 118, 104, 240, "#e08e5e", "rgba(224,142,94,.07)", spokes=6)
KU_GEAR_MID = gear_svg(14, 70, 58, 144, "#e6c07a", "rgba(230,192,122,.07)", spokes=5)
KU_GEAR_SMALL = gear_svg(10, 46, 36, 96, "#e08e5e", "rgba(224,142,94,.08)", spokes=4)
KU_PLATE = f"""<svg {NS} width='120' height='46'><defs><linearGradient id='p' x2='0' y2='1'><stop offset='0' stop-color='#4a3f39'/><stop offset='.1' stop-color='#2f2825'/><stop offset='1' stop-color='#221d1b'/></linearGradient>
<radialGradient id='r' cx='.35' cy='.3' r='.75'><stop offset='0' stop-color='#f6c9a6'/><stop offset='.5' stop-color='#c9733f'/><stop offset='1' stop-color='#5e2c14'/></radialGradient></defs>
<rect width='120' height='46' fill='url(#p)'/><path d='M0 1 H120' stroke='#e08e5e' stroke-opacity='.45'/><circle cx='30' cy='23' r='4.2' fill='url(#r)'/><circle cx='90' cy='23' r='4.2' fill='url(#r)'/></svg>"""
KU_BOLT = f"""<svg {NS} viewBox='0 0 12 12'><defs><linearGradient id='b' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f6d8a0'/><stop offset='1' stop-color='#a8742e'/></linearGradient></defs>
<polygon points='6,.5 10.8,3.25 10.8,8.75 6,11.5 1.2,8.75 1.2,3.25' fill='url(#b)'/><circle cx='6' cy='6' r='2' fill='#5a3d14' fill-opacity='.6'/></svg>"""


# ---------------------------------------------------------------- Weitere Bedienelemente
ZEN_WASHI = f"""<svg {NS} width='240' height='240'><filter id='n' x='0' y='0' width='100%' height='100%'>
<feTurbulence type='fractalNoise' baseFrequency='.9 .05' numOctaves='3' seed='12' stitchTiles='stitch'/>
<feColorMatrix values='0 0 0 0 .3 0 0 0 0 .31 0 0 0 0 .28 0 0 0 .09 0'/></filter><rect width='240' height='240' filter='url(#n)'/></svg>"""


def kr_shape(shape, color, opacity):
    return f"""<svg {NS} viewBox='0 0 200 130' preserveAspectRatio='none'><defs>{CHALK_FILTER}
<filter id='w'><feTurbulence type='fractalNoise' baseFrequency='.05' numOctaves='2' seed='7'/><feDisplacementMap in='SourceGraphic' scale='2.4'/></filter></defs>
<g filter='url(#c)'>{shape.format(color=color, opacity=opacity)}</g></svg>"""


KR_RECT = "<rect x='4' y='4' width='192' height='122' rx='14' fill='none' stroke='{color}' stroke-opacity='{opacity}' stroke-width='2' vector-effect='non-scaling-stroke' filter='url(#w)'/>"
KR_PILLSHAPE = "<rect x='4' y='6' width='192' height='118' rx='59' fill='none' stroke='{color}' stroke-opacity='{opacity}' stroke-width='2.2' vector-effect='non-scaling-stroke' filter='url(#w)'/>"
KR_OUT_FAINT = kr_shape(KR_RECT, "#f4f1e8", ".55")
KR_PILL_Y = kr_shape(KR_PILLSHAPE, "#f6d776", ".95")
KR_OUT_PILL = kr_shape(KR_PILLSHAPE, "#f4f1e8", ".5")
KR_ROUND = f"""<svg {NS} viewBox='0 0 40 40'><defs>{CHALK_FILTER}
<filter id='w'><feTurbulence type='fractalNoise' baseFrequency='.08' numOctaves='2' seed='4'/><feDisplacementMap in='SourceGraphic' scale='1.6'/></filter></defs>
<g filter='url(#c)'><circle cx='20' cy='20' r='17.5' fill='none' stroke='#f4f1e8' stroke-opacity='.6' stroke-width='1.8' filter='url(#w)'/></g></svg>"""
