# Erzeugt public/icons/designs/<design>.svg – das Logo „Ein Tropfen fällt in den Pool“ im Stil jedes Designs.
# Erscheint beim Einloggen, beim Entsperren und beim Start (das Symbol auf dem Home-Bildschirm bleibt gleich).
# Aufruf im Projektordner: python3 scripts/designs/icons.py
import math
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "public/icons/designs"

DROP = "M512 170C512 170 384 344 384 458A128 128 0 0 0 640 458C640 344 512 170 512 170Z"


def stops(cols):
    k = len(cols) - 1
    return "".join(f'<stop offset="{i / k:.2f}" stop-color="{c}"/>' for i, c in enumerate(cols))


def icon(bg, pool, ring, inner, drop, edge, back="", mid="", front="", glare="#ffffff", rings=True, drop_shape=DROP, shine=True):
    """bg/drop: Farbverläufe (Listen), pool: Schein im Wasser, ring: äussere Wellen, inner: innerster Ring."""
    ring_svg = ""
    if rings:
        ring_svg = (
            f'<ellipse cx="512" cy="724" rx="410" ry="150" fill="url(#pool)"/>'
            f'<ellipse cx="512" cy="724" rx="340" ry="116" fill="none" stroke="{ring}" stroke-width="18" opacity=".45"/>'
            f'<ellipse cx="512" cy="724" rx="236" ry="80" fill="none" stroke="{ring}" stroke-width="24" opacity=".8"/>'
            f'<ellipse cx="512" cy="724" rx="134" ry="44" fill="none" stroke="{inner}" stroke-width="40" opacity=".5" filter="url(#glow)"/>'
            f'<ellipse cx="512" cy="724" rx="134" ry="44" fill="none" stroke="{inner}" stroke-width="28"/>'
        )
    shine_svg = (
        f'<path d="M448 440C448 398 468 356 490 324" fill="none" stroke="{glare}" stroke-width="20" stroke-linecap="round" opacity=".9"/>'
        f'<circle cx="584" cy="504" r="11" fill="{glare}" opacity=".85"/>'
        if shine
        else ""
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
        "<defs>"
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">{stops(bg)}</linearGradient>'
        f'<radialGradient id="pool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{pool}" stop-opacity=".55"/><stop offset="1" stop-color="{pool}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="drop" x1=".3" y1="0" x2=".6" y2="1">{stops(drop)}</linearGradient>'
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>'
        '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>'
        "</defs>"
        '<rect width="1024" height="1024" fill="url(#bg)"/>'
        f"{back}{ring_svg}{mid}"
        f'<path d="{drop_shape}" fill="{drop[-1]}" opacity=".35" filter="url(#glow)"/>'
        f'<path d="{drop_shape}" fill="url(#drop)"/>'
        f'<path d="{drop_shape}" fill="none" stroke="{edge}" stroke-width="8" opacity=".85"/>'
        f"{shine_svg}{front}</svg>"
    )


# ------------------------------------------------------------------ kleine Motive
def stars(seed, n=40, area=(0, 0, 1024, 560), col="#fff", rmax=5):
    r = random.Random(seed)
    x0, y0, x1, y1 = area
    return "".join(f'<circle cx="{r.uniform(x0, x1):.0f}" cy="{r.uniform(y0, y1):.0f}" r="{r.uniform(1.5, rmax):.1f}" fill="{col}" opacity="{r.uniform(.4, 1):.2f}"/>' for _ in range(n))


def petals(cx, cy, r, col, n=5, center="#ffd34d", rot=0):
    out = "".join(f'<ellipse cx="{cx}" cy="{cy - r * .55:.0f}" rx="{r * .38:.0f}" ry="{r * .55:.0f}" fill="{col}" transform="rotate({rot + i * 360 / n:.0f} {cx} {cy})"/>' for i in range(n))
    return out + f'<circle cx="{cx}" cy="{cy}" r="{r * .2:.0f}" fill="{center}"/>'


