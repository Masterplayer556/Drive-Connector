# Neue Designs zur Auswahl: Farben, Schrift, Szene, Karten, Vorschau.
# $R steht für :root[data-theme="…"], {{NAME}} für eine Grafik aus svgs_neu.py.


def rgb(h):
    h = h.lstrip("#")
    return f"{int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}"


def glass_light(tint="40, 40, 60", a1=0.84, a2=0.62, rim="#fff", shadow="60, 60, 80"):
    return dict(
        lg_fill=f"linear-gradient(168deg, rgba(255, 255, 255, {a1}) 0%, rgba(255, 255, 255, {a2}) 60%, rgba(255, 255, 255, {(a1 + a2) / 2:.2f}) 100%)",
        lg_shadow=f"inset 0 1.5px 0.5px -0.5px #fff, inset 0 0 0 0.5px rgba({tint}, 0.1), 0 10px 26px rgba({shadow}, 0.1), 0 1px 3px rgba({shadow}, 0.08)",
        lg_rim=f"linear-gradient(140deg, {rim} 0%, rgba(255, 255, 255, 0.4) 35%, rgba(255, 255, 255, 0) 55%, rgba(255, 255, 255, 0.4) 80%, {rim} 100%)",
        lg_blur="blur(22px) saturate(130%)",
    )


def glass_dark(fill, rim_rgb="255, 255, 255", shadow="0, 0, 0"):
    return dict(
        lg_fill=f"linear-gradient(168deg, rgba({fill}, 0.62) 0%, rgba({fill}, 0.48) 60%, rgba({fill}, 0.56) 100%)",
        lg_shadow=f"inset 0 1px 0 rgba({rim_rgb}, 0.16), inset 0 0 0 0.5px rgba({rim_rgb}, 0.14), 0 12px 30px rgba({shadow}, 0.45), 0 2px 6px rgba({shadow}, 0.3)",
        lg_rim=f"linear-gradient(140deg, rgba({rim_rgb}, 0.5) 0%, rgba({rim_rgb}, 0.08) 30%, rgba({rim_rgb}, 0) 55%, rgba({rim_rgb}, 0.06) 75%, rgba({rim_rgb}, 0.32) 100%)",
        lg_blur="blur(22px) saturate(150%)",
    )


THEMES = []


def theme(**kw):
    THEMES.append(kw)


# ============================================================================================ HELL

theme(
    id="lavendel", name="Lavendel", desc="Lavendelfeld in der Provence, Schmetterlinge", light=True, color="#ece5f7",
    font=dict(display='"Snell Roundhand", "Apple Chancery", cursive', weight=700, spacing="0", label='"Optima", "Avenir Next", sans-serif', label_spacing="0.18em"),
    pal=dict(bg="#f1ecf8", surface="252, 250, 255", scrim="40, 30, 60", tint="58, 42, 92", shadow="70, 50, 110", text="#2b2142", muted="#5d5279", faint="#8a80a3",
             accent="#7655b3", accent2="#6f8a3f", accent3="#9a7bd0", grad="linear-gradient(135deg, #9677d6 0%, #6a4ea6 100%)", gradtext="linear-gradient(100deg, #3a2a63 0%, #7655b3 100%)",
             archiv="linear-gradient(160deg, #a98ad8 0%, #7a5bb6 50%, #563c8f 100%)", privat="linear-gradient(160deg, #a6b57c 0%, #7a8c4c 50%, #57673a 100%)",
             claude="linear-gradient(110deg, #9a6a2e 0%, #c4913f 55%, #e8c27a 100%)", radius="20px", **glass_light("58, 42, 92", 0.8, 0.58, "#fff", "70, 50, 110")),
    css="""
$R .aurora {
  background:
    radial-gradient(60% 34% at 84% 4%, rgba(255, 244, 222, 0.95), rgba(255, 244, 222, 0) 70%),
    linear-gradient(180deg, #e6ddf5 0%, #f3eefa 42%, #efe9f5 100%);
}

/* Sonne im Dunst – atmet langsam */
$R .aurora::before {
  right: -20vw;
  top: -14vh;
  width: 72vw;
  height: 72vw;
  border-radius: 50%;
  background: radial-gradient(closest-side, rgba(255, 238, 208, 0.9), rgba(255, 238, 208, 0));
  animation: lavSun 14s ease-in-out infinite alternate;
}

@keyframes lavSun {
  to {
    transform: scale(1.1);
    opacity: 0.75;
  }
}

/* Lavendelreihen laufen zum Horizont – ein Windhauch streicht als heller Schimmer darüber */
$R .aurora b {
  display: block;
  height: 44%;
  overflow: hidden;
  background: {{LAV_FIELD}} center bottom / cover no-repeat;
  -webkit-mask: linear-gradient(180deg, transparent 0, #000 16%);
  mask: linear-gradient(180deg, transparent 0, #000 16%);
}

$R .aurora b::before {
  content: "";
  position: absolute;
  inset: 0 -50%;
  background: linear-gradient(100deg, rgba(255, 255, 255, 0) 38%, rgba(255, 255, 255, 0.28) 48%, rgba(255, 255, 255, 0) 58%);
  animation: lavWind 11s ease-in-out infinite;
}

@keyframes lavWind {
  from {
    transform: translateX(-40%);
  }
  to {
    transform: translateX(40%);
  }
}

/* Zwei Schmetterlinge gaukeln durchs Bild (Weg über „translate“, Flügelschlag über „transform“) */
$R .aurora i:nth-child(1),
$R .aurora i:nth-child(2) {
  display: block;
  left: 0;
  top: 0;
  width: 30px;
  height: 24px;
  background: {{LAV_BUTTERFLY}} center / contain no-repeat;
  animation:
    lavFly 34s linear infinite,
    lavFlap 0.24s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2) {
  width: 22px;
  height: 18px;
  animation-duration: 46s, 0.2s;
  animation-delay: -21s, 0s;
  animation-direction: reverse, alternate;
}

@keyframes lavFly {
  0% {
    translate: -12vw 62vh;
  }
  18% {
    translate: 20vw 50vh;
  }
  32% {
    translate: 38vw 58vh;
  }
  50% {
    translate: 58vw 40vh;
  }
  68% {
    translate: 72vw 52vh;
  }
  84% {
    translate: 92vw 36vh;
  }
  100% {
    translate: 112vw 44vh;
  }
}

@keyframes lavFlap {
  to {
    transform: scaleX(0.3);
  }
}

$R .section-title > span:first-child::before {
  width: 8px;
  height: 18px;
  vertical-align: -4px;
  background-image: {{LAV_SPRIG}};
}

/* Bereiche: ein Lavendelzweig wiegt sich im Wind */
$R .area-card::after {
  right: 14px;
  top: 8px;
  width: 30px;
  height: 76px;
  background: {{LAV_SPRIG_WHITE}} center / contain no-repeat;
  opacity: 0.45;
  transform-origin: 50% 100%;
  animation: lavSway 3.6s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.3s);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -38px;
}

@keyframes lavSway {
  from {
    transform: rotate(-6deg);
  }
  to {
    transform: rotate(7deg);
  }
}

$R .hero-big {
  font-family: "Optima", "Avenir Next", sans-serif;
  font-weight: 700;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.35),
    0 8px 22px rgba(106, 78, 166, 0.35);
}

$R .tab-indicator {
  background: rgba(150, 119, 214, 0.16);
  box-shadow: inset 0 0 0 1px rgba(118, 85, 179, 0.28);
}
""",
    preview=dict(
        bg="radial-gradient(60% 34% at 84% 4%,rgba(255,244,222,.95),rgba(255,244,222,0) 70%),linear-gradient(180deg,#e6ddf5,#f3eefa 42%,#efe9f5)",
        overlay="{{LAV_FIELD}} center bottom / 100% 44% no-repeat",
        title="linear-gradient(100deg,#3a2a63,#7655b3)", card="linear-gradient(168deg,rgba(255,255,255,.84),rgba(255,255,255,.62))",
        cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(70,50,110,.12)", track="rgba(58,42,92,.1)", line="rgba(58,42,92,.2)",
        areas=["linear-gradient(160deg,#a98ad8,#7a5bb6 50%,#563c8f)", "linear-gradient(160deg,#a6b57c,#7a8c4c 50%,#57673a)"],
        areaShadow="0 4px 10px rgba(70,50,110,.2)", radius=10),
)

theme(
    id="zitrone", name="Zitrone", desc="Frische Zitrusscheiben auf Vichy-Karo", light=True, color="#fffbea",
    font=dict(display='"Arial Rounded MT Bold", "Avenir Next", sans-serif', weight=700, spacing="-0.01em", label='"Arial Rounded MT Bold", sans-serif', label_spacing="0.1em"),
    pal=dict(bg="#fffbea", surface="255, 255, 250", scrim="40, 40, 10", tint="60, 60, 20", shadow="120, 100, 20", text="#26300f", muted="#56602f", faint="#868c5c",
             accent="#5f8f0f", accent2="#e0a800", accent3="#f08c00", grad="linear-gradient(135deg, #ffe25a 0%, #ffc400 100%)", gradtext="linear-gradient(100deg, #3c5a07 0%, #6f9e14 100%)",
             onaccent="#3d3000", tabactive="#26300f",
             archiv="linear-gradient(160deg, #9ccf3c 0%, #6aa51c 50%, #4a7f10 100%)", privat="linear-gradient(160deg, #ffb347 0%, #f58a07 50%, #d06a00 100%)",
             claude="linear-gradient(110deg, #b5651d 0%, #d98b2b 55%, #f2c14e 100%)", radius="24px", **glass_light("60, 60, 20", 0.9, 0.72, "#fff", "150, 120, 20")),
    css="""
/* Tischtuch mit gelbem Vichy-Karo */
$R .aurora {
  background:
    linear-gradient(rgba(255, 214, 51, 0.14) 50%, transparent 50%) 0 0 / 44px 44px,
    linear-gradient(90deg, rgba(255, 214, 51, 0.14) 50%, transparent 50%) 0 0 / 44px 44px,
    radial-gradient(90% 60% at 50% 30%, #fffdf2 0%, #fff8dd 100%);
}

/* Grosse Zitronenscheibe oben rechts, Limette unten links – drehen sich ganz langsam */
$R .aurora::before {
  right: -26vw;
  top: -10vh;
  width: 66vw;
  height: 66vw;
  background: {{CIT_LEMON}} center / contain no-repeat;
  filter: drop-shadow(0 10px 18px rgba(200, 160, 0, 0.25));
  animation: citSpin 90s linear infinite;
}

$R .aurora::after {
  left: -22vw;
  bottom: 4vh;
  width: 54vw;
  height: 54vw;
  background: {{CIT_LIME}} center / contain no-repeat;
  filter: drop-shadow(0 10px 18px rgba(80, 130, 20, 0.22));
  animation: citSpin 120s linear infinite reverse;
}

@keyframes citSpin {
  to {
    transform: rotate(360deg);
  }
}

/* Orangenscheibe und Blätter schweben */
$R .aurora i:nth-child(1) {
  display: block;
  right: 6vw;
  top: 46vh;
  width: 74px;
  height: 74px;
  background: {{CIT_ORANGE}} center / contain no-repeat;
  animation: citBob 7s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2) {
  display: block;
  right: 30vw;
  top: 6vh;
  width: 70px;
  height: 44px;
  background: {{CIT_LEAF}} center / contain no-repeat;
  animation: citBob 6s ease-in-out -2s infinite alternate;
}

$R .aurora i:nth-child(3) {
  display: block;
  left: 30vw;
  bottom: 10vh;
  width: 54px;
  height: 34px;
  background: {{CIT_LEAF}} center / contain no-repeat;
  transform: scaleX(-1);
  animation: citBob 8s ease-in-out -4s infinite alternate;
}

@keyframes citBob {
  from {
    translate: 0 -8px;
    rotate: -6deg;
  }
  to {
    translate: 0 8px;
    rotate: 6deg;
  }
}

$R .section-title > span:first-child::before {
  width: 13px;
  height: 13px;
  vertical-align: -2px;
  background-image: {{CIT_LEMON}};
}

/* Bereiche: eine helle Zitrusscheibe dreht sich in der Ecke */
$R .area-card::after {
  right: -26px;
  top: -26px;
  width: 104px;
  height: 104px;
  background: {{CIT_WHITE}} center / contain no-repeat;
  opacity: 0.3;
  animation: citSpin 40s linear infinite;
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -52px;
  right: -20px;
}

$R .btn.primary,
$R .fab {
  color: #3d3000;
  box-shadow:
    inset 0 -2px 0 rgba(180, 120, 0, 0.35),
    inset 0 1px 0 rgba(255, 255, 255, 0.6),
    0 8px 20px rgba(224, 168, 0, 0.35);
}

$R .tab-indicator {
  background: rgba(255, 214, 51, 0.38);
  box-shadow: inset 0 0 0 1px rgba(224, 168, 0, 0.4);
}
""",
    preview=dict(
        bg="linear-gradient(rgba(255,214,51,.16) 50%,transparent 50%) 0 0/16px 16px,linear-gradient(90deg,rgba(255,214,51,.16) 50%,transparent 50%) 0 0/16px 16px,#fffbea",
        overlay="{{CIT_LEMON}} right -28px top -28px / 80px 80px no-repeat, {{CIT_LIME}} left -24px bottom -10px / 60px 60px no-repeat",
        title="linear-gradient(100deg,#3c5a07,#6f9e14)", card="rgba(255,255,255,.9)", cardShadow="0 4px 12px rgba(150,120,20,.14)", track="rgba(60,60,20,.1)",
        line="rgba(60,60,20,.2)", areas=["linear-gradient(160deg,#9ccf3c,#6aa51c 50%,#4a7f10)", "linear-gradient(160deg,#ffb347,#f58a07 50%,#d06a00)"],
        areaShadow="0 4px 10px rgba(150,120,20,.22)", radius=12),
)

