# Erzeugt src/designs.css und src/lib/previewArt.ts aus designs.template.css + svgs.py.
# Aufruf im Projektordner: python3 scripts/designs/gen.py
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import svgs  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
tpl = (pathlib.Path(__file__).parent / "designs.template.css").read_text()


def repl(m):
    name = m.group(1)
    return svgs.uri(getattr(svgs, name))


THEMES = ["aquarell", "origami", "kirschbluete", "sepia", "morgenrot", "nebel", "zen",
          "blaupause", "kreide", "kerze", "glut", "regen", "espresso", "kupfer"]
DISPLAY = [".topbar-title h1", ".auth-card h1", ".splash h1", ".hero-big", ".area-card strong", ".modal h3", ".theme-meta strong", ".design-tile-text strong"]
LABEL = [".section-title", ".topbar-title .eyebrow"]


def selectors(parts):
    return ",\n".join(f':root[data-theme="{t}"] {p}' for t in THEMES for p in parts)


tpl = tpl.replace("[[DISPLAY]]", selectors(DISPLAY)).replace("[[LABEL]]", selectors(LABEL))
css = re.sub(r"\{\{([A-Z0-9_]+)\}\}", repl, tpl)
missing = re.findall(r"\{\{", css)
assert not missing, missing
(ROOT / "src/designs.css").write_text(css)

ART = {
    "aqBlue": "AQ_BLUE",
    "aqPink": "AQ_PINK",
    "crane": "ORI_CRANE_CORAL",
    "peaks": "ORI_PEAKS",
    "branch": "SAK_BRANCH",
    "film": "SEP_FILM",
    "hills": "MR_HILLS",
    "clouds": "MR_CLOUDS",
    "pines": "NB_NEAR",
    "pinesFar": "NB_MID",
    "garden": "ZEN_GARDEN",
    "blueGear": "BP_GEAR",
    "doodles": "KR_DOODLES",
    "candle": "CANDLE",
    "flame": "FLAME",
    "lava": "GL_LAVA",
    "rain": "RG_RAIN",
    "cup": "ES_CUP",
    "gear": "KU_GEAR_BIG",
    "gearSmall": "KU_GEAR_MID",
}
lines = [
    "// Erzeugt aus den SVG-Grafiken der Designs (designs.css) – kleine Motive für die Vorschau-Kacheln im Design-Picker.",
    "// Nicht von Hand ändern – erzeugt mit scripts/designs/gen.py (gleiche Motive wie designs.css).",
    "",
]
for key, name in ART.items():
    lines.append(f"export const {key} = {svgs.uri(getattr(svgs, name))!r};")
(ROOT / "src/lib/previewArt.ts").write_text("\n".join(lines) + "\n")
print("css bytes", len(css), "lines", css.count("\n"))
