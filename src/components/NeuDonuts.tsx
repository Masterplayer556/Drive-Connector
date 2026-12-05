// Speicher-Diagramm der neueren Designs (Lavendel … Kintsugi, Herbst, Glühwürmchen, Pool): je eine eigene Form. Aussehen in designs-neu.css.
import { arcPath, colorAt, wedgePath, type Range } from "../lib/donutGeometry";
import type { ShapeProps } from "./DesignDonuts";

const TAU = Math.PI * 2;
const TOP = -Math.PI / 2;
const r2 = (n: number) => Math.round(n * 100) / 100;
/** Punkt auf dem Kreis um die Mitte (60/60) */
const at = (r: number, a: number): [number, number] => [
  r2(60 + r * Math.cos(a)),
  r2(60 + r * Math.sin(a)),
];
const pt = (r: number, a: number) => at(r, a).join(" ");
const deg = (a: number) => r2((a * 180) / Math.PI);
/** Feste Pseudo-Zufallsfolge (gleiche Form bei jedem Aufruf) */
const seeded = (seed: number) => () => {
  seed = (seed * 16807) % 2147483647;
  return (seed - 1) / 2147483646;
};

/** Maske, die von 0° bis zum Verbrauch aufdeckt (gleich wie beim schlichten Ring) */
function RevealMask({
  id,
  usedFrac,
  shown,
  r = 50,
}: {
  id: string;
  usedFrac: number;
  shown: boolean;
  r?: number;
}) {
  const c = TAU * r;
  return (
    <mask
      id={id}
      maskUnits="userSpaceOnUse"
      x="-40"
      y="-40"
      width="200"
      height="200"
    >
      <circle
        className="donut-reveal"
        cx="60"
        cy="60"
        r={r}
        strokeDasharray={`${shown ? usedFrac * c + 4 : 0} ${c + 4}`}
        strokeDashoffset={2}
        transform="rotate(-90 60 60)"
      />
    </mask>
  );
}

/** Tortenstücke der Konten (werden von einer Form oder Maske zugeschnitten) */
const wedges = (ranges: Range[]) =>
  ranges.map((s, i) => (
    <path
      key={i}
      d={wedgePath(60, 60, 75, TOP + s.from * TAU, TOP + s.to * TAU)}
      fill={s.color}
    />
  ));

/* ---------- Lavendel: Kranz aus Lavendelähren – belegte in der Kontofarbe, unten eine Schleife ---------- */
const SPIKE = (() => {
  let d = "";
  for (let k = 0; k < 8; k++) {
    const y = -5.6 - k * 1.75;
    const x = (k % 2 ? 1.25 : -1.25) * (1 - k / 10);
    const rx = r2(1.75 - k * 0.13);
    const ry = r2(1.35 - k * 0.07);
    d += `M${r2(x - rx)} ${r2(y)}a${rx} ${ry} 0 1 0 ${r2(2 * rx)} 0a${rx} ${ry} 0 1 0 ${r2(-2 * rx)} 0`;
  }
  return d + "M-.8 -19.6a.8 1 0 1 0 1.6 0a.8 1 0 1 0 -1.6 0";
})();
const LAV_LEAF = "M0 0 C -1.6 -5, -1.4 -10, 0 -14 C 1.4 -10, 1.6 -5, 0 0 Z";

export function LavenderWreath({ ranges, size }: ShapeProps) {
  const n = 28;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <circle className="lav-wreath" cx="60" cy="60" r="42.5" />
      {Array.from({ length: n }, (_, i) => {
        const a = TOP + ((i + 0.25) / n) * TAU;
        const [x, y] = at(42.5, a);
        return (
          <path
            key={`l${i}`}
            className="lav-leaf"
            d={LAV_LEAF}
            transform={`translate(${x} ${y}) rotate(${r2(deg(a) + 90 - 32)})`}
          />
        );
      })}
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        const color = colorAt(ranges, t);
        const a = TOP + t * TAU;
        const [x, y] = at(41.5, a);
        return (
          <g
            key={i}
            transform={`translate(${x} ${y}) rotate(${r2(deg(a) + 90 + (i % 2 ? 24 : 10))}) scale(${i % 2 ? 1.08 : 1.2})`}
          >
            <g className="lav-spike" style={{ transitionDelay: `${i * 35}ms` }}>
              <path className="lav-stem" d="M0 0 V -6" />
              <path
                className={color ? "lav-flower" : "lav-flower off"}
                d={SPIKE}
                fill={color ?? undefined}
              />
            </g>
          </g>
        );
      })}
      <g className="lav-bow">
        <path d="M60 105 C 51 96, 43 101, 47 108 C 50 112, 56 110, 60 105 Z M60 105 C 69 96, 77 101, 73 108 C 70 112, 64 110, 60 105 Z" />
        <path d="M59 106 L 53 120 L 56 119 L 57 122 L 61 107 Z M61 106 L 67 120 L 64 119 L 63 122 L 59 107 Z" />
        <circle cx="60" cy="105.5" r="2.6" />
        <path
          className="lav-bow-hi"
          d="M58 103 C 53 99, 48 101, 48.5 105 M62 103 C 67 99, 72 101, 71.5 105"
        />
      </g>
    </svg>
  );
}

