# Erzeugt src/designs-neu.css und src/lib/themesNeu.ts – die neueren Designs (Lavendel … Kintsugi, Herbst, Glühwürmchen, Pool).
# Aufruf im Projektordner: python3 scripts/designs/neu.py
# Grafiken: svgs_neu.py, Farben/Szenen/Vorschau: neu_themes.py
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import svgs_neu  # noqa: E402
from neu_themes import THEMES, rgb  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
IDS = [t["id"] for t in THEMES]
LIGHT = [t["id"] for t in THEMES if t["light"]]
DARK = [t["id"] for t in THEMES if not t["light"]]
FLAT = [t["id"] for t in THEMES if t.get("flat")]
DARK_GLASS = [t["id"] for t in THEMES if t.get("dark_glass")]

DISPLAY = [".topbar-title h1", ".auth-card h1", ".splash h1", ".hero-big", ".area-card strong", ".modal h3", ".theme-meta strong", ".design-tile-text strong"]
LABEL = [".section-title", ".topbar-title .eyebrow"]


def art(text: str) -> str:
    def repl(m):
        return svgs_neu.uri(getattr(svgs_neu, m.group(1)))

    out = re.sub(r"\{\{([A-Z0-9_]+)\}\}", repl, text)
    assert "{{" not in out, re.findall(r"\{\{[^}]*\}\}", out)
    return out


def R(i):
    return f':root[data-theme="{i}"]'


def sel(ids, parts):
    return ",\n".join(f"{R(i)} {p}" for i in ids for p in parts)


def block(selector, body):
    # Gruppe ohne Designs (z. B. kein flaches Design dabei): keine leere Regel schreiben
    if not selector.strip():
        return ""
    return f"{selector} {{\n{body.strip()}\n}}\n"


def vars_block(t):
    p = t["pal"]
    light = t["light"]
    fnt = t["font"]
    v = {
        "color-scheme": "light" if light else "dark",
        "--bg": p["bg"],
        "--bg-rgb": rgb(p["bg"]),
        "--surface-rgb": p["surface"],
        "--scrim-rgb": p["scrim"],
        "--tint-rgb": p["tint"],
        "--shadow-rgb": p["shadow"],
        "--shadow-k": "0.3" if light else "1",
        "--text": p["text"],
        "--muted": p["muted"],
        "--faint": p["faint"],
        "--glow-rgb": rgb(p["accent"]),
        "--accent-rgb": rgb(p["accent"]),
        "--accent2-rgb": rgb(p["accent2"]),
        "--accent3-rgb": rgb(p["accent3"]),
        "--violet": p["accent"],
        "--blue": p["accent"],
        "--cyan": p["accent2"],
        "--pink": "#b84a7a" if light else "#ff9ec4",
        "--green": "#2f7a45" if light else "#7ee0a0",
        "--red": "#c4303f" if light else "#ff8a8a",
        "--amber": "#9a5a0a" if light else "#ffd27a",
        "--grad": p["grad"],
        "--grad-text": p["gradtext"],
        "--on-accent": p.get("onaccent", "#fff"),
        "--tab-active": p.get("tabactive", p["text"]),
        "--inset-bg": f"rgba({p['tint']}, {0.05 if light else 0.08})",
        "--glass-border": p.get("glassborder", f"rgba({p['tint']}, {0.1 if light else 0.14})"),
        "--glass-highlight": "rgba(255, 255, 255, 0.5)" if light else "rgba(255, 255, 255, 0.14)",
        "--grain-opacity": "0",
        "--seg-glow": "none",
        "--aurora-top": p["bg"],
        "--blob-opacity": "0",
        "--radius": p["radius"],
        "--radius-sm": p.get("radiussm", f"{max(0, round(int(p['radius'].rstrip('px')) * 0.65))}px"),
        "--area-archiv": p["archiv"],
        "--area-privat": p["privat"],
        "--area-claude": p["claude"],
        "--lg-fill": p["lg_fill"],
        "--lg-blur": p["lg_blur"],
        "--lg-shadow": p["lg_shadow"],
        "--lg-rim": p["lg_rim"],
        "--display": fnt["display"],
        "--display-weight": str(fnt.get("weight", 700)),
        "--display-style": fnt.get("style", "normal"),
        "--display-spacing": fnt.get("spacing", "-0.015em"),
        "--display-case": fnt.get("case", "none"),
        "--label": fnt.get("label", "inherit"),
        "--label-spacing": fnt.get("label_spacing", "0.08em"),
    }
    body = "\n".join(f"  {k}: {art(val)};" for k, val in v.items())
    return f"{R(t['id'])} {{\n{body}\n}}\n"