theme(
    id="toskana", name="Toskana", desc="Hügel, Zypressen und Ziegeldächer", light=True, color="#f7ecdc",
    font=dict(display='"Palatino", "Book Antiqua", serif', weight=700, spacing="0", label='"Palatino", serif', label_spacing="0.16em"),
    pal=dict(bg="#f7ecdc", surface="255, 250, 242", scrim="50, 30, 20", tint="80, 50, 30", shadow="110, 70, 40", text="#3a2418", muted="#6e5040", faint="#9a7d6a",
             accent="#b4512f", accent2="#6f7a3a", accent3="#c98a3a", grad="linear-gradient(135deg, #d4704a 0%, #a8462a 100%)", gradtext="linear-gradient(100deg, #5a2c18 0%, #a8462a 100%)",
             archiv="linear-gradient(160deg, #e08a62 0%, #c0603c 50%, #8f3f22 100%)", privat="linear-gradient(160deg, #a2a868 0%, #74803e 50%, #535d2a 100%)",
             claude="linear-gradient(110deg, #8a5a2a 0%, #c08a44 55%, #e8c487 100%)", radius="14px",
             lg_fill="linear-gradient(170deg, rgba(255, 250, 242, 0.9) 0%, rgba(252, 244, 232, 0.78) 100%)",
             lg_shadow="inset 0 0 0 1px rgba(160, 100, 60, 0.16), 0 10px 26px rgba(110, 70, 40, 0.12), 0 1px 3px rgba(110, 70, 40, 0.08)",
             lg_rim="none", lg_blur="blur(18px) saturate(120%)"),
    css="""
$R .aurora {
  background:
    radial-gradient(70% 40% at 12% 4%, rgba(255, 226, 170, 0.85), rgba(255, 226, 170, 0) 70%),
    linear-gradient(180deg, #f3e3c8 0%, #f8eedf 40%, #f5e8d4 100%);
}

/* Warme Sonne oben links, flimmert in der Hitze */
$R .aurora::before {
  left: -14vw;
  top: -10vh;
  width: 60vw;
  height: 60vw;
  border-radius: 50%;
  background: radial-gradient(closest-side, rgba(255, 214, 140, 0.95), rgba(255, 214, 140, 0.4) 50%, rgba(255, 214, 140, 0));
  animation: tosHeat 8s ease-in-out infinite alternate;
}

@keyframes tosHeat {
  to {
    transform: scale(1.06);
    opacity: 0.82;
  }
}

/* Olivenzweig oben rechts wiegt sich */
$R .aurora::after {
  right: -6vw;
  top: -2vh;
  width: min(62vw, 300px);
  height: min(46vw, 220px);
  background: {{TOS_OLIVE}} center / contain no-repeat;
  transform-origin: 100% 0;
  animation: tosSway 7s ease-in-out infinite alternate;
}

@keyframes tosSway {
  from {
    transform: rotate(-2.5deg);
  }
  to {
    transform: rotate(2.5deg);
  }
}

/* Hügel mit Zypressen, Weinreihen und einem Bauernhaus */
$R .aurora b {
  display: block;
  height: 40%;
  background: {{TOS_HILLS}} center bottom / cover no-repeat;
  -webkit-mask: linear-gradient(180deg, transparent 0, #000 22%);
  mask: linear-gradient(180deg, transparent 0, #000 22%);
}

$R .section-title > span:first-child::before {
  width: 13px;
  height: 11px;
  vertical-align: -1px;
  background-image: {{TOS_TILE}};
}

/* Bereiche: Kalkputz mit einem Olivenkranz */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: radial-gradient(120% 80% at 0% 100%, rgba(0, 0, 0, 0.14), rgba(0, 0, 0, 0) 60%);
  pointer-events: none;
}

$R .area-card::after {
  right: -18px;
  top: -18px;
  width: 92px;
  height: 92px;
  background: {{TOS_OLIVE_WHITE}} center / contain no-repeat;
  opacity: 0.32;
  animation: dzFadeScale 1.2s var(--ease) both;
  animation-delay: calc(0.15s + var(--i, 0) * 120ms);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -46px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.3),
    inset 0 -2px 0 rgba(90, 30, 10, 0.25),
    0 8px 20px rgba(168, 70, 42, 0.32);
}

$R .tab-indicator {
  border-radius: 12px;
  background: rgba(196, 96, 60, 0.12);
  box-shadow: inset 0 0 0 1px rgba(196, 96, 60, 0.3);
}

$R .tabbar {
  border-radius: 18px;
}
""",
    preview=dict(
        bg="radial-gradient(70% 40% at 12% 4%,rgba(255,226,170,.85),rgba(255,226,170,0) 70%),linear-gradient(180deg,#f3e3c8,#f8eedf 40%,#f5e8d4)",
        overlay="{{TOS_HILLS}} center bottom / 100% 42% no-repeat, {{TOS_OLIVE}} right -8px top -6px / 70px 52px no-repeat",
        title="linear-gradient(100deg,#5a2c18,#a8462a)", card="rgba(255,250,242,.9)", cardShadow="inset 0 0 0 1px rgba(160,100,60,.16), 0 4px 12px rgba(110,70,40,.12)",
        track="rgba(80,50,30,.1)", line="rgba(80,50,30,.2)", areas=["linear-gradient(160deg,#e08a62,#c0603c 50%,#8f3f22)", "linear-gradient(160deg,#a2a868,#74803e 50%,#535d2a)"],
        areaShadow="0 4px 10px rgba(110,70,40,.2)", radius=8),
)

theme(
    id="bauhaus", name="Bauhaus", desc="Kreis, Quadrat und Dreieck in Grundfarben", light=True, color="#f3efe4",
    font=dict(display='"DIN Condensed", "Avenir Next Condensed", "Arial Narrow", sans-serif', weight=700, spacing="0.02em", case="uppercase", label='"DIN Condensed", "Arial Narrow", sans-serif', label_spacing="0.14em"),
    pal=dict(bg="#f3efe4", surface="255, 255, 255", scrim="20, 20, 20", tint="21, 21, 21", shadow="21, 21, 21", text="#151515", muted="#4a4a46", faint="#7c7a72",
             accent="#1d4e9e", accent2="#e8402f", accent3="#f2b705", grad="linear-gradient(#e8402f, #e8402f)", gradtext="linear-gradient(#151515, #151515)", tabactive="#151515",
             archiv="#1d4e9e", privat="#e8402f", claude="#151515", radius="0px", radiussm="0px",
             lg_fill="linear-gradient(#fff, #fff)", lg_shadow="inset 0 0 0 2px #151515", lg_rim="none", lg_blur="none", glassborder="rgba(21, 21, 21, 0.9)"),
    flat=True,
    css="""
$R .aurora {
  background: radial-gradient(120% 80% at 50% 30%, #f6f3ea 0%, #ece6d6 100%);
}

/* Roter Kreis oben rechts – pulsiert ganz leicht */
$R .aurora::before {
  right: -14vw;
  top: 6vh;
  width: 56vw;
  height: 56vw;
  border-radius: 50%;
  background: #e8402f;
  animation: bauBreathe 9s ease-in-out infinite alternate;
}

@keyframes bauBreathe {
  to {
    transform: scale(1.07) translate(-2vw, 1vh);
  }
}

/* Blaues Quadrat unten links – kippt hin und her */
$R .aurora::after {
  left: -12vw;
  bottom: 18vh;
  width: 40vw;
  height: 40vw;
  background: #1d4e9e;
  animation: bauTilt 12s ease-in-out infinite alternate;
}

@keyframes bauTilt {
  from {
    transform: rotate(8deg);
  }
  to {
    transform: rotate(-10deg) translate(2vw, -1vh);
  }
}

/* Gelbes Dreieck, schwarzer Balken, kleiner Kreis */
$R .aurora i:nth-child(1) {
  display: block;
  right: 8vw;
  top: 50vh;
  width: 30vw;
  height: 26vw;
  background: {{BAU_TRIANGLE}} center / contain no-repeat;
  animation: bauSpin 40s linear infinite;
}

@keyframes bauSpin {
  to {
    transform: rotate(360deg);
  }
}

$R .aurora i:nth-child(2) {
  display: block;
  left: -10vw;
  top: 38vh;
  width: 120vw;
  height: 10px;
  background: #151515;
  transform: rotate(-18deg);
  animation: bauSlide 14s ease-in-out infinite alternate;
}

@keyframes bauSlide {
  to {
    translate: 0 6vh;
  }
}

$R .aurora i:nth-child(3) {
  display: block;
  left: 22vw;
  top: 14vh;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: #151515;
  animation: bauBob 6s ease-in-out infinite alternate;
}

@keyframes bauBob {
  to {
    translate: 6vw 3vh;
  }
}

/* Bögen und Linien am unteren Rand */
$R .aurora b {
  display: block;
  height: 26%;
  background: {{BAU_LINES}} left bottom / cover no-repeat;
  opacity: 0.85;
}

$R .section-title {
  color: #151515;
}

$R .section-title > span:first-child::before {
  width: 30px;
  height: 10px;
  vertical-align: 0;
  background-image: {{BAU_MARK}};
}

/* Karten, Leiste, Knöpfe: flach, schwarzer Rand, eckig */
$R .tabbar {
  box-shadow: inset 0 0 0 2px #151515, 6px 6px 0 #151515;
}

$R .tab-indicator {
  background: #f2b705;
  border: 0;
  box-shadow: inset 0 0 0 2px #151515;
}

$R .tab.active {
  color: #151515;
}

$R .btn.primary,
$R .fab {
  color: #fff;
  animation: popIn 0.5s var(--spring) both;
  box-shadow:
    inset 0 0 0 2px #151515,
    5px 5px 0 #151515;
}

$R .area-card {
  border: 0;
  box-shadow: inset 0 0 0 2px #151515, 6px 6px 0 rgba(21, 21, 21, 0.9);
}

/* Bereiche: je eine grosse Form in der Ecke */
$R .area-card::after {
  right: -24px;
  top: -24px;
  width: 92px;
  height: 92px;
  border-radius: 50%;
  background: #f2b705;
  animation: dzFadeScale 0.9s var(--spring) both;
  animation-delay: calc(0.1s + var(--i, 0) * 120ms);
}

$R .area-card.privat::after {
  border-radius: 0;
  background: {{BAU_TRIANGLE}} center / contain no-repeat;
  right: -10px;
  top: -16px;
  transform: rotate(14deg);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -46px;
  right: -30px;
  border-radius: 0;
  background: #e8402f;
  transform: rotate(45deg);
}

$R .folder-icon {
  border-radius: 50%;
  background: hsl(var(--h) 70% 48%);
  box-shadow: inset 0 0 0 2px #151515;
}

$R .folder,
$R .icon-btn {
  border-radius: 0;
}
""",
    preview=dict(
        bg="radial-gradient(circle at 100% 18%,#e8402f 0 34px,transparent 34.5px),linear-gradient(-14deg,transparent 40%,#1d4e9e 40% 62%,transparent 62%) 0 100%/60px 60px no-repeat,#f3efe4",
        overlay="{{BAU_TRIANGLE}} right 8px bottom 22px / 30px 26px no-repeat",
        title="linear-gradient(#151515,#151515)", card="#fff", cardShadow="inset 0 0 0 1.5px #151515, 3px 3px 0 #151515", track="rgba(21,21,21,.1)",
        line="rgba(21,21,21,.35)", areas=["#1d4e9e", "#e8402f"], areaShadow="inset 0 0 0 1.5px #151515, 3px 3px 0 #151515", radius=0),
)

theme(
    id="comic", name="Comic", desc="Pop-Art mit Rasterpunkten und Sprechblasen", light=True, color="#dff4fb",
    font=dict(display='"Marker Felt", "Chalkboard SE", "Comic Sans MS", sans-serif', weight=700, spacing="0.01em", label='"Marker Felt", "Chalkboard SE", sans-serif', label_spacing="0.08em"),
    pal=dict(bg="#dff4fb", surface="255, 255, 255", scrim="20, 20, 20", tint="20, 20, 20", shadow="20, 20, 20", text="#141414", muted="#3f4a52", faint="#6a7680",
             accent="#2f7de1", accent2="#ef476f", accent3="#ff9f1c", grad="linear-gradient(#ffde3b, #ffde3b)", gradtext="linear-gradient(#141414, #141414)", onaccent="#141414",
             tabactive="#141414",
             archiv="linear-gradient(160deg, #4f97f0 0%, #2f7de1 60%, #1f5fb8 100%)", privat="linear-gradient(160deg, #ff6f91 0%, #ef476f 60%, #c9304f 100%)",
             claude="linear-gradient(110deg, #ff9f1c 0%, #ff7f11 100%)", radius="16px",
             lg_fill="linear-gradient(#fff, #fff)", lg_shadow="inset 0 0 0 2.5px #141414, 4px 4px 0 #141414", lg_rim="none", lg_blur="none", glassborder="#141414"),
    flat=True,
    css="""
/* Rasterpunkte – in den Ecken kräftig, zur Mitte hin weg */
$R .aurora {
  background: linear-gradient(180deg, #d4f0fa 0%, #e6f7fc 50%, #d9f2fb 100%);
}

$R .aurora::before {
  inset: 0;
  background: radial-gradient(circle, rgba(47, 125, 225, 0.32) 1.6px, transparent 2.2px) 0 0 / 11px 11px;
  -webkit-mask: radial-gradient(130% 90% at 50% 45%, transparent 35%, #000 85%);
  mask: radial-gradient(130% 90% at 50% 45%, transparent 35%, #000 85%);
}

/* Sprechblase oben rechts wippt, „POW!“ unten links pocht */
$R .aurora::after {
  right: 3vw;
  top: calc(var(--safe-top) + 74px);
  width: 34vw;
  height: 26vw;
  background: {{COM_BUBBLE}} center / contain no-repeat;
  transform-origin: 20% 100%;
  animation: comBob 2.8s ease-in-out infinite alternate;
}

@keyframes comBob {
  from {
    transform: rotate(-4deg) translateY(0);
  }
  to {
    transform: rotate(3deg) translateY(-6px);
  }
}

$R .aurora i:nth-child(1) {
  display: block;
  left: -6vw;
  bottom: 16vh;
  width: 40vw;
  height: 40vw;
  background: {{COM_POW}} center / contain no-repeat;
  animation: comPow 1.6s cubic-bezier(0.3, 1.6, 0.5, 1) infinite alternate;
}

@keyframes comPow {
  from {
    transform: scale(0.92) rotate(-4deg);
  }
  to {
    transform: scale(1.04) rotate(3deg);
  }
}

$R .aurora i:nth-child(2) {
  display: block;
  right: -4vw;
  top: 52vh;
  width: 26vw;
  height: 26vw;
  background: {{COM_ZAP}} center / contain no-repeat;
  animation: comPow 2.2s cubic-bezier(0.3, 1.6, 0.5, 1) -1s infinite alternate;
}

/* Tempolinien */
$R .aurora i:nth-child(3) {
  display: block;
  left: 0;
  right: 0;
  top: 30vh;
  height: 40vh;
  background: repeating-linear-gradient(-12deg, transparent 0 46px, rgba(20, 20, 20, 0.07) 46px 49px, transparent 49px 110px);
  -webkit-mask: linear-gradient(90deg, transparent, #000 30%, transparent 70%);
  mask: linear-gradient(90deg, transparent, #000 30%, transparent 70%);
  animation: comSpeed 3s linear infinite;
}

@keyframes comSpeed {
  from {
    transform: translateX(-30%);
    opacity: 0;
  }
  30%,
  70% {
    opacity: 1;
  }
  to {
    transform: translateX(30%);
    opacity: 0;
  }
}

$R .section-title {
  color: #141414;
}

$R .section-title > span:first-child::before {
  width: 15px;
  height: 15px;
  vertical-align: -3px;
  background-image: {{COM_STAR}};
}

$R .tabbar {
  box-shadow: inset 0 0 0 2.5px #141414, 5px 5px 0 #141414;
}

$R .tab-indicator {
  border: 0;
  background: #ffde3b;
  box-shadow: inset 0 0 0 2.5px #141414;
}

$R .tab.active {
  color: #141414;
}

$R .btn.primary,
$R .fab {
  animation: popIn 0.5s var(--spring) both;
  box-shadow:
    inset 0 0 0 2.5px #141414,
    4px 4px 0 #141414;
}

$R .area-card {
  border: 0;
  box-shadow: inset 0 0 0 2.5px #141414, 5px 5px 0 #141414;
}

/* Bereiche: Rasterpunkte in der Ecke und ein kleiner Stern, der aufpoppt */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.4) 1.6px, transparent 2.2px) 0 0 / 9px 9px;
  -webkit-mask: radial-gradient(90% 90% at 100% 0%, #000 20%, transparent 70%);
  mask: radial-gradient(90% 90% at 100% 0%, #000 20%, transparent 70%);
  pointer-events: none;
}

$R .area-card::after {
  right: 12px;
  top: 10px;
  width: 30px;
  height: 30px;
  background: {{COM_STAR}} center / contain no-repeat;
  animation: dzFadeScale 0.7s cubic-bezier(0.3, 1.8, 0.5, 1) both;
  animation-delay: calc(0.2s + var(--i, 0) * 140ms);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -15px;
  right: 16px;
}

$R .folder-icon {
  box-shadow: inset 0 0 0 2px #141414;
}
""",
    preview=dict(
        bg="radial-gradient(circle,rgba(47,125,225,.32) 1px,transparent 1.5px) 0 0/6px 6px,#dff4fb",
        overlay="{{COM_POW}} left -14px bottom -6px / 54px 54px no-repeat, {{COM_BUBBLE}} right 4px top 2px / 42px 32px no-repeat",
        title="linear-gradient(#141414,#141414)", card="#fff", cardShadow="inset 0 0 0 1.5px #141414, 3px 3px 0 #141414", track="rgba(20,20,20,.1)",
        line="rgba(20,20,20,.3)", areas=["linear-gradient(160deg,#4f97f0,#2f7de1 60%,#1f5fb8)", "linear-gradient(160deg,#ff6f91,#ef476f 60%,#c9304f)"],
        areaShadow="inset 0 0 0 1.5px #141414, 3px 3px 0 #141414", radius=8),
)

