// Speicher-Diagramm der weiteren Designs (Aquarell … Kupfer): je eine eigene Form. Aussehen in designs.css.
import { arcPath, colorAt, type Range } from "../lib/donutGeometry";

export interface ShapeProps {
  ranges: Range[];
  /** belegter Anteil 0 … 1 */
  usedFrac: number;
  shown: boolean;
  uid: string;
  size: number;
}

const TAU = Math.PI * 2;
const TOP = -Math.PI / 2;
const r2 = (n: number) => Math.round(n * 100) / 100;
/** Punkt auf dem Kreis um die Mitte (60/60) */
const at = (r: number, a: number): [number, number] => [r2(60 + r * Math.cos(a)), r2(60 + r * Math.sin(a))];
const deg = (a: number) => r2((a * 180) / Math.PI);
const delay = (from: number, total = 1.2) => ({ transitionDelay: `${Math.round(from * total * 1000)}ms` });

/** Ring mit Maske: ein Bogen füllt von 0° bis zum Verbrauch (wie der schlichte Ring) */
function RevealRing({ ranges, usedFrac, shown, uid, r }: ShapeProps & { r: number }) {
  const c = TAU * r;
  const gap = ranges.length > 1 ? 3 : 0;
  const lead = 8;
  return (
    <>
      <defs>
        <mask id={`${uid}-m`} maskUnits="userSpaceOnUse" x="-40" y="-40" width="200" height="200">
          <circle
            className="donut-reveal"
            cx="60"
            cy="60"
            r={r}
            strokeDasharray={`${shown ? usedFrac * c + 2 * lead : 0} ${c + 2 * lead}`}
            strokeDashoffset={lead}
            transform="rotate(-90 60 60)"
          />
        </mask>
      </defs>
      <circle className="donut-track" cx="60" cy="60" r={r} />
      <g mask={`url(#${uid}-m)`}>
        {ranges.map((s, i) => (
          <path
            key={i}
            className="donut-seg"
            d={arcPath(60, 60, r, TOP + s.from * TAU, TOP + s.from * TAU + Math.max(0.001, (s.to - s.from) * TAU - gap / r))}
            stroke={s.color}
          />
        ))}
      </g>
    </>
  );
}

/** Bögen, die sich wie ein Pinselstrich ziehen (Länge über stroke-dasharray) */
function strokes(ranges: Range[], r: number, gap: number) {
  return ranges.map((s, i) => ({
    key: i,
    color: s.color,
    from: s.from,
    d: arcPath(60, 60, r, TOP + s.from * TAU, TOP + s.to * TAU),
    len: Math.max(0.01, (s.to - s.from) * TAU * r - gap),
  }));
}

/* ---------- Aquarell: gemalter Ring mit verlaufender Farbe ---------- */
export function AquarellRing({ ranges, shown, size, uid }: ShapeProps) {
  const r = 50;
  const arcs = strokes(ranges, r, ranges.length > 1 ? 6 : 0);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <filter id={`${uid}-wc`} x="-30%" y="-30%" width="160%" height="160%">
          <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="7" result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G" />
        </filter>
        <filter id={`${uid}-bl`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="3" />
        </filter>
      </defs>
      <circle className="aq-track" cx="60" cy="60" r={r} />
      <g filter={`url(#${uid}-bl)`}>
        {arcs.map((a) => (
          <path key={a.key} className="aq-bleed" d={a.d} stroke={a.color} strokeDasharray={`${shown ? a.len : 0} 999`} style={delay(a.from, 1.4)} />
        ))}
      </g>
      <g filter={`url(#${uid}-wc)`}>
        {arcs.map((a) => (
          <path key={a.key} className="aq-seg" d={a.d} stroke={a.color} strokeDasharray={`${shown ? a.len : 0} 999`} style={delay(a.from, 1.4)} />
        ))}
      </g>
    </svg>
  );
}