/* ---------- Zitrone: Zitrusscheibe – die Schnitze füllen sich in den Kontofarben ---------- */
const CIT_N = 12;
const citSegment = (i: number) => {
  const ri = 34.5;
  const ro = 49;
  const a0 = TOP + (i / CIT_N) * TAU;
  const a1 = TOP + ((i + 1) / CIT_N) * TAU;
  const gi = 1.2 / ri;
  const go = 1.1 / ro;
  const k = 4 / ro;
  return [
    `M${pt(ri, a0 + gi)}`,
    `L${pt(ro - 4, a0 + go)}`,
    `Q${pt(ro, a0 + go)} ${pt(ro, a0 + go + k)}`,
    `A${ro} ${ro} 0 0 1 ${pt(ro, a1 - go - k)}`,
    `Q${pt(ro, a1 - go)} ${pt(ro - 4, a1 - go)}`,
    `L${pt(ri, a1 - gi)}`,
    `A${ri} ${ri} 0 0 0 ${pt(ri, a0 + gi)}Z`,
  ].join("");
};
const CIT_SEGS = Array.from({ length: CIT_N }, (_, i) => citSegment(i)).join(
  "",
);
/** Saftbläschen: kleine Tropfen in jedem Schnitz */
const CIT_VESICLES = (() => {
  const rnd = seeded(11);
  let d = "";
  for (let i = 0; i < CIT_N; i++) {
    for (let k = 0; k < 5; k++) {
      const r = 37 + rnd() * 10;
      const a = TOP + ((i + 0.22 + rnd() * 0.56) / CIT_N) * TAU;
      const [x, y] = at(r, a);
      const [x2, y2] = at(r + 2.6, a);
      d += `M${x} ${y}L${x2} ${y2}`;
    }
  }
  return d;
})();
const CIT_GLANDS = (() => {
  const rnd = seeded(5);
  return Array.from({ length: 46 }, () => at(55.5 + rnd() * 2, rnd() * TAU));
})();