css = [
    """/* =========================================================================
   Neuere Designs: Lavendel, Zitrone, Marmor, Tropen, Herbst (hell) und Kintsugi, Glühwürmchen, Pool (dunkel).
   Jedes Design: Farben, Schrift, eine eigene Szene im Hintergrund (.aurora mit ::before/::after, i, b),
   Merkzeichen vor Überschriften, Karten/Knöpfe/Leiste im eigenen Stil und ein Motiv auf den Bereichskarten.
   Bewegung nur über transform/opacity; „Hintergrund bewegen“ aus hält alles an (unten).
   Erzeugt mit scripts/designs/neu.py aus neu_themes.py und svgs_neu.py – Änderungen dort machen, dann neu erzeugen.
   ========================================================================= */
""",
    "/* ---------- Gemeinsam: Szene leeren – jedes Design baut seine eigene ---------- */\n",
    block(
        sel(IDS, [".aurora::before", ".aurora::after"]),
        """
  content: "";
  position: absolute;
  inset: auto;
  width: auto;
  height: auto;
  margin: 0;
  border-radius: 0;
  background: none;
  -webkit-mask: none;
  mask: none;
  mix-blend-mode: normal;
  filter: none;
  opacity: 1;
  transform: none;
  animation: none;
  will-change: auto;
""",
    ),
    block(
        sel(IDS, [".aurora i"]),
        """
  display: none;
  inset: auto;
  width: auto;
  height: auto;
  border-radius: 0;
  background: none;
  opacity: 1;
  transform: none;
  animation: none;
""",
    ),
    block(sel(IDS, [".aurora b"]), "  display: none;\n  overflow: visible;\n  -webkit-mask: none;\n  mask: none;"),
    block(sel(IDS, [".area-card"]), "  isolation: isolate;"),
    block(
        sel(IDS, [".area-card::after"]),
        """
  z-index: -1;
  inset: auto;
  width: auto;
  height: auto;
  margin: 0;
  border-radius: 0;
  background: none;
  filter: none;
  opacity: 1;
  transform: none;
  animation: none;
  pointer-events: none;
""",
    ),
    "\n/* ---------- Gemeinsam: helle Designs ---------- */\n",
    block(sel(LIGHT, [".dot"]), "  box-shadow: none;"),
    "/* Glanz mit „screen“ ist auf hellem Grund nur ein grauer Schleier */\n",
    block(sel(LIGHT, [".glass::after", ".icon-btn::after"]), "  display: none;"),
    block(sel(LIGHT, [".modal-backdrop"]), "  background: rgba(var(--scrim-rgb), 0.28);"),
    block(sel(LIGHT, [".sheet-backdrop"]), "  background: rgba(var(--scrim-rgb), 0.2);"),
    block(sel(LIGHT, [".sheet"]), "  box-shadow: 0 -12px 40px rgba(var(--shadow-rgb), 0.14);"),
    block(sel(LIGHT, [".status-pill"]), "  background: rgba(22, 163, 74, 0.1);"),
    block(sel(LIGHT, [".status-pill.err"]), "  background: rgba(225, 29, 72, 0.1);"),
    block(sel(LIGHT, [".donut-center strong.lvl-warn"]), "  color: #a16207;"),
    block(sel(LIGHT, [".theme-card.on"]), "  box-shadow:\n    inset 0 0 0 2px rgba(var(--accent-rgb), 0.9),\n    0 8px 22px rgba(var(--shadow-rgb), 0.18);"),
    "\n/* ---------- Gemeinsam: flache Designs (Papier, Fliesen, Karte …) – keine Lichtkante, deckende Flächen ---------- */\n",
    block(sel(FLAT, [".glass::before", ".icon-btn::before", ".folder::before", ".glass::after", ".icon-btn::after"]), "  display: none;"),
    block(sel(FLAT, [".tabbar", ".modal", ".menu", ".toast", ".actionbar", ".sheet"]), "  background: rgb(var(--surface-rgb));"),
    "\n/* ---------- Gemeinsam: dunkle Glas-Designs – Ordner-Kacheln dichter ---------- */\n",
    block(sel(DARK_GLASS, [".folder"]), "  background:\n    var(--lg-fill),\n    rgba(var(--surface-rgb), 0.78);"),
    "\n/* ---------- Gemeinsam: Schriften ---------- */\n",
    block(
        sel(IDS, DISPLAY),
        """
  font-family: var(--display, inherit);
  font-weight: var(--display-weight, 700);
  font-style: var(--display-style, normal);
  letter-spacing: var(--display-spacing, -0.015em);
  text-transform: var(--display-case, none);
""",
    ),
    block(sel(IDS, LABEL), "  font-family: var(--label, inherit);\n  letter-spacing: var(--label-spacing, 0.08em);"),
    "\n/* ---------- Gemeinsam: Merkzeichen vor Überschriften (Motiv setzt jedes Design) ---------- */\n",
    block(
        sel(IDS, [".section-title > span:first-child::before"]),
        """
  content: "";
  display: inline-block;
  width: 11px;
  height: 11px;
  margin-right: 8px;
  vertical-align: -1px;
  background-position: center;
  background-size: contain;
  background-repeat: no-repeat;
""",
    ),
]