/* ---------- Origami: gefalteter Papierring – 24 Facetten mit heller und dunkler Hälfte ---------- */
export function OrigamiRing({ ranges, size }: ShapeProps) {
  const n = 24;
  const ro = 58;
  const ri = 41;
  const pad = 0.012;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      {Array.from({ length: n }, (_, i) => {
        const color = colorAt(ranges, (i + 0.5) / n);
        const a0 = TOP + (i / n) * TAU + pad;
        const a1 = TOP + ((i + 1) / n) * TAU - pad;
        const [ox0, oy0] = at(ro, a0);
        const [ox1, oy1] = at(ro, a1);
        const [ix0, iy0] = at(ri, a0);
        const [ix1, iy1] = at(ri, a1);
        const a = `${ox0},${oy0} ${ox1},${oy1} ${ix1},${iy1}`;
        const b = `${ox0},${oy0} ${ix1},${iy1} ${ix0},${iy0}`;
        return (
          <g key={i} className="ori-facet" style={{ transitionDelay: `${i * 30}ms` }}>
            <polygon points={a} className={color ? undefined : "ori-paper-a"} fill={color ?? undefined} />
            <polygon points={b} className={color ? undefined : "ori-paper-b"} fill={color ?? undefined} />
            <polygon points={b} className="ori-shade" />
          </g>
        );
      })}
    </svg>
  );
}

/* ---------- Kirschblüte: Blütenkranz – belegte Blüten in der Kontofarbe, freie als Knospe ---------- */
const PETAL = "M0 0 C -6 -5 -6.5 -12 -2.4 -15 L 0 -13 L 2.4 -15 C 6.5 -12 6 -5 0 0 Z";

export function SakuraRing({ ranges, size }: ShapeProps) {
  const n = 18;
  const r = 50;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <circle className="sak-wreath" cx="60" cy="60" r={r} />
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        const color = colorAt(ranges, t);
        const [x, y] = at(r, TOP + t * TAU);
        if (!color) return <circle key={i} className="sak-bud" cx={x} cy={y} r={2.6} />;
        return (
          <g key={i} transform={`translate(${x} ${y}) rotate(${i * 23})`}>
            <g className="sak-flower" style={{ transitionDelay: `${i * 40}ms` }}>
              {[0, 72, 144, 216, 288].map((a) => (
                <path key={a} d={PETAL} transform={`rotate(${a}) scale(0.62)`} fill={color} stroke="#fff" strokeOpacity={0.55} strokeWidth={0.8} />
              ))}
              <circle r={2.2} fill="#fff" fillOpacity={0.9} />
            </g>
          </g>
        );
      })}
    </svg>
  );
}

/* ---------- Sepia: Filmspule – der Film (Kontofarben) ist aufgewickelt, die Spule dreht sich ein ---------- */
export function FilmReel(props: ShapeProps) {
  const { size } = props;
  const perfs = 40;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <g className="reel">
        <circle className="reel-flange" cx="60" cy="60" r="44" />
        {Array.from({ length: 6 }, (_, i) => {
          const [x, y] = at(36, (i / 6) * TAU);
          return <circle key={i} className="reel-hole" cx={x} cy={y} r={5.5} />;
        })}
        <circle className="reel-flange" cx="60" cy="60" r="27" />
      </g>
      <RevealRing {...props} r={52} />
      {Array.from({ length: perfs }, (_, i) => {
        const a = (i / perfs) * TAU;
        return [56.4, 47.6].map((rr) => {
          const [x, y] = at(rr, a);
          return (
            <rect key={`${i}-${rr}`} className="film-perf" x={r2(x - 1.1)} y={r2(y - 1.1)} width={2.2} height={2.2} rx={0.5} transform={`rotate(${deg(a)} ${x} ${y})`} />
          );
        });
      })}
    </svg>
  );
}

/* ---------- Morgenrot: Sonne mit Strahlenkranz – belegte Strahlen in der Kontofarbe ---------- */
export function Sunburst({ ranges, shown, size, uid }: ShapeProps) {
  const n = 36;
  const r0 = 36;
  const r1 = 57;
  const len = r1 - r0;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <radialGradient id={`${uid}-sun`} cx="0.5" cy="0.45" r="0.6">
          <stop offset="0" stopColor="#fffbe8" />
          <stop offset="0.55" stopColor="#ffe3a0" />
          <stop offset="1" stopColor="#ffc07a" />
        </radialGradient>
      </defs>
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        const color = colorAt(ranges, t);
        const a = TOP + t * TAU;
        const [x1, y1] = at(r0, a);
        const [x2, y2] = at(r1, a);
        return (
          <line
            key={i}
            className={`ray ${color ? "" : "off"}`}
            x1={x1}
            y1={y1}
            x2={x2}
            y2={y2}
            stroke={color ?? undefined}
            strokeDasharray={`${shown ? len : 0} 99`}
            style={{ transitionDelay: `${i * 22}ms` }}
          />
        );
      })}
      <circle className="sun-core" cx="60" cy="60" r="31" fill={`url(#${uid}-sun)`} />
    </svg>
  );
}