theme(
    id="seifenblasen", name="Seifenblasen", desc="Schillernde Blasen steigen auf", light=True, color="#eef4fe",
    font=dict(display='"Hiragino Maru Gothic ProN", "Arial Rounded MT Bold", sans-serif', weight=700, spacing="-0.01em", label='"Hiragino Maru Gothic ProN", sans-serif', label_spacing="0.12em"),
    pal=dict(bg="#eef4fe", surface="255, 255, 255", scrim="30, 30, 60", tint="44, 40, 90", shadow="80, 70, 140", text="#25224a", muted="#57537e", faint="#8682a8",
             accent="#6c5ce7", accent2="#22b8cf", accent3="#ff6fb5", grad="linear-gradient(120deg, #7c5cff 0%, #22b8cf 50%, #ff6fb5 100%)",
             gradtext="linear-gradient(100deg, #5b45d6 0%, #1c9fb8 55%, #d6449a 100%)",
             archiv="linear-gradient(150deg, #8ab4ff 0%, #6a8dff 40%, #57c7d4 100%)", privat="linear-gradient(150deg, #ff9ecb 0%, #f472b6 45%, #fb923c 100%)",
             claude="linear-gradient(110deg, #f59e0b 0%, #f472b6 100%)", radius="26px",
             lg_fill="linear-gradient(168deg, rgba(255, 255, 255, 0.72) 0%, rgba(255, 255, 255, 0.48) 60%, rgba(255, 255, 255, 0.6) 100%)",
             lg_shadow="inset 0 1.5px 0.5px -0.5px #fff, inset 0 0 0 0.5px rgba(44, 40, 90, 0.08), 0 10px 30px rgba(80, 70, 140, 0.12)",
             lg_rim="linear-gradient(130deg, #ff9fd6 0%, #9fe3ff 25%, rgba(255, 255, 255, 0) 45%, rgba(255, 255, 255, 0) 60%, #fff59a 80%, #c3a6ff 100%)",
             lg_blur="blur(26px) saturate(160%)"),
    css="""
$R .aurora {
  background:
    radial-gradient(70% 40% at 20% 10%, rgba(196, 225, 255, 0.9), rgba(196, 225, 255, 0) 70%),
    radial-gradient(70% 40% at 90% 80%, rgba(255, 214, 236, 0.8), rgba(255, 214, 236, 0) 70%),
    linear-gradient(180deg, #edf4ff 0%, #f6f0fc 60%, #fdf1f6 100%);
}

/* Zwei grosse Blasen treiben langsam */
$R .aurora::before {
  right: -16vw;
  top: 8vh;
  width: 58vw;
  height: 58vw;
  background: {{BUB_A}} center / contain no-repeat;
  animation: bubDrift 16s ease-in-out infinite alternate;
}

$R .aurora::after {
  left: -14vw;
  top: 56vh;
  width: 44vw;
  height: 44vw;
  background: {{BUB_B}} center / contain no-repeat;
  animation: bubDrift 19s ease-in-out -7s infinite alternate-reverse;
}

@keyframes bubDrift {
  from {
    transform: translate(0, 0) scale(1, 1);
  }
  50% {
    transform: translate(3vw, -3vh) scale(1.03, 0.97);
  }
  to {
    transform: translate(-2vw, -6vh) scale(0.98, 1.02);
  }
}

/* Kleine Blasen steigen von unten auf, wackeln dabei hin und her (je zwei pro Ebene) */
$R .aurora i {
  display: block;
  bottom: -60px;
  width: 46px;
  height: 46px;
  background: {{BUB_C}} center / contain no-repeat;
  animation: bubRise 18s linear infinite;
}

$R .aurora i::before {
  content: "";
  position: absolute;
  left: 60px;
  top: 40px;
  width: 22px;
  height: 22px;
  background: {{BUB_A}} center / contain no-repeat;
  animation: bubWobble 2.6s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(1) {
  left: 12vw;
}

$R .aurora i:nth-child(2) {
  left: 52vw;
  width: 32px;
  height: 32px;
  animation-duration: 23s;
  animation-delay: -9s;
}

$R .aurora i:nth-child(3) {
  left: 78vw;
  width: 58px;
  height: 58px;
  animation-duration: 27s;
  animation-delay: -17s;
}

@keyframes bubRise {
  0% {
    transform: translate(0, 0);
    opacity: 0;
  }
  6% {
    opacity: 1;
  }
  25% {
    transform: translate(4vw, -30vh);
  }
  50% {
    transform: translate(-3vw, -60vh);
  }
  75% {
    transform: translate(5vw, -90vh);
    opacity: 1;
  }
  100% {
    transform: translate(0, -118vh);
    opacity: 0;
  }
}

@keyframes bubWobble {
  to {
    transform: translate(-10px, -6px) scale(1.1, 0.92);
  }
}

$R .section-title > span:first-child::before {
  width: 12px;
  height: 12px;
  vertical-align: -1px;
  background-image: {{BUB_A}};
}

/* Bereiche: eine Blase steigt in der Karte auf */
$R .area-card::after {
  right: 18px;
  bottom: -40px;
  width: 44px;
  height: 44px;
  background: {{BUB_C}} center / contain no-repeat;
  opacity: 0.9;
  animation: bubCard 6s ease-in infinite;
  animation-delay: calc(var(--i, 0) * -2s);
}

@keyframes bubCard {
  0% {
    transform: translate(0, 0) scale(0.6);
    opacity: 0;
  }
  15% {
    opacity: 0.9;
  }
  100% {
    transform: translate(-14px, -170px) scale(1);
    opacity: 0;
  }
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.45),
    0 0 0 3px rgba(255, 255, 255, 0.55),
    0 10px 26px rgba(108, 92, 231, 0.3);
}

$R .tab-indicator {
  background:
    radial-gradient(100% 90% at 30% 10%, rgba(255, 255, 255, 0.95), rgba(255, 255, 255, 0.4) 60%),
    linear-gradient(120deg, rgba(255, 159, 214, 0.4), rgba(159, 227, 255, 0.4), rgba(255, 245, 154, 0.4));
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.9), 0 4px 14px rgba(108, 92, 231, 0.18);
}
""",
    preview=dict(
        bg="radial-gradient(70% 40% at 20% 10%,rgba(196,225,255,.9),rgba(196,225,255,0) 70%),linear-gradient(180deg,#edf4ff,#f6f0fc 60%,#fdf1f6)",
        overlay="{{BUB_A}} right -20px top 6px / 62px 62px no-repeat, {{BUB_B}} left -12px bottom 8px / 46px 46px no-repeat, {{BUB_C}} left 60px top 22px / 14px 14px no-repeat",
        title="linear-gradient(100deg,#5b45d6,#1c9fb8 55%,#d6449a)", card="linear-gradient(168deg,rgba(255,255,255,.78),rgba(255,255,255,.52))",
        cardShadow="inset 0 0 0 1px rgba(255,255,255,.9), 0 4px 12px rgba(80,70,140,.12)", track="rgba(44,40,90,.1)", line="rgba(44,40,90,.2)",
        areas=["linear-gradient(150deg,#8ab4ff,#6a8dff 40%,#57c7d4)", "linear-gradient(150deg,#ff9ecb,#f472b6 45%,#fb923c)"], areaShadow="0 4px 12px rgba(80,70,140,.2)", radius=13),
)

theme(
    id="mohn", name="Mohnfeld", desc="Roter Mohn im goldenen Kornfeld", light=True, color="#e8eff3",
    font=dict(display='"Georgia", "Times New Roman", serif', weight=700, style="italic", spacing="-0.01em", label='"Georgia", serif', label_spacing="0.14em"),
    pal=dict(bg="#f7efdc", surface="255, 252, 245", scrim="40, 25, 15", tint="70, 45, 20", shadow="110, 80, 30", text="#2e2012", muted="#634d33", faint="#937a5d",
             accent="#c81d2a", accent2="#3f63c8", accent3="#c9922e", grad="linear-gradient(135deg, #ef3b45 0%, #b5121c 100%)", gradtext="linear-gradient(100deg, #5a1a12 0%, #c81d2a 100%)",
             archiv="linear-gradient(160deg, #6f8fe6 0%, #4a6fd6 50%, #2f4fa8 100%)", privat="linear-gradient(160deg, #f0525c 0%, #d62835 50%, #a6141f 100%)",
             claude="linear-gradient(110deg, #9a6420 0%, #d9a441 55%, #f2d28a 100%)", radius="18px", **glass_light("70, 45, 20", 0.86, 0.68, "#fff", "110, 80, 30")),
    css="""
$R .aurora {
  background:
    radial-gradient(60% 30% at 86% 6%, rgba(255, 246, 214, 0.95), rgba(255, 246, 214, 0) 70%),
    linear-gradient(180deg, #e7eff3 0%, #f6f1e4 38%, #f7ecd2 100%);
}

/* Sonne */
$R .aurora::before {
  right: -10vw;
  top: -6vh;
  width: 50vw;
  height: 50vw;
  border-radius: 50%;
  background: radial-gradient(closest-side, #fff7da 0%, rgba(255, 238, 180, 0.7) 45%, rgba(255, 238, 180, 0));
  animation: lavSun 12s ease-in-out infinite alternate;
}

/* Kornfeld mit Mohn – wogt im Wind */
$R .aurora b {
  display: block;
  height: 46%;
  background: {{POP_FIELD}} center bottom / cover no-repeat;
  -webkit-mask: linear-gradient(180deg, transparent 0, #000 14%);
  mask: linear-gradient(180deg, transparent 0, #000 14%);
  transform-origin: 50% 100%;
  animation: popWave 6s ease-in-out infinite alternate;
}

@keyframes popWave {
  from {
    transform: skewX(-1.2deg);
  }
  to {
    transform: skewX(1.2deg);
  }
}

/* Grosse Mohnblumen ganz vorne links */
$R .aurora::after {
  left: -6vw;
  bottom: -2vh;
  width: 40vw;
  height: 64vw;
  background: {{POP_FRONT}} left bottom / contain no-repeat;
  transform-origin: 30% 100%;
  animation: popSway 4.5s ease-in-out infinite alternate;
}

@keyframes popSway {
  from {
    transform: rotate(-3deg);
  }
  to {
    transform: rotate(3deg);
  }
}

/* Eine Hummel brummt herum, zwei Blütenblätter treiben im Wind */
$R .aurora i:nth-child(1) {
  display: block;
  left: 0;
  top: 0;
  width: 26px;
  height: 20px;
  background: {{POP_BEE}} center / contain no-repeat;
  animation: popBee 22s ease-in-out infinite;
}

@keyframes popBee {
  0% {
    transform: translate(-10vw, 58vh) rotate(4deg);
  }
  20% {
    transform: translate(30vw, 50vh) rotate(-6deg);
  }
  35% {
    transform: translate(46vw, 60vh) rotate(8deg);
  }
  55% {
    transform: translate(64vw, 46vh) rotate(-4deg);
  }
  75% {
    transform: translate(82vw, 56vh) rotate(6deg);
  }
  100% {
    transform: translate(110vw, 48vh) rotate(0deg);
  }
}

$R .aurora i:nth-child(2),
$R .aurora i:nth-child(3) {
  display: block;
  left: -20px;
  top: 30vh;
  width: 16px;
  height: 13px;
  background: {{POP_PETAL}} center / contain no-repeat;
  animation: popPetal 17s linear infinite;
}

$R .aurora i:nth-child(3) {
  top: 46vh;
  width: 12px;
  height: 10px;
  animation-duration: 23s;
  animation-delay: -11s;
}

@keyframes popPetal {
  0% {
    transform: translate(0, 0) rotate(0deg);
    opacity: 0;
  }
  8% {
    opacity: 1;
  }
  50% {
    transform: translate(55vw, -8vh) rotate(260deg);
  }
  92% {
    opacity: 1;
  }
  100% {
    transform: translate(110vw, 4vh) rotate(520deg);
    opacity: 0;
  }
}

$R .section-title > span:first-child::before {
  width: 14px;
  height: 14px;
  vertical-align: -2px;
  background-image: {{POP_ICON}};
}

/* Bereiche: Halme wiegen sich am Kartenrand */
$R .area-card::after {
  right: 10px;
  bottom: -6px;
  width: 54px;
  height: 90px;
  background: {{POP_FRONT}} right bottom / contain no-repeat;
  opacity: 0.32;
  filter: brightness(0) invert(1);
  transform-origin: 70% 100%;
  animation: popSway 3.4s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.1s);
}

$R .area-card.claude::after {
  height: 74px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.3),
    0 8px 22px rgba(200, 29, 42, 0.32);
}

$R .tab-indicator {
  background: rgba(239, 59, 69, 0.1);
  box-shadow: inset 0 0 0 1px rgba(200, 29, 42, 0.26);
}
""",
    preview=dict(
        bg="radial-gradient(60% 30% at 86% 6%,rgba(255,246,214,.95),rgba(255,246,214,0) 70%),linear-gradient(180deg,#e7eff3,#f6f1e4 38%,#f7ecd2)",
        overlay="{{POP_FIELD}} center bottom / 100% 46% no-repeat",
        title="linear-gradient(100deg,#5a1a12,#c81d2a)", card="rgba(255,252,245,.88)", cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(110,80,30,.14)",
        track="rgba(70,45,20,.1)", line="rgba(70,45,20,.2)", areas=["linear-gradient(160deg,#6f8fe6,#4a6fd6 50%,#2f4fa8)", "linear-gradient(160deg,#f0525c,#d62835 50%,#a6141f)"],
        areaShadow="0 4px 10px rgba(110,80,30,.2)", radius=9),
)

theme(
    id="heft", name="Heft", desc="Häuschenpapier mit Kritzeleien", light=True, color="#fdfdfb",
    font=dict(display='"Bradley Hand", "Noteworthy", "Segoe Print", cursive', weight=700, spacing="0", label='"Bradley Hand", "Noteworthy", cursive', label_spacing="0.06em"),
    pal=dict(bg="#fdfdfb", surface="255, 255, 255", scrim="20, 30, 60", tint="33, 72, 184", shadow="33, 50, 100", text="#1a2440", muted="#45527a", faint="#7a84a3",
             accent="#2148b8", accent2="#d6402c", accent3="#2f9e5f", grad="linear-gradient(#2148b8, #2148b8)", gradtext="linear-gradient(#1a3a9e, #1a3a9e)", tabactive="#2148b8",
             archiv="linear-gradient(160deg, #4f78e0 0%, #2c5fd6 50%, #1d3f9e 100%)", privat="linear-gradient(160deg, #4cbf80 0%, #2f9e5f 50%, #1f7444 100%)",
             claude="linear-gradient(110deg, #e0662c 0%, #f08c3a 60%, #f7b06a 100%)", radius="12px",
             lg_fill="linear-gradient(#fff, #fff)", lg_shadow="inset 0 0 0 1.6px rgba(33, 72, 184, 0.5), 2px 3px 0 rgba(33, 72, 184, 0.12)", lg_rim="none", lg_blur="none",
             glassborder="rgba(33, 72, 184, 0.4)"),
    flat=True,
    css="""
/* Häuschenpapier (5 mm) mit rotem Korrekturrand rechts */
$R .aurora {
  background:
    linear-gradient(90deg, transparent calc(100% - 16px), rgba(214, 64, 44, 0.55) calc(100% - 16px) calc(100% - 14.5px), transparent calc(100% - 14.5px)),
    linear-gradient(rgba(70, 120, 200, 0.2) 1px, transparent 1px) 0 0 / 20px 20px,
    linear-gradient(90deg, rgba(70, 120, 200, 0.2) 1px, transparent 1px) 0 0 / 20px 20px,
    #fdfdfb;
}

/* Kugelschreiber-Kritzeleien */
$R .aurora::before {
  inset: 0;
  background: {{HEFT_DOODLES}} center / cover no-repeat;
}

/* Ein Papierflieger zieht ab und zu durchs Bild, mit gestrichelter Spur */
$R .aurora::after {
  left: 0;
  top: 0;
  width: 70vw;
  height: 28vw;
  background: {{HEFT_TRAIL}} center / contain no-repeat;
  opacity: 0;
  animation: heftTrail 20s ease-in-out infinite;
}

@keyframes heftTrail {
  0%,
  12% {
    transform: translate(-8vw, 64vh);
    opacity: 0;
  }
  30% {
    opacity: 0.8;
  }
  48%,
  100% {
    transform: translate(-8vw, 64vh);
    opacity: 0;
  }
}

$R .aurora i:nth-child(1) {
  display: block;
  left: 0;
  top: 0;
  width: 46px;
  height: 30px;
  background: {{HEFT_PLANE}} center / contain no-repeat;
  animation: heftPlane 20s ease-in-out infinite;
}

@keyframes heftPlane {
  0% {
    transform: translate(-14vw, 86vh) rotate(-12deg);
  }
  14% {
    transform: translate(10vw, 80vh) rotate(-30deg);
  }
  24% {
    transform: translate(28vw, 70vh) rotate(4deg);
  }
  34% {
    transform: translate(48vw, 74vh) rotate(-8deg);
  }
  48% {
    transform: translate(70vw, 62vh) rotate(-42deg);
  }
  60%,
  100% {
    transform: translate(110vw, 40vh) rotate(-40deg);
  }
}

/* Ringbindung am linken Rand */
$R .aurora b {
  display: block;
  top: 0;
  right: auto;
  width: 22px;
  background: {{HEFT_RINGS}} 0 6px / 22px 34px repeat-y;
}

$R .section-title {
  color: #2148b8;
}

$R .section-title > span:first-child::before {
  width: 14px;
  height: 14px;
  vertical-align: -2px;
  background-image: {{HEFT_CHECK}};
}

/* Leuchtmarker statt Glas */
$R .tab-indicator {
  border: 0;
  border-radius: 8px;
  background: linear-gradient(100deg, rgba(255, 233, 77, 0.8), rgba(255, 233, 77, 0.6));
  box-shadow: none;
  transform: rotate(-1.2deg);
}

$R .btn.primary,
$R .fab {
  color: #fff;
  border-radius: 14px 18px 12px 20px;
  animation: popIn 0.5s var(--spring) both;
  box-shadow:
    inset 0 0 0 2px #142f7d,
    3px 4px 0 rgba(33, 72, 184, 0.25);
}

$R .tabbar {
  border-radius: 16px 20px 14px 22px;
}

$R .area-card {
  border: 0;
  border-radius: 14px 18px 12px 20px;
}

/* Bereiche: Karopapier und ein Stern, der gezeichnet wird */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background:
    linear-gradient(rgba(255, 255, 255, 0.14) 1px, transparent 1px) 0 0 / 14px 14px,
    linear-gradient(90deg, rgba(255, 255, 255, 0.14) 1px, transparent 1px) 0 0 / 14px 14px;
  pointer-events: none;
}

$R .area-card::after {
  right: 12px;
  top: 10px;
  width: 40px;
  height: 40px;
  background: {{HEFT_STAR_WHITE}} center / contain no-repeat;
  opacity: 0.7;
  animation: heftDoodle 3s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1s);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -20px;
}

@keyframes heftDoodle {
  from {
    transform: rotate(-8deg) scale(0.92);
  }
  to {
    transform: rotate(6deg) scale(1.05);
  }
}

$R .folder,
$R .icon-btn {
  box-shadow: inset 0 0 0 1.4px rgba(33, 72, 184, 0.45);
}
""",
    preview=dict(
        bg="linear-gradient(90deg,transparent 141px,rgba(214,64,44,.55) 141px 142px,transparent 142px),linear-gradient(rgba(70,120,200,.22) 1px,transparent 1px) 0 0/8px 8px,linear-gradient(90deg,rgba(70,120,200,.22) 1px,transparent 1px) 0 0/8px 8px,#fdfdfb",
        overlay="{{HEFT_PLANE}} right 14px bottom 14px / 26px 17px no-repeat",
        title="linear-gradient(#1a3a9e,#1a3a9e)", card="#fff", cardShadow="inset 0 0 0 1px rgba(33,72,184,.5), 1px 2px 0 rgba(33,72,184,.12)", track="rgba(33,72,184,.1)",
        line="rgba(33,72,184,.3)", areas=["linear-gradient(160deg,#4f78e0,#2c5fd6 50%,#1d3f9e)", "linear-gradient(160deg,#4cbf80,#2f9e5f 50%,#1f7444)"],
        areaShadow="0 2px 6px rgba(33,50,100,.2)", radius=7),
)