export function CitrusRing({ ranges, usedFrac, shown, size, uid }: ShapeProps) {
  return (
    <svg
      viewBox="-10 -10 140 140"
      width={size}
      height={size}
      className="cit-slice"
    >
      <defs>
        <radialGradient id={`${uid}-rind`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0.86" stopColor="#fff3a6" />
          <stop offset="0.92" stopColor="#ffd51f" />
          <stop offset="1" stopColor="#f2b200" />
        </radialGradient>
        <radialGradient id={`${uid}-pith`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#fffef6" />
          <stop offset="0.8" stopColor="#fffbe3" />
          <stop offset="1" stopColor="#fff3c0" />
        </radialGradient>
        <clipPath id={`${uid}-segs`}>
          <path d={CIT_SEGS} />
        </clipPath>
        <RevealMask id={`${uid}-m`} usedFrac={usedFrac} shown={shown} />
      </defs>
      <circle cx="60" cy="60" r="59" fill={`url(#${uid}-rind)`} />
      <g className="cit-glands">
        {CIT_GLANDS.map(([x, y], i) => (
          <circle key={i} cx={x} cy={y} r={0.7} />
        ))}
      </g>
      <circle cx="60" cy="60" r="51.5" fill={`url(#${uid}-pith)`} />
      <path className="cit-seg" d={CIT_SEGS} />
      <g clipPath={`url(#${uid}-segs)`}>
        <g mask={`url(#${uid}-m)`} className="cit-juice">
          {wedges(ranges)}
        </g>
        <path className="cit-ves" d={CIT_VESICLES} />
        <circle className="cit-sheen" cx="48" cy="42" r="26" fill="#fff" />
      </g>
    </svg>
  );
}

/* ---------- Marmor: Medaillon aus Marmor mit Goldrand – belegte Teile als farbiger Marmor ---------- */
export function MarbleMedallion({
  ranges,
  usedFrac,
  shown,
  size,
  uid,
}: ShapeProps) {
  const r = 52;
  const veins = (
    id: string,
    seed: number,
    freq: string,
    color: string,
    table: string,
  ) => (
    <filter
      id={id}
      filterUnits="userSpaceOnUse"
      x="-10"
      y="-10"
      width="140"
      height="140"
    >
      <feTurbulence
        type="fractalNoise"
        baseFrequency={freq}
        numOctaves="3"
        seed={seed}
      />
      <feColorMatrix
        type="matrix"
        values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 0 0 0 0"
      />
      <feComponentTransfer result="a">
        <feFuncA type="table" tableValues={table} />
      </feComponentTransfer>
      <feFlood floodColor={color} result="c" />
      <feComposite in="c" in2="a" operator="in" result="v" />
      <feComposite in="v" in2="SourceAlpha" operator="in" />
    </filter>
  );
  const seams = ranges
    .flatMap((s) => [s.from, s.to])
    .filter((t, i, all) => t > 0 && t < 1 && all.indexOf(t) === i);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        {veins(
          `${uid}-vg`,
          4,
          "0.018 0.05",
          "#6f6a62",
          "0 0 0 0 0 0 0 .5 1 .5 0 0 0 0 0 0",
        )}
        {veins(
          `${uid}-vw`,
          9,
          "0.024 0.07",
          "#ffffff",
          "0 0 0 0 0 .4 1 .4 0 0 0 0 0 0 0 0",
        )}
        <linearGradient
          id={`${uid}-gold`}
          gradientUnits="userSpaceOnUse"
          x1="0"
          y1="0"
          x2="120"
          y2="120"
        >
          <stop offset="0" stopColor="#f6dc8e" />
          <stop offset="0.35" stopColor="#b8862c" />
          <stop offset="0.6" stopColor="#f3d27a" />
          <stop offset="1" stopColor="#9c7124" />
        </linearGradient>
        <filter
          id={`${uid}-soft`}
          filterUnits="userSpaceOnUse"
          x="-10"
          y="-10"
          width="140"
          height="140"
        >
          <feGaussianBlur stdDeviation="2.4" />
        </filter>
        <RevealMask id={`${uid}-m`} usedFrac={usedFrac} shown={shown} />
      </defs>
      <circle className="mar-slab" cx="60" cy="60" r={r} />
      <g mask={`url(#${uid}-m)`}>
        {ranges.map((s, i) => (
          <path
            key={i}
            className="mar-seg"
            d={arcPath(60, 60, r, TOP + s.from * TAU, TOP + s.to * TAU)}
            stroke={s.color}
          />
        ))}
      </g>
      <circle
        className="mar-vein"
        cx="60"
        cy="60"
        r={r}
        filter={`url(#${uid}-vg)`}
      />
      <circle
        className="mar-vein w"
        cx="60"
        cy="60"
        r={r}
        filter={`url(#${uid}-vw)`}
      />
      <circle
        className="mar-glint"
        cx="60"
        cy="60"
        r={r}
        filter={`url(#${uid}-soft)`}
      />
      <g stroke={`url(#${uid}-gold)`} className="mar-gold">
        <circle cx="60" cy="60" r="45" />
        <circle cx="60" cy="60" r="59" />
        <circle className="thin" cx="60" cy="60" r="61.6" />
        <circle className="thin" cx="60" cy="60" r="41.6" />
        {seams.map((t) => {
          const a = TOP + t * TAU;
          const [x1, y1] = at(45, a);
          const [x2, y2] = at(59, a);
          return (
            <line
              key={t}
              className="mar-seam"
              x1={x1}
              y1={y1}
              x2={x2}
              y2={y2}
            />
          );
        })}
      </g>
      <g fill={`url(#${uid}-gold)`}>
        {[0, 1, 2, 3].map((k) => {
          const [x, y] = at(61.6, TOP + (k * TAU) / 4);
          return (
            <rect
              key={k}
              className="mar-gem"
              x={x - 2.2}
              y={y - 2.2}
              width="4.4"
              height="4.4"
              transform={`rotate(45 ${x} ${y})`}
            />
          );
        })}
      </g>
    </svg>
  );
}

/* ---------- Tropen: Kranz aus Tropenblättern – belegte Blätter in der Kontofarbe ---------- */
const TRO_LEAF = "M0 0 C -6.2 -4, -6.6 -14, 0 -22 C 6.6 -14, 6.2 -4, 0 0 Z";
const TRO_VEINS =
  "M0 -1 L0 -20 M0 -5 L-3.6 -8.4 M0 -5 L3.6 -8.4 M0 -10 L-3.8 -13.6 M0 -10 L3.8 -13.6 M0 -15 L-2.6 -18 M0 -15 L2.6 -18";
const TRO_HALF = "M0 0 C -6.2 -4, -6.6 -14, 0 -22 Z";

export function LeafWreath({ ranges, size }: ShapeProps) {
  const n = 20;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <circle className="tro-vine" cx="60" cy="60" r="50" />
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        const color = colorAt(ranges, t);
        const a = TOP + t * TAU;
        const [x, y] = at(i % 2 ? 46.5 : 53.5, a);
        const tilt = i % 2 ? -22 : 22;
        return (
          <g
            key={i}
            transform={`translate(${x} ${y}) rotate(${r2(deg(a) + 180 + tilt)})`}
          >
            <g className="tro-leaf" style={{ transitionDelay: `${i * 30}ms` }}>
              <path
                d={TRO_LEAF}
                className={color ? undefined : "off"}
                fill={color ?? undefined}
              />
              <path d={TRO_HALF} className="tro-shade" />
              <path d={TRO_VEINS} className="tro-veins" />
            </g>
          </g>
        );
      })}
    </svg>
  );
}