def leaf(x, y, s, rot, col, vein="#ffffff"):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M0 0C-60 -60 -60 -170 0 -240C60 -170 60 -60 0 0Z" fill="{col}"/>'
            f'<path d="M0 -8V-226" stroke="{vein}" stroke-width="6" opacity=".5"/></g>')


def sprig(x, y, s, col="#8a68c2", stem="#6f7f4d"):
    flowers = "".join(f'<ellipse cx="{(-1) ** i * 9}" cy="{-60 - i * 22}" rx="14" ry="11" fill="{col}"/>' for i in range(8))
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0V-230" stroke="{stem}" stroke-width="8"/>{flowers}</g>'


def gear(cx, cy, r, teeth, col):
    pts = []
    for i in range(teeth * 2):
        a = math.pi * i / teeth
        rr = r if i % 2 == 0 else r * .82
        for da in (-.12, .12):
            pts.append(f"{cx + rr * math.cos(a + da * math.pi / teeth * 2):.0f},{cy + rr * math.sin(a + da * math.pi / teeth * 2):.0f}")
    return f'<polygon points="{" ".join(pts)}" fill="{col}"/><circle cx="{cx}" cy="{cy}" r="{r * .35:.0f}" fill="none" stroke="{col}" stroke-width="{r * .1:.0f}"/>'


def fireflies(seed, n=9):
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y = r.uniform(80, 940), r.uniform(560, 960)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="26" fill="#e8ff8a" opacity=".35" filter="url(#glow)"/><circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#f4ffb0"/>'
    return out


# ------------------------------------------------------------------ die Designs
GOLD = "#f3c45a"
ICONS = {}

ICONS["aurora"] = icon(["#132a52", "#0a1634", "#050a1c"], "#4dffd2", "#bff8e8", GOLD, ["#ffffff", "#e8fff6", "#9ff0d4"], "#d8fff1",
                       back='<path d="M-40 300C200 120 420 380 620 200S940 80 1080 180L1080 420C860 330 700 520 480 420S120 300 -40 470Z" fill="#3dffb0" opacity=".35" filter="url(#soft)"/>'
                            '<path d="M-40 200C260 60 520 240 760 110S1000 60 1080 80L1080 250C840 220 620 330 380 250S80 220 -40 320Z" fill="#a35cff" opacity=".35" filter="url(#soft)"/>' + stars(1, 30, (0, 0, 1024, 420)))
ICONS["sunset"] = icon(["#ffb35c", "#f0567a", "#5a2a7a"], "#ffd27a", "#ffe2b0", "#fff1c8", ["#ffffff", "#ffe9b0", "#ffb060"], "#fff0c8",
                       back='<circle cx="512" cy="640" r="300" fill="#ffd46a" opacity=".85"/>' + "".join(f'<rect x="0" y="{560 + i * 34}" width="1024" height="{10 + i * 3}" fill="#f0567a" opacity=".55"/>' for i in range(6)))
ICONS["polar"] = icon(["#f4fbff", "#cfe8f8", "#8fc2e6"], "#bfe6ff", "#ffffff", "#5aa7e0", ["#ffffff", "#eef8ff", "#b8dcf5"], "#7fb8e0", glare="#ffffff",
                      back='<path d="M0 620L160 430L260 520L380 360L520 560L640 420L800 600L900 470L1024 560V700H0Z" fill="#ffffff" opacity=".85"/><path d="M380 360L420 560H300ZM640 420L700 600H580Z" fill="#cfe4f5"/>')
ICONS["neon"] = icon(["#1a0033", "#0a0016", "#000000"], "#ff2bd6", "#28f0ff", "#ff2bd6", ["#ffffff", "#ffb3f2", "#ff2bd6"], "#ff8af0",
                     back="".join(f'<path d="M512 560L{x} 1024" stroke="#ff2bd6" stroke-width="4" opacity=".55"/>' for x in range(-600, 1700, 160))
                          + "".join(f'<path d="M0 {y}H1024" stroke="#28f0ff" stroke-width="4" opacity=".5"/>' for y in (600, 650, 720, 820, 960)))