theme(
    id="marmor", name="Marmor", desc="Weisser Marmor mit Goldadern", light=True, color="#f7f5f1",
    font=dict(display='"Bodoni 72", "Didot", "Bodoni MT", serif', weight=400, spacing="0.01em", label='"Bodoni 72 Smallcaps", "Bodoni 72", serif', label_spacing="0.24em"),
    pal=dict(bg="#f7f5f1", surface="255, 254, 251", scrim="30, 28, 24", tint="60, 54, 44", shadow="80, 70, 50", text="#24201a", muted="#5b5448", faint="#8a8274",
             accent="#a8781f", accent2="#3f5f50", accent3="#7a6a58", grad="linear-gradient(120deg, #c8962f 0%, #f3d27a 45%, #b8892d 70%, #e6c46a 100%)",
             gradtext="linear-gradient(100deg, #24201a 0%, #5b4a2a 60%, #a8781f 100%)", onaccent="#2a1f0a", tabactive="#24201a",
             archiv="linear-gradient(150deg, #4f7a66 0%, #2f5546 55%, #1d3a2f 100%)", privat="linear-gradient(150deg, #4a4744 0%, #2a2826 55%, #151413 100%)",
             claude="linear-gradient(110deg, #b87a68 0%, #d9a594 55%, #efd1c4 100%)", radius="6px", radiussm="4px",
             lg_fill="linear-gradient(168deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.78) 100%)",
             lg_shadow="inset 0 0 0 1px rgba(184, 137, 45, 0.42), 0 12px 30px rgba(80, 70, 50, 0.12), 0 1px 3px rgba(80, 70, 50, 0.08)",
             lg_rim="linear-gradient(130deg, #f3d27a 0%, rgba(243, 210, 122, 0) 30%, rgba(243, 210, 122, 0) 70%, #c8962f 100%)", lg_blur="blur(14px) saturate(110%)"),
    css="""
/* Weisser Marmor mit grauen Adern */
$R .aurora {
  background:
    {{MAR_WHITE}} center / cover no-repeat,
    #f7f5f1;
}

/* Goldadern */
$R .aurora::before {
  inset: 0;
  background: {{MAR_GOLD}} center / cover no-repeat;
}

/* Ein Lichtschein gleitet über das Gold (nur die Adern leuchten auf) */
$R .aurora b {
  display: block;
  top: 0;
  overflow: hidden;
  -webkit-mask: {{MAR_GOLD_MASK}} center / cover no-repeat;
  mask: {{MAR_GOLD_MASK}} center / cover no-repeat;
}

$R .aurora b::before {
  content: "";
  position: absolute;
  top: -20%;
  bottom: -20%;
  left: -60%;
  width: 60%;
  background: linear-gradient(100deg, rgba(255, 255, 255, 0) 0%, rgba(255, 250, 220, 0.95) 50%, rgba(255, 255, 255, 0) 100%);
  transform: rotate(14deg);
  animation: marGlint 9s ease-in-out infinite;
}

@keyframes marGlint {
  0% {
    translate: 0 0;
  }
  60%,
  100% {
    translate: 280% 0;
  }
}

/* Polierter Glanz über der ganzen Fläche */
$R .aurora::after {
  inset: 0;
  background: linear-gradient(125deg, rgba(255, 255, 255, 0) 30%, rgba(255, 255, 255, 0.5) 45%, rgba(255, 255, 255, 0) 60%);
  animation: marPolish 14s ease-in-out infinite alternate;
}

@keyframes marPolish {
  from {
    transform: translateX(-30%);
  }
  to {
    transform: translateX(30%);
  }
}

$R .section-title > span:first-child::before {
  width: 9px;
  height: 9px;
  vertical-align: 0;
  background-image: {{MAR_DIAMOND}};
}

$R .topbar-title h1 {
  font-weight: 400;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.6),
    inset 0 -1px 0 rgba(120, 80, 10, 0.35),
    0 8px 22px rgba(168, 120, 31, 0.3);
}

$R .tab-indicator {
  border-radius: 4px;
  background: linear-gradient(180deg, rgba(243, 210, 122, 0.25), rgba(200, 150, 47, 0.18));
  box-shadow: inset 0 0 0 1px rgba(184, 137, 45, 0.5);
}

$R .tabbar {
  border-radius: 8px;
}

/* Bereiche: Verde, Nero und Rosa mit hellen Adern, ein Lichtschein gleitet darüber */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: {{MAR_VEINS_WHITE}} center / 260px 260px;
  opacity: 0.55;
  pointer-events: none;
}

$R .area-card::after {
  top: -40%;
  bottom: -40%;
  left: -40%;
  width: 30%;
  background: linear-gradient(100deg, rgba(255, 255, 255, 0), rgba(255, 255, 255, 0.28), rgba(255, 255, 255, 0));
  transform: rotate(18deg);
  animation: marCard 7s ease-in-out infinite;
  animation-delay: calc(var(--i, 0) * 1.2s);
}

@keyframes marCard {
  0% {
    translate: 0 0;
  }
  45%,
  100% {
    translate: 560% 0;
  }
}

$R .area-card {
  border: 1px solid rgba(243, 210, 122, 0.55);
}

$R .area-card.claude {
  color: #3a2018;
}
""",
    preview=dict(
        bg="linear-gradient(125deg,transparent 30%,rgba(255,255,255,.5) 45%,transparent 60%),#f7f5f1",
        overlay="{{MAR_WHITE}} center / cover no-repeat, {{MAR_GOLD}} center / cover no-repeat",
        title="linear-gradient(100deg,#24201a,#5b4a2a 60%,#a8781f)", card="rgba(255,255,255,.88)", cardShadow="inset 0 0 0 1px rgba(184,137,45,.5), 0 4px 12px rgba(80,70,50,.12)",
        track="rgba(60,54,44,.1)", line="rgba(60,54,44,.2)", areas=["linear-gradient(150deg,#4f7a66,#2f5546 55%,#1d3a2f)", "linear-gradient(150deg,#4a4744,#2a2826 55%,#151413)"],
        areaShadow="inset 0 0 0 1px rgba(243,210,122,.6), 0 4px 10px rgba(80,70,50,.2)", radius=3),
)

theme(
    id="herbst", name="Herbst", desc="Buntes Laub fällt im Wald", light=True, color="#f8ead4",
    font=dict(display='"Charter", "Georgia", serif', weight=700, spacing="-0.01em", label='"Charter", "Georgia", serif', label_spacing="0.14em"),
    pal=dict(bg="#f8ead4", surface="255, 250, 241", scrim="45, 25, 10", tint="80, 45, 20", shadow="120, 70, 30", text="#3a2010", muted="#6e4a30", faint="#9a7a60",
             accent="#c4531f", accent2="#8a1f3a", accent3="#ca8a04", grad="linear-gradient(135deg, #e07a2a 0%, #b8401a 100%)", gradtext="linear-gradient(100deg, #5a2410 0%, #c4531f 100%)",
             archiv="linear-gradient(160deg, #e8783a 0%, #c2410c 50%, #8a2c0a 100%)", privat="linear-gradient(160deg, #c4405e 0%, #9f1239 50%, #6b0f2a 100%)",
             claude="linear-gradient(110deg, #8a5a00 0%, #ca8a04 55%, #ecc458 100%)", radius="16px", **glass_light("80, 45, 20", 0.86, 0.68, "#fff", "120, 70, 30")),
    css="""
$R .aurora {
  background:
    radial-gradient(70% 40% at 80% 0%, rgba(255, 220, 160, 0.8), rgba(255, 220, 160, 0) 70%),
    linear-gradient(180deg, #f6e3c4 0%, #f9eedc 45%, #f2dcbc 100%);
}

/* Ast mit Herbstlaub oben links */
$R .aurora::before {
  left: -8vw;
  top: -2vh;
  width: min(78vw, 360px);
  height: min(45vw, 206px);
  background: {{AUT_BRANCH}} center / contain no-repeat;
  transform-origin: 0 0;
  animation: autSway 8s ease-in-out infinite alternate;
}

@keyframes autSway {
  from {
    transform: rotate(-1.5deg);
  }
  to {
    transform: rotate(2deg);
  }
}

/* Waldboden mit Laub und Pilzen */
$R .aurora b {
  display: block;
  height: 22%;
  background: {{AUT_FLOOR}} center bottom / cover no-repeat;
  -webkit-mask: linear-gradient(180deg, transparent 0, #000 30%);
  mask: linear-gradient(180deg, transparent 0, #000 30%);
}

/* Blätter fallen und trudeln – je zwei pro Ebene, verschiedene Arten */
$R .aurora i {
  display: block;
  top: -60px;
  width: 30px;
  height: 30px;
  background: {{AUT_MAPLE}} center / contain no-repeat;
  animation: autFall 19s linear infinite;
}

$R .aurora i::before {
  content: "";
  position: absolute;
  left: 34vw;
  top: -24vh;
  width: 22px;
  height: 34px;
  background: {{AUT_OAK}} center / contain no-repeat;
  animation: autTwirl 3.4s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(1) {
  left: 8vw;
}

$R .aurora i:nth-child(2) {
  left: 44vw;
  width: 24px;
  height: 34px;
  background-image: {{AUT_BIRCH}};
  animation-duration: 24s;
  animation-delay: -8s;
}

$R .aurora i:nth-child(3) {
  left: 70vw;
  width: 26px;
  height: 26px;
  background-image: {{AUT_MAPLE_Y}};
  animation-duration: 21s;
  animation-delay: -15s;
}

@keyframes autFall {
  0% {
    transform: translate(0, 0) rotate(0deg);
    opacity: 0;
  }
  5% {
    opacity: 1;
  }
  25% {
    transform: translate(12vw, 28vh) rotate(140deg);
  }
  50% {
    transform: translate(-4vw, 56vh) rotate(300deg);
  }
  75% {
    transform: translate(14vw, 84vh) rotate(470deg);
    opacity: 1;
  }
  100% {
    transform: translate(4vw, 112vh) rotate(620deg);
    opacity: 0;
  }
}

@keyframes autTwirl {
  from {
    transform: rotate(-30deg) scaleX(1);
  }
  to {
    transform: rotate(40deg) scaleX(0.5);
  }
}

$R .section-title > span:first-child::before {
  width: 14px;
  height: 14px;
  vertical-align: -2px;
  background-image: {{AUT_MAPLE}};
}

/* Bereiche: ein Blatt trudelt durch die Karte */
$R .area-card::after {
  right: 22px;
  top: -30px;
  width: 30px;
  height: 30px;
  background: {{AUT_LEAF_WHITE}} center / contain no-repeat;
  opacity: 0.5;
  animation: autCard 7s ease-in-out infinite;
  animation-delay: calc(var(--i, 0) * -2.3s);
}

@keyframes autCard {
  0% {
    transform: translate(0, 0) rotate(0deg);
    opacity: 0;
  }
  15% {
    opacity: 0.55;
  }
  50% {
    transform: translate(-18px, 80px) rotate(160deg);
  }
  85% {
    opacity: 0.55;
  }
  100% {
    transform: translate(6px, 170px) rotate(320deg);
    opacity: 0;
  }
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.3),
    0 8px 22px rgba(196, 83, 31, 0.32);
}

$R .tab-indicator {
  background: rgba(224, 122, 42, 0.13);
  box-shadow: inset 0 0 0 1px rgba(196, 83, 31, 0.28);
}
""",
    preview=dict(
        bg="radial-gradient(70% 40% at 80% 0%,rgba(255,220,160,.8),rgba(255,220,160,0) 70%),linear-gradient(180deg,#f6e3c4,#f9eedc 45%,#f2dcbc)",
        overlay="{{AUT_BRANCH}} left -10px top -4px / 96px 56px no-repeat, {{AUT_FLOOR}} center bottom / 100% 22% no-repeat, {{AUT_MAPLE_Y}} right 18px top 40px / 12px 12px no-repeat",
        title="linear-gradient(100deg,#5a2410,#c4531f)", card="rgba(255,250,241,.88)", cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(120,70,30,.14)", track="rgba(80,45,20,.1)",
        line="rgba(80,45,20,.2)", areas=["linear-gradient(160deg,#e8783a,#c2410c 50%,#8a2c0a)", "linear-gradient(160deg,#c4405e,#9f1239 50%,#6b0f2a)"],
        areaShadow="0 4px 10px rgba(120,70,30,.2)", radius=8),
)