def shared_art(text, tid):
    """Grafiken, die ein Design mehrfach braucht, nur einmal als Variable ablegen (spart viel Platz)."""
    names = re.findall(r"\{\{([A-Z0-9_]+)\}\}", text)
    twice = sorted({n for n in names if names.count(n) > 1})
    if not twice:
        return "", text
    for n in twice:
        text = text.replace("{{" + n + "}}", f"var(--art-{n.lower().replace('_', '-')})")
    body = "\n".join(f"  --art-{n.lower().replace('_', '-')}: {{{{{n}}}}};" for n in twice)
    return f"{R(tid)} {{\n{body}\n}}\n", text


for t in THEMES:
    css.append(f"\n/* =========================================================================\n   {t['name']} ({'hell' if t['light'] else 'dunkel'}): {t['desc']}\n   ========================================================================= */\n")
    css.append(vars_block(t))
    head, body = shared_art(t["css"], t["id"])
    css.append(art(head + "\n" + body.replace("$R", R(t["id"]))).strip() + "\n")

css.append(
    """
/* =========================================================================
   Speicher-Diagramme der neueren Designs (Formen in src/components/NeuDonuts.tsx)
   ========================================================================= */

/* Lavendel: Kranz aus Ähren – sie wachsen nacheinander aus dem Kranz, unten eine Schleife */
.lav-wreath {
  fill: none;
  stroke: #7d8b62;
  stroke-width: 2.2;
  opacity: 0.7;
}

.lav-leaf {
  fill: #93a179;
  opacity: 0.85;
}

.lav-stem {
  fill: none;
  stroke: #6f7f52;
  stroke-width: 1.1;
  stroke-linecap: round;
}

.lav-flower {
  stroke: rgba(255, 255, 255, 0.5);
  stroke-width: 0.35;
}

.lav-flower.off {
  fill: #e2d8f1;
  stroke: #c6b6df;
}

.lav-spike {
  transform-box: fill-box;
  transform-origin: 50% 100%;
  transition:
    transform 0.6s var(--spring),
    opacity 0.3s;
}

.donut-stage:not(.shown) .lav-spike {
  transform: scale(0.15);
  opacity: 0;
}

.lav-bow {
  fill: rgb(var(--accent-rgb));
  transform-box: fill-box;
  transform-origin: 50% 20%;
  transition:
    transform 0.5s var(--spring) 0.75s,
    opacity 0.3s 0.75s;
}

.lav-bow .lav-bow-hi {
  fill: none;
  stroke: rgba(255, 255, 255, 0.5);
  stroke-width: 0.8;
  stroke-linecap: round;
}

.donut-stage:not(.shown) .lav-bow {
  transform: scale(0.3);
  opacity: 0;
}

/* Zitrone: Zitrusscheibe – dreht sich herein, die Schnitze füllen sich mit Saft in den Kontofarben */
.cit-slice {
  transition: transform 0.9s var(--spring);
}

.donut-stage:not(.shown) .cit-slice {
  transform: rotate(-60deg) scale(0.86);
}

.cit-glands circle {
  fill: #e09a00;
  opacity: 0.45;
}

.cit-seg {
  fill: #fcf0b4;
}

.cit-juice {
  opacity: 0.9;
}

.cit-ves {
  fill: none;
  stroke: #fff;
  stroke-width: 1.1;
  stroke-linecap: round;
  opacity: 0.45;
}

.cit-sheen {
  opacity: 0.18;
}

/* Marmor: Medaillon aus Marmor mit Goldrand – belegte Teile als farbiger Marmor, ein Lichtschein wandert */
.mar-slab,
.mar-seg,
.mar-vein,
.mar-glint {
  fill: none;
  stroke-width: 13;
}

.mar-slab {
  stroke: #f5f1e8;
}

.mar-seg {
  opacity: 0.9;
}

.mar-vein {
  stroke: #000;
  opacity: 0.5;
}

.mar-vein.w {
  opacity: 0.75;
}

.mar-glint {
  stroke: #fff;
  stroke-dasharray: 20 307;
  opacity: 0;
  transform-box: view-box;
  transform-origin: 60px 60px;
  animation: marDonutGlint 7s ease-in-out 1.4s infinite;
}

@keyframes marDonutGlint {
  0% {
    transform: rotate(-110deg);
    opacity: 0;
  }
  12% {
    opacity: 0.7;
  }
  45% {
    opacity: 0.7;
  }
  55%,
  100% {
    transform: rotate(250deg);
    opacity: 0;
  }
}

.mar-gold {
  fill: none;
  stroke-width: 1.4;
}

.mar-gold .thin {
  stroke-width: 0.6;
  opacity: 0.85;
}

.mar-seam {
  stroke-width: 1.8;
}

/* Tropen: Kranz aus Tropenblättern – sie entrollen sich nacheinander */
.tro-vine {
  fill: none;
  stroke: #4f8a5b;
  stroke-width: 1.4;
  opacity: 0.5;
}

.tro-leaf .off {
  fill: #d3e7cc;
  stroke: #a8cd9f;
  stroke-width: 0.6;
}

.tro-shade {
  fill: rgba(0, 0, 0, 0.13);
}

.tro-veins {
  fill: none;
  stroke: rgba(255, 255, 255, 0.55);
  stroke-width: 0.7;
  stroke-linecap: round;
}

.tro-leaf {
  transform-box: fill-box;
  transform-origin: 50% 100%;
  transition:
    transform 0.6s var(--spring),
    opacity 0.3s;
}

.donut-stage:not(.shown) .tro-leaf {
  transform: scale(0.15) rotate(-40deg);
  opacity: 0;
}

/* Herbst: Zweigkranz mit Ahornblättern – sie wachsen nacheinander heraus, unten drei Eicheln */
.aut-twig {
  fill: none;
  stroke: #7a5232;
  stroke-width: 2.4;
  stroke-linecap: round;
  opacity: 0.75;
}

.aut-twig.thin {
  stroke-width: 1.2;
}

.aut-leaf .off {
  fill: #ead9bd;
  stroke: #cdb48c;
  stroke-width: 0.5;
}

.aut-veins {
  fill: none;
  stroke: rgba(60, 20, 0, 0.35);
  stroke-width: 0.6;
}

.aut-leaf {
  transform-box: fill-box;
  transform-origin: 50% 100%;
  transition:
    transform 0.6s var(--spring),
    opacity 0.3s;
}

.donut-stage:not(.shown) .aut-leaf {
  transform: scale(0.15) rotate(50deg);
  opacity: 0;
}

.aut-nut {
  fill: #b9822e;
}

.aut-cap {
  fill: #6b4420;
}

.aut-acorns {
  transform-box: fill-box;
  transform-origin: 50% 50%;
  transition:
    transform 0.5s var(--spring) 0.7s,
    opacity 0.3s 0.7s;
}

.donut-stage:not(.shown) .aut-acorns {
  transform: scale(0.2);
  opacity: 0;
}

/* Glühwürmchen: Kreis aus Glühwürmchen – die belegten leuchten auf und blinken versetzt */
.gw-track {
  fill: none;
  stroke: rgba(200, 220, 255, 0.12);
  stroke-width: 7;
}

.gw-dim {
  fill: rgba(200, 220, 255, 0.28);
}

.gw-core {
  fill: #fbffe0;
}

.gw-fly {
  animation: gwDonut 3s ease-in-out infinite;
  transition: opacity 0.5s;
}

.donut-stage:not(.shown) .gw-fly {
  opacity: 0;
  animation: none;
}

@keyframes gwDonut {
  0%,
  100% {
    opacity: 0.55;
  }
  50% {
    opacity: 1;
  }
}

.still-bg .gw-fly {
  animation: none;
}

/* Kintsugi: Keramikring aus Scherben – fügt sich zusammen, dann laufen die Goldnähte ein */
.ks-clay {
  fill: #2c2825;
}

.ks-glaze-col {
  opacity: 0.88;
}

.ks-lip {
  fill: none;
  stroke: rgba(255, 255, 255, 0.2);
  stroke-width: 0.8;
}

.ks-lip.in {
  stroke: rgba(0, 0, 0, 0.55);
}

.ks-ring {
  transform-box: view-box;
  transform-origin: 60px 60px;
  transition:
    transform 0.7s var(--spring),
    opacity 0.4s;
}

.donut-stage:not(.shown) .ks-ring {
  transform: scale(0.9) rotate(-14deg);
  opacity: 0;
}

.ks-seam,
.ks-seam-glow {
  fill: none;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.ks-seam {
  stroke-width: 1.3;
  transition: stroke-dasharray 1s var(--ease) 0.7s;
}

.ks-seam-glow,
.ks-chips {
  transition: opacity 0.6s 1.3s;
}

.ks-seam-glow {
  stroke-width: 3.4;
  opacity: 0.55;
}

.donut-stage:not(.shown) .ks-seam-glow,
.donut-stage:not(.shown) .ks-chips {
  opacity: 0;
  transition-delay: 0s;
}

/* Pool (Konzept): Wasserring mit goldenem Innenring, Wellen laufen nach aussen */
.pool-water,
.pool-seg,
.pool-ripple,
.pool-gold {
  fill: none;
}

.pool-water {
  stroke: rgba(77, 255, 210, 0.16);
  stroke-width: 12;
}

.pool-seg {
  stroke-width: 12;
  stroke-linecap: round;
}

.pool-gold {
  stroke-width: 2.4;
}

.pool-ripple {
  stroke: rgba(216, 255, 241, 0.7);
  stroke-width: 1.4;
  opacity: 0;
  transform-box: view-box;
  transform-origin: 60px 60px;
  animation: poolDonutRipple 3.6s ease-out infinite;
}

@keyframes poolDonutRipple {
  from {
    transform: scale(1);
    opacity: 0.7;
  }
  to {
    transform: scale(1.24);
    opacity: 0;
  }
}
"""
)

