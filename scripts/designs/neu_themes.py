# Neuere Designs (Lavendel, Zitrone, Marmor, Tropen, Kintsugi): Farben, Schrift, Szene, Karten, Vorschau.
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
    linear-gradient(180deg, #e3d9f4 0%, #f1ebf9 38%, #f7efe6 55%, #efe9f5 100%);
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

/* Blütenstaub und einzelne Blüten treiben im Wind schräg nach oben */
$R .aurora::after {
  inset: -300px;
  background: {{LAV_DRIFT}} 0 0 / 300px 300px;
  opacity: 0.55;
  animation: lavDrift 80s linear infinite;
}

@keyframes lavDrift {
  to {
    transform: translate(300px, -300px);
  }
}

/* Provence: Hügel, Mas mit Zypressen, Lavendelreihen bis zum Horizont – ein Windhauch streicht darüber */
$R .aurora b {
  display: block;
  height: 46%;
  overflow: hidden;
  background: {{LAV_FIELD}} center bottom / cover no-repeat;
  -webkit-mask: linear-gradient(180deg, transparent 0, #000 14%);
  mask: linear-gradient(180deg, transparent 0, #000 14%);
}

$R .aurora b::before {
  content: "";
  position: absolute;
  inset: 0 -50%;
  background: linear-gradient(100deg, rgba(255, 255, 255, 0) 38%, rgba(255, 255, 255, 0.26) 48%, rgba(255, 255, 255, 0) 58%);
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

/* Hohe Halme ganz vorne links und rechts – neigen sich im Wind */
$R .aurora b::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 30vh;
  background: {{LAV_FRONT}} center bottom / cover no-repeat;
  transform-origin: 50% 100%;
  animation: lavFront 5.5s ease-in-out infinite alternate;
}

@keyframes lavFront {
  from {
    transform: skewX(2deg);
  }
  to {
    transform: skewX(-3deg);
  }
}

/* Zwei Schmetterlinge gaukeln durchs Bild (Weg über „translate“, Flügelschlag über „transform“) */
$R .aurora i:nth-child(1),
$R .aurora i:nth-child(2) {
  display: block;
  left: 0;
  top: 0;
  width: 32px;
  height: 26px;
  background: {{LAV_BUTTERFLY}} center / contain no-repeat;
  animation:
    lavFly 34s linear infinite,
    lavFlap 0.24s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2) {
  width: 24px;
  height: 19px;
  background-image: {{LAV_BUTTERFLY_2}};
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

/* Eine Biene summt von Blüte zu Blüte und bleibt kurz stehen */
$R .aurora i:nth-child(3) {
  display: block;
  left: 0;
  top: 0;
  width: 26px;
  height: 20px;
  background: {{LAV_BEE}} center / contain no-repeat;
  animation: lavBee 24s ease-in-out infinite;
}

$R .aurora i:nth-child(3)::before {
  content: "";
  position: absolute;
  inset: 0;
  background: {{LAV_BEE_WINGS}} center / contain no-repeat;
  transform-origin: 50% 40%;
  animation: lavBuzz 0.07s linear infinite alternate;
}

@keyframes lavBuzz {
  to {
    transform: scaleY(0.35);
  }
}

@keyframes lavBee {
  0%,
  6% {
    translate: 10vw 80vh;
  }
  18%,
  24% {
    translate: 30vw 73vh;
  }
  38%,
  44% {
    translate: 52vw 77vh;
  }
  58%,
  64% {
    translate: 76vw 71vh;
  }
  80%,
  86% {
    translate: 60vw 82vh;
  }
  100% {
    translate: 10vw 80vh;
  }
}

$R .section-title > span:first-child::before {
  width: 8px;
  height: 18px;
  vertical-align: -4px;
  background-image: {{LAV_SPRIG}};
}

/* Bereiche: ein gebundenes Lavendelsträusschen wiegt sich */
$R .area-card::after {
  right: 12px;
  top: 6px;
  width: 36px;
  height: 78px;
  background: {{LAV_BUNDLE_WHITE}} center / contain no-repeat;
  opacity: 0.5;
  transform-origin: 50% 100%;
  animation: lavSway 3.6s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.3s);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -39px;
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
        bg="radial-gradient(60% 34% at 84% 4%,rgba(255,244,222,.95),rgba(255,244,222,0) 70%),linear-gradient(180deg,#e3d9f4,#f1ebf9 38%,#f7efe6 55%,#efe9f5)",
        overlay="{{LAV_FIELD}} center bottom / 100% 46% no-repeat",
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
/* Tischtuch mit gelbem Vichy-Karo: feines Gewebe, weiche Falten, ein paar Wassertropfen */
$R .aurora {
  background:
    {{CIT_DROPS}} 30px 60px / 260px 260px,
    linear-gradient(115deg, rgba(255, 255, 255, 0.45) 0%, rgba(255, 255, 255, 0) 22%, rgba(150, 110, 0, 0.05) 34%, rgba(255, 255, 255, 0) 46%, rgba(255, 255, 255, 0.38) 64%, rgba(255, 255, 255, 0) 80%),
    linear-gradient(rgba(255, 206, 40, 0.16) 50%, transparent 50%) 0 0 / 44px 44px,
    linear-gradient(90deg, rgba(255, 206, 40, 0.16) 50%, transparent 50%) 0 0 / 44px 44px,
    repeating-linear-gradient(45deg, rgba(180, 140, 0, 0.035) 0 1px, transparent 1px 4px),
    radial-gradient(90% 60% at 50% 30%, #fffdf2 0%, #fff8dd 100%);
}

/* Grosse Zitronenscheibe oben rechts, Limette unten links – drehen sich ganz langsam um ihre Mitte */
$R .aurora::before {
  right: -26vw;
  top: -10vh;
  width: 66vw;
  height: 66vw;
  background: {{CIT_LEMON}} center / contain no-repeat;
  animation: citSpin 90s linear infinite;
}

$R .aurora::after {
  left: -22vw;
  bottom: 4vh;
  width: 54vw;
  height: 54vw;
  background: {{CIT_LIME}} center / contain no-repeat;
  animation: citSpin 120s linear infinite reverse;
}

@keyframes citSpin {
  to {
    transform: rotate(360deg);
  }
}

/* Blattschatten des Zitronenbaums wandern langsam über das Tuch */
$R .aurora b {
  display: block;
  inset: -5vh -6vw;
  height: auto;
  background: {{CIT_DAPPLE}} center / cover no-repeat;
  animation: citDapple 18s ease-in-out infinite alternate;
}

@keyframes citDapple {
  from {
    transform: translate(-2vw, -1vh) rotate(-1.5deg);
  }
  to {
    transform: translate(2vw, 1vh) rotate(1.5deg);
  }
}

/* Grapefruit-Scheibe rechts, eine ganze Zitrone am Zweig links – schaukeln leicht */
$R .aurora i:nth-child(1) {
  display: block;
  right: 4vw;
  top: 47vh;
  width: 78px;
  height: 78px;
  background: {{CIT_GRAPEFRUIT}} center / contain no-repeat;
  animation: citBob 7s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2) {
  display: block;
  left: -6vw;
  top: 33vh;
  width: 150px;
  height: 122px;
  border-radius: 0;
  background: {{CIT_BRANCH}} center / contain no-repeat;
  transform-origin: 30% 30%;
  animation: citBob 8s ease-in-out -3s infinite alternate;
}

@keyframes citBob {
  from {
    translate: 0 -8px;
    rotate: -5deg;
  }
  to {
    translate: 0 8px;
    rotate: 5deg;
  }
}

/* Weisse Zitronenblüten schweben herab */
$R .aurora i:nth-child(3) {
  display: block;
  inset: -300px 0 0 -300px;
  border-radius: 0;
  background: {{CIT_PETALS}} 0 0 / 300px 300px;
  opacity: 0.85;
  animation: citPetals 70s linear infinite;
}

@keyframes citPetals {
  to {
    transform: translate(300px, 300px);
  }
}

$R .section-title > span:first-child::before {
  width: 13px;
  height: 13px;
  vertical-align: -2px;
  background-image: {{CIT_LEMON}};
}

/* Bereiche: je eine Zitrusscheibe in der Ecke – Zitrone, Limette, Grapefruit –, dreht sich um ihre Mitte */
$R .area-card::after {
  right: -24px;
  top: -24px;
  width: 100px;
  height: 100px;
  background: {{CIT_LEMON}} center / contain no-repeat;
  opacity: 0.95;
  animation: citSpin 50s linear infinite;
}

$R .area-card.privat::after {
  background-image: {{CIT_LIME}};
  animation-direction: reverse;
}

$R .area-card.claude::after {
  top: 50%;
  right: -32px;
  margin-top: -50px;
  background-image: {{CIT_GRAPEFRUIT}};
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
        bg="linear-gradient(rgba(255,206,40,.18) 50%,transparent 50%) 0 0/16px 16px,linear-gradient(90deg,rgba(255,206,40,.18) 50%,transparent 50%) 0 0/16px 16px,#fffbea",
        overlay="{{CIT_LEMON}} right -28px top -28px / 80px 80px no-repeat, {{CIT_LIME}} left -24px bottom -10px / 60px 60px no-repeat",
        title="linear-gradient(100deg,#3c5a07,#6f9e14)", card="rgba(255,255,255,.9)", cardShadow="0 4px 12px rgba(150,120,20,.14)", track="rgba(60,60,20,.1)",
        line="rgba(60,60,20,.2)", areas=["linear-gradient(160deg,#9ccf3c,#6aa51c 50%,#4a7f10)", "linear-gradient(160deg,#ffb347,#f58a07 50%,#d06a00)"],
        areaShadow="0 4px 10px rgba(150,120,20,.22)", radius=12),
)

theme(
    id="marmor", pair="kintsugi", name="Marmor", desc="Weisser Marmor mit Goldadern", light=True, color="#f7f5f1",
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
/* Calacatta-Marmor: warmes Weiss, graue Wolken, diagonale Adern */
$R .aurora {
  background:
    {{MAR_WHITE}} center / cover no-repeat,
    #f9f7f2;
}

/* Goldadern mit kleinen Goldflecken */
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

/* Feiner Goldrahmen mit Art-déco-Ecken (Fächer, Viertelbögen) */
$R .aurora i:nth-child(1),
$R .aurora i:nth-child(2) {
  display: block;
  inset: calc(var(--safe-top) + 4px) 6px calc(var(--safe-bottom) + 6px) 6px;
  border-radius: 0;
}

$R .aurora i:nth-child(1) {
  border: 1px solid rgba(184, 137, 45, 0.5);
  box-shadow:
    inset 0 0 0 3px rgba(249, 247, 242, 0.55),
    inset 0 0 0 4px rgba(184, 137, 45, 0.28);
}

$R .aurora i:nth-child(2) {
  background:
    {{MAR_CORNER_TL}} left -4px top -4px / 44px 44px no-repeat,
    {{MAR_CORNER_TR}} right -4px top -4px / 44px 44px no-repeat,
    {{MAR_CORNER_BL}} left -4px bottom -4px / 44px 44px no-repeat,
    {{MAR_CORNER_BR}} right -4px bottom -4px / 44px 44px no-repeat;
  opacity: 0.85;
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

/* Bereiche: Verde, Nero und Rosa – jede Platte mit eigenen hellen Adern, ein Lichtschein gleitet darüber */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: {{MAR_VEINS_WHITE}} calc(var(--i, 0) * -97px) calc(var(--i, 0) * -61px) / 260px 260px;
  opacity: 0.6;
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
  border: 1px solid rgba(243, 210, 122, 0.6);
  box-shadow:
    inset 0 0 0 3px rgba(255, 255, 255, 0.06),
    inset 0 0 0 4px rgba(243, 210, 122, 0.25),
    0 14px 30px rgba(80, 70, 50, 0.22);
}

$R .area-card.claude {
  color: #3a2018;
}
""",
    preview=dict(
        bg="linear-gradient(125deg,transparent 30%,rgba(255,255,255,.5) 45%,transparent 60%),#f9f7f2",
        overlay="{{MAR_WHITE}} center / cover no-repeat, {{MAR_GOLD}} center / cover no-repeat",
        title="linear-gradient(100deg,#24201a,#5b4a2a 60%,#a8781f)", card="rgba(255,255,255,.88)", cardShadow="inset 0 0 0 1px rgba(184,137,45,.5), 0 4px 12px rgba(80,70,50,.12)",
        track="rgba(60,54,44,.1)", line="rgba(60,54,44,.2)", areas=["linear-gradient(150deg,#4f7a66,#2f5546 55%,#1d3a2f)", "linear-gradient(150deg,#4a4744,#2a2826 55%,#151413)"],
        areaShadow="inset 0 0 0 1px rgba(243,210,122,.6), 0 4px 10px rgba(80,70,50,.2)", radius=3),
)

theme(
    id="tropen", name="Tropen", desc="Monstera, Palmen und Flamingo", light=True, color="#fdeee8",
    font=dict(display='"Optima", "Candara", sans-serif', weight=700, spacing="0", label='"Optima", sans-serif', label_spacing="0.16em"),
    pal=dict(bg="#fdeee8", surface="255, 252, 250", scrim="40, 20, 20", tint="40, 70, 50", shadow="120, 60, 60", text="#1f2e24", muted="#4f6355", faint="#7f9083",
             accent="#1f6b46", accent2="#e85a7a", accent3="#f5a524", grad="linear-gradient(135deg, #f48aa0 0%, #e2577a 100%)", gradtext="linear-gradient(100deg, #164f35 0%, #2a7d52 100%)",
             archiv="linear-gradient(160deg, #3f9a6e 0%, #2f7d5b 50%, #1d5a40 100%)", privat="linear-gradient(160deg, #f68aa6 0%, #f06d8e 50%, #d9466f 100%)",
             claude="linear-gradient(110deg, #e0772b 0%, #f5a524 60%, #fbd36b 100%)", radius="24px", **glass_light("40, 70, 50", 0.8, 0.6, "#fff", "120, 60, 60")),
    css="""
/* Warmes Licht auf einer Bananenblatt-Tapete (Ton in Ton) */
$R .aurora {
  background:
    radial-gradient(60% 40% at 70% 30%, rgba(255, 232, 218, 0.92), rgba(255, 232, 218, 0) 70%),
    {{TRO_PRINT}} 0 0 / 240px 240px,
    linear-gradient(165deg, #fdf1ec 0%, #fbe5dd 50%, #f7d9d0 100%);
}

/* Monstera oben links, Palmwedel unten rechts – wiegen sich in der Brise */
$R .aurora::before {
  left: -22vw;
  top: -6vh;
  width: 76vw;
  height: 76vw;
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

/* Bananenblatt ragt von rechts ins Bild */
$R .aurora b {
  display: block;
  left: 74vw;
  right: auto;
  bottom: auto;
  top: 24vh;
  width: 30vw;
  height: 100vw;
  background: {{TRO_BANANA}} center / contain no-repeat;
  transform: rotate(-104deg);
  animation: troBanana 8s ease-in-out infinite alternate;
}

@keyframes troBanana {
  to {
    transform: rotate(-98deg);
  }
}

/* Flamingo steht im Wasser und nickt */
$R .aurora i:nth-child(1) {
  display: block;
  left: 5vw;
  bottom: calc(118px + var(--safe-bottom));
  width: 74px;
  height: 148px;
  border-radius: 0;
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

/* Hibiskus oben rechts, daneben eine goldene Blüte – drehen sich sacht */
$R .aurora i:nth-child(2) {
  display: block;
  right: -26px;
  top: calc(var(--safe-top) + 2px);
  width: 112px;
  height: 112px;
  background: {{TRO_HIBISCUS}} center / contain no-repeat;
  animation: troBloom 9s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2)::before {
  content: "";
  position: absolute;
  left: -46px;
  top: 64px;
  width: 58px;
  height: 58px;
  background: {{TRO_HIBISCUS_GOLD}} center / contain no-repeat;
  animation: troBloom 7s ease-in-out -3s infinite alternate-reverse;
}

@keyframes troBloom {
  from {
    transform: rotate(-8deg) scale(0.97);
  }
  to {
    transform: rotate(8deg) scale(1.03);
  }
}

/* Paradiesvogelblume unten rechts */
$R .aurora i:nth-child(3) {
  display: block;
  right: 8vw;
  bottom: calc(190px + var(--safe-bottom));
  width: 70px;
  height: 100px;
  border-radius: 0;
  background: {{TRO_STRELITZIA}} center bottom / contain no-repeat;
  transform-origin: 50% 100%;
  animation: troBob 6s ease-in-out -1s infinite alternate;
}

$R .section-title > span:first-child::before {
  width: 13px;
  height: 13px;
  vertical-align: -2px;
  background-image: {{TRO_LEAF_ICON}};
}

/* Bereiche: ein Monstera-Schatten wiegt sich */
$R .area-card::after {
  right: -30px;
  top: -34px;
  width: 124px;
  height: 124px;
  background: {{TRO_MONSTERA_WHITE}} center / contain no-repeat;
  opacity: 0.22;
  transform-origin: 80% 20%;
  animation: troSway 4.6s ease-in-out infinite alternate;
  animation-delay: calc(var(--i, 0) * -1.5s);
}

$R .area-card.claude::after {
  top: 50%;
  margin-top: -62px;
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
        bg="radial-gradient(60% 40% at 70% 30%,rgba(255,232,218,.9),rgba(255,232,218,0) 70%),linear-gradient(165deg,#fdf1ec,#fbe5dd 50%,#f7d9d0)",
        overlay="{{TRO_MONSTERA}} left -26px top -14px / 86px 86px no-repeat, {{TRO_HIBISCUS}} right -14px top -10px / 46px 46px no-repeat, {{TRO_PALM}} right -26px bottom 0 / 100px 72px no-repeat",
        title="linear-gradient(100deg,#164f35,#2a7d52)", card="linear-gradient(168deg,rgba(255,255,255,.84),rgba(255,255,255,.64))", cardShadow="inset 0 1px 0 #fff, 0 4px 12px rgba(120,60,60,.14)",
        track="rgba(40,70,50,.1)", line="rgba(40,70,50,.2)", areas=["linear-gradient(160deg,#3f9a6e,#2f7d5b 50%,#1d5a40)", "linear-gradient(160deg,#f68aa6,#f06d8e 50%,#d9466f)"],
        areaShadow="0 4px 10px rgba(120,60,60,.2)", radius=12),
)

theme(
    id="kintsugi", pair="marmor", name="Kintsugi", desc="Schwarze Keramik mit goldenen Rissen", light=False, color="#151413",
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
/* Matte, dunkle Glasur mit Eisenflecken und den feinen Drehrillen der Töpferscheibe */
$R .aurora {
  background:
    {{KS_SPECK}} 0 0 / 180px 180px,
    {{KS_NOISE}} 0 0 / 200px 200px,
    repeating-radial-gradient(circle at 30% -20%, rgba(255, 240, 210, 0.022) 0 1px, rgba(255, 240, 210, 0) 1px 9px),
    radial-gradient(120% 70% at 30% 0%, #2a2723 0%, #181715 55%, #0f0e0d 100%);
}

/* Goldene Bruchlinien mit warmem Schein und kleinen Goldflicken */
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
  background: radial-gradient(closest-side, rgba(255, 240, 210, 0.07), rgba(255, 240, 210, 0));
  animation: ksGlow 12s ease-in-out infinite alternate;
}

@keyframes ksGlow {
  to {
    transform: scale(1.1);
    opacity: 0.7;
  }
}

/* Goldstaub funkelt (zwei Ebenen im Wechsel) */
$R .aurora i:nth-child(1),
$R .aurora i:nth-child(2) {
  display: block;
  inset: 0;
  border-radius: 0;
  background: {{KS_DUST_A}} 0 0 / 220px 220px;
  animation: ksTwinkle 5s ease-in-out infinite alternate;
}

$R .aurora i:nth-child(2) {
  background-image: {{KS_DUST_B}};
  background-position: 110px 60px;
  animation-delay: -2.5s;
}

@keyframes ksTwinkle {
  from {
    opacity: 0.12;
  }
  to {
    opacity: 0.75;
  }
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

/* Bereiche: farbige Glasur mit Eisenflecken, mit Gold geflickt – der Riss leuchtet auf */
$R .area-card::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background:
    radial-gradient(120% 90% at 18% 0%, rgba(255, 255, 255, 0.14), rgba(255, 255, 255, 0) 60%),
    {{KS_SPECK}} calc(var(--i, 0) * 47px) 0 / 120px 120px;
  pointer-events: none;
}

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