/* ---------- Kintsugi: Keramikring aus Scherben, mit Gold wieder zusammengefügt ---------- */
/** Gezackte Naht quer durch den Ring bei Winkel a (von innen nach aussen) */
const jaggedSeam = (a: number, rnd: () => number) => {
  const pts: string[] = [];
  for (let k = 0; k <= 4; k++) {
    const r = 40.5 + k * 4.5;
    const j = k === 0 || k === 4 ? 0 : (rnd() - 0.5) * 0.14;
    pts.push(pt(r, a + j));
  }
  return `M${pts.join("L")}`;
};
const KS_SEAMS = (() => {
  const rnd = seeded(23);
  const out: string[] = [];
  for (let i = 0; i < 7; i++)
    out.push(jaggedSeam(TOP + ((i + 0.25 + rnd() * 0.5) / 7) * TAU, rnd));
  // zwei Risse, die ein Stück entlang des Rings laufen
  for (const [a0, len, r] of [
    [0.9, 0.55, 49],
    [3.7, 0.42, 51],
  ]) {
    const p: string[] = [];
    for (let k = 0; k <= 6; k++)
      p.push(pt(r + (rnd() - 0.5) * 4, a0 + (k / 6) * len));
    out.push(`M${p.join("L")}`);
  }
  return out.join("");
})();
/** Gold-Splitter an den Nähten */
const KS_CHIPS = (() => {
  const rnd = seeded(41);
  return Array.from({ length: 9 }, () => ({
    p: at(42 + rnd() * 16, rnd() * TAU),
    r: r2(0.6 + rnd() * 0.8),
  }));
})();