/* ---------- Nebel: Ring mit weichem Hof, innen kreisen Nebelschwaden ---------- */
export function MistRing(props: ShapeProps) {
  const { ranges, size, uid } = props;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <filter id={`${uid}-mist`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="3.5" />
        </filter>
        <filter id={`${uid}-soft`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="2" />
        </filter>
      </defs>
      <g filter={`url(#${uid}-mist)`} opacity="0.45">
        {ranges.map((s, i) => (
          <path key={i} d={arcPath(60, 60, 52, TOP + s.from * TAU, TOP + s.to * TAU)} stroke={s.color} strokeWidth="14" fill="none" />
        ))}
      </g>
      <g filter={`url(#${uid}-soft)`}>
        <path className="mist-swirl" d={arcPath(60, 60, 38, 0, 2.4)} strokeWidth="5" />
        <path className="mist-swirl b" d={arcPath(60, 60, 31, 2, 4.6)} strokeWidth="4" />
      </g>
      <RevealRing {...props} r={52} />
    </svg>
  );
}

/* ---------- Zen: gerechte Rillen um die Mitte, am Ende der Spur liegt ein Stein ---------- */
export function ZenRing(props: ShapeProps) {
  const { usedFrac, size, uid } = props;
  const [sx, sy] = at(52, TOP + usedFrac * TAU);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <radialGradient id={`${uid}-st`} cx="0.38" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#a3a39c" />
          <stop offset="0.6" stopColor="#6c6c66" />
          <stop offset="1" stopColor="#4b4b46" />
        </radialGradient>
      </defs>
      {[44, 38, 32].map((g, i) => (
        <circle key={g} className="zen-groove" cx="60" cy="60" r={g} style={{ transitionDelay: `${200 + i * 150}ms` }} />
      ))}
      <RevealRing {...props} r={52} />
      <g className="zen-stone">
        <ellipse cx={r2(sx + 1.5)} cy={r2(sy + 3)} rx="8" ry="3.4" fill="rgba(60,50,40,.25)" />
        <ellipse cx={sx} cy={sy} rx="7.5" ry="5.6" fill={`url(#${uid}-st)`} />
        <ellipse cx={r2(sx - 2.4)} cy={r2(sy - 1.8)} rx="2.6" ry="1.3" fill="#fff" fillOpacity="0.3" />
      </g>
    </svg>
  );
}

/* ---------- Blaupause: Zeichnung mit Hilfskreis, Teilung, Mittellinien und Masspfeilen ---------- */
export function BlueprintRing({ ranges, shown, size }: ShapeProps) {
  const r = 52;
  const gap = ranges.length > 1 ? 4 : 0;
  const arcs = strokes(ranges, r, gap);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <circle className="bp-construct" cx="60" cy="60" r={r} />
      <path className="bp-tick" d="M60 -6 V 9 M60 111 V 126 M-6 60 H 9 M111 60 H 126" strokeDasharray="5 2 1 2" />
      {Array.from({ length: 36 }, (_, i) => {
        const a = TOP + (i / 36) * TAU;
        const major = i % 9 === 0;
        const [x1, y1] = at(major ? 56 : 57.5, a);
        const [x2, y2] = at(major ? 63 : 60.5, a);
        return <line key={i} className="bp-tick" x1={x1} y1={y1} x2={x2} y2={y2} />;
      })}
      {arcs.map((s) => (
        <path key={s.key} className="bp-seg" d={s.d} stroke={s.color} strokeDasharray={`${shown ? s.len : 0} 999`} style={delay(s.from, 1.3)} />
      ))}
      {ranges.map((s, i) =>
        [s.from, s.to].map((t, k) => {
          const a = TOP + t * TAU - (k === 1 ? gap / r : 0);
          const [x1, y1] = at(46.5, a);
          const [x2, y2] = at(57.5, a);
          return <line key={`${i}-${k}`} className="bp-end" x1={x1} y1={y1} x2={x2} y2={y2} stroke={s.color} />;
        }),
      )}
      <text className="bp-label" x="98" y="4">
        R 52
      </text>
    </svg>
  );
}

