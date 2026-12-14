import type * as PreviewArt from "./previewArt";
import { THEMES_NEU, type NeuThemeId } from "./themesNeu";

// Designs: Aurora (Standard, Polarnacht), Sunset, Polar (hell, Polartag), Neon, Düne (hell), Botanik (hell), Terminal, Tiefsee, Kosmos.
// Farben stehen in styles.css unter [data-theme]. Dazu die weiteren Designs aus designs.css:
// Aquarell, Origami, Kirschblüte, Sepia, Morgenrot, Nebel, Zen (hell) – Blaupause, Kreidetafel, Kerze, Glut, Regen, Espresso, Kupfer (dunkel).

export type ThemeId =
  | "aurora"
  | "sunset"
  | "polar"
  | "neon"
  | "duene"
  | "botanik"
  | "terminal"
  | "tiefsee"
  | "kosmos"
  | "aquarell"
  | "origami"
  | "kirschbluete"
  | "sepia"
  | "morgenrot"
  | "nebel"
  | "zen"
  | "blaupause"
  | "kreide"
  | "kerze"
  | "glut"
  | "regen"
  | "espresso"
  | "kupfer"
  | NeuThemeId;

/** Speicher-Ring der Vorschau: drei Konten (gleiche Farben wie im Diagramm), dahinter die Spur im Ton des Designs. */
const previewRing = (track: string) =>
  `conic-gradient(#8b5cf6 0 18%,transparent 0 20%,#0891b2 0 32%,transparent 0 34%,#d97706 0 42%,${track} 0)`;

/** Mini-Ansicht der App für die Design-Kachel unter „Mehr“ (Titel, Speicher-Karte mit Ring, Archiv/Privat). */
export interface ThemePreview {
  bg: string;
  blobs: [string, string, string];
  /**
   * Muster über dem Hintergrund (Raster, Punkte …). Als Funktion, wenn es Bilder aus previewArt braucht –
   * die werden erst geladen, wenn die Design-Auswahl offen ist (rund 37 kB, beim Start unnötig).
   */
  overlay?: string | ((art: typeof PreviewArt) => string);
  title: string;
  card: string;
  cardShadow: string;
  ring: string;
  line: string;
  areas: [string, string];
  areaShadow: string;
  radius: number;
}

export interface ThemeInfo {
  id: ThemeId;
  name: string;
  description: string;
  light: boolean;
  /** Gegenstück für „Automatisch hell/dunkel“ (hell ↔ dunkel) */
  pair: ThemeId;
  themeColor: string;
  preview: ThemePreview;
}