theme(
    id="koralle", name="Koralle", desc="Korallenriff im seichten Wasser", light=True, color="#d6f4f2",
    font=dict(display='"Trebuchet MS", "Avenir Next", sans-serif', weight=700, spacing="-0.01em", label='"Trebuchet MS", sans-serif', label_spacing="0.12em"),
    pal=dict(bg="#d6f4f2", surface="250, 255, 255", scrim="10, 40, 50", tint="14, 70, 80", shadow="20, 90, 100", text="#0f3a40", muted="#3c6a70", faint="#6b9399",
             accent="#0e8a8a", accent2="#ff6b5b", accent3="#f6a04d", grad="linear-gradient(135deg, #ff8e72 0%, #ff5f6d 100%)", gradtext="linear-gradient(100deg, #0f4a52 0%, #0e8a8a 100%)",
             archiv="linear-gradient(160deg, #2cc6b6 0%, #14a3a0 50%, #0e7490 100%)", privat="linear-gradient(160deg, #ff9a8a 0%, #ff6b5b 50%, #e0484a 100%)",
             claude="linear-gradient(110deg, #c4782a 0%, #f2a44a 55%, #f9d48a 100%)", radius="22px",
             **glass_light("14, 70, 80", 0.72, 0.5, "#fff", "20, 90, 100")),
    css="""
$R .aurora {
  background: linear-gradient(180deg, #e6faf8 0%, #bfeceb 50%, #8fd8dc 100%);
}

/* Lichtnetz im Wasser – zwei Ebenen ziehen gegeneinander */
$R .aurora::before {
  left: -320px;
  right: -320px;
  top: -320px;
  bottom: -320px;
  background: {{CAU_A}} 0 0 / 320px 320px;
  opacity: 0.75;
  animation: korCaustA 22s linear infinite;
}

$R .aurora::after {
  left: -260px;
  right: -260px;
  top: -260px;
  bottom: -260px;
  background: {{CAU_B}} 0 0 / 260px 260px;
  opacity: 0.6;
  animation: korCaustB 28s linear infinite;
}

@keyframes korCaustA {
  to {
    transform: translate(320px, 160px);
  }
}

@keyframes korCaustB {
  to {
    transform: translate(-260px, 130px);
  }
}

/* Riff am Grund */
$R .aurora b {
  display: block;
  height: 30%;
  background: {{KOR_REEF}} center bottom / cover no-repeat;
  -webkit-mask: linear-gradient(180deg, transparent 0, #000 26%);
  mask: linear-gradient(180deg, transparent 0, #000 26%);
}

/* Zwei Fische schwimmen vorbei, Luftblasen steigen auf */
$R .aurora i:nth-child(1),
$R .aurora i:nth-child(2) {
  display: block;
  left: 0;
  top: 0;
  width: 52px;
  height: 30px;
  background: {{KOR_FISH_A}} center / contain no-repeat;
  animation: korSwim 26s ease-in-out infinite;
}

$R .aurora i:nth-child(2) {
  width: 40px;
  height: 23px;
  background-image: {{KOR_FISH_B}};
  animation-duration: 34s;
  animation-delay: -14s;
}

@keyframes korSwim {
  0% {
    transform: translate(110vw, 58vh) scaleX(1);
  }
  45% {
    transform: translate(-20vw, 50vh) scaleX(1);
  }
  50% {
    transform: translate(-20vw, 40vh) scaleX(-1);
  }
  95% {
    transform: translate(110vw, 36vh) scaleX(-1);
  }
  100% {
    transform: translate(110vw, 58vh) scaleX(1);
  }
}

$R .aurora i:nth-child(3) {
  display: block;
  left: 70vw;
  bottom: 12vh;
  width: 20px;
  height: 80px;
  background: {{KOR_BUBBLES}} center / contain no-repeat;
  animation: korBubbles 7s linear infinite;
}

@keyframes korBubbles {
  0% {
    transform: translateY(0);
    opacity: 0;
  }
  15% {
    opacity: 1;
  }
  100% {
    transform: translateY(-62vh);
    opacity: 0;
  }
}

$R .section-title > span:first-child::before {
  width: 13px;
  height: 13px;
  vertical-align: -2px;
  background-image: {{KOR_ICON}};
}

/* Bereiche: Lichtnetz spielt über die Karte */
$R .area-card::after {
  left: -160px;
  top: -160px;
  right: -160px;
  bottom: -160px;
  background: {{CAU_B}} 0 0 / 160px 160px;
  opacity: 0.3;
  animation: korCard 14s linear infinite;
}

@keyframes korCard {
  to {
    transform: translate(160px, 80px);
  }
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.4),
    0 8px 22px rgba(255, 95, 109, 0.35);
}

$R .tab-indicator {
  background: rgba(255, 255, 255, 0.7);
  box-shadow: inset 0 0 0 1px rgba(14, 138, 138, 0.25), 0 4px 14px rgba(20, 90, 100, 0.12);
}
""",
    preview=dict(
        bg="linear-gradient(180deg,#e6faf8,#bfeceb 50%,#8fd8dc)",
        overlay="{{CAU_A}} 0 0 / 90px 90px, {{KOR_REEF}} center bottom / 100% 32% no-repeat",
        title="linear-gradient(100deg,#0f4a52,#0e8a8a)", card="linear-gradient(168deg,rgba(255,255,255,.78),rgba(255,255,255,.56))", cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(20,90,100,.14)",
        track="rgba(14,70,80,.1)", line="rgba(14,70,80,.2)", areas=["linear-gradient(160deg,#2cc6b6,#14a3a0 50%,#0e7490)", "linear-gradient(160deg,#ff9a8a,#ff6b5b 50%,#e0484a)"],
        areaShadow="0 4px 10px rgba(20,90,100,.2)", radius=11),
)

theme(
    id="azulejo", name="Azulejo", desc="Portugiesische Fliesen in Kobaltblau", light=True, color="#f8f9fc",
    font=dict(display='"Hoefler Text", "Georgia", serif', weight=700, spacing="0", label='"Hoefler Text", serif', label_spacing="0.18em"),
    pal=dict(bg="#f8f9fc", surface="255, 255, 255", scrim="10, 25, 60", tint="29, 79, 163", shadow="20, 40, 90", text="#14244a", muted="#43557e", faint="#7685a8",
             accent="#1d4fa3", accent2="#c98a1a", accent3="#0f766e", grad="linear-gradient(135deg, #2a62c4 0%, #163f86 100%)", gradtext="linear-gradient(100deg, #0f2a66 0%, #1d4fa3 100%)",
             tabactive="#14244a",
             archiv="linear-gradient(160deg, #3a6fcf 0%, #1d4fa3 50%, #123574 100%)", privat="linear-gradient(160deg, #e0a53a 0%, #c98a1a 50%, #8a5a0c 100%)",
             claude="linear-gradient(110deg, #0b5a54 0%, #0f766e 55%, #3aa89c 100%)", radius="8px", radiussm="6px",
             lg_fill="linear-gradient(170deg, #ffffff 0%, #f6f8fd 100%)",
             lg_shadow="inset 0 0 0 1px rgba(29, 79, 163, 0.55), inset 0 0 0 4px #fff, inset 0 0 0 5px rgba(29, 79, 163, 0.22), 0 8px 22px rgba(20, 40, 90, 0.1)",
             lg_rim="none", lg_blur="none", glassborder="rgba(29, 79, 163, 0.3)"),
    flat=True,
    css="""
/* Fliesenwand – zur Mitte hin von weisser Glasur überdeckt, damit alles lesbar bleibt */
$R .aurora {
  background: {{AZ_TILE}} 0 0 / 96px 96px, #fdfdfb;
}

$R .aurora::before {
  inset: 0;
  background: linear-gradient(180deg, rgba(253, 253, 251, 0.15) 0%, rgba(253, 253, 251, 0.82) 22%, rgba(253, 253, 251, 0.9) 60%, rgba(253, 253, 251, 0.35) 100%);
}

/* Glanz der Glasur gleitet schräg darüber */
$R .aurora::after {
  top: -20vh;
  bottom: -20vh;
  left: -60vw;
  width: 50vw;
  background: linear-gradient(100deg, rgba(255, 255, 255, 0), rgba(255, 255, 255, 0.7), rgba(255, 255, 255, 0));
  transform: rotate(16deg);
  animation: azGlaze 12s ease-in-out infinite;
}

@keyframes azGlaze {
  0% {
    translate: 0 0;
  }
  55%,
  100% {
    translate: 260vw 0;
  }
}

/* Fliesenfries am unteren Rand */
$R .aurora b {
  display: block;
  height: 48px;
  bottom: 0;
  background: {{AZ_BORDER}} 0 0 / 48px 48px repeat-x;
  opacity: 0.85;
}

/* Eine Fliese oben rechts dreht ihr Muster ganz langsam */
$R .aurora i:nth-child(1) {
  display: block;
  right: 14px;
  top: calc(var(--safe-top) + 70px);
  width: 48px;
  height: 48px;
  background: {{AZ_ICON}} center / contain no-repeat;
  opacity: 0;
}

$R .section-title > span:first-child::before {
  width: 12px;
  height: 12px;
  vertical-align: -1px;
  background-image: {{AZ_ICON}};
}

$R .tab-indicator {
  border: 0;
  border-radius: 6px;
  background: #1d4fa3;
  box-shadow: inset 0 0 0 2px #fff, inset 0 0 0 3px #1d4fa3;
}

$R .tab.active {
  color: #fff;
}

$R .tabbar {
  border-radius: 10px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 0 0 2px rgba(255, 255, 255, 0.85),
    inset 0 0 0 3px #1d4fa3,
    0 8px 20px rgba(29, 79, 163, 0.3);
}

$R .fab {
  border-radius: 10px;
}

/* Bereiche: Fliesenmuster mit weisser Glasur, die Ornament-Ecke dreht sich */
$R .area-card {
  border: 0;
  box-shadow: inset 0 0 0 2px rgba(255, 255, 255, 0.85), 0 8px 20px rgba(20, 40, 90, 0.18);
}

$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: {{AZ_TILE_WHITE}} 0 0 / 72px 72px;
  -webkit-mask: linear-gradient(200deg, #000 0%, rgba(0, 0, 0, 0.35) 55%, transparent 90%);
  mask: linear-gradient(200deg, #000 0%, rgba(0, 0, 0, 0.35) 55%, transparent 90%);
  pointer-events: none;
}

$R .area-card::after {
  right: -24px;
  top: -24px;
  width: 72px;
  height: 72px;
  background: {{AZ_TILE_WHITE}} center / contain no-repeat;
  animation: bauSpin 50s linear infinite;
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -36px;
}
""",
    preview=dict(
        bg="linear-gradient(180deg,rgba(253,253,251,.1),rgba(253,253,251,.85) 26%,rgba(253,253,251,.9) 60%,rgba(253,253,251,.3)),#fdfdfb",
        overlay="{{AZ_TILE}} 0 0 / 34px 34px",
        title="linear-gradient(100deg,#0f2a66,#1d4fa3)", card="#fff", cardShadow="inset 0 0 0 1px rgba(29,79,163,.6), inset 0 0 0 3px #fff, inset 0 0 0 3.5px rgba(29,79,163,.25)",
        track="rgba(29,79,163,.1)", line="rgba(29,79,163,.25)", areas=["linear-gradient(160deg,#3a6fcf,#1d4fa3 50%,#123574)", "linear-gradient(160deg,#e0a53a,#c98a1a 50%,#8a5a0c)"],
        areaShadow="inset 0 0 0 1.5px rgba(255,255,255,.85)", radius=4),
)

theme(
    id="memphis", name="Memphis", desc="80er: Kringel, Dreiecke, Konfetti", light=True, color="#fdeef2",
    font=dict(display='"Avenir Next", "Futura", sans-serif', weight=800, spacing="0.02em", case="uppercase", label='"Avenir Next", sans-serif', label_spacing="0.16em"),
    pal=dict(bg="#fdeef2", surface="255, 255, 255", scrim="20, 20, 20", tint="20, 20, 20", shadow="20, 20, 20", text="#141414", muted="#4a3f46", faint="#7a6d75",
             accent="#19c2b2", accent2="#ff6f91", accent3="#ffb400", grad="linear-gradient(#19c2b2, #19c2b2)", gradtext="linear-gradient(#141414, #141414)", onaccent="#141414",
             tabactive="#141414",
             archiv="#19c2b2", privat="#ff6f61", claude="#7b61ff", radius="6px", radiussm="4px",
             lg_fill="linear-gradient(#fff, #fff)", lg_shadow="inset 0 0 0 2px #141414, 6px 6px 0 #ffd23f", lg_rim="none", lg_blur="none", glassborder="#141414"),
    flat=True,
    css="""
/* Rosa Grund mit Punktraster in den Ecken und Konfetti */
$R .aurora {
  background:
    radial-gradient(circle, rgba(20, 20, 20, 0.22) 1.4px, transparent 1.9px) 0 0 / 16px 16px,
    #fdeef2;
}

$R .aurora::before {
  inset: 0;
  background:
    {{MEM_CONFETTI}} center / cover no-repeat,
    radial-gradient(70% 50% at 50% 50%, #fdeef2 40%, rgba(253, 238, 242, 0) 100%);
}

/* Kringel oben rechts dreht sich, Zickzack unten links gleitet */
$R .aurora::after {
  right: -10vw;
  top: calc(var(--safe-top) + 92px);
  width: 46vw;
  height: 14vw;
  background: {{MEM_SQUIGGLE}} center / contain no-repeat;
  animation: memWiggle 5s ease-in-out infinite alternate;
}

@keyframes memWiggle {
  from {
    transform: rotate(-14deg) translateX(0);
  }
  to {
    transform: rotate(-4deg) translateX(-4vw);
  }
}

$R .aurora i:nth-child(1) {
  display: block;
  left: -6vw;
  bottom: 22vh;
  width: 44vw;
  height: 11vw;
  background: {{MEM_ZIGZAG}} center / contain no-repeat;
  animation: memZig 7s ease-in-out infinite alternate;
}

@keyframes memZig {
  from {
    transform: rotate(22deg);
  }
  to {
    transform: rotate(10deg) translateX(6vw);
  }
}

$R .aurora i:nth-child(2) {
  display: block;
  right: 6vw;
  top: 48vh;
  width: 22vw;
  height: 20vw;
  background: {{MEM_TRI}} center / contain no-repeat;
  animation: bauSpin 26s linear infinite;
}

$R .aurora i:nth-child(3) {
  display: block;
  left: 8vw;
  top: 30vh;
  width: 20vw;
  height: 20vw;
  background: {{MEM_STRIPE_CIRCLE}} center / contain no-repeat;
  animation: memRoll 9s ease-in-out infinite alternate;
}

@keyframes memRoll {
  to {
    transform: translate(10vw, 6vh) rotate(180deg);
  }
}

$R .aurora b {
  display: block;
  left: auto;
  right: 20vw;
  bottom: 12vh;
  width: 26vw;
  height: 13vw;
  background: {{MEM_HALF}} center bottom / contain no-repeat;
  animation: bauBob 8s ease-in-out infinite alternate;
}

$R .section-title {
  color: #141414;
}

$R .section-title > span:first-child::before {
  width: 12px;
  height: 11px;
  vertical-align: 0;
  background-image: {{MEM_TRI_SMALL}};
}

$R .tabbar {
  box-shadow: inset 0 0 0 2px #141414, 5px 5px 0 #19c2b2;
}

$R .tab-indicator {
  border: 0;
  background: #ffd23f;
  box-shadow: inset 0 0 0 2px #141414;
}

$R .tab.active {
  color: #141414;
}

$R .btn.primary,
$R .fab {
  animation: popIn 0.5s var(--spring) both;
  box-shadow:
    inset 0 0 0 2px #141414,
    5px 5px 0 #ff6f91;
}

$R .area-card {
  border: 0;
  box-shadow: inset 0 0 0 2px #141414, 6px 6px 0 #141414;
}

$R .area-card.privat {
  box-shadow: inset 0 0 0 2px #141414, 6px 6px 0 #ffd23f;
}

/* Bereiche: Punkte, ein weisser Kringel wackelt */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: radial-gradient(circle, rgba(20, 20, 20, 0.35) 1.4px, transparent 1.9px) 0 0 / 10px 10px;
  -webkit-mask: linear-gradient(225deg, #000 0%, transparent 55%);
  mask: linear-gradient(225deg, #000 0%, transparent 55%);
  pointer-events: none;
}

$R .area-card::after {
  right: 10px;
  top: 14px;
  width: 64px;
  height: 20px;
  background: {{MEM_SQUIGGLE_WHITE}} center / contain no-repeat;
  animation: memWiggle 2.6s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -0.9s);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -10px;
  right: 18px;
}

$R .folder-icon {
  border-radius: 6px;
  box-shadow: inset 0 0 0 2px #141414;
}
""",
    preview=dict(
        bg="radial-gradient(circle,rgba(20,20,20,.22) 1px,transparent 1.4px) 0 0/7px 7px,#fdeef2",
        overlay="{{MEM_SQUIGGLE}} right -6px top 8px / 52px 16px no-repeat, {{MEM_ZIGZAG}} left -4px bottom 26px / 48px 12px no-repeat, {{MEM_TRI}} right 10px bottom 28px / 20px 18px no-repeat",
        title="linear-gradient(#141414,#141414)", card="#fff", cardShadow="inset 0 0 0 1.5px #141414, 3px 3px 0 #ffd23f", track="rgba(20,20,20,.1)",
        line="rgba(20,20,20,.3)", areas=["#19c2b2", "#ff6f61"], areaShadow="inset 0 0 0 1.5px #141414, 3px 3px 0 #141414", radius=3),
)