/* ---------- Kreidetafel: von Hand gezogener Kreidekreis ---------- */
export function ChalkRing({ ranges, shown, size, uid }: ShapeProps) {
  const r = 51;
  const arcs = strokes(ranges, r, ranges.length > 1 ? 6 : 0);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <filter id={`${uid}-ch`} x="-20%" y="-20%" width="140%" height="140%">
          <feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="2" seed="3" result="w" />
          <feDisplacementMap in="SourceGraphic" in2="w" scale="3" xChannelSelector="R" yChannelSelector="G" result="m" />
          <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="1" seed="8" result="g" />
          <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.9 1.55" result="h" />
          <feComposite in="m" in2="h" operator="in" />
        </filter>
      </defs>
      <g filter={`url(#${uid}-ch)`}>
        <circle className="chalk-track" cx="60" cy="60" r={r} />
        <circle className="chalk-track" cx="60.8" cy="59.4" r={r + 1.4} opacity="0.6" />
        {arcs.map((a) => (
          <g key={a.key}>
            <path className="chalk-seg" d={a.d} stroke={a.color} strokeDasharray={`${shown ? a.len : 0} 999`} style={delay(a.from, 1.4)} />
            <path className="chalk-dust" d={a.d} strokeDasharray={`${shown ? a.len : 0} 999`} style={delay(a.from, 1.4)} />
          </g>
        ))}
      </g>
    </svg>
  );
}

/* ---------- Kerze: der Ring brennt wie eine Zündschnur, am Ende flackert eine Flamme ---------- */
export function CandleFuse(props: ShapeProps) {
  const { usedFrac, size, uid } = props;
  const [fx, fy] = at(52, TOP + usedFrac * TAU);
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <radialGradient id={`${uid}-glow`}>
          <stop offset="0" stopColor="#ffd98a" stopOpacity="0.75" />
          <stop offset="1" stopColor="#ffb84d" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${uid}-fl`} cx="0.5" cy="0.72" r="0.7">
          <stop offset="0" stopColor="#fff" />
          <stop offset="0.35" stopColor="#ffe08a" />
          <stop offset="0.75" stopColor="#ffb02e" />
          <stop offset="1" stopColor="#ff7a1e" />
        </radialGradient>
      </defs>
      <RevealRing {...props} r={52} />
      {usedFrac > 0 && (
        <g transform={`translate(${fx} ${fy})`}>
          <circle className="fuse-glow" r="13" fill={`url(#${uid}-glow)`} />
          <path className="fuse-flame" d="M0 -14 C 3 -8, 6 -4, 5 1 C 4 4.5, 2 6, 0 6 C -2 6, -4 4.5, -5 1 C -6 -4, -3 -8, 0 -14 Z" fill={`url(#${uid}-fl)`} />
        </g>
      )}
    </svg>
  );
}

/* ---------- Glut: Ring aus Kohlestücken – belegte glühen in der Kontofarbe ---------- */
export function CoalRing({ ranges, shown, size, uid }: ShapeProps) {
  const n = 26;
  const step = TAU / n;
  const pad = 0.07;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <filter id={`${uid}-heat`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="3" />
        </filter>
      </defs>
      <circle className="coal-heat" cx="60" cy="60" r="41" filter={`url(#${uid}-heat)`} />
      {Array.from({ length: n }, (_, i) => {
        const color = colorAt(ranges, (i + 0.5) / n);
        const a0 = TOP + i * step + pad / 2;
        return (
          <path
            key={i}
            className={`coal ${color && shown ? "on" : ""}`}
            d={arcPath(60, 60, 51, a0, a0 + step - pad)}
            stroke={color ?? undefined}
            style={{ color: color ?? undefined, transitionDelay: `${i * 35}ms`, animationDelay: `${-((i * 0.37) % 2.6)}s` }}
          />
        );
      })}
    </svg>
  );
}