export const THEMES: ThemeInfo[] = [
  {
    id: "aurora",
    pair: "polar",
    name: "Aurora",
    description: "Polarnacht – Nordlicht über den Bergen",
    light: false,
    themeColor: "#040915",
    preview: {
      bg: "linear-gradient(180deg,#07122e,#050c1c 70%,#040915)",
      blobs: ["#10b981", "#7c3aed", "transparent"],
      // Sterne, darunter der Nordlicht-Vorhang (Strahlen, die nach unten im Nachthimmel auslaufen)
      overlay:
        "radial-gradient(1px 1px at 84% 10%,#fff,transparent),radial-gradient(1px 1px at 58% 20%,#d1fae5,transparent),radial-gradient(1px 1px at 94% 58%,#fff,transparent),linear-gradient(180deg,rgba(5,12,28,0) 18%,#050c1c 64%),repeating-linear-gradient(90deg,rgba(110,231,183,0) 0 4px,rgba(110,231,183,.42) 7px,rgba(110,231,183,0) 10px,rgba(167,139,250,.3) 14px,rgba(167,139,250,0) 18px,rgba(94,234,212,.3) 21px,rgba(94,234,212,0) 25px)",
      title: "linear-gradient(100deg,#a7f3d0,#7dd3fc,#c4b5fd)",
      card: "linear-gradient(165deg,rgba(190,255,238,.2),rgba(196,170,255,.08))",
      cardShadow: "inset 0 1px 0 rgba(167,243,208,.6), inset 0 0 0 .5px rgba(167,243,208,.25)",
      ring: "conic-gradient(#8b5cf6 0 18%,transparent 0 20%,#0891b2 0 32%,transparent 0 34%,#d97706 0 42%,rgba(222,244,255,.12) 0)",
      line: "rgba(222,244,255,.35)",
      areas: ["linear-gradient(180deg,#0f9f86,#0b3f66 62%,#0a2450)", "linear-gradient(180deg,#c026d3,#4c2aa6 62%,#251a6e)"],
      areaShadow: "inset 0 1px 0 rgba(210,255,240,.55)",
      radius: 9,
    },
  },
  {
    id: "sunset",
    pair: "polar",
    name: "Sunset",
    description: "Goldene Stunde über dem Meer",
    light: false,
    themeColor: "#12060c",
    preview: {
      // Himmel bis zum Horizont (65 %), darunter das dunkle Meer
      bg: "linear-gradient(180deg,#170a2b 0%,#5a123f 38%,#c2452a 65%,#4a1230 65%,#12060c 100%)",
      blobs: ["#c026d3", "#7c3aed", "transparent"],
      // Halbe Sonne am Horizont, ihr Schein und der Glitzerpfad auf dem Wasser
      overlay:
        "linear-gradient(180deg,transparent 65%,#4a1230 65%,rgba(18,6,12,0) 100%),radial-gradient(circle at 50% 65%,#fcc660 0 10px,#f8693f 17px,#f43f5e 21px,rgba(244,63,94,0) 22px),radial-gradient(circle at 50% 65%,rgba(255,176,90,.6),rgba(255,176,90,0) 46px),repeating-linear-gradient(180deg,rgba(255,224,150,.8) 0 1px,rgba(255,224,150,0) 1px 4px) 50% 100%/34px 35% no-repeat",
      title: "linear-gradient(100deg,#fde68a,#fdba74,#f9a8d4)",
      card: "linear-gradient(165deg,rgba(255,228,214,.2),rgba(255,228,214,.06))",
      cardShadow: "inset 0 1px 0 rgba(255,236,224,.5), inset 0 0 0 .5px rgba(255,220,200,.22)",
      ring: "conic-gradient(#fbbf24 0 18%,transparent 0 20%,#f43f5e 0 32%,transparent 0 34%,#a855f7 0 42%,rgba(255,230,220,.14) 0)",
      line: "rgba(255,226,214,.38)",
      areas: [
        "linear-gradient(180deg,#f59e0b,#ef4444 50%,#a02c1c 50%,#5a1512)",
        "linear-gradient(180deg,#5b21b6,#f0597e 50%,#6b1d6e 50%,#33104a)",
      ],
      areaShadow: "inset 0 1px 0 rgba(255,240,210,.55)",
      radius: 9,
    },
  },
  {
    id: "polar",
    pair: "aurora",
    name: "Polar",
    description: "Polartag – Eis, Halo und Schnee",
    light: true,
    themeColor: "#bedbf8",
    preview: {
      bg: "linear-gradient(180deg,#bcd9f8,#ecf3fb 62%,#f6f9fd)",
      blobs: ["#bae6fd", "transparent", "#ffd9bf"],
      // Sonne mit Halo-Ring, dazu ein paar Schneeflocken
      overlay:
        "radial-gradient(circle at 80% 64%,#fff 0 4px,rgba(255,214,170,.7) 9px,rgba(255,214,170,0) 18px),radial-gradient(circle at 80% 64%,rgba(255,255,255,0) 0 31px,rgba(255,168,112,.55) 32.5px,#fff 34.5px,rgba(120,190,255,.55) 36.5px,rgba(255,255,255,0) 40px),radial-gradient(1.6px 1.6px at 14% 20%,rgba(140,182,230,.95),transparent),radial-gradient(1.6px 1.6px at 46% 12%,rgba(140,182,230,.95),transparent),radial-gradient(1.6px 1.6px at 30% 70%,rgba(140,182,230,.95),transparent)",
      title: "linear-gradient(100deg,#0b3a8c,#1d6fe0,#0891b2)",
      card: "linear-gradient(168deg,rgba(255,255,255,.92),rgba(236,246,255,.74))",
      cardShadow: "inset 0 1px 0 #fff, 0 4px 12px rgba(30,76,128,.14)",
      ring: "conic-gradient(#8b5cf6 0 18%,transparent 0 20%,#0891b2 0 32%,transparent 0 34%,#d97706 0 42%,rgba(12,38,66,.1) 0)",
      line: "rgba(12,38,66,.2)",
      areas: ["linear-gradient(155deg,#1e40af,#0369a1 48%,#0e9fc4)", "linear-gradient(155deg,#86198f,#c0266d 46%,#ea6a4b)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.6), 0 4px 10px rgba(14,116,214,.22)",
      radius: 9,
    },
  },
  {
    id: "neon",
    pair: "polar",
    name: "Neon",
    description: "Nachtstadt – Skyline, Raster, Leuchtreklame",
    light: false,
    themeColor: "#000000",
    preview: {
      bg: "linear-gradient(180deg,rgba(0,0,0,0) 66%,#22d3ee 66%,#f0abfc 67%,rgba(0,0,0,0) 67.5%),radial-gradient(110% 34% at 50% 66%, rgba(217,70,239,.5), rgba(217,70,239,0) 70%),linear-gradient(180deg,#03010b,#150726 66%,#000 66%)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay:
        "linear-gradient(rgba(163,230,53,.13) 1px,transparent 1px) 0 0/12px 12px,linear-gradient(90deg,rgba(163,230,53,.13) 1px,transparent 1px) 0 0/12px 12px",
      title: "linear-gradient(100deg,#d9f99d,#a3e635,#22d3ee)",
      card: "rgba(163,230,53,.06)",
      cardShadow: "inset 0 0 0 1px rgba(163,230,53,.7), 0 0 12px rgba(163,230,53,.35)",
      ring: "conic-gradient(#a3e635 0 18%,transparent 0 20%,#22d3ee 0 32%,transparent 0 34%,#e879f9 0 42%,rgba(163,230,53,.12) 0)",
      line: "rgba(163,230,53,.45)",
      areas: ["#040805", "#080406"],
      areaShadow: "inset 0 0 0 1px rgba(163,230,53,.7), 0 0 10px rgba(163,230,53,.3)",
      radius: 5,
    },
  },
  {
    id: "duene",
    pair: "kosmos",
    name: "Düne",
    description: "Wüste am Vormittag – Dünen, Oase, Türkis",
    light: true,
    themeColor: "#c6e9e8",
    preview: {
      bg: "linear-gradient(180deg,#c4e8e7,#f4efdd 58%,#f4e6c8)",
      blobs: ["transparent", "transparent", "transparent"],
      // Blasse Sonne oben links, unten drei Dünen mit Licht- und Schattenseite
      overlay:
        "radial-gradient(circle at 20% 22%,#fff 0 5px,rgba(255,244,205,.6) 9px,rgba(255,244,205,0) 22px),radial-gradient(90px 34px at 28% 104%,#d6b071 0 99%,rgba(214,176,113,0) 100%),radial-gradient(110px 46px at 82% 104%,#e5ca91 0 99%,rgba(229,202,145,0) 100%),radial-gradient(120px 52px at 44% 106%,#eedfbb 0 99%,rgba(238,223,187,0) 100%)",
      title: "linear-gradient(100deg,#7a3e12,#b5651d,#d2932f)",
      card: "linear-gradient(165deg,rgba(255,252,244,.96),rgba(252,245,230,.86))",
      cardShadow: "inset 0 1px 0 #fff, 0 4px 12px rgba(120,84,40,.16)",
      ring: "conic-gradient(#8b5cf6 0 18%,transparent 0 20%,#0891b2 0 32%,transparent 0 34%,#d97706 0 42%,rgba(62,44,24,.1) 0)",
      line: "rgba(62,44,24,.22)",
      areas: ["linear-gradient(160deg,#0d7780,#159a94 58%,#55bfa6)", "linear-gradient(160deg,#262d68,#3a479c 56%,#6a7dcc)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.35), 0 4px 10px rgba(120,84,40,.22)",
      radius: 9,
    },
  },
  {
    id: "botanik",
    pair: "aurora",
    name: "Botanik",
    description: "Gewächshaus mit Palmen und Topfpflanzen",
    light: true,
    themeColor: "#e8ede0",
    preview: {
      bg: "radial-gradient(110% 70% at 100% 0%, #d3dfc8, #e8ede0 60%)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay:
        "radial-gradient(18px 34px at 92% 18%, rgba(95,127,85,.35) 60%, transparent 62%),radial-gradient(14px 26px at 6% 92%, rgba(95,127,85,.28) 60%, transparent 62%)",
      title: "linear-gradient(100deg,#2f4a2a,#6f8f63)",
      card: "#fbf8f0",
      cardShadow: "0 4px 12px rgba(60,80,50,.14)",
      ring: "conic-gradient(#c8643b 0 18%,transparent 0 20%,#6f8f63 0 32%,transparent 0 34%,#d9a441 0 42%,rgba(47,74,42,.1) 0)",
      line: "rgba(47,74,42,.25)",
      areas: ["linear-gradient(140deg,#5f7f55,#87a878)", "linear-gradient(140deg,#b5532f,#d9895b)"],
      areaShadow: "0 4px 10px rgba(60,80,50,.2)",
      radius: 12,
    },
  },
  {
    id: "terminal",
    pair: "polar",
    name: "Terminal",
    description: "Bernstein-Monitor, Scanlines, blinkender Cursor",
    light: false,
    themeColor: "#0b0703",
    preview: {
      bg: "radial-gradient(120% 90% at 50% 40%, #1a1206, #0b0703 70%)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: "repeating-linear-gradient(0deg, rgba(0,0,0,.35) 0 1px, transparent 1px 3px)",
      title: "linear-gradient(#ffb547,#ffb547)",
      card: "rgba(255,176,0,.04)",
      cardShadow: "inset 0 0 0 1px rgba(255,181,71,.5), 0 0 10px rgba(255,176,0,.15)",
      ring: "conic-gradient(#ffb547 0 18%,transparent 0 20%,#ff8c1a 0 32%,transparent 0 34%,#ffd27a 0 42%,rgba(255,181,71,.12) 0)",
      line: "rgba(255,181,71,.45)",
      areas: ["#ffb547", "rgba(255,176,0,.05)"],
      areaShadow: "inset 0 0 0 1px rgba(255,181,71,.6)",
      radius: 3,
    },
  },
  {
    id: "tiefsee",
    pair: "polar",
    name: "Tiefsee",
    description: "Riff am Meeresgrund, Fischschwarm, Quallen",
    light: false,
    themeColor: "#03161d",
    preview: {
      bg: "linear-gradient(180deg,#0a4d5c 0%,#06303d 35%,#031a24 70%,#01070b 100%)",
      blobs: ["#0e7490", "transparent", "#db2777"],
      overlay:
        "radial-gradient(circle at 18% 70%, transparent 2.5px, rgba(180,250,255,.5) 3px, transparent 3.6px),radial-gradient(circle at 84% 52%, transparent 3.5px, rgba(180,250,255,.45) 4px, transparent 4.8px),repeating-linear-gradient(100deg, rgba(150,240,255,.08) 0 5px, transparent 5px 18px)",
      title: "linear-gradient(100deg,#9ff3ff,#5ad1e6)",
      card: "linear-gradient(165deg,rgba(160,240,255,.18),rgba(160,240,255,.05))",
      cardShadow: "inset 0 1px 0 rgba(200,255,255,.45), inset 0 0 0 .5px rgba(200,255,255,.25)",
      ring: "conic-gradient(#5ad1e6 0 18%,transparent 0 20%,#14b8a6 0 32%,transparent 0 34%,#a78bfa 0 42%,rgba(160,240,255,.12) 0)",
      line: "rgba(200,255,255,.35)",
      areas: ["linear-gradient(180deg,#19b8a8,#0e7f95 46%,#0a4a66)", "linear-gradient(180deg,#c026d3,#7e3adb 46%,#3a1c7c)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.4)",
      radius: 9,
    },
  },
  {
    id: "kosmos",
    pair: "polar",
    name: "Kosmos",
    description: "Planet am Horizont, Sternbilder",
    light: false,
    themeColor: "#05050f",
    preview: {
      bg: "radial-gradient(120% 40% at 50% 118%, #05050f 0 62%, #d6ceff 63%, rgba(124,108,255,.55) 66%, rgba(124,108,255,0) 82%),radial-gradient(90% 70% at 85% 0%, #2a1b5c 0%, #0b0b24 55%, #04040d 100%)",
      blobs: ["transparent", "#4c1d95", "transparent"],
      overlay:
        "radial-gradient(1px 1px at 12% 20%,#fff,transparent),radial-gradient(1px 1px at 40% 8%,#fff,transparent),radial-gradient(1.4px 1.4px at 70% 30%,#fff,transparent),radial-gradient(1px 1px at 92% 64%,#cfe0ff,transparent),radial-gradient(1px 1px at 28% 88%,#fff,transparent),radial-gradient(1.4px 1.4px at 58% 96%,#ffe9c9,transparent)",
      title: "linear-gradient(100deg,#ecebff,#b9b0ff)",
      card: "rgba(20,18,50,.6)",
      cardShadow: "inset 0 0 0 .5px rgba(190,180,255,.4), 0 0 18px rgba(110,90,255,.2)",
      ring: "conic-gradient(#7c6cff 0 18%,transparent 0 20%,#22d3ee 0 32%,transparent 0 34%,#ff7ab8 0 42%,rgba(190,180,255,.12) 0)",
      line: "rgba(190,180,255,.4)",
      areas: ["linear-gradient(160deg,#5a45d6,#2f1f8f 48%,#140d45)", "linear-gradient(160deg,#d6459a,#86256a 48%,#3a0f33)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.3)",
      radius: 9,
    },
  },
  // ---- Weitere Designs (designs.css): eigene Szenen, Details und Diagrammformen (DesignDonuts.tsx) ----
  {
    id: "aquarell",
    pair: "blaupause",
    name: "Aquarell",
    description: "Büttenpapier, Farbkleckse, gemalte Hügel",
    light: true,
    themeColor: "#fffdf8",
    preview: {
      bg: "radial-gradient(120% 70% at 50% 0%,#fffdf8,#fbf6ec)",
      blobs: ["#8dbce9", "#f2a7c3", "#f6d27a"],
      title: "linear-gradient(100deg,#2c3e66,#3d5fa0,#9a3f6c)",
      card: "linear-gradient(168deg,rgba(255,255,255,.88),rgba(255,255,255,.66))",
      cardShadow: "inset 0 1px 0 #fff, 0 4px 12px rgba(60,80,120,.14)",
      ring: previewRing("rgba(44,62,102,.1)"),
      line: "rgba(44,62,102,.22)",
      areas: ["radial-gradient(130% 110% at 15% 0%,#8fbbe8,#4f80c8 50%,#33609f)", "radial-gradient(130% 110% at 15% 0%,#efa0c0,#c95889 50%,#9c3a66)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.5), 0 4px 10px rgba(60,80,120,.18)",
      radius: 9,
    },
  },
  {
    id: "origami",
    pair: "kintsugi",
    name: "Origami",
    description: "Mintgrüner Faltbogen, Papierkraniche",
    light: true,
    themeColor: "#dcede6",
    preview: {
      bg: "linear-gradient(155deg,#e6f3ee 0 50%,#d3e7df 50%)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.crane} 118px 4px / 30px 20px no-repeat, ${art.peaks} center bottom / 100% 14% no-repeat`,
      title: "linear-gradient(100deg,#24212e,#3e3a58)",
      card: "linear-gradient(135deg,#fff 0 50%,#f5f2f8 50%)",
      cardShadow: "0 1px 2px rgba(60,55,80,.12), 0 4px 10px rgba(60,55,80,.08)",
      ring: previewRing("rgba(46,42,58,.1)"),
      line: "rgba(46,42,58,.2)",
      areas: ["linear-gradient(45deg,#43709f 0 50%,#6893c4 50%)", "linear-gradient(45deg,#b4553d 0 50%,#d77d63 50%)"],
      areaShadow: "0 2px 6px rgba(60,55,80,.18)",
      radius: 4,
    },
  },
  {
    id: "kirschbluete",
    pair: "kosmos",
    name: "Kirschblüte",
    description: "Blühender Zweig vor blasser Sonne",
    light: true,
    themeColor: "#f9e8ee",
    preview: {
      bg: "radial-gradient(circle at 74% 14%,rgba(238,140,168,.3) 0 21px,rgba(238,140,168,0) 21.5px),linear-gradient(180deg,#f9e8ee,#fcf3f6 45%,#f6edf5)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.branch} right -16px top -14px / 74px 64px no-repeat`,
      title: "linear-gradient(100deg,#7a1f48,#a8325f,#7a4aae)",
      card: "linear-gradient(168deg,rgba(255,255,255,.9),rgba(255,240,246,.72))",
      cardShadow: "inset 0 1px 0 #fff, 0 4px 12px rgba(160,60,100,.14)",
      ring: previewRing("rgba(92,30,58,.1)"),
      line: "rgba(92,30,58,.2)",
      areas: ["linear-gradient(160deg,#ee9dbb,#cf5586 50%,#a32f61)", "linear-gradient(160deg,#c3a4ec,#8e62c9 50%,#63409c)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.5), 0 4px 10px rgba(160,60,100,.2)",
      radius: 9,
    },
  },
  {
    id: "sepia",
    pair: "espresso",
    name: "Sepia",
    description: "Altes Fotoalbum, Filmstreifen, Staub",
    light: true,
    themeColor: "#efe3cc",
    preview: {
      bg: "radial-gradient(ellipse 110% 85% at 50% 45%,rgba(110,76,40,0) 55%,rgba(110,76,40,.28)),radial-gradient(60% 45% at 0% 0%,rgba(255,150,70,.3),rgba(255,150,70,0) 70%),linear-gradient(180deg,#efe3cc,#eadcbf)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.film} 0 100% / 60px 16px repeat-x`,
      title: "linear-gradient(100deg,#3b2a1e,#6b4a30)",
      card: "linear-gradient(180deg,#fbf5e9,#f7eedd)",
      cardShadow: "inset 0 0 0 1px rgba(59,42,30,.14), 0 3px 8px rgba(90,60,30,.12)",
      ring: "conic-gradient(#8a6d8f 0 18%,transparent 0 20%,#4f7c80 0 32%,transparent 0 34%,#a8742e 0 42%,rgba(59,42,30,.1) 0)",
      line: "rgba(59,42,30,.22)",
      areas: ["linear-gradient(170deg,#b8966b,#8a6642 50%,#634427)", "linear-gradient(170deg,#ad8e7e,#855c52 50%,#5a3933)"],
      areaShadow: "inset 0 0 0 2px rgba(251,245,233,.9), 0 3px 8px rgba(90,60,30,.22)",
      radius: 5,
    },
  },
  {
    id: "morgenrot",
    pair: "kerze",
    name: "Morgenrot",
    description: "Sonnenaufgang hinter Hügeln, Wolken",
    light: true,
    themeColor: "#bfd3ee",
    preview: {
      bg: "linear-gradient(180deg,#bfd3ee,#d9cfe7 24%,#f4c7c8 48%,#ffcfa4 72%,#ffe6bc)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.hills} center bottom / 100% 16% no-repeat, radial-gradient(circle at 50% 98%,#fffbe8 0 8px,#ffc477 13px,rgba(255,196,119,0) 26px), ${art.clouds} 0 6px / 140px 48px repeat-x`,
      title: "linear-gradient(100deg,#7a2e3c,#b04a3a,#b8682a)",
      card: "linear-gradient(168deg,rgba(255,255,255,.78),rgba(255,255,255,.52))",
      cardShadow: "inset 0 1px 0 #fff, 0 4px 12px rgba(150,70,90,.14)",
      ring: previewRing("rgba(91,42,60,.12)"),
      line: "rgba(91,42,60,.22)",
      areas: ["linear-gradient(165deg,rgba(255,255,255,.88),rgba(255,228,212,.7))", "linear-gradient(165deg,rgba(255,255,255,.88),rgba(228,216,248,.7))"],
      areaShadow: "inset 0 1px 0 #fff, 0 4px 10px rgba(150,70,90,.14)",
      radius: 9,
    },
  },
  {
    id: "nebel",
    pair: "regen",
    name: "Nebel",
    description: "Nadelwald im Morgennebel",
    light: true,
    themeColor: "#e4eaec",
    preview: {
      bg: "radial-gradient(50% 30% at 80% 10%,rgba(255,255,255,.95),rgba(255,255,255,0) 70%),linear-gradient(180deg,#e4eaec,#eef2f3 45%,#e3e9eb)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.pines} center bottom / 100% 30% no-repeat, ${art.pinesFar} center bottom 12% / 100% 30% no-repeat`,
      title: "linear-gradient(100deg,#1d2b2e,#3e605a)",
      card: "linear-gradient(168deg,rgba(255,255,255,.82),rgba(255,255,255,.58))",
      cardShadow: "inset 0 1px 0 #fff, 0 4px 12px rgba(56,74,78,.12)",
      ring: previewRing("rgba(36,52,56,.1)"),
      line: "rgba(36,52,56,.2)",
      areas: ["linear-gradient(165deg,#93aaa6,#637e7a 50%,#435c59)", "linear-gradient(165deg,#a9a7c0,#78739a 50%,#565174)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.45), 0 4px 10px rgba(56,74,78,.18)",
      radius: 9,
    },
  },
  {
    id: "zen",
    pair: "kreide",
    name: "Zen",
    description: "Steingarten aus Kies, Moos und Bambus",
    light: true,
    themeColor: "#e8e8e3",
    preview: {
      bg: "radial-gradient(circle at 104% 4%,#e8e8e3 0 9px,rgba(232,232,227,0) 9.5px),radial-gradient(circle at 104% 4%,rgba(232,232,227,0) 0 50px,#e8e8e3 95px),repeating-radial-gradient(circle at 104% 4%,#e8e8e3 0 4px,#d2d2ca 4.5px 5.5px,#e8e8e3 6px),#e8e8e3",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.garden} center bottom / 100% 40% no-repeat`,
      title: "linear-gradient(100deg,#2b2722,#4f4a3c)",
      card: "#fafaf7",
      cardShadow: "inset 0 0 0 1px rgba(63,58,51,.12), 0 3px 8px rgba(70,60,45,.1)",
      ring: previewRing("rgba(63,58,51,.1)"),
      line: "rgba(63,58,51,.2)",
      areas: ["linear-gradient(165deg,#98a687,#6c7d5c 50%,#4f5f42)", "linear-gradient(165deg,#a3a39c,#71716b 50%,#4c4c47)"],
      areaShadow: "0 3px 8px rgba(70,60,45,.2)",
      radius: 7,
    },
  },
  {
    id: "blaupause",
    pair: "aquarell",
    name: "Blaupause",
    description: "Technische Zeichnung, Zahnrad, Raster",
    light: false,
    themeColor: "#1b4680",
    preview: {
      bg: "linear-gradient(rgba(234,242,255,.16) 1px,transparent 1px) 0 0/24px 24px,linear-gradient(90deg,rgba(234,242,255,.16) 1px,transparent 1px) 0 0/24px 24px,linear-gradient(rgba(234,242,255,.07) 1px,transparent 1px) 0 0/6px 6px,linear-gradient(90deg,rgba(234,242,255,.07) 1px,transparent 1px) 0 0/6px 6px,#1b4680",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.blueGear} right -26px top -26px / 74px 74px no-repeat`,
      title: "linear-gradient(#eaf2ff,#eaf2ff)",
      card: "rgba(25,66,120,.82)",
      cardShadow: "inset 0 0 0 1px rgba(234,242,255,.5)",
      ring: previewRing("rgba(234,242,255,.14)"),
      line: "rgba(234,242,255,.45)",
      areas: ["rgba(234,242,255,.07)", "rgba(156,195,245,.16)"],
      areaShadow: "inset 0 0 0 1px rgba(234,242,255,.55)",
      radius: 4,
    },
  },
  {
    id: "kreide",
    pair: "zen",
    name: "Kreidetafel",
    description: "Tafel mit Formeln und Kreidestaub",
    light: false,
    themeColor: "#2f4b3c",
    preview: {
      bg: "radial-gradient(ellipse 60% 14% at 70% 62%,rgba(255,255,255,.07),rgba(255,255,255,0)),radial-gradient(ellipse 70% 16% at 25% 28%,rgba(255,255,255,.06),rgba(255,255,255,0)),radial-gradient(120% 90% at 30% 10%,#36584a,#2b4436 60%,#233a2d)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.doodles} center / cover no-repeat`,
      title: "linear-gradient(#f4f1e8,#f4f1e8)",
      card: "rgba(255,255,255,.045)",
      cardShadow: "inset 0 0 0 1.5px rgba(244,241,232,.6)",
      ring: previewRing("rgba(244,241,232,.14)"),
      line: "rgba(244,241,232,.45)",
      areas: ["rgba(255,255,255,.05)", "rgba(246,215,118,.07)"],
      areaShadow: "inset 0 0 0 1.5px rgba(244,241,232,.8)",
      radius: 7,
    },
  },
  {
    id: "kerze",
    pair: "morgenrot",
    name: "Kerze",
    description: "Zwei Kerzen, goldenes Licht",
    light: false,
    themeColor: "#0f0c09",
    preview: {
      bg: "radial-gradient(45% 40% at 85% 6%,rgba(255,200,100,.42),rgba(255,200,100,0) 70%),radial-gradient(circle at 18% 20%,rgba(255,214,130,.5) 0 1.6px,rgba(255,214,130,0) 2.6px),radial-gradient(circle at 60% 12%,rgba(255,214,130,.35) 0 2.4px,rgba(255,214,130,0) 3.8px),radial-gradient(circle at 92% 72%,rgba(255,214,130,.4) 0 2px,rgba(255,214,130,0) 3.2px),radial-gradient(120% 80% at 50% 0%,#15110d,#0b0907 60%,#080605)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.flame} 125px 1px / 6px 12px no-repeat, ${art.candle} 122px 10px / 12px 22px no-repeat`,
      title: "linear-gradient(100deg,#fff6e2,#ffe2a3,#f2b84b)",
      card: "linear-gradient(165deg,rgba(255,226,163,.13),rgba(255,226,163,.05))",
      cardShadow: "inset 0 1px 0 rgba(255,236,196,.4), inset 0 0 0 .5px rgba(255,226,163,.22)",
      ring: previewRing("rgba(255,236,200,.12)"),
      line: "rgba(255,236,200,.32)",
      areas: ["linear-gradient(165deg,#e8b54e,#9a6514 50%,#3e2606)", "linear-gradient(165deg,#b0425a,#651a2c 50%,#2a0a12)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.35)",
      radius: 9,
    },
  },
  {
    id: "glut",
    pair: "duene",
    name: "Glut",
    description: "Lavafeld, glühende Risse, Funken",
    light: false,
    themeColor: "#0b0606",
    preview: {
      bg: "radial-gradient(circle at 26% 18%,#ffb347 0 1.2px,rgba(255,179,71,0) 2.2px),radial-gradient(circle at 74% 10%,#ffd27a 0 1px,rgba(255,210,122,0) 1.8px),radial-gradient(circle at 90% 44%,#ff6a3d 0 1.3px,rgba(255,106,61,0) 2.2px),radial-gradient(90% 40% at 50% 100%,rgba(255,50,20,.45),rgba(255,50,20,0) 70%),linear-gradient(180deg,#0b0606,#120707 50%,#1d0807)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.lava} center bottom / 100% 24% no-repeat`,
      title: "linear-gradient(100deg,#ffd0b8,#ff8a5c,#ff3b30)",
      card: "linear-gradient(165deg,rgba(255,110,80,.13),rgba(255,90,60,.05))",
      cardShadow: "inset 0 1px 0 rgba(255,190,170,.4), inset 0 0 0 .5px rgba(255,140,110,.25)",
      ring: previewRing("rgba(255,220,210,.12)"),
      line: "rgba(255,220,210,.32)",
      areas: ["linear-gradient(165deg,#ff5a36,#a8160c 50%,#3a0604)", "linear-gradient(165deg,#e0306e,#7d0c36 50%,#2c0414)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.35)",
      radius: 9,
    },
  },
  {
    id: "regen",
    pair: "nebel",
    name: "Regen",
    description: "Regennacht, Stadtlichter, Tropfen",
    light: false,
    themeColor: "#0c141f",
    preview: {
      bg: "radial-gradient(circle 9px at 16% 82%,rgba(255,179,92,.5),rgba(255,179,92,0)),radial-gradient(circle 13px at 60% 88%,rgba(91,157,255,.45),rgba(91,157,255,0)),radial-gradient(circle 7px at 86% 76%,rgba(255,95,95,.5),rgba(255,95,95,0)),radial-gradient(circle 6px at 40% 70%,rgba(255,240,200,.45),rgba(255,240,200,0)),linear-gradient(180deg,#0c141f,#122033 45%,#182638)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.rain} 0 0 / 66px 96px repeat`,
      title: "linear-gradient(100deg,#f2f7fd,#b8d8ff)",
      card: "linear-gradient(165deg,rgba(210,228,250,.2),rgba(210,228,250,.08))",
      cardShadow: "inset 0 1px 0 rgba(225,238,255,.4), inset 0 0 0 .5px rgba(210,228,250,.25)",
      ring: previewRing("rgba(220,232,248,.12)"),
      line: "rgba(220,232,248,.35)",
      areas: ["linear-gradient(165deg,#5f8fc8,#2f5888 50%,#162c48)", "linear-gradient(165deg,#8a7fd0,#4e4590 50%,#221d48)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.35)",
      radius: 9,
    },
  },
  {
    id: "espresso",
    pair: "sepia",
    name: "Espresso",
    description: "Dampfende Tasse, Bohnen, Latte Art",
    light: false,
    themeColor: "#2e1f17",
    preview: {
      bg: "radial-gradient(110% 70% at 50% -10%,#3a271c,#1e1410 60%,#160e0b)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.cup} 112px 9px / 34px 20px no-repeat`,
      title: "linear-gradient(100deg,#fff4e4,#f1dfc8,#d9ae7a)",
      card: "linear-gradient(180deg,rgba(214,166,110,.24),rgba(214,166,110,.06) 50%,rgba(241,223,200,.05))",
      cardShadow: "inset 0 1px 0 rgba(241,214,176,.4), inset 0 0 0 .5px rgba(214,166,110,.25)",
      ring: previewRing("rgba(241,223,200,.12)"),
      line: "rgba(241,223,200,.32)",
      areas: ["linear-gradient(180deg,#c89560,#7a4b2c 30%,#3b2418)", "linear-gradient(180deg,#b88a6a,#6e4232 30%,#38201a)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.3)",
      radius: 9,
    },
  },
  {
    id: "kupfer",
    pair: "sepia",
    name: "Kupfer",
    description: "Zahnräder aus Kupfer und Messing",
    light: false,
    themeColor: "#2a2523",
    preview: {
      bg: "repeating-linear-gradient(90deg,rgba(255,240,225,.035) 0 1px,rgba(255,255,255,0) 1px 3px),radial-gradient(120% 70% at 30% -10%,#3a3330,#201c1a 55%,#161312)",
      blobs: ["transparent", "transparent", "transparent"],
      overlay: (art) => `${art.gear} right -30px top -30px / 80px 80px no-repeat, ${art.gearSmall} right 34px top -12px / 34px 34px no-repeat`,
      title: "linear-gradient(100deg,#f8d6bc,#e0956a,#f3c29e)",
      card: "linear-gradient(165deg,rgba(255,240,225,.12),rgba(255,240,225,.04))",
      cardShadow: "inset 0 1px 0 rgba(255,222,196,.45), inset 0 0 0 .5px rgba(255,255,255,.12)",
      ring: previewRing("rgba(244,234,224,.1)"),
      line: "rgba(244,234,224,.3)",
      areas: ["linear-gradient(160deg,#d98a5f,#a0532e 40%,#5e2c14)", "linear-gradient(160deg,#c99c4c,#8f6a2a 40%,#533c12)"],
      areaShadow: "inset 0 1px 0 rgba(255,255,255,.45)",
      radius: 7,
    },
  },
  ...THEMES_NEU,
];

export interface ThemePrefs {
  theme: ThemeId;
  /** Hell/Dunkel vom iPhone übernehmen */
  auto: boolean;
  /** Design bei hellem iPhone (mit Automatik) */
  light: ThemeId;
  /** Design bei dunklem iPhone (mit Automatik) */
  dark: ThemeId;
  /** Jeden Tag ein neues, zufälliges Design (mit Automatik: je eines für hell und dunkel) */
  daily: boolean;
  /** Tag (JJJJ-MM-TT), an dem zuletzt gewürfelt wurde */
  day: string;
}

const KEY = "drivepool.theme";
const DEFAULT: ThemePrefs = { theme: "aurora", auto: false, light: "polar", dark: "aurora", daily: false, day: "" };
const known = (id: unknown): id is ThemeId => THEMES.some((t) => t.id === id);
/** Frühere Designs: „Riso“ wurde durch „Düne“ ersetzt, „Tinte“ durch Kintsugi – gespeicherte Einstellungen wandern mit. */
/** Umbenannte oder ersetzte Designs → Nachfolger */
const RENAMED: Record<string, string> = {
  riso: "duene",
  tinte: "kintsugi",
  jahreszeit: "herbst",
  jahreszeiten: "herbst",
};
const renamed = (id: unknown): unknown => (typeof id === "string" && RENAMED[id]) || id;

export function readPrefs(): ThemePrefs {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) ?? "null");
    if (raw) for (const k of ["theme", "light", "dark"]) raw[k] = renamed(raw[k]);
    if (raw && known(raw.theme)) {
      // Ältere Einstellungen ohne eigene Hell/Dunkel-Wahl: Paar aus dem gewählten Design ableiten
      const pair = autoPair(raw.theme);
      return {
        theme: raw.theme,
        auto: !!raw.auto,
        light: known(raw.light) ? raw.light : pair.light,
        dark: known(raw.dark) ? raw.dark : pair.dark,
        daily: !!raw.daily,
        day: typeof raw.day === "string" ? raw.day : "",
      };
    }
  } catch {
    /* ignorieren */
  }
  return DEFAULT;
}

const lightQuery = () => window.matchMedia?.("(prefers-color-scheme: light)");

export const isLight = (id: ThemeId) => THEMES.find((t) => t.id === id)?.light ?? false;

/** Vorschlag fürs Paar: das gewählte Design plus sein Gegenstück (Düne ↔ Kosmos, sonst Polar ↔ Aurora bzw. das dunkle Design). */
export function autoPair(theme: ThemeId): { light: ThemeId; dark: ThemeId } {
  const pair = THEMES.find((t) => t.id === theme)?.pair ?? "aurora";
  return isLight(theme) ? { light: theme, dark: pair } : { light: pair, dark: theme };
}

export function resolveTheme(prefs: ThemePrefs): ThemeId {
  if (!prefs.auto) return prefs.theme;
  return lightQuery()?.matches ? prefs.light : prefs.dark;
}

// ---- Würfeln: zufälliges Design, auf Wunsch jeden Tag ein neues ----

/** Heutiges Datum (Ortszeit) als JJJJ-MM-TT. */
export function dayKey(d = new Date()): string {
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

/** Ein anderes Design aus der Auswahl als das bisherige (gibt es nur eines, bleibt es). */
function another(pool: ThemeId[], current: ThemeId, rnd: () => number): ThemeId {
  const rest = pool.filter((id) => id !== current);
  const from = rest.length ? rest : pool;
  return from[Math.min(from.length - 1, Math.floor(rnd() * from.length))] ?? current;
}

/**
 * Neu würfeln – immer etwas anderes als bisher.
 * Mit „Automatisch hell/dunkel“: ein helles Design fürs helle und ein dunkles fürs dunkle iPhone.
 * Ohne: irgendein Design aus allen.
 */
export function rollThemes(prefs: ThemePrefs, rnd: () => number = Math.random): ThemePrefs {
  const ids = (light?: boolean) =>
    THEMES.filter((t) => light === undefined || t.light === light).map((t) => t.id);
  if (prefs.auto) return { ...prefs, light: another(ids(true), prefs.light, rnd), dark: another(ids(false), prefs.dark, rnd) };
  return { ...prefs, theme: another(ids(), prefs.theme, rnd) };
}

/** „Jeden Tag neu“: ist seit dem letzten Würfeln ein neuer Tag angebrochen, wird neu gewürfelt (sonst unverändert). */
export function rollIfNewDay(prefs: ThemePrefs, today = dayKey(), rnd: () => number = Math.random): ThemePrefs {
  if (!prefs.daily || prefs.day === today) return prefs;
  return { ...rollThemes(prefs, rnd), day: today };
}

/** Wird bei jedem Designwechsel ausgelöst (z. B. für das Speicher-Diagramm). */
export const THEME_EVENT = "drivepool:theme";

export function currentTheme(): ThemeId {
  const id = document.documentElement.dataset.theme as ThemeId | undefined;
  return id && THEMES.some((t) => t.id === id) ? id : "aurora";
}

// Die Designs aus designs.css und designs-neu.css (zusammen über 600 kB CSS) werden erst geladen, wenn eines
// davon gewählt ist – beim Start nicht für alle rund 40 Designs, von denen eines sichtbar ist.
const DESIGNS_CSS = new Set<string>(["aquarell", "blaupause", "espresso", "glut", "kerze", "kirschbluete", "kreide", "kupfer", "morgenrot", "nebel", "origami", "regen", "sepia", "zen"]);
const DESIGNS_NEU_CSS = new Set<string>(["gluehwurm", "herbst", "kintsugi", "lavendel", "marmor", "pool", "tropen", "zitrone"]);
const cssLoaded = new Set<string>();
// Je ein eigener import() pro Datei – in einem gemeinsamen Ausdruck (a ? import(x) : import(y)) hängt Vite
// beim Bauen nur eine der beiden Dateien an
const CSS_LOADERS: Record<"designs" | "neu", () => Promise<unknown>> = {
  designs: () => import("../designs.css"),
  neu: () => import("../designs-neu.css"),
};

/** Das Stylesheet eines Designs laden (sofort erledigt bei den Grunddesigns aus styles.css). */
export function loadThemeCss(id: ThemeId): Promise<void> {
  const file: "designs" | "neu" | null = DESIGNS_CSS.has(id) ? "designs" : DESIGNS_NEU_CSS.has(id) ? "neu" : null;
  if (!file || cssLoaded.has(file)) return Promise.resolve();
  return CSS_LOADERS[file]().then(
    () => void cssLoaded.add(file),
    () => undefined, // ohne Netz und ohne Speicher: dann eben ohne die Szene (Farben kommen trotzdem)
  );
}
const cssReady = (id: ThemeId) => {
  const file = DESIGNS_CSS.has(id) ? "designs" : DESIGNS_NEU_CSS.has(id) ? "neu" : null;
  return !file || cssLoaded.has(file);
};

let wanted: ThemeId | null = null;

export function applyTheme(prefs: ThemePrefs, animate = false) {
  const id = resolveTheme(prefs);
  wanted = id;
  // Stylesheet erst laden, dann umschalten – sonst blitzt das Design kurz ohne seine Szene auf
  if (!cssReady(id)) {
    void loadThemeCss(id).then(() => wanted === id && setTheme(id, animate));
    return;
  }
  setTheme(id, animate);
}

function setTheme(id: ThemeId, animate: boolean) {
  const root = document.documentElement;
  if (animate) {
    root.classList.add("theme-switching");
    setTimeout(() => root.classList.remove("theme-switching"), 600);
  }
  root.dataset.theme = id;
  window.dispatchEvent(new CustomEvent(THEME_EVENT, { detail: id }));
  const info = THEMES.find((t) => t.id === id)!;
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", info.themeColor);
  document
    .querySelector('meta[name="apple-mobile-web-app-status-bar-style"]')
    ?.setAttribute("content", info.light ? "default" : "black-translucent");
}

export function savePrefs(prefs: ThemePrefs) {
  try {
    localStorage.setItem(KEY, JSON.stringify(prefs));
  } catch {
    /* ignorieren */
  }
  applyTheme(prefs, true);
}

/** Wird ausgelöst, wenn sich die Einstellungen von selbst ändern (neuer Tag → neues Design). */
export const PREFS_EVENT = "drivepool:theme-prefs";

/** Neuer Tag? Dann würfeln, speichern und anwenden. */
function dailyCheck(animate: boolean) {
  const prefs = readPrefs();
  const next = rollIfNewDay(prefs);
  if (next === prefs) return;
  try {
    localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    /* ignorieren */
  }
  applyTheme(next, animate);
  window.dispatchEvent(new CustomEvent(PREFS_EVENT));
}

/** Beim Start aufrufen: Design setzen und auf Hell/Dunkel-Wechsel des iPhones reagieren. */
export function initTheme() {
  // Rest der früheren Jahreszeiten-Designs (Jahreszeit festhalten) aufräumen
  try {
    localStorage.removeItem("drivepool.season");
  } catch {
    /* ignorieren */
  }
  applyTheme(readPrefs());
  dailyCheck(false);
  applyFolderBlend(readFolderBlend());
  applyStillBackground(readStillBackground());
  lightQuery()?.addEventListener?.("change", () => {
    const prefs = readPrefs();
    if (prefs.auto) applyTheme(prefs, true);
  });
  // App bleibt oft tagelang offen: beim Zurückkommen (und sonst stündlich) schauen, ob ein neuer Tag ist
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") dailyCheck(true);
  });
  setInterval(() => document.visibilityState === "visible" && dailyCheck(true), 3600_000);
}

/** Feste, kräftige Farben pro Konto (Reihenfolge der Verbindung). */
export const ACCOUNT_COLORS = ["#8b5cf6", "#0891b2", "#d97706", "#ec4899", "#16a34a", "#3b82f6", "#e11d48", "#0d9488"];

export function accountColor(index: number): string {
  return ACCOUNT_COLORS[index % ACCOUNT_COLORS.length];
}

/** Stabiler Farbton aus einem Ordnernamen (für die Ordner-Symbole). */
export function folderHue(name: string): number {
  let h = 0;
  for (const c of name.toLowerCase()) h = (h * 31 + c.charCodeAt(0)) % 360;
  return h;
}

// Ordnerfarben-Verlauf: wie stark das Ordner-Symbol in einen zweiten Farbton übergeht (0 = aus, einfarbig).
// Gilt nur auf diesem Gerät, wie das Design.
const BLEND_KEY = "drivepool.folderBlend";
export const BLEND_DEFAULT = 45;
export const BLEND_MAX = 120;

export function readFolderBlend(): number {
  try {
    const v = Number(localStorage.getItem(BLEND_KEY));
    if (localStorage.getItem(BLEND_KEY) !== null && Number.isFinite(v)) return Math.min(BLEND_MAX, Math.max(0, v));
  } catch {
    /* ignorieren */
  }
  return BLEND_DEFAULT;
}

export function applyFolderBlend(deg: number) {
  document.documentElement.style.setProperty("--folder-blend", String(deg));
}

export function saveFolderBlend(deg: number) {
  try {
    localStorage.setItem(BLEND_KEY, String(deg));
  } catch {
    /* ignorieren */
  }
  applyFolderBlend(deg);
}

// Hintergrund-Bewegung (Nordlicht, Sonne, Raster …) – aus spart etwas Akku. Gilt nur auf diesem Gerät.
const STILL_KEY = "drivepool.stillBg";

export function readStillBackground(): boolean {
  try {
    return localStorage.getItem(STILL_KEY) === "1";
  } catch {
    return false;
  }
}

export function applyStillBackground(still: boolean) {
  document.documentElement.classList.toggle("still-bg", still);
}

export function saveStillBackground(still: boolean) {
  try {
    localStorage.setItem(STILL_KEY, still ? "1" : "0");
  } catch {
    /* ignorieren */
  }
  applyStillBackground(still);
}