ICONS["duene"] = icon(["#ffe8b8", "#f0c27a", "#c98a4a"], "#3fe0d0", "#ffffff", "#1fb8a8", ["#ffffff", "#c8fff6", "#3fd8c8"], "#1fa898",
                      back='<circle cx="780" cy="230" r="90" fill="#fff4d0"/><path d="M0 560C200 470 380 600 560 520S900 430 1024 500V1024H0Z" fill="#e8a860" opacity=".7"/>')
ICONS["botanik"] = icon(["#f0f4e8", "#cfe0bc", "#8fb07a"], "#7fd08a", "#ffffff", "#4f9a5a", ["#ffffff", "#e8ffe8", "#a8e0a0"], "#5fa060",
                        back=leaf(190, 760, 2.2, -32, "#5f9a50") + leaf(850, 740, 2.1, 34, "#7ab865") + leaf(300, 420, 1.2, -62, "#8fc47a"))
ICONS["terminal"] = icon(["#0a120a", "#050905", "#000000"], "#33ff66", "#33ff66", "#33ff66", ["#ccffd8", "#66ff8a", "#22cc55"], "#33ff66", glare="#e8ffe8",
                         back="".join(f'<rect x="0" y="{y}" width="1024" height="3" fill="#33ff66" opacity=".08"/>' for y in range(0, 1024, 12))
                              + '<text x="80" y="210" font-family="monospace" font-weight="700" font-size="190" fill="#33ff66" opacity=".85">&gt;_</text>')