css.append(
    """
/* =========================================================================
   „Hintergrund bewegen“ aus: auch diese Szenen stehen still, Auftritte auf den Karten werden übersprungen
   ========================================================================= */
"""
)
css.append(block(",\n".join(f":root.still-bg[data-theme=\"{i}\"] {p}" for i in IDS for p in [".area-card::after", ".area-card::before", ".pool-card::after", ".section-title > span:first-child::before"]), "  animation: none;"))
css.append(block(",\n".join(f":root.still-bg[data-theme=\"{i}\"] {p}" for i in IDS for p in [".aurora i", ".aurora b", ".aurora b::before", ".aurora b::after", ".aurora i::before", ".aurora i::after"]), "  animation-play-state: paused;"))

out_css = "\n".join(css)
(ROOT / "src/designs-neu.css").write_text(out_css)

# ---------------------------------------------------------------- TypeScript: Liste der neuen Designs
def ts_str(s):
    return json.dumps(art(s), ensure_ascii=False)


lines = [
    "// Neuere Designs (Lavendel, Zitrone, Marmor, Tropen, Herbst, Kintsugi, Glühwürmchen, Pool) – erzeugt mit scripts/designs/neu.py (nicht von Hand ändern).",
    'import type { ThemeInfo } from "./theme";',
    "",
    "export type NeuThemeId = " + " | ".join(json.dumps(i) for i in IDS) + ";",
    "",
    "/** Speicher-Ring der Vorschau (gleich wie in theme.ts) */",
    "const ring = (track: string) =>",
    "  `conic-gradient(#8b5cf6 0 18%,transparent 0 20%,#0891b2 0 32%,transparent 0 34%,#d97706 0 42%,${track} 0)`;",
    "",
    "export const THEMES_NEU: ThemeInfo[] = [",
]
for t in THEMES:
    pv = t["preview"]
    lines += [
        "  {",
        f"    id: {json.dumps(t['id'])},",
        f"    pair: {json.dumps(t.get('pair', 'aurora' if t['light'] else 'polar'))},",
        f"    name: {json.dumps(t['name'], ensure_ascii=False)},",
        f"    description: {json.dumps(t['desc'], ensure_ascii=False)},",
        f"    light: {'true' if t['light'] else 'false'},",
        f"    themeColor: {json.dumps(t['color'])},",
        "    preview: {",
        f"      bg: {ts_str(pv['bg'])},",
        '      blobs: ["transparent", "transparent", "transparent"],',
        f"      overlay: {ts_str(pv['overlay'])},",
        f"      title: {ts_str(pv['title'])},",
        f"      card: {ts_str(pv['card'])},",
        f"      cardShadow: {ts_str(pv['cardShadow'])},",
        f"      ring: ring({ts_str(pv['track'])}),",
        f"      line: {ts_str(pv['line'])},",
        f"      areas: [{ts_str(pv['areas'][0])}, {ts_str(pv['areas'][1])}],",
        f"      areaShadow: {ts_str(pv['areaShadow'])},",
        f"      radius: {pv['radius']},",
        "    },",
        "  },",
    ]
lines.append("];")
(ROOT / "src/lib/themesNeu.ts").write_text("\n".join(lines) + "\n")
print("css", len(out_css) // 1024, "KB, ts", len("\n".join(lines)) // 1024, "KB,", len(LIGHT), "hell,", len(DARK), "dunkel")