/* ---------- Regen: ein Tropfen fällt in die Mitte, Wellen laufen aus ---------- */
export function RippleRing(props: ShapeProps) {
  const { size, uid } = props;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <clipPath id={`${uid}-pool`}>
          <circle cx="60" cy="60" r="43" />
        </clipPath>
      </defs>
      <g clipPath={`url(#${uid}-pool)`}>
        <circle className="ripple" cx="60" cy="60" r="42" />
        <circle className="ripple b" cx="60" cy="60" r="42" />
        <circle className="ripple c" cx="60" cy="60" r="42" />
      </g>
      <path
        className="raindrop"
        d="M60 44 C 62 48, 64 51, 64 53.5 C 64 56, 62 58, 60 58 C 58 58, 56 56, 56 53.5 C 56 51, 58 48, 60 44 Z"
        fill="rgba(207,227,255,.85)"
      />
      <RevealRing {...props} r={52} />
    </svg>
  );
}

/* ---------- Espresso: Tasse von oben auf der Untertasse – der Ring liegt auf der Untertasse ---------- */
export function CoffeeCup(props: ShapeProps) {
  const { size, uid } = props;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <radialGradient id={`${uid}-coffee`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#3b2418" />
          <stop offset="0.62" stopColor="#5a321c" />
          <stop offset="0.86" stopColor="#a8723f" />
          <stop offset="1" stopColor="#d9a66a" />
        </radialGradient>
      </defs>
      <circle className="cup-saucer" cx="60" cy="60" r="59" />
      <RevealRing {...props} r={52.5} />
      <circle className="cup-rim" cx="60" cy="60" r="46" />
      <circle cx="60" cy="60" r="41" fill={`url(#${uid}-coffee)`} />
      <circle className="crema" cx="60" cy="60" r="30" />
    </svg>
  );
}

/* ---------- Kupfer: Manometer – Messingrand, Skala über 270°, der Zeiger federt auf den Füllstand ---------- */
export function Manometer({ ranges, usedFrac, shown, size, uid }: ShapeProps) {
  const start = (135 * Math.PI) / 180;
  const sweep = (270 * Math.PI) / 180;
  const r = 42;
  const gap = ranges.length > 1 ? 3 : 0;
  return (
    <svg viewBox="-10 -10 140 140" width={size} height={size}>
      <defs>
        <linearGradient id={`${uid}-brass`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#f6d8a0" />
          <stop offset="0.45" stopColor="#a8742e" />
          <stop offset="1" stopColor="#e6c07a" />
        </linearGradient>
        <radialGradient id={`${uid}-face`} cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#3a3330" />
          <stop offset="1" stopColor="#191514" />
        </radialGradient>
      </defs>
      <circle cx="60" cy="60" r="57" fill={`url(#${uid}-face)`} stroke={`url(#${uid}-brass)`} strokeWidth="4" />
      <path className="donut-track" d={arcPath(60, 60, r, start, start + sweep)} />
      {ranges.map((s, i) => {
        const a0 = start + s.from * sweep;
        const a1 = start + s.to * sweep - (i < ranges.length - 1 ? gap / r : 0);
        const len = Math.max(0.01, (a1 - a0) * r);
        return (
          <path key={i} className="mano-seg" d={arcPath(60, 60, r, a0, Math.max(a0 + 0.001, a1))} stroke={s.color} strokeDasharray={`${shown ? len : 0} 999`} style={delay(s.from, 1.1)} />
        );
      })}
      {Array.from({ length: 25 }, (_, i) => {
        const a = start + (i / 24) * sweep;
        const major = i % 6 === 0;
        const [x1, y1] = at(major ? 45.5 : 47.5, a);
        const [x2, y2] = at(52, a);
        return <line key={i} className={`mano-tick ${major ? "major" : ""}`} x1={x1} y1={y1} x2={x2} y2={y2} />;
      })}
      <g className="mano-needle" style={{ ["--to" as string]: `${r2(135 + usedFrac * 270)}deg` }}>
        <path d="M54 60 L 60 57.6 L 103 60 L 60 62.4 Z" fill="#e08e5e" />
      </g>
      <circle cx="60" cy="60" r="6" fill={`url(#${uid}-brass)`} />
      <circle cx="60" cy="60" r="2" fill="#5a3d14" />
    </svg>
  );
}
