# Erzeugt src/designs-neu.css und src/lib/themesNeu.ts – die neuen Designs zur Auswahl.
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
   Neue Designs ZUR AUSWAHL (16 hell, 5 dunkel) – im Design-Picker unter „Neu – zur Auswahl“.
   Gewählt werden 5 helle und 1 dunkles; die übrigen fliegen danach wieder raus.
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

for t in THEMES:
    css.append(f"\n/* =========================================================================\n   {t['name']} ({'hell' if t['light'] else 'dunkel'}): {t['desc']}\n   ========================================================================= */\n")
    css.append(vars_block(t))
    css.append(art(t["css"].replace("$R", R(t["id"]))).strip() + "\n")

css.append(
    """
/* =========================================================================
   „Hintergrund bewegen“ aus: auch diese Szenen stehen still, Auftritte auf den Karten werden übersprungen
   ========================================================================= */
"""
)
css.append(block(",\n".join(f":root.still-bg[data-theme=\"{i}\"] {p}" for i in IDS for p in [".area-card::after", ".area-card::before", ".section-title > span:first-child::before"]), "  animation: none;"))
css.append(block(",\n".join(f":root.still-bg[data-theme=\"{i}\"] {p}" for i in IDS for p in [".aurora i", ".aurora b", ".aurora b::before", ".aurora b::after", ".aurora i::before", ".aurora i::after"]), "  animation-play-state: paused;"))

out_css = "\n".join(css)
(ROOT / "src/designs-neu.css").write_text(out_css)

# ---------------------------------------------------------------- TypeScript: Liste der neuen Designs
def ts_str(s):
    return json.dumps(art(s), ensure_ascii=False)


lines = [
    "// Neue Designs ZUR AUSWAHL – erzeugt mit scripts/designs/neu.py (nicht von Hand ändern).",
    "// Gewählt werden 5 helle und 1 dunkles; die übrigen fliegen danach wieder raus.",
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
        f"    pair: {json.dumps('aurora' if t['light'] else 'polar')},",
        f"    name: {json.dumps(t['name'], ensure_ascii=False)},",
        f"    description: {json.dumps(t['desc'], ensure_ascii=False)},",
        f"    light: {'true' if t['light'] else 'false'},",
        "    candidate: true,",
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