theme(
    id="wanderkarte", name="Wanderkarte", desc="Höhenlinien, See und Wanderweg", light=True, color="#f3f0e3",
    font=dict(display='"DIN Alternate", "Avenir Next", "Arial", sans-serif', weight=700, spacing="0", label='"DIN Alternate", "Arial", sans-serif', label_spacing="0.14em"),
    pal=dict(bg="#f3f0e3", surface="255, 253, 246", scrim="30, 30, 20", tint="80, 60, 30", shadow="90, 70, 40", text="#232a1c", muted="#535b45", faint="#848b74",
             accent="#2f6b3a", accent2="#d6402c", accent3="#3b82c4", grad="linear-gradient(135deg, #3d8a4a 0%, #2a5c33 100%)", gradtext="linear-gradient(100deg, #1f3a1f 0%, #2f6b3a 100%)",
             archiv="linear-gradient(160deg, #5a9a5a 0%, #3a7a42 50%, #285a30 100%)", privat="linear-gradient(160deg, #5ea2dc 0%, #3b82c4 50%, #24598f 100%)",
             claude="linear-gradient(110deg, #7a4e26 0%, #a8763e 55%, #d6b07a 100%)", radius="10px", radiussm="7px",
             lg_fill="linear-gradient(170deg, rgba(255, 253, 246, 0.94) 0%, rgba(250, 247, 236, 0.9) 100%)",
             lg_shadow="inset 0 0 0 1px rgba(122, 78, 38, 0.3), 0 6px 18px rgba(90, 70, 40, 0.1)", lg_rim="none", lg_blur="blur(6px)",
             glassborder="rgba(122, 78, 38, 0.3)"),
    flat=True,
    css="""
/* Kartenpapier mit Kilometernetz */
$R .aurora {
  background:
    linear-gradient(rgba(59, 130, 196, 0.12) 1px, transparent 1px) 0 0 / 120px 120px,
    linear-gradient(90deg, rgba(59, 130, 196, 0.12) 1px, transparent 1px) 0 0 / 120px 120px,
    #f3f0e3;
}

/* Höhenlinien, Wald, See und der Wanderweg */
$R .aurora::before {
  inset: 0;
  background: {{TOP_MAP}} center / cover no-repeat;
}

/* Stecknadel am Ziel hüpft */
$R .aurora i:nth-child(1) {
  display: block;
  /* Ende des Wegs (300 | 160 in der 390 × 844 grossen Karte, die den Bildschirm füllt) */
  left: calc(50% + max(100vw, 46.21vh) * 0.2692 - 13px);
  top: calc(50% - max(216.4vw, 100vh) * 0.3104 - 34px);
  width: 26px;
  height: 34px;
  background: {{TOP_PIN}} center / contain no-repeat;
  transform-origin: 50% 100%;
  animation: topPin 2.4s cubic-bezier(0.3, 1.4, 0.5, 1) infinite;
}

@keyframes topPin {
  0%,
  60%,
  100% {
    transform: translateY(0) scale(1, 1);
  }
  20% {
    transform: translateY(-10px) scale(0.95, 1.05);
  }
  40% {
    transform: translateY(0) scale(1.1, 0.9);
  }
}

/* Kompassrose unten links – die Nadel pendelt sich ein */
$R .aurora i:nth-child(2) {
  display: block;
  left: 4vw;
  bottom: calc(110px + var(--safe-bottom));
  width: 84px;
  height: 84px;
  background: {{TOP_COMPASS}} center / contain no-repeat;
  animation: topCompass 6s ease-in-out infinite alternate;
}

@keyframes topCompass {
  from {
    transform: rotate(-8deg);
  }
  to {
    transform: rotate(6deg);
  }
}

$R .section-title {
  color: #2f6b3a;
}

$R .section-title > span:first-child::before {
  width: 12px;
  height: 10px;
  vertical-align: 0;
  background-image: {{TOP_SUMMIT}};
}

$R .tab-indicator {
  border: 0;
  border-radius: 8px;
  background: rgba(47, 107, 58, 0.12);
  box-shadow: inset 0 0 0 1.4px rgba(47, 107, 58, 0.5);
}

$R .tabbar {
  border-radius: 12px;
  box-shadow: inset 0 0 0 1px rgba(122, 78, 38, 0.35), 0 6px 18px rgba(90, 70, 40, 0.12);
}

$R .btn.primary,
$R .fab {
  border-radius: 10px;
  box-shadow:
    inset 0 -2px 0 rgba(0, 0, 0, 0.2),
    0 6px 16px rgba(47, 107, 58, 0.3);
}

/* Bereiche: Höhenlinien um einen Gipfel – „wachsen“ beim Öffnen */
$R .area-card::after {
  right: -26px;
  top: -30px;
  width: 120px;
  height: 120px;
  background: {{TOP_RINGS_WHITE}} center / contain no-repeat;
  animation: dzFadeScale 1.4s var(--ease) both;
  animation-delay: calc(0.15s + var(--i, 0) * 120ms);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -60px;
}
""",
    preview=dict(
        bg="linear-gradient(rgba(59,130,196,.14) 1px,transparent 1px) 0 0/40px 40px,linear-gradient(90deg,rgba(59,130,196,.14) 1px,transparent 1px) 0 0/40px 40px,#f3f0e3",
        overlay="{{TOP_MAP}} center / cover no-repeat",
        title="linear-gradient(100deg,#1f3a1f,#2f6b3a)", card="rgba(255,253,246,.94)", cardShadow="inset 0 0 0 1px rgba(122,78,38,.35)", track="rgba(80,60,30,.1)",
        line="rgba(80,60,30,.22)", areas=["linear-gradient(160deg,#5a9a5a,#3a7a42 50%,#285a30)", "linear-gradient(160deg,#5ea2dc,#3b82c4 50%,#24598f)"],
        areaShadow="0 3px 8px rgba(90,70,40,.2)", radius=5),
)

theme(
    id="tropen", name="Tropen", desc="Monstera, Palmen und Flamingo", light=True, color="#fdeee8",
    font=dict(display='"Optima", "Candara", sans-serif', weight=700, spacing="0", label='"Optima", sans-serif', label_spacing="0.16em"),
    pal=dict(bg="#fdeee8", surface="255, 252, 250", scrim="40, 20, 20", tint="40, 70, 50", shadow="120, 60, 60", text="#1f2e24", muted="#4f6355", faint="#7f9083",
             accent="#1f6b46", accent2="#e85a7a", accent3="#f5a524", grad="linear-gradient(135deg, #f48aa0 0%, #e2577a 100%)", gradtext="linear-gradient(100deg, #164f35 0%, #2a7d52 100%)",
             archiv="linear-gradient(160deg, #3f9a6e 0%, #2f7d5b 50%, #1d5a40 100%)", privat="linear-gradient(160deg, #f68aa6 0%, #f06d8e 50%, #d9466f 100%)",
             claude="linear-gradient(110deg, #e0772b 0%, #f5a524 60%, #fbd36b 100%)", radius="24px", **glass_light("40, 70, 50", 0.8, 0.6, "#fff", "120, 60, 60")),
    css="""
$R .aurora {
  background:
    radial-gradient(60% 40% at 70% 30%, rgba(255, 228, 214, 0.9), rgba(255, 228, 214, 0) 70%),
    linear-gradient(165deg, #fdf1ec 0%, #fbe5dd 50%, #f7d9d0 100%);
}

/* Monstera oben links, Palmwedel unten rechts – wiegen sich in der Brise */
$R .aurora::before {
  left: -22vw;
  top: -6vh;
  width: 74vw;
  height: 74vw;
  background: {{TRO_MONSTERA}} center / contain no-repeat;
  transform-origin: 10% 10%;
  animation: troSway 7s ease-in-out infinite alternate;
}

$R .aurora::after {
  right: -20vw;
  bottom: 6vh;
  width: 86vw;
  height: 62vw;
  background: {{TRO_PALM}} center / contain no-repeat;
  transform: scaleX(-1);
  transform-origin: 100% 100%;
  animation: troSwayFlip 6s ease-in-out -2s infinite alternate;
}

@keyframes troSway {
  from {
    transform: rotate(-3deg);
  }
  to {
    transform: rotate(3deg);
  }
}

@keyframes troSwayFlip {
  from {
    transform: scaleX(-1) rotate(-3deg);
  }
  to {
    transform: scaleX(-1) rotate(4deg);
  }
}

/* Dunkleres Blatt oben rechts */
$R .aurora b {
  display: block;
  left: auto;
  right: -18vw;
  bottom: auto;
  top: 18vh;
  width: 56vw;
  height: 56vw;
  background: {{TRO_MONSTERA_DARK}} center / contain no-repeat;
  transform: rotate(-120deg);
  opacity: 0.85;
}

/* Flamingo steht im Wasser und nickt */
$R .aurora i:nth-child(1) {
  display: block;
  left: 6vw;
  bottom: calc(120px + var(--safe-bottom));
  width: 70px;
  height: 140px;
  background: {{TRO_FLAMINGO}} center bottom / contain no-repeat;
  transform-origin: 50% 100%;
  animation: troBob 5s ease-in-out infinite alternate;
}

@keyframes troBob {
  from {
    transform: rotate(-1.5deg);
  }
  to {
    transform: rotate(1.5deg) translateY(-2px);
  }
}

$R .section-title > span:first-child::before {
  width: 13px;
  height: 13px;
  vertical-align: -2px;
  background-image: {{TRO_LEAF_ICON}};
}

/* Bereiche: ein Blatt-Schatten wiegt sich */
$R .area-card::after {
  right: -30px;
  top: -34px;
  width: 120px;
  height: 120px;
  background: {{TRO_MONSTERA_WHITE}} center / contain no-repeat;
  opacity: 0.22;
  transform-origin: 80% 20%;
  animation: troSway 4.6s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.5s);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -60px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.4),
    0 8px 22px rgba(226, 87, 122, 0.35);
}

$R .tab-indicator {
  background: rgba(31, 107, 70, 0.1);
  box-shadow: inset 0 0 0 1px rgba(31, 107, 70, 0.25);
}
""",
    preview=dict(
        bg="radial-gradient(60% 40% at 70% 30%,rgba(255,228,214,.9),rgba(255,228,214,0) 70%),linear-gradient(165deg,#fdf1ec,#fbe5dd 50%,#f7d9d0)",
        overlay="{{TRO_MONSTERA}} left -26px top -14px / 86px 86px no-repeat, {{TRO_PALM}} right -26px bottom 0 / 100px 72px no-repeat",
        title="linear-gradient(100deg,#164f35,#2a7d52)", card="linear-gradient(168deg,rgba(255,255,255,.84),rgba(255,255,255,.64))", cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(120,60,60,.14)",
        track="rgba(40,70,50,.1)", line="rgba(40,70,50,.2)", areas=["linear-gradient(160deg,#3f9a6e,#2f7d5b 50%,#1d5a40)", "linear-gradient(160deg,#f68aa6,#f06d8e 50%,#d9466f)"],
        areaShadow="0 4px 10px rgba(120,60,60,.2)", radius=12),
)

theme(
    id="freibad", name="Freibad", desc="Schwimmbecken mit Lichtnetz und Leinen", light=True, color="#9ee0f0",
    font=dict(display='"Verdana", "Avenir Next", sans-serif', weight=700, spacing="-0.02em", label='"Verdana", sans-serif', label_spacing="0.1em"),
    pal=dict(bg="#b8e9f5", surface="250, 254, 255", scrim="5, 40, 70", tint="8, 60, 100", shadow="10, 70, 110", text="#06304e", muted="#2c5a78", faint="#5f86a0",
             accent="#0b6fb8", accent2="#e5484d", accent3="#ffc21a", grad="linear-gradient(135deg, #1a86d6 0%, #0a5a99 100%)", gradtext="linear-gradient(100deg, #053256 0%, #0b6fb8 100%)",
             archiv="linear-gradient(160deg, #2f86e0 0%, #1d6fd1 50%, #0b4a96 100%)", privat="linear-gradient(160deg, #f0686c 0%, #e5484d 50%, #c22f3a 100%)",
             claude="linear-gradient(110deg, #e08a00 0%, #f5a300 55%, #ffd43b 100%)", radius="18px",
             **glass_light("8, 60, 100", 0.82, 0.62, "#fff", "10, 70, 110")),
    css="""
/* Becken: Fliesenraster unter Wasser */
$R .aurora {
  background:
    linear-gradient(rgba(255, 255, 255, 0.38) 1.5px, transparent 1.5px) 0 0 / 30px 30px,
    linear-gradient(90deg, rgba(255, 255, 255, 0.38) 1.5px, transparent 1.5px) 0 0 / 30px 30px,
    linear-gradient(180deg, #c8f0f8 0%, #9fdff0 45%, #6fcbe6 100%);
}

/* Lichtnetz – zwei Ebenen ziehen gegeneinander */
$R .aurora::before {
  left: -320px;
  right: -320px;
  top: -320px;
  bottom: -320px;
  background: {{CAU_A}} 0 0 / 300px 300px;
  opacity: 0.85;
  animation: korCaustA 18s linear infinite;
}

$R .aurora::after {
  left: -260px;
  right: -260px;
  top: -260px;
  bottom: -260px;
  background: {{CAU_B}} 0 0 / 240px 240px;
  opacity: 0.7;
  animation: korCaustB 24s linear infinite;
}

/* Bahnmarkierung am Grund */
$R .aurora b {
  display: block;
  left: auto;
  right: 10vw;
  top: 0;
  width: 50px;
  background: {{FRB_LANE}} center bottom / 50px 100% no-repeat;
  opacity: 0.7;
}

/* Leine mit Schwimmern oben – schaukelt auf den Wellen */
$R .aurora i:nth-child(1) {
  display: block;
  left: -40px;
  right: -40px;
  top: calc(var(--safe-top) + 2px);
  height: 16px;
  background: {{FRB_ROPE}} 0 0 / 44px 16px repeat-x;
  animation: frbRope 3.2s ease-in-out infinite alternate;
}

@keyframes frbRope {
  from {
    transform: translate(0, 0) rotate(-0.4deg);
  }
  to {
    transform: translate(14px, 3px) rotate(0.4deg);
  }
}

/* Gummiente treibt vorbei */
$R .aurora i:nth-child(2) {
  display: block;
  left: 0;
  top: 0;
  width: 46px;
  height: 38px;
  background: {{FRB_DUCK}} center / contain no-repeat;
  animation: frbDuck 40s linear infinite;
}

@keyframes frbDuck {
  0% {
    transform: translate(-16vw, 64vh) rotate(-4deg);
  }
  25% {
    transform: translate(20vw, 61vh) rotate(4deg);
  }
  50% {
    transform: translate(52vw, 65vh) rotate(-3deg);
  }
  75% {
    transform: translate(84vw, 62vh) rotate(4deg);
  }
  100% {
    transform: translate(116vw, 64vh) rotate(-4deg);
  }
}

$R .section-title {
  color: #0a4f84;
}

$R .section-title > span:first-child::before {
  width: 16px;
  height: 10px;
  vertical-align: 0;
  background-image: {{FRB_FLOAT}};
}

/* Bereiche: Lichtnetz spielt über die Karte */
$R .area-card::after {
  left: -150px;
  top: -150px;
  right: -150px;
  bottom: -150px;
  background: {{CAU_A}} 0 0 / 150px 150px;
  opacity: 0.35;
  animation: frbCard 10s linear infinite;
}

@keyframes frbCard {
  to {
    transform: translate(150px, 75px);
  }
}

$R .area-card.claude {
  color: #3a2a00;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.35),
    0 8px 22px rgba(11, 111, 184, 0.35);
}

$R .tab-indicator {
  background: rgba(255, 255, 255, 0.85);
  box-shadow: inset 0 0 0 1px rgba(11, 111, 184, 0.25), 0 4px 12px rgba(10, 70, 110, 0.14);
}
""",
    preview=dict(
        bg="linear-gradient(rgba(255,255,255,.4) 1px,transparent 1px) 0 0/11px 11px,linear-gradient(90deg,rgba(255,255,255,.4) 1px,transparent 1px) 0 0/11px 11px,linear-gradient(180deg,#c8f0f8,#9fdff0 45%,#6fcbe6)",
        overlay="{{CAU_A}} 0 0 / 100px 100px, {{FRB_ROPE}} 0 2px / 22px 8px repeat-x",
        title="linear-gradient(100deg,#053256,#0b6fb8)", card="linear-gradient(168deg,rgba(255,255,255,.86),rgba(255,255,255,.66))", cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(10,70,110,.16)",
        track="rgba(8,60,100,.1)", line="rgba(8,60,100,.2)", areas=["linear-gradient(160deg,#2f86e0,#1d6fd1 50%,#0b4a96)", "linear-gradient(160deg,#f0686c,#e5484d 50%,#c22f3a)"],
        areaShadow="0 4px 10px rgba(10,70,110,.22)", radius=9),
)