export function ShardRing({ ranges, usedFrac, shown, size, uid }: ShapeProps) {
  const range = (t: number) =>
    jaggedSeam(TOP + t * TAU, seeded(Math.round(t * 1000) + 3));
  const extra = ranges
    .flatMap((s) => [s.from, s.to])
    .filter((t, i, all) => t > 0 && t < 1 && all.indexOf(t) === i)
    .map(range)
    .join("");
  const seams = KS_SEAMS + extra;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <clipPath id={`${uid}-ring`}>
          <path
            d={`M${pt(58, 0)}A58 58 0 1 1 ${pt(58, Math.PI)}A58 58 0 1 1 ${pt(58, 0)}ZM${pt(41, 0)}A41 41 0 1 0 ${pt(41, Math.PI)}A41 41 0 1 0 ${pt(41, 0)}Z`}
          />
        </clipPath>
        <radialGradient id={`${uid}-glaze`} cx="0.32" cy="0.22" r="0.9">
          <stop offset="0" stopColor="#fff" stopOpacity="0.34" />
          <stop offset="0.45" stopColor="#fff" stopOpacity="0.06" />
          <stop offset="1" stopColor="#000" stopOpacity="0.3" />
        </radialGradient>
        <linearGradient
          id={`${uid}-gold`}
          gradientUnits="userSpaceOnUse"
          x1="0"
          y1="0"
          x2="120"
          y2="120"
        >
          <stop offset="0" stopColor="#fbe7a6" />
          <stop offset="0.45" stopColor="#d4a84b" />
          <stop offset="0.7" stopColor="#f3d38a" />
          <stop offset="1" stopColor="#a6762a" />
        </linearGradient>
        <filter id={`${uid}-glow`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="1.6" />
        </filter>
        <RevealMask id={`${uid}-m`} usedFrac={usedFrac} shown={shown} />
      </defs>
      <g className="ks-ring" clipPath={`url(#${uid}-ring)`}>
        <circle className="ks-clay" cx="60" cy="60" r="58" />
        <g mask={`url(#${uid}-m)`} className="ks-glaze-col">
          {wedges(ranges)}
        </g>
        <circle cx="60" cy="60" r="58" fill={`url(#${uid}-glaze)`} />
        <circle className="ks-lip" cx="60" cy="60" r="57" />
        <circle className="ks-lip in" cx="60" cy="60" r="42" />
      </g>
      {/* Nähte, Glanz und Splitter bleiben im Ring (sonst ragen Enden und Schein über den Rand) */}
      <g clipPath={`url(#${uid}-ring)`}>
        <path
          className="ks-seam-glow"
          d={seams}
          stroke={`url(#${uid}-gold)`}
          filter={`url(#${uid}-glow)`}
        />
        <path
          className="ks-seam"
          d={seams}
          stroke={`url(#${uid}-gold)`}
          strokeDasharray={`${shown ? 40 : 0} 40`}
        />
        <g fill={`url(#${uid}-gold)`} className="ks-chips">
          {KS_CHIPS.map(({ p: [x, y], r }, i) => (
            <circle key={i} cx={x} cy={y} r={r} />
          ))}
        </g>
      </g>
    </svg>
  );
}

/* ---------- Pool (Konzept): Wasserring mit goldenem Innenring, Wellen laufen nach aussen ---------- */
export function PoolRing({ ranges, usedFrac, shown, size, uid }: ShapeProps) {
  const r = 52;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <linearGradient
          id={`${uid}-gold`}
          gradientUnits="userSpaceOnUse"
          x1="0"
          y1="0"
          x2="0"
          y2="120"
        >
          <stop offset="0" stopColor="#e0901c" />
          <stop offset="0.5" stopColor="#ffc840" />
          <stop offset="1" stopColor="#fff0b0" />
        </linearGradient>
        <filter id={`${uid}-glow`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="2.2" />
        </filter>
        <RevealMask id={`${uid}-m`} usedFrac={usedFrac} shown={shown} />
      </defs>
      {[0, 1].map((k) => (
        <circle
          key={k}
          className="pool-ripple"
          cx="60"
          cy="60"
          r={r}
          style={{ animationDelay: `${k * 1.8}s` }}
        />
      ))}
      <circle className="pool-water" cx="60" cy="60" r={r} />
      <g mask={`url(#${uid}-m)`}>
        {ranges.map((s, i) => (
          <path
            key={i}
            className="pool-seg"
            d={arcPath(60, 60, r, TOP + s.from * TAU, TOP + s.to * TAU)}
            stroke={s.color}
          />
        ))}
      </g>
      <circle
        cx="60"
        cy="60"
        r="43.5"
        fill="none"
        stroke="#ffc840"
        strokeWidth="4"
        opacity="0.45"
        filter={`url(#${uid}-glow)`}
      />
      <circle
        className="pool-gold"
        cx="60"
        cy="60"
        r="43.5"
        stroke={`url(#${uid}-gold)`}
      />
    </svg>
  );
}