ICONS["tiefsee"] = icon(["#0a4a7a", "#022a4a", "#000814"], "#28e0ff", "#8ff0ff", "#28e0ff", ["#e8ffff", "#8ff0ff", "#18b8e0"], "#8ff0ff",
                        back='<path d="M380 0L240 700H330L470 0ZM620 0L560 700H640L700 0Z" fill="#8ff0ff" opacity=".1"/>'
                             + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#8ff0ff" stroke-width="5" opacity=".6"/>' for x, y, r in ((200, 300, 22), (240, 220, 14), (820, 380, 18), (790, 290, 11), (860, 200, 8))))
ICONS["kosmos"] = icon(["#3a1a6a", "#160a3a", "#05020f"], "#b38aff", "#d8c8ff", "#ffd27a", ["#ffffff", "#f0e8ff", "#c8b0ff"], "#e0d0ff",
                       back=stars(3, 60) + '<circle cx="800" cy="250" r="120" fill="#ff9a6a"/><ellipse cx="800" cy="250" rx="220" ry="44" fill="none" stroke="#ffd2a8" stroke-width="16" transform="rotate(-20 800 250)"/>')
ICONS["aquarell"] = icon(["#fffdf8", "#f6f1ea", "#ece4da"], "#7fb8f0", "#7fb8f0", "#f08aa8", ["#e8f4ff", "#a8d0f5", "#5a9ae0"], "#5a9ae0",
                         back='<circle cx="250" cy="280" r="190" fill="#f8b8c8" opacity=".55" filter="url(#soft)"/><circle cx="780" cy="330" r="210" fill="#a8d8f5" opacity=".6" filter="url(#soft)"/><circle cx="560" cy="860" r="240" fill="#c8e8b0" opacity=".5" filter="url(#soft)"/>')
ICONS["origami"] = icon(["#f6f3fa", "#e6e0ef", "#cfc6e0"], "#b8a8e0", "#8f7fc0", "#e07a5a", ["#ffffff", "#ece6f6", "#b8a8e0"], "#8f7fc0", rings=True,
                        back='<path d="M0 0L512 240L1024 0ZM0 0L0 600L512 240Z" fill="#ffffff" opacity=".45"/><path d="M1024 0L1024 600L512 240Z" fill="#8f7fc0" opacity=".12"/>',
                        drop_shape="M512 170L392 400L432 560L592 560L632 400Z", shine=False,
                        front='<path d="M512 170L512 560M392 400L512 470L632 400" stroke="#8f7fc0" stroke-width="6" fill="none" opacity=".6"/><path d="M512 170L392 400L512 470Z" fill="#ffffff" opacity=".5"/>')
ICONS["kirschbluete"] = icon(["#fff5f8", "#ffdce8", "#f5b0c8"], "#ff9ac0", "#ffffff", "#e8608e", ["#ffffff", "#ffe2ee", "#ff9ac0"], "#e8608e",
                             back='<path d="M-20 160C200 200 360 120 520 60" stroke="#6b3a2a" stroke-width="22" fill="none"/>' + petals(220, 200, 80, "#ffb8d0") + petals(420, 110, 60, "#ffc8dc", rot=20) + petals(860, 280, 70, "#ffb8d0", rot=10))
ICONS["sepia"] = icon(["#d8b88a", "#a8804f", "#5a3e22"], "#ffe0a8", "#f6e2c0", "#ffd27a", ["#fff8e8", "#f0d8a8", "#c89a58"], "#f6e2c0",
                      back='<rect x="0" y="70" width="1024" height="90" fill="#2a1a0e" opacity=".75"/>' + "".join(f'<rect x="{x}" y="96" width="44" height="38" rx="6" fill="#d8b88a"/>' for x in range(30, 1024, 90)))
ICONS["morgenrot"] = icon(["#ffd6e0", "#ffc8a8", "#b8d0f0"], "#ffd0a0", "#ffffff", "#ff8a6a", ["#ffffff", "#ffe6d8", "#ffb090"], "#ff9a7a",
                          back="".join(f'<path d="M512 620L{512 + 900 * math.cos(math.radians(a)):.0f} {620 - 900 * math.sin(math.radians(a)):.0f}" stroke="#fff3e0" stroke-width="34" opacity=".45"/>' for a in range(15, 170, 22)) + '<circle cx="512" cy="640" r="170" fill="#ffe8b0"/>')
ICONS["nebel"] = icon(["#e6ebf0", "#c8d2dc", "#9aa8b8"], "#ffffff", "#ffffff", "#7a8a9e", ["#ffffff", "#eef2f6", "#b8c4d2"], "#8a9aae",
                      back='<rect x="-100" y="260" width="1300" height="120" rx="60" fill="#ffffff" opacity=".5" filter="url(#soft)"/><rect x="-100" y="520" width="1300" height="110" rx="55" fill="#ffffff" opacity=".45" filter="url(#soft)"/>',
                      front='<rect x="-100" y="830" width="1300" height="120" rx="60" fill="#ffffff" opacity=".5" filter="url(#soft)"/>')
ICONS["zen"] = icon(["#f0ece4", "#ddd6ca", "#bfb6a6"], "#ffffff", "#a89e8e", "#6c6c66", ["#f8f6f2", "#d8d2c8", "#9a948a"], "#7a746a",
                    back="".join(f'<ellipse cx="512" cy="724" rx="{r}" ry="{r * .36:.0f}" fill="none" stroke="#a89e8e" stroke-width="10" opacity=".5"/>' for r in range(470, 900, 70))
                         + '<ellipse cx="830" cy="260" rx="90" ry="64" fill="#6c6c66"/><ellipse cx="808" cy="240" rx="34" ry="16" fill="#fff" opacity=".3"/>')
ICONS["blaupause"] = icon(["#1f5fae", "#174c8f", "#0f3466"], "#ffffff", "#ffffff", "#ffffff", ["#1f5fae", "#1f5fae", "#1f5fae"], "#ffffff", shine=False,
                          back="".join(f'<path d="M{x} 0V1024" stroke="#ffffff" stroke-width="2" opacity=".18"/><path d="M0 {x}H1024" stroke="#ffffff" stroke-width="2" opacity=".18"/>' for x in range(0, 1024, 64)),
                          front='<path d="M300 170V600M724 170V600" stroke="#fff" stroke-width="3" stroke-dasharray="14 10" opacity=".7"/><path d="M384 640H640M384 625V655M640 625V655" stroke="#fff" stroke-width="5"/><text x="512" y="700" font-family="monospace" font-size="44" fill="#fff" text-anchor="middle">Ø 256</text>')
ICONS["kreide"] = icon(["#2f4a3a", "#243a2e", "#1a2a22"], "#ffffff", "#f4f4ea", "#ffe27a", ["#2f4a3a", "#2f4a3a", "#2f4a3a"], "#f4f4ea", shine=False,
                       back='<path d="M120 900C300 880 500 910 700 890" stroke="#ffffff" stroke-width="12" opacity=".25" stroke-linecap="round"/>',
                       front='<path d="M452 430C452 392 470 356 490 330" fill="none" stroke="#f4f4ea" stroke-width="14" stroke-linecap="round" opacity=".8"/>')
ICONS["kerze"] = icon(["#3a2a18", "#1e140a", "#0a0603"], "#ffb84a", "#ffd88a", "#ffb84a", ["#fff8e0", "#ffd27a", "#ff9a2a"], "#ffe0a0",
                      back='<circle cx="512" cy="420" r="380" fill="#ffb84a" opacity=".22" filter="url(#soft)"/>',
                      drop_shape="M512 170C470 260 400 340 400 450C400 530 450 590 512 590C574 590 624 530 624 450C624 340 554 260 512 170Z")
ICONS["glut"] = icon(["#3a0a04", "#1a0402", "#050100"], "#ff5a1a", "#ff8a3a", "#ffcf5a", ["#fff2c0", "#ffaa3a", "#ff4a10"], "#ffb050",
                     back="".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ff7a2a" opacity=".8"/>' for x, y, r in ((160, 300, 10), (240, 180, 6), (820, 260, 9), (880, 420, 6), (720, 140, 5), (300, 460, 5))))
ICONS["regen"] = icon(["#5a6f8c", "#3a4a64", "#1f2a3c"], "#8fc0ff", "#cfe4ff", "#8fc0ff", ["#ffffff", "#cfe4ff", "#7fb0f0"], "#a8ccff",
                      back="".join(f'<path d="M{x} {y}l-24 90" stroke="#cfe4ff" stroke-width="8" stroke-linecap="round" opacity=".45"/>' for x, y in ((120, 80), (260, 200), (380, 40), (700, 90), (820, 230), (930, 60), (180, 420), (880, 440), (620, 20))))
ICONS["espresso"] = icon(["#6a4028", "#3e2414", "#1e1009"], "#e8c08a", "#e8c08a", "#fff4e0", ["#ffffff", "#fff4e0", "#f0d8b8"], "#fff4e0",
                         back='<ellipse cx="512" cy="724" rx="430" ry="170" fill="#f4efe4"/><ellipse cx="512" cy="724" rx="380" ry="140" fill="#5a3218"/><ellipse cx="512" cy="724" rx="340" ry="118" fill="#b07a45"/>')
ICONS["kupfer"] = icon(["#e0a070", "#a8643a", "#4a2a16"], "#ffcfa0", "#ffd8b0", "#ffe8c8", ["#fff0e0", "#f0b088", "#b8683a"], "#ffd8b0",
                       back=gear(180, 220, 120, 10, "#7a4422") + gear(870, 330, 90, 8, "#7a4422"))
ICONS["lavendel"] = icon(["#efe8fa", "#d8c8f0", "#a88ad8"], "#b79ae6", "#ffffff", "#6a4ea6", ["#ffffff", "#ece0ff", "#b79ae6"], "#7655b3",
                         back=sprig(140, 700, 2.4) + sprig(270, 760, 2, "#9a7bd0") + sprig(880, 700, 2.4) + sprig(750, 770, 1.9, "#9a7bd0"))
ICONS["zitrone"] = icon(["#fffbe0", "#ffeb8a", "#f5c518"], "#ffe25a", "#ffffff", "#5f8f0f", ["#ffffff", "#fff6c0", "#ffd84a"], "#e0a800",
                        back='<circle cx="830" cy="210" r="150" fill="#f5c518"/><circle cx="830" cy="210" r="128" fill="#fff6c0"/>'
                             + "".join(f'<path d="M830 210L{830 + 118 * math.cos(math.radians(a)):.0f} {210 + 118 * math.sin(math.radians(a)):.0f}" stroke="#ffffff" stroke-width="10"/>' for a in range(0, 360, 36))
                             + '<circle cx="830" cy="210" r="30" fill="#ffffff"/>')
ICONS["marmor"] = icon(["#fbf9f4", "#ece8e0", "#d6d0c4"], "#f3d27a", "#c8962f", "#c8962f", ["#ffffff", "#f6f3ec", "#ddd6ca"], "#c8962f",
                       back='<path d="M-40 260C160 300 300 200 460 260S760 420 1080 330" stroke="#aaa398" stroke-width="5" fill="none" opacity=".6"/><path d="M-40 520C220 470 420 600 640 520S900 470 1080 560" stroke="#c8962f" stroke-width="7" fill="none" opacity=".7"/>'
                            '<rect x="36" y="36" width="952" height="952" rx="40" fill="none" stroke="#c8962f" stroke-width="10"/>')
ICONS["tropen"] = icon(["#fde8e0", "#f8c8c0", "#e88a90"], "#3fd8c8", "#ffffff", "#1f6b46", ["#ffffff", "#ffe0e8", "#f48aa0"], "#e2577a",
                       back=leaf(130, 520, 1.6, 40, "#2a7d52", "#bfe8c8") + leaf(900, 560, 1.5, -40, "#1f6b46", "#bfe8c8") + petals(820, 200, 110, "#e85a7a", center="#f5a524"))
ICONS["kintsugi"] = icon(["#2a2723", "#181715", "#0b0a09"], "#d4a84b", "#d4a84b", "#f3d38a", ["#3a3632", "#24211e", "#141210"], "#d4a84b", glare="#f3d38a",
                         front='<path d="M512 200L490 300L530 380L480 470L520 580" stroke="#f3d38a" stroke-width="12" fill="none" stroke-linejoin="round"/><path d="M530 380L600 420" stroke="#f3d38a" stroke-width="9"/>')
ICONS["gluehwurm"] = icon(["#13224a", "#0b1328", "#03060f"], "#d8f27a", "#cfe0ff", "#d8f27a", ["#ffffff", "#f0ffd0", "#c8e870"], "#e8ff9a", glare="#ffffff",
                          back=stars(9, 40, (0, 0, 1024, 480)) + '<circle cx="800" cy="190" r="70" fill="#fbf6dc"/><circle cx="830" cy="170" r="62" fill="#13224a"/>',
                          front=fireflies(4))

# Pool (Konzept): das App-Symbol selbst
ICONS["pool"] = (ROOT / "public/icons/icon.svg").read_text()

# Herbst: Ahornblätter fallen um den Tropfen, das Wasser glänzt golden
def maple(x, y, s, rot, col, vein="#7a1d12"):
    pts = []
    for a, rr in [(-90, 30), (-62, 14), (-45, 26), (-20, 12), (0, 22), (20, 10), (40, 8), (90, 4), (140, 8), (160, 10), (180, 22), (200, 12), (225, 26), (242, 14)]:
        ra = math.radians(a)
        pts.append(f"{rr * math.cos(ra):.1f},{rr * math.sin(ra):.1f}")
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><polygon points="{" ".join(pts)}" fill="{col}" stroke-linejoin="round"/>'
            f'<path d="M0 4V-26M0 2-20-10M0 2 20-10M0 4-14 18M0 4 14 18M0 4V28" stroke="{vein}" stroke-width="1.2" opacity=".6" fill="none"/></g>')


ICONS["herbst"] = icon(["#f8e4c4", "#eab27a", "#c2602a"], "#ffb84a", "#fff4e0", "#c4531f", ["#ffffff", "#fff0d8", "#f2b56a"], "#b8401a",
                       back=maple(180, 230, 3.4, -24, "#d8572a") + maple(860, 200, 2.8, 30, "#f0b23a", "#a8641a") + maple(150, 560, 2.2, 60, "#b8401a")
                       + maple(880, 520, 2.4, -50, "#e07a2a", "#9a3f12"))

OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()
total = 0
for name, svg in ICONS.items():
    (OUT / f"{name}.svg").write_text(svg)
    total += len(svg)
print(len(ICONS), "Logos,", total // 1024, "KB")