# ============================================================================================ DUNKEL

theme(
    id="gluehwuermchen", name="Glühwürmchen", desc="Sommernacht auf der Waldlichtung", light=False, color="#0c1712",
    font=dict(display='"Times New Roman", "Georgia", serif', weight=700, style="italic", spacing="0", label='"Times New Roman", serif', label_spacing="0.16em"),
    pal=dict(bg="#0c1712", surface="18, 34, 26", scrim="2, 8, 4", tint="226, 255, 214", shadow="0, 0, 0", text="#eef7e6", muted="#a6bea0", faint="#71886c",
             accent="#c9e86a", accent2="#7fb8a0", accent3="#e8d06a", grad="linear-gradient(135deg, #e6ff8a 0%, #b9dc4a 100%)", gradtext="linear-gradient(100deg, #f4ffd6 0%, #c9e86a 100%)",
             onaccent="#1a2a10", tabactive="#f4ffd6",
             archiv="linear-gradient(160deg, #3f7a4c 0%, #2f5d3a 50%, #1a3a24 100%)", privat="linear-gradient(160deg, #4c4a86 0%, #3b3a6b 50%, #24234a 100%)",
             claude="linear-gradient(110deg, #7a4b12 0%, #b7791f 55%, #e8b45a 100%)", radius="20px", **glass_dark("22, 42, 30", "226, 255, 214")),
    dark_glass=True,
    css="""
$R .aurora {
  background:
    radial-gradient(70% 40% at 76% 0%, rgba(80, 120, 90, 0.35), rgba(80, 120, 90, 0) 70%),
    linear-gradient(180deg, #0b1712 0%, #10221a 55%, #0c1812 100%);
}

/* Mondlicht oben rechts */
$R .aurora::before {
  right: -16vw;
  top: -14vh;
  width: 64vw;
  height: 64vw;
  border-radius: 50%;
  background: radial-gradient(closest-side, rgba(220, 240, 210, 0.22), rgba(220, 240, 210, 0));
}

/* Ferne Glühwürmchen blinken als ganzes Feld */
$R .aurora::after {
  inset: 0;
  background: {{GW_FIELD}} 0 0 / 300px 300px;
  -webkit-mask: linear-gradient(180deg, transparent 20%, #000 60%);
  mask: linear-gradient(180deg, transparent 20%, #000 60%);
  animation: gwField 3.6s ease-in-out infinite alternate;
}

@keyframes gwField {
  from {
    opacity: 0.25;
  }
  to {
    opacity: 0.9;
  }
}

/* Waldrand und Gräser */
$R .aurora b {
  display: block;
  height: 40%;
  z-index: 1;
  background: {{GW_FOREST}} center bottom / cover no-repeat;
}

/* Glühwürmchen: je drei pro Ebene, wandern und blinken */
$R .aurora i,
$R .aurora i::before,
$R .aurora i::after {
  display: block;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: radial-gradient(circle, #fbffd6 0 14%, rgba(214, 255, 106, 0.85) 26%, rgba(214, 255, 106, 0.22) 52%, rgba(214, 255, 106, 0) 72%);
}

$R .aurora i {
  z-index: 2;
  animation:
    gwWander 16s ease-in-out infinite alternate,
    gwBlink 2.8s ease-in-out infinite;
}

$R .aurora i::before,
$R .aurora i::after {
  content: "";
  position: absolute;
  animation: gwBlink 3.4s ease-in-out infinite;
}

$R .aurora i::before {
  left: 18vw;
  top: -14vh;
  animation-delay: -1.2s;
}

$R .aurora i::after {
  left: -12vw;
  top: 9vh;
  width: 10px;
  height: 10px;
  animation-duration: 2.2s;
  animation-delay: -0.6s;
}

$R .aurora i:nth-child(1) {
  left: 20vw;
  top: 58vh;
}

$R .aurora i:nth-child(2) {
  left: 62vw;
  top: 66vh;
  animation-duration: 20s, 3.6s;
  animation-delay: -6s, -1.4s;
}

$R .aurora i:nth-child(3) {
  left: 44vw;
  top: 44vh;
  animation-duration: 24s, 2.4s;
  animation-delay: -11s, -0.8s;
}

@keyframes gwWander {
  0% {
    translate: 0 0;
  }
  33% {
    translate: 8vw -5vh;
  }
  66% {
    translate: -6vw -9vh;
  }
  100% {
    translate: 5vw -3vh;
  }
}

@keyframes gwBlink {
  0%,
  100% {
    opacity: 0.15;
    transform: scale(0.7);
  }
  45%,
  60% {
    opacity: 1;
    transform: scale(1.1);
  }
}

$R .section-title > span:first-child::before {
  width: 10px;
  height: 10px;
  vertical-align: 0;
  border-radius: 50%;
  background: radial-gradient(circle, #fbffd6 0 22%, #c9e86a 45%, rgba(201, 232, 106, 0) 72%);
  animation: gwBlink 2.6s ease-in-out infinite;
}

/* Bereiche: ein Glühwürmchen leuchtet in der Ecke */
$R .area-card::after {
  right: 16px;
  top: 14px;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: radial-gradient(circle, #fbffd6 0 8%, rgba(214, 255, 106, 0.8) 18%, rgba(214, 255, 106, 0.2) 42%, rgba(214, 255, 106, 0) 70%);
  animation:
    gwBlink 3s ease-in-out infinite,
    gwCard 9s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.1s), calc(var(--i, 0) * -3s);
}

@keyframes gwCard {
  to {
    translate: -60px 40px;
  }
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -22px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.5),
    0 0 22px rgba(214, 255, 106, 0.45),
    0 8px 22px rgba(0, 0, 0, 0.4);
}

$R .tab-indicator {
  background: radial-gradient(100% 120% at 50% 100%, rgba(214, 255, 106, 0.28), rgba(214, 255, 106, 0.06));
  border: 0;
  box-shadow: inset 0 0 0 1px rgba(214, 255, 106, 0.3), 0 0 16px rgba(214, 255, 106, 0.18);
}
""",
    preview=dict(
        bg="radial-gradient(circle at 30% 60%,#fbffd6 0 1.5px,rgba(214,255,106,.4) 3px,transparent 6px),radial-gradient(circle at 70% 70%,#fbffd6 0 1.5px,rgba(214,255,106,.4) 3px,transparent 6px),radial-gradient(circle at 54% 48%,#fbffd6 0 1px,rgba(214,255,106,.4) 2px,transparent 5px),linear-gradient(180deg,#0b1712,#10221a 55%,#0c1812)",
        overlay="{{GW_FOREST}} center bottom / 100% 40% no-repeat",
        title="linear-gradient(100deg,#f4ffd6,#c9e86a)", card="linear-gradient(168deg,rgba(22,42,30,.72),rgba(22,42,30,.56))", cardShadow="inset 0 1px 0 rgba(226,255,214,.16), 0 4px 12px rgba(0,0,0,.4)",
        track="rgba(226,255,214,.12)", line="rgba(226,255,214,.3)", areas=["linear-gradient(160deg,#3f7a4c,#2f5d3a 50%,#1a3a24)", "linear-gradient(160deg,#4c4a86,#3b3a6b 50%,#24234a)"],
        areaShadow="inset 0 1px 0 rgba(255,255,255,.2), 0 4px 10px rgba(0,0,0,.4)", radius=10),
)

theme(
    id="mondnacht", name="Mondnacht", desc="Vollmond über Wolken, Eule im Baum", light=False, color="#100e28",
    font=dict(display='"Bodoni 72 Oldstyle", "Bodoni 72", "Didot", serif', weight=700, spacing="0.01em", label='"Bodoni 72 Oldstyle", serif', label_spacing="0.2em"),
    pal=dict(bg="#100e28", surface="30, 27, 70", scrim="4, 3, 14", tint="236, 232, 255", shadow="0, 0, 10", text="#f1efff", muted="#b3acd8", faint="#7f78a8",
             accent="#c9c3f0", accent2="#f6d36b", accent3="#9b8cf0", grad="linear-gradient(135deg, #f6f4ff 0%, #cfc8f5 100%)", gradtext="linear-gradient(100deg, #ffffff 0%, #cfc8f5 100%)",
             onaccent="#1d1846", tabactive="#ffffff",
             archiv="linear-gradient(160deg, #5264de 0%, #3b4cca 50%, #24307f 100%)", privat="linear-gradient(160deg, #9a56c4 0%, #7b3fa0 50%, #4a2266 100%)",
             claude="linear-gradient(110deg, #8a6d3b 0%, #c9a86a 55%, #ecd6a2 100%)", radius="18px", **glass_dark("36, 32, 86", "236, 232, 255", "0, 0, 10")),
    dark_glass=True,
    css="""
$R .aurora {
  background:
    radial-gradient(70% 45% at 82% 6%, rgba(130, 120, 220, 0.35), rgba(130, 120, 220, 0) 70%),
    linear-gradient(180deg, #0f0d26 0%, #191641 55%, #221c4e 100%);
}

/* Sterne funkeln (zwei Ebenen im Wechsel) */
$R .aurora i:nth-child(1),
$R .aurora i:nth-child(2) {
  display: block;
  inset: 0 0 30% 0;
  background: {{MN_STARS_A}} 0 0 / 300px 300px;
  animation: gwField 4s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2) {
  background: {{MN_STARS_B}} 40px 70px / 260px 260px;
  animation-delay: -2s;
}

/* Vollmond mit Hof */
$R .aurora::before {
  right: 4vw;
  top: calc(var(--safe-top) + 64px);
  width: 46vw;
  height: 46vw;
  background:
    {{MN_MOON}} center / 62% 62% no-repeat,
    radial-gradient(closest-side, rgba(236, 232, 255, 0.35), rgba(236, 232, 255, 0.08) 70%, rgba(236, 232, 255, 0));
  animation: mnGlow 8s ease-in-out infinite alternate;
}

@keyframes mnGlow {
  to {
    transform: scale(1.03);
    opacity: 0.9;
  }
}

/* Wolken ziehen vor dem Mond vorbei */
$R .aurora::after {
  left: -40vw;
  right: -40vw;
  top: calc(var(--safe-top) + 50px);
  height: 40vw;
  background: {{MN_CLOUDS}} center / contain no-repeat;
  animation: mnClouds 60s linear infinite alternate;
}

@keyframes mnClouds {
  from {
    transform: translateX(-20vw);
  }
  to {
    transform: translateX(26vw);
  }
}

/* Sternschnuppe ab und zu */
$R .aurora i:nth-child(3) {
  display: block;
  left: 10vw;
  top: 14vh;
  width: 90px;
  height: 2px;
  border-radius: 2px;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0), #fff);
  transform: rotate(18deg);
  opacity: 0;
  animation: mnShoot 11s ease-in infinite;
}

@keyframes mnShoot {
  0%,
  86% {
    translate: 0 0;
    opacity: 0;
  }
  88% {
    opacity: 1;
  }
  94%,
  100% {
    translate: 40vw 13vh;
    opacity: 0;
  }
}

/* Hügel mit einem Baum, darin eine Eule */
$R .aurora b {
  display: block;
  height: 28%;
  background: {{MN_HILL}} center bottom / cover no-repeat;
}

$R .section-title > span:first-child::before {
  width: 11px;
  height: 11px;
  vertical-align: -1px;
  background-image: {{MN_CRESCENT}};
}

/* Bereiche: eine Mondsichel geht auf */
$R .area-card::after {
  right: 14px;
  top: 12px;
  width: 34px;
  height: 34px;
  background: {{MN_CRESCENT_WHITE}} center / contain no-repeat;
  opacity: 0.55;
  filter: drop-shadow(0 0 8px rgba(255, 255, 255, 0.6));
  animation: mnRise 1.4s var(--ease) both;
  animation-delay: calc(0.2s + var(--i, 0) * 140ms);
}

@keyframes mnRise {
  from {
    transform: translateY(30px) rotate(-30deg);
    opacity: 0;
  }
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -17px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 #fff,
    0 0 24px rgba(207, 200, 245, 0.4),
    0 8px 22px rgba(0, 0, 0, 0.45);
}

$R .tab-indicator {
  border: 0;
  background: radial-gradient(100% 120% at 50% 0%, rgba(236, 232, 255, 0.3), rgba(236, 232, 255, 0.08));
  box-shadow: inset 0 0 0 1px rgba(236, 232, 255, 0.3);
}
""",
    preview=dict(
        bg="radial-gradient(circle at 78% 26%,#fffdf2 0 13px,rgba(236,232,255,.3) 14px,rgba(236,232,255,0) 30px),linear-gradient(180deg,#0f0d26,#191641 55%,#221c4e)",
        overlay="{{MN_STARS_A}} 0 0 / 100px 100px, {{MN_HILL}} center bottom / 100% 30% no-repeat",
        title="linear-gradient(100deg,#fff,#cfc8f5)", card="linear-gradient(168deg,rgba(36,32,86,.72),rgba(36,32,86,.56))", cardShadow="inset 0 1px 0 rgba(236,232,255,.18), 0 4px 12px rgba(0,0,10,.4)",
        track="rgba(236,232,255,.12)", line="rgba(236,232,255,.3)", areas=["linear-gradient(160deg,#5264de,#3b4cca 50%,#24307f)", "linear-gradient(160deg,#9a56c4,#7b3fa0 50%,#4a2266)"],
        areaShadow="inset 0 1px 0 rgba(255,255,255,.2), 0 4px 10px rgba(0,0,0,.4)", radius=9),
)