/* ---------- Herbst: Zweigkranz mit Ahornblättern – belegte leuchten in der Kontofarbe, die übrigen sind welk ---------- */
const AUT_LEAF =
  "M0 -10.8 L2.4 -4.5 L6.6 -6.6 L4.1 -1.5 L7.9 0 L3.4 1.2 L2.2 1.9 L0 1.4 L-2.2 1.9 L-3.4 1.2 L-7.9 0 L-4.1 -1.5 L-6.6 -6.6 L-2.4 -4.5 Z";
const AUT_VEINS = "M0 9 V-9 M0 0 L-6 -5 M0 0 L6 -5 M0 1 L-6 0 M0 1 L6 0";
const AUT_TWIGS = (() => {
  const rnd = seeded(29);
  return Array.from({ length: 9 }, (_, i) => {
    const a = TOP + ((i + 0.3 + rnd() * 0.4) / 9) * TAU;
    const out = rnd() > 0.5 ? 1 : -1;
    const [x1, y1] = at(50, a);
    const [x2, y2] = at(50 + out * 7, a + 0.12);
    return `M${x1} ${y1}L${x2} ${y2}`;
  }).join("");
})();

export function AutumnWreath({ ranges, size }: ShapeProps) {
  const n = 22;
  const rnd = seeded(31);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <circle className="aut-twig" cx="60" cy="60" r="50" />
      <path className="aut-twig thin" d={AUT_TWIGS} />
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        const color = colorAt(ranges, t);
        const a = TOP + t * TAU;
        const [x, y] = at(i % 2 ? 47 : 53, a);
        const tilt = (i % 2 ? -1 : 1) * (26 + rnd() * 14);
        const s = r2(0.9 + rnd() * 0.25);
        return (
          <g
            key={i}
            transform={`translate(${x} ${y}) rotate(${r2(deg(a) + 180 + tilt)}) scale(${s})`}
          >
            <g className="aut-leaf" style={{ transitionDelay: `${i * 30}ms` }}>
              <g transform="translate(0 -9)">
                <path
                  d={AUT_LEAF}
                  className={color ? undefined : "off"}
                  fill={color ?? undefined}
                  transform="scale(1.2)"
                />
                <path d={AUT_VEINS} className="aut-veins" />
              </g>
            </g>
          </g>
        );
      })}
      <g transform="translate(60 111)">
        <g className="aut-acorns">
          {[-7, 0, 7].map((x, k) => (
            <g
              key={k}
              transform={`translate(${x} ${k === 1 ? 2 : 0}) rotate(${x * 2})`}
            >
              <path
                className="aut-nut"
                d="M0 -2 C -4.4 -2, -5 4, -3.6 7 C -2.2 9.6, 2.2 9.6, 3.6 7 C 5 4, 4.4 -2, 0 -2 Z"
              />
              <path
                className="aut-cap"
                d="M-5 0 C -5 -4.4, 5 -4.4, 5 0 C 3 1.4, -3 1.4, -5 0 Z"
              />
            </g>
          ))}
        </g>
      </g>
    </svg>
  );
}

/* ---------- Glühwürmchen: ein Kreis aus Glühwürmchen – belegte leuchten in der Kontofarbe und blinken ---------- */
export function FireflyRing({ ranges, size, uid }: ShapeProps) {
  const n = 30;
  const rnd = seeded(37);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <filter
          id={`${uid}-glow`}
          x="-100%"
          y="-100%"
          width="300%"
          height="300%"
        >
          <feGaussianBlur stdDeviation="2.4" />
        </filter>
      </defs>
      <circle className="gw-track" cx="60" cy="60" r="50" />
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        const color = colorAt(ranges, t);
        const wobble = (rnd() - 0.5) * 6;
        const [x, y] = at(50 + wobble, TOP + t * TAU);
        const delay = `${r2(-rnd() * 3)}s`;
        return color ? (
          <g
            key={i}
            className="gw-fly"
            style={{ animationDelay: delay, transitionDelay: `${i * 30}ms` }}
          >
            <circle
              cx={x}
              cy={y}
              r="4.6"
              fill={color}
              filter={`url(#${uid}-glow)`}
            />
            <circle cx={x} cy={y} r="1.9" className="gw-core" />
          </g>
        ) : (
          <circle key={i} cx={x} cy={y} r="1.3" className="gw-dim" />
        );
      })}
    </svg>
  );
}