theme(
    id="leuchtturm", name="Leuchtturm", desc="Leuchtfeuer über der dunklen See", light=False, color="#071822",
    font=dict(display='"Avenir", "Avenir Next", sans-serif', weight=900, spacing="0.06em", case="uppercase", label='"Avenir", sans-serif', label_spacing="0.2em"),
    pal=dict(bg="#071822", surface="12, 36, 48", scrim="2, 8, 12", tint="214, 240, 248", shadow="0, 4, 8", text="#eaf6fa", muted="#9fbfca", faint="#6c8c98",
             accent="#ffd25e", accent2="#5fc4d6", accent3="#e5534b", grad="linear-gradient(135deg, #ffe38a 0%, #f7b733 100%)", gradtext="linear-gradient(100deg, #ffffff 0%, #bfe6ef 100%)",
             onaccent="#0b2431", tabactive="#ffffff",
             archiv="linear-gradient(160deg, #1a8a84 0%, #0f766e 50%, #134e5e 100%)", privat="linear-gradient(160deg, #d6493c 0%, #c0392b 50%, #7f1d1d 100%)",
             claude="linear-gradient(110deg, #7a5a2a 0%, #b8925a 55%, #e2c792 100%)", radius="14px", **glass_dark("12, 40, 54", "214, 240, 248", "0, 4, 8")),
    dark_glass=True,
    css="""
$R .aurora {
  background:
    radial-gradient(60% 40% at 84% 40%, rgba(255, 210, 94, 0.12), rgba(255, 210, 94, 0) 70%),
    linear-gradient(180deg, #06141d 0%, #0a2130 50%, #0d2b38 100%);
}

/* Sterne */
$R .aurora i:nth-child(1) {
  display: block;
  inset: 0 0 40% 0;
  background: {{LT_STARS}} 0 0 / 300px 300px;
  opacity: 0.7;
}

/* Leuchtturm auf dem Felsen */
$R .aurora::before {
  right: 2vw;
  bottom: 14vh;
  width: 20vw;
  height: 50vw;
  background: {{LT_TOWER}} center bottom / contain no-repeat;
  z-index: 2;
}

/* Lichtkegel dreht sich um die Laterne */
$R .aurora::after {
  right: calc(2vw + 10vw);
  bottom: calc(14vh + 50vw * 0.78);
  width: 150vw;
  height: 30vw;
  margin-right: -75vw;
  margin-bottom: -15vw;
  background: conic-gradient(from 264deg at 50% 50%, rgba(255, 230, 150, 0) 0deg, rgba(255, 230, 150, 0.5) 6deg, rgba(255, 230, 150, 0) 12deg, rgba(255, 230, 150, 0) 180deg, rgba(255, 230, 150, 0.5) 186deg, rgba(255, 230, 150, 0) 192deg);
  -webkit-mask: radial-gradient(closest-side, #000 20%, transparent 100%);
  mask: radial-gradient(closest-side, #000 20%, transparent 100%);
  z-index: 3;
  animation: ltBeam 10s linear infinite;
}

@keyframes ltBeam {
  from {
    transform: scaleY(0.35) rotate(0deg);
  }
  to {
    transform: scaleY(0.35) rotate(360deg);
  }
}

/* Wellen in drei Schichten, jede zieht anders */
$R .aurora b {
  display: block;
  height: 24%;
  z-index: 4;
  background: {{LT_WAVE_A}} 0 0 / 600px 40% repeat-x;
}

$R .aurora b::before,
$R .aurora b::after {
  content: "";
  position: absolute;
  left: -600px;
  right: -600px;
  background-repeat: repeat-x;
}

$R .aurora b::before {
  top: 28%;
  height: 50%;
  background-image: {{LT_WAVE_B}};
  background-size: 600px 100%;
  animation: ltWave 14s linear infinite;
}

$R .aurora b::after {
  bottom: 0;
  height: 52%;
  background-image: {{LT_WAVE_C}};
  background-size: 600px 100%;
  animation: ltWave 9s linear infinite reverse;
}

@keyframes ltWave {
  to {
    transform: translateX(600px);
  }
}

$R .aurora i:nth-child(2) {
  display: block;
  left: 0;
  right: 0;
  bottom: 0;
  height: 24%;
  z-index: 4;
  background: linear-gradient(180deg, rgba(6, 20, 29, 0) 0%, rgba(6, 20, 29, 0.6) 100%);
}

$R .section-title > span:first-child::before {
  width: 8px;
  height: 14px;
  vertical-align: -2px;
  background-image: {{LT_ICON}};
}

/* Bereiche: ein Lichtkegel streicht über die Karte */
$R .area-card::after {
  left: 50%;
  top: 50%;
  width: 360px;
  height: 360px;
  margin: -180px 0 0 -180px;
  background: conic-gradient(from 0deg, rgba(255, 230, 150, 0) 0deg, rgba(255, 230, 150, 0.22) 10deg, rgba(255, 230, 150, 0) 22deg, rgba(255, 230, 150, 0) 360deg);
  animation: bauSpin 8s linear infinite;
  animation-delay: calc(var(--i, 0) * -2.6s);
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.55),
    0 0 26px rgba(255, 210, 94, 0.4),
    0 8px 22px rgba(0, 0, 0, 0.45);
}

$R .tab-indicator {
  border: 0;
  background: rgba(255, 210, 94, 0.16);
  box-shadow: inset 0 0 0 1px rgba(255, 210, 94, 0.4);
}

$R .tab.active {
  color: #ffd25e;
}
""",
    preview=dict(
        bg="conic-gradient(from 250deg at 84% 22%,transparent 0deg,rgba(255,230,150,.35) 10deg,transparent 20deg),linear-gradient(180deg,#06141d,#0a2130 50%,#0d2b38)",
        overlay="{{LT_TOWER}} right 6px bottom 18px / 28px 70px no-repeat, {{LT_WAVE_C}} center bottom / 100% 22% no-repeat",
        title="linear-gradient(100deg,#fff,#bfe6ef)", card="linear-gradient(168deg,rgba(12,40,54,.74),rgba(12,40,54,.58))", cardShadow="inset 0 1px 0 rgba(214,240,248,.16), 0 4px 12px rgba(0,4,8,.45)",
        track="rgba(214,240,248,.12)", line="rgba(214,240,248,.3)", areas=["linear-gradient(160deg,#1a8a84,#0f766e 50%,#134e5e)", "linear-gradient(160deg,#d6493c,#c0392b 50%,#7f1d1d)"],
        areaShadow="inset 0 1px 0 rgba(255,255,255,.2), 0 4px 10px rgba(0,0,0,.4)", radius=7),
)

theme(
    id="kintsugi", name="Kintsugi", desc="Schwarze Keramik mit goldenen Rissen", light=False, color="#151413",
    font=dict(display='"Hiragino Sans", "Hiragino Kaku Gothic ProN", "Helvetica Neue", sans-serif', weight=300, spacing="0.04em", label='"Hiragino Sans", sans-serif', label_spacing="0.28em"),
    pal=dict(bg="#151413", surface="30, 28, 26", scrim="4, 4, 3", tint="240, 228, 200", shadow="0, 0, 0", text="#f3ece0", muted="#b9ad98", faint="#857a68",
             accent="#d4a84b", accent2="#7f9f8e", accent3="#c46a4a", grad="linear-gradient(120deg, #c8963e 0%, #f3d38a 45%, #a6762a 100%)", gradtext="linear-gradient(100deg, #f3ece0 0%, #e9c983 100%)",
             onaccent="#1a1408", tabactive="#f3d38a",
             archiv="linear-gradient(160deg, #3a4a7a 0%, #2b3a67 50%, #1a2340 100%)", privat="linear-gradient(160deg, #6f9080 0%, #5f7f6e 50%, #3a5446 100%)",
             claude="linear-gradient(110deg, #5a2e1c 0%, #8c4a2f 55%, #b8704e 100%)", radius="12px", radiussm="9px",
             lg_fill="linear-gradient(170deg, rgba(38, 36, 33, 0.92) 0%, rgba(28, 27, 25, 0.9) 100%)",
             lg_shadow="inset 0 0 0 1px rgba(212, 168, 75, 0.22), inset 0 1px 0 rgba(255, 240, 210, 0.06), 0 12px 30px rgba(0, 0, 0, 0.5)",
             lg_rim="linear-gradient(140deg, rgba(243, 211, 138, 0.5) 0%, rgba(243, 211, 138, 0) 35%, rgba(243, 211, 138, 0) 70%, rgba(243, 211, 138, 0.25) 100%)", lg_blur="blur(10px)"),
    dark_glass=True,
    css="""
/* Matte, dunkle Glasur */
$R .aurora {
  background:
    {{KS_NOISE}} 0 0 / 200px 200px,
    radial-gradient(120% 70% at 30% 0%, #2a2723 0%, #181715 55%, #0f0e0d 100%);
}

/* Goldene Bruchlinien mit warmem Schein */
$R .aurora::before {
  inset: 0;
  background: {{KS_CRACKS}} center / cover no-repeat;
}

/* Ein Lichtschein wandert nur entlang der Risse */
$R .aurora b {
  display: block;
  top: 0;
  overflow: hidden;
  -webkit-mask: {{KS_MASK}} center / cover no-repeat;
  mask: {{KS_MASK}} center / cover no-repeat;
}

$R .aurora b::before {
  content: "";
  position: absolute;
  top: -30%;
  bottom: -30%;
  left: -40%;
  width: 40%;
  background: linear-gradient(100deg, rgba(255, 240, 200, 0) 0%, rgba(255, 246, 214, 1) 50%, rgba(255, 240, 200, 0) 100%);
  transform: rotate(20deg);
  animation: ksShine 8s ease-in-out infinite;
}

@keyframes ksShine {
  0% {
    translate: 0 0;
  }
  55%,
  100% {
    translate: 360% 0;
  }
}

/* Weicher Lichtfleck von oben, wie auf einer Glasur */
$R .aurora::after {
  left: -20vw;
  top: -20vh;
  width: 90vw;
  height: 60vh;
  border-radius: 50%;
  background: radial-gradient(closest-side, rgba(255, 240, 210, 0.06), rgba(255, 240, 210, 0));
  animation: lavSun 12s ease-in-out infinite alternate;
}

$R .section-title > span:first-child::before {
  width: 14px;
  height: 12px;
  vertical-align: -1px;
  background-image: {{KS_MARK}};
}

$R .topbar-title h1 {
  font-weight: 300;
}

/* Bereiche: farbige Glasur, mit Gold geflickt – der Riss leuchtet auf */
$R .area-card::after {
  right: 0;
  top: 0;
  width: 110px;
  height: 110px;
  background: {{KS_CARD_CRACK}} center / contain no-repeat;
  filter: drop-shadow(0 0 4px rgba(243, 211, 138, 0.6));
  animation: ksCard 4s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.3s);
}

@keyframes ksCard {
  from {
    opacity: 0.55;
  }
  to {
    opacity: 1;
  }
}

$R .area-card.claude::after {
  width: 84px;
  height: 84px;
}

$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 1px 0 rgba(255, 246, 214, 0.6),
    inset 0 -1px 0 rgba(90, 60, 10, 0.5),
    0 0 20px rgba(212, 168, 75, 0.25),
    0 8px 22px rgba(0, 0, 0, 0.5);
}

$R .tab-indicator {
  border: 0;
  border-radius: 9px;
  background: rgba(212, 168, 75, 0.1);
  box-shadow: inset 0 0 0 1px rgba(212, 168, 75, 0.45);
}

$R .tabbar {
  border-radius: 14px;
}
""",
    preview=dict(
        bg="radial-gradient(120% 70% at 30% 0%,#2a2723,#181715 55%,#0f0e0d)",
        overlay="{{KS_CRACKS}} center / cover no-repeat",
        title="linear-gradient(100deg,#f3ece0,#e9c983)", card="rgba(34,32,29,.92)", cardShadow="inset 0 0 0 1px rgba(212,168,75,.3), 0 4px 12px rgba(0,0,0,.5)",
        track="rgba(240,228,200,.1)", line="rgba(240,228,200,.25)", areas=["linear-gradient(160deg,#3a4a7a,#2b3a67 50%,#1a2340)", "linear-gradient(160deg,#6f9080,#5f7f6e 50%,#3a5446)"],
        areaShadow="inset 0 0 0 1px rgba(212,168,75,.3), 0 4px 10px rgba(0,0,0,.4)", radius=6),
)

theme(
    id="vinyl", name="Vinyl", desc="Plattenspieler in der Jazzbar", light=False, color="#16080d",
    font=dict(display='"Rockwell", "Roboto Slab", "Georgia", serif', weight=700, spacing="0", label='"Rockwell", serif', label_spacing="0.16em"),
    pal=dict(bg="#16080d", surface="40, 16, 24", scrim="6, 2, 4", tint="255, 228, 236", shadow="0, 0, 0", text="#fbeef1", muted="#cfa8b3", faint="#9a7480",
             accent="#ff4f7b", accent2="#f4d6a0", accent3="#3fb8b0", grad="linear-gradient(135deg, #ff6f93 0%, #ff3d6e 100%)", gradtext="linear-gradient(100deg, #ffffff 0%, #ffb3c6 100%)",
             tabactive="#ffffff",
             archiv="linear-gradient(160deg, #158086 0%, #0f5e63 50%, #0a3a3e 100%)", privat="linear-gradient(160deg, #b0244a 0%, #8e1b3a 50%, #5a0f25 100%)",
             claude="linear-gradient(110deg, #7a5a22 0%, #b8893a 55%, #e6c47a 100%)", radius="16px", **glass_dark("44, 16, 26", "255, 228, 236")),
    dark_glass=True,
    css="""
$R .aurora {
  background:
    radial-gradient(70% 50% at 18% 0%, rgba(255, 120, 150, 0.18), rgba(255, 120, 150, 0) 70%),
    radial-gradient(90% 60% at 80% 100%, rgba(244, 214, 160, 0.08), rgba(244, 214, 160, 0) 70%),
    linear-gradient(180deg, #1c0a11 0%, #16080d 60%, #12060a 100%);
}

/* Schallplatte unten rechts dreht sich, der Glanz bleibt stehen */
$R .aurora::before {
  right: -34vw;
  bottom: 8vh;
  width: 96vw;
  height: 96vw;
  background: {{VY_RECORD}} center / contain no-repeat;
  animation: bauSpin 6s linear infinite;
}

$R .aurora::after {
  right: -34vw;
  bottom: 8vh;
  width: 96vw;
  height: 96vw;
  background: {{VY_SHEEN}} center / contain no-repeat;
}

/* Tonarm */
$R .aurora b {
  display: block;
  left: auto;
  right: -2vw;
  bottom: calc(8vh + 40vw);
  width: 30vw;
  height: 55vw;
  background: {{VY_ARM}} center / contain no-repeat;
  transform-origin: 75% 12%;
  animation: vyArm 30s ease-in-out infinite alternate;
}

@keyframes vyArm {
  from {
    transform: rotate(-2deg);
  }
  to {
    transform: rotate(3deg);
  }
}

/* Noten steigen auf und verblassen */
$R .aurora i {
  display: block;
  left: 54vw;
  bottom: 40vh;
  width: 22px;
  height: 30px;
  background: {{VY_NOTE_A}} center / contain no-repeat;
  animation: vyNote 9s ease-out infinite;
}

$R .aurora i:nth-child(2) {
  left: 70vw;
  width: 16px;
  height: 28px;
  background-image: {{VY_NOTE_B}};
  animation-delay: -3s;
}

$R .aurora i:nth-child(3) {
  left: 40vw;
  bottom: 36vh;
  width: 18px;
  height: 25px;
  animation-delay: -6s;
}

@keyframes vyNote {
  0% {
    transform: translate(0, 0) rotate(-10deg);
    opacity: 0;
  }
  15% {
    opacity: 0.9;
  }
  100% {
    transform: translate(-12vw, -38vh) rotate(14deg);
    opacity: 0;
  }
}

$R .section-title > span:first-child::before {
  width: 11px;
  height: 11px;
  vertical-align: -1px;
  background-image: {{VY_MARK}};
}

/* Bereiche: kleine Platte dreht sich in der Ecke */
$R .area-card::after {
  right: -30px;
  top: -30px;
  width: 100px;
  height: 100px;
  background: {{VY_RECORD_SMALL}} center / contain no-repeat;
  opacity: 0.5;
  animation: bauSpin 5s linear infinite;
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -50px;
}

/* Knopf wie eine Leuchtreklame */
$R .btn.primary,
$R .fab {
  box-shadow:
    inset 0 0 0 1.5px rgba(255, 220, 230, 0.8),
    0 0 14px rgba(255, 79, 123, 0.7),
    0 0 34px rgba(255, 79, 123, 0.35);
  text-shadow: 0 0 8px rgba(255, 255, 255, 0.6);
}

$R .tab-indicator {
  border: 0;
  background: rgba(255, 79, 123, 0.14);
  box-shadow: inset 0 0 0 1px rgba(255, 79, 123, 0.55), 0 0 14px rgba(255, 79, 123, 0.3);
}

$R .tab.active {
  color: #fff;
  text-shadow: 0 0 8px rgba(255, 79, 123, 0.8);
}
""",
    preview=dict(
        bg="radial-gradient(70% 50% at 18% 0%,rgba(255,120,150,.2),rgba(255,120,150,0) 70%),linear-gradient(180deg,#1c0a11,#16080d 60%,#12060a)",
        overlay="{{VY_RECORD}} right -40px bottom -10px / 110px 110px no-repeat",
        title="linear-gradient(100deg,#fff,#ffb3c6)", card="linear-gradient(168deg,rgba(44,16,26,.74),rgba(44,16,26,.58))", cardShadow="inset 0 1px 0 rgba(255,228,236,.16), 0 4px 12px rgba(0,0,0,.45)",
        track="rgba(255,228,236,.12)", line="rgba(255,228,236,.3)", areas=["linear-gradient(160deg,#158086,#0f5e63 50%,#0a3a3e)", "linear-gradient(160deg,#b0244a,#8e1b3a 50%,#5a0f25)"],
        areaShadow="inset 0 1px 0 rgba(255,255,255,.2), 0 4px 10px rgba(0,0,0,.4)", radius=8),
)
