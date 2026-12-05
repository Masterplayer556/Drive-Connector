// Hintergrund der Jahreszeiten-Designs: Himmel nach Tageszeit, Landschaft nach Jahreszeit, Schmuck an Feiertagen.
// „Jahreszeit“ (ein Ort): derselbe Hof mit Apfelbaum verwandelt sich übers Jahr.
// „Jahreszeiten“ (vier Szenen): Tulpenfeld, Badesee, Herbstwald, Bergdorf.
// „Glühwürmchen“: derselbe Hof in einer Sommernacht.
// Aussehen und Bewegung in seasons.css.
import { useEffect, useMemo, useState, type JSX } from "react";
import {
  currentSeason,
  SEASON_EVENT,
  type Holiday,
  type Season,
  type SeasonState,
} from "../lib/season";
import "../seasons.css";

function useSeasonState(): SeasonState {
  const [s, set] = useState(currentSeason);
  useEffect(() => {
    const on = () => set(currentSeason());
    window.addEventListener(SEASON_EVENT, on);
    return () => window.removeEventListener(SEASON_EVENT, on);
  }, []);
  return s;
}

/* ---------------------------------------------------------------- Werkzeuge */
const rng = (seed: number) => () => {
  seed = (seed * 16807) % 2147483647;
  return (seed - 1) / 2147483646;
};
const n = (v: number) => Math.round(v * 10) / 10;
const circ = (x: number, y: number, r: number) =>
  `M${n(x - r)} ${n(y)}a${n(r)} ${n(r)} 0 1 0 ${n(2 * r)} 0a${n(r)} ${n(r)} 0 1 0 ${n(-2 * r)} 0`;
const ell = (x: number, y: number, rx: number, ry: number) =>
  `M${n(x - rx)} ${n(y)}a${n(rx)} ${n(ry)} 0 1 0 ${n(2 * rx)} 0a${n(rx)} ${n(ry)} 0 1 0 ${n(-2 * rx)} 0`;
const poly = (pts: [number, number][]) =>
  `M${pts.map(([x, y]) => `${n(x)} ${n(y)}`).join("L")}Z`;

/** Sammelt Formen nach Farbe → wenige, grosse Pfade (schnell) */
class Paint {
  private m = new Map<string, string>();
  add(fill: string, d: string) {
    this.m.set(fill, (this.m.get(fill) ?? "") + d);
    return this;
  }
  out(key: string, extra?: Record<string, string | number>) {
    return [...this.m].map(([fill, d], i) => (
      <path key={`${key}${i}`} fill={fill} d={d} {...extra} />
    ));
  }
}

interface Pal {
  sky: string;
  mtn: string;
  shade: string;
  cap: number;
  far: string;
  mid: string;
  near: string;
  fore: string;
  foreShade: string;
  forest: string;
  lake: string;
  path: string;
}
const PAL: Record<Season | "nacht", Pal> = {
  fruehling: {
    sky: "#cfe6f7",
    mtn: "#a9bcd8",
    shade: "#8ea5c8",
    cap: 0.6,
    far: "#b9dc9c",
    mid: "#a1d283",
    near: "#8cc76f",
    fore: "#a6d886",
    foreShade: "#8bc46b",
    forest: "#5f9a58",
    lake: "#9fd0ee",
    path: "#e8dbb8",
  },
  sommer: {
    sky: "#bfe0f7",
    mtn: "#9fb3cf",
    shade: "#8299bd",
    cap: 0.32,
    far: "#97c675",
    mid: "#80b95f",
    near: "#6cab4e",
    fore: "#8cc463",
    foreShade: "#6fab4d",
    forest: "#3f7a3e",
    lake: "#5fb4e4",
    path: "#ead6a6",
  },
  herbst: {
    sky: "#e8e2d8",
    mtn: "#b3b6c9",
    shade: "#979bb4",
    cap: 0.45,
    far: "#d9bd78",
    mid: "#cfa65c",
    near: "#c2914b",
    fore: "#d7ae65",
    foreShade: "#c0934d",
    forest: "#94572c",
    lake: "#8fb6cc",
    path: "#dcc49c",
  },
  winter: {
    sky: "#e3ecf5",
    mtn: "#eef3f9",
    shade: "#c9d6e6",
    cap: 1,
    far: "#f5f8fc",
    mid: "#edf2f8",
    near: "#e4ecf5",
    fore: "#f8fafd",
    foreShade: "#dde7f1",
    forest: "#50706a",
    lake: "#d3e5f1",
    path: "#e9eff6",
  },
  nacht: {
    sky: "#0d1630",
    mtn: "#2a3658",
    shade: "#1f2946",
    cap: 0.3,
    far: "#1d3a3a",
    mid: "#183232",
    near: "#132a29",
    fore: "#16302c",
    foreShade: "#102522",
    forest: "#0c1f1d",
    lake: "#1d3557",
    path: "#2e3b3a",
  },
};

/* ---------------------------------------------------------------- Bausteine */
type Pt = [number, number];
/** Berge: Täler und Gipfel abwechselnd (ungerade = Gipfel), Schatten rechts, Schneekappen */
function Mountains({
  p,
  pts,
  base,
  cap,
}: {
  p: Pal;
  pts: Pt[];
  base: number;
  cap?: number;
}) {
  const c = cap ?? p.cap;
  const shade: string[] = [];
  const snow: string[] = [];
  const snowShade: string[] = [];
  for (let i = 1; i < pts.length; i += 2) {
    const [px, py] = pts[i];
    const L = pts[i - 1];
    const R = pts[i + 1] ?? [px + 60, base];
    shade.push(
      poly([[px, py], R, [R[0], base], [px + (R[0] - px) * 0.2, base]]),
    );
    const depth = c * (base - py) * 0.42;
    if (depth < 2) continue;
    const on = (v: Pt) => {
      const f = Math.min(1, depth / Math.max(1, v[1] - py));
      return [px + (v[0] - px) * f, py + (v[1] - py) * f] as Pt;
    };
    const l = on(L);
    const r = on(R);
    const mid = (k: number, dy: number): Pt => [
      l[0] + (r[0] - l[0]) * k,
      Math.max(py + 2, l[1] + (r[1] - l[1]) * k + dy),
    ];
    snow.push(
      poly([
        [px, py],
        r,
        mid(0.78, -depth * 0.35),
        mid(0.6, depth * 0.1),
        mid(0.42, -depth * 0.3),
        mid(0.22, depth * 0.08),
        l,
      ]),
    );
    snowShade.push(
      poly([
        [px, py],
        r,
        mid(0.78, -depth * 0.35),
        mid(0.6, depth * 0.1),
        [px + 1, py + depth * 0.5],
      ]),
    );
  }
  return (
    <g>
      <path
        fill={p.mtn}
        d={`M${pts[0][0]} ${base}L${pts.map(([x, y]) => `${x} ${y}`).join("L")}L${pts[pts.length - 1][0]} ${base}Z`}
      />
      <path fill={p.shade} d={shade.join("")} />
      <path className="ss-snow" d={snow.join("")} />
      <path className="ss-snow-shade" d={snowShade.join("")} />
    </g>
  );
}

/** Tannen (eine Farbe, ein Pfad), auf Wunsch mit Schnee */
function firs(
  list: [number, number, number][],
  color: string,
  snow: boolean,
  key: string,
) {
  const body = new Paint();
  const white = new Paint();
  for (const [x, y, h] of list) {
    const w = h * 0.56;
    const t = (k: number) => y - h * k;
    body.add(
      color,
      poly([
        [x, t(1)],
        [x + w * 0.3, t(0.66)],
        [x + w * 0.17, t(0.66)],
        [x + w * 0.42, t(0.36)],
        [x + w * 0.24, t(0.36)],
        [x + w * 0.5, t(0.04)],
        [x - w * 0.5, t(0.04)],
        [x - w * 0.24, t(0.36)],
        [x - w * 0.42, t(0.36)],
        [x - w * 0.17, t(0.66)],
        [x - w * 0.3, t(0.66)],
      ]),
    );
    body.add(
      "#5b3d2a",
      `M${n(x - w * 0.05)} ${n(t(0.05))}h${n(w * 0.1)}v${n(h * 0.08)}h${n(-w * 0.1)}Z`,
    );
    if (snow)
      for (const [k, s] of [
        [1, 0.3],
        [0.66, 0.42],
        [0.36, 0.5],
      ])
        white.add(
          "#fbfdff",
          poly([
            [x, t(k)],
            [x + w * s * 0.62, t(k - 0.17)],
            [x + w * s * 0.2, t(k - 0.12)],
            [x, t(k - 0.16)],
            [x - w * s * 0.25, t(k - 0.11)],
            [x - w * s * 0.62, t(k - 0.17)],
          ]),
        );
  }
  return [...body.out(key), ...white.out(`${key}s`)];
}

/** Runde Laubbäume im Hintergrund */
function grove(
  list: [number, number, number][],
  colors: string[],
  seed: number,
  key: string,
  blossom?: string[],
) {
  const r = rng(seed);
  const paint = new Paint();
  for (const [x, y, s] of list) {
    paint.add(
      "#6d4b33",
      `M${n(x - s * 0.08)} ${y}h${n(s * 0.16)}v${n(-s * 0.9)}h${n(-s * 0.16)}Z`,
    );
    for (let k = 0; k < 5; k++)
      paint.add(
        colors[k % colors.length],
        circ(
          x + (r() - 0.5) * s * 0.9,
          y - s * (1 + r() * 0.7),
          s * (0.42 + r() * 0.2),
        ),
      );
    if (blossom)
      for (let k = 0; k < 9; k++)
        paint.add(
          blossom[k % blossom.length],
          circ(x + (r() - 0.5) * s * 1.2, y - s * (0.8 + r() * 1.1), s * 0.09),
        );
  }
  return paint.out(key);
}

/** Apfelbaum: Äste immer gleich, Krone je nach Jahreszeit */
function appleBranches() {
  const out: { d: string; w: number }[] = [];
  const r = rng(7);
  const grow = (
    x: number,
    y: number,
    a: number,
    len: number,
    w: number,
    depth: number,
  ) => {
    const x2 = x + Math.cos(a) * len;
    const y2 = y + Math.sin(a) * len;
    const bend = (r() - 0.5) * len * 0.3;
    out.push({
      d: `M${n(x)} ${n(y)}Q${n((x + x2) / 2 + bend)} ${n((y + y2) / 2 - bend * 0.3)} ${n(x2)} ${n(y2)}`,
      w,
    });
    if (depth === 0) return;
    const k = depth > 2 ? 3 : 2;
    for (let i = 0; i < k; i++)
      grow(
        x2,
        y2,
        a + (i - (k - 1) / 2) * (0.55 + r() * 0.2) + (r() - 0.5) * 0.2,
        len * (0.66 + r() * 0.12),
        w * 0.62,
        depth - 1,
      );
  };
  out.push({ d: "M74 338 C 78 300, 70 270, 80 236", w: 15 });
  grow(80, 236, -Math.PI / 2 - 0.5, 42, 9, 4);
  grow(80, 236, -Math.PI / 2 + 0.45, 44, 9, 4);
  grow(80, 240, -Math.PI / 2 + 0.05, 34, 7, 3);
  return out;
}
const APPLE_BRANCHES = appleBranches();

function AppleTree({
  season,
  next,
  t,
}: {
  season: Season | "nacht";
  next: Season | null;
  t: number;
}) {
  const r = rng(31);
  const crown = new Paint();
  const extra = new Paint();
  const hint = new Paint();
  const cols: Record<Season | "nacht", string[]> = {
    fruehling: ["#a8d98a", "#93cc75", "#bfe3a2"],
    sommer: ["#4f9a46", "#62ab52", "#3f863b", "#74b95e"],
    herbst: ["#e0892c", "#cf5a24", "#f0b23a", "#b8471f", "#e9a13a"],
    winter: [],
    nacht: ["#1a3a2c", "#21463a", "#163226"],
  };
  const c = cols[season];
  const count = season === "herbst" ? 34 : 46;
  for (let i = 0; i < count && c.length; i++) {
    const a = r() * Math.PI * 2;
    const d = Math.sqrt(r());
    crown.add(
      c[i % c.length],
      circ(80 + Math.cos(a) * d * 74, 176 + Math.sin(a) * d * 54, 13 + r() * 9),
    );
  }
  for (let i = 0; i < 70; i++) {
    const a = r() * Math.PI * 2;
    const d = Math.sqrt(r());
    const x = 80 + Math.cos(a) * d * 80;
    const y = 176 + Math.sin(a) * d * 60;
    if (season === "fruehling")
      extra.add(
        ["#fff", "#ffd9e6", "#ffc4d8", "#fff4f8"][i % 4],
        circ(x, y, 2.6 + r() * 1.6),
      );
    if (season === "sommer" && i % 4 === 0)
      extra.add(i % 8 ? "#9cc24a" : "#d9452e", circ(x, y, 3.2));
    if (season === "herbst" && i % 3 === 0)
      extra.add("#c8281e", circ(x, y, 3.6));
    if (next === "herbst" && i % 3 === 0)
      hint.add(["#f0b23a", "#e0892c"][i % 2], circ(x, y, 7));
    if (next === "sommer" && i % 5 === 0) hint.add("#9cc24a", circ(x, y, 2.6));
  }
  return (
    <g>
      <ellipse cx="82" cy="338" rx="62" ry="9" fill="rgba(40,50,30,.16)" />
      <g className="ss-bark">
        {APPLE_BRANCHES.map((b, i) => (
          <path key={i} d={b.d} strokeWidth={b.w} />
        ))}
      </g>
      {season === "winter" && (
        <g className="ss-branch-snow">
          {APPLE_BRANCHES.filter((b) => b.w > 2).map((b, i) => (
            <path
              key={i}
              d={b.d}
              strokeWidth={Math.max(1.2, b.w * 0.45)}
              transform={`translate(0 ${-b.w * 0.42})`}
            />
          ))}
        </g>
      )}
      <g className="ss-crown">{crown.out("c")}</g>
      <g className="ss-crown">{extra.out("e")}</g>
      <g style={{ opacity: t }}>{hint.out("h")}</g>
    </g>
  );
}

/** Chalet mit Fenstern (abends und an Feiertagen beleuchtet), Kamin mit Rauch, Schmuck */
function Chalet({
  x,
  y,
  w,
  snow,
  holiday,
  advent,
  smoke,
}: {
  x: number;
  y: number;
  w: number;
  snow: boolean;
  holiday: Holiday | null;
  advent: number;
  smoke: boolean;
}) {
  const h = w * 0.5;
  const top = y - h;
  const roofY = top - w * 0.34;
  const win = (wx: number) => (
    <g key={wx}>
      <rect
        className="ss-win-glow"
        x={wx - 2}
        y={top + h * 0.22 - 2}
        width={w * 0.16 + 4}
        height={h * 0.3 + 4}
        rx="2"
      />
      <rect
        className="ss-win"
        x={wx}
        y={top + h * 0.22}
        width={w * 0.16}
        height={h * 0.3}
      />
      <path
        d={`M${wx + w * 0.08} ${top + h * 0.22}v${h * 0.3}M${wx} ${top + h * 0.37}h${w * 0.16}`}
        stroke="#6b4428"
        strokeWidth="0.8"
      />
      <rect
        x={wx - w * 0.07}
        y={top + h * 0.2}
        width={w * 0.06}
        height={h * 0.34}
        fill="#4f7b52"
      />
      <rect
        x={wx + w * 0.17}
        y={top + h * 0.2}
        width={w * 0.06}
        height={h * 0.34}
        fill="#4f7b52"
      />
      {(holiday === "advent" || holiday === "weihnachten") && (
        <path
          className="ss-win-star"
          d={starPath(wx + w * 0.08, top + h * 0.3, 2.4)}
        />
      )}
    </g>
  );
  return (
    <g>
      {smoke && (
        <g className="ss-smoke">
          {[0, 1, 2].map((i) => (
            <circle
              key={i}
              cx={x + w * 0.74}
              cy={roofY + 2}
              r={3 + i}
              style={{ animationDelay: `${i * 1.3}s` }}
            />
          ))}
        </g>
      )}
      <rect
        x={x + w * 0.68}
        y={roofY - 2}
        width={w * 0.1}
        height={w * 0.2}
        fill="#7a5a48"
      />
      <rect x={x} y={top} width={w} height={h} fill="#a8693d" />
      <path
        d={Array.from(
          { length: 6 },
          (_, i) => `M${x} ${n(top + (h / 6) * (i + 1))}h${w}`,
        ).join("")}
        stroke="#8a522c"
        strokeWidth="0.7"
      />
      <path
        d={poly([
          [x - w * 0.1, top + 2],
          [x + w / 2, roofY],
          [x + w * 1.1, top + 2],
          [x + w * 1.1, top + 6],
          [x + w / 2, roofY + 5],
          [x - w * 0.1, top + 6],
        ])}
        fill="#5d3b2b"
      />
      {snow && (
        <path
          d={poly([
            [x - w * 0.12, top + 1],
            [x + w / 2, roofY - 2],
            [x + w * 1.12, top + 1],
            [x + w * 1.05, top + 3],
            [x + w * 0.8, top - 6],
            [x + w / 2, roofY + 4],
            [x + w * 0.2, top - 5],
            [x - w * 0.04, top + 4],
          ])}
          fill="#fbfdff"
        />
      )}
      {snow && (
        <path
          d={Array.from(
            { length: 7 },
            (_, i) =>
              `M${n(x - w * 0.06 + i * w * 0.17)} ${top + 5}l1.2 ${4 + (i % 3) * 2}l1.2 ${-4 - (i % 3) * 2}`,
          ).join("")}
          fill="#e3f0fb"
        />
      )}
      {win(x + w * 0.12)}
      {win(x + w * 0.72)}
      <rect
        x={x + w * 0.42}
        y={top + h * 0.4}
        width={w * 0.16}
        height={h * 0.6}
        fill="#5d3b2b"
      />
      <path
        d={`M${x - w * 0.02} ${top + h * 0.12}h${w * 1.04}`}
        stroke="#6b4428"
        strokeWidth="1.6"
      />
      {(holiday === "advent" || holiday === "weihnachten") && (
        <g>
          <circle
            cx={x + w * 0.5}
            cy={top + h * 0.56}
            r={w * 0.07}
            fill="none"
            stroke="#2f6b3a"
            strokeWidth="2.2"
          />
          <circle
            cx={x + w * 0.5 + w * 0.05}
            cy={top + h * 0.6}
            r="1.2"
            fill="#d8312c"
          />
          <circle
            cx={x + w * 0.5 - w * 0.05}
            cy={top + h * 0.53}
            r="1.2"
            fill="#d8312c"
          />
          {Array.from({ length: 4 }, (_, i) => (
            <g key={i}>
              <rect
                x={x + w * (0.4 + i * 0.065)}
                y={top - 7}
                width="2"
                height="5"
                fill="#e9e2d0"
              />
              {i < advent && (
                <ellipse
                  className="ss-flame"
                  cx={x + w * (0.4 + i * 0.065) + 1}
                  cy={top - 8.6}
                  rx="1"
                  ry="1.8"
                />
              )}
            </g>
          ))}
        </g>
      )}
    </g>
  );
}

const starPath = (x: number, y: number, r: number) =>
  poly(
    Array.from(
      { length: 10 },
      (_, i): Pt => [
        x + Math.cos(-Math.PI / 2 + (i * Math.PI) / 5) * (i % 2 ? r * 0.45 : r),
        y + Math.sin(-Math.PI / 2 + (i * Math.PI) / 5) * (i % 2 ? r * 0.45 : r),
      ],
    ),
  );

/** Geschmückte Tanne an Weihnachten */
function XmasTree({ x, y, h }: { x: number; y: number; h: number }) {
  const r = rng(77);
  const lights = Array.from({ length: 16 }, (_, i) => {
    const k = 0.1 + r() * 0.8;
    const half = h * 0.28 * k;
    return {
      cx: x + (r() - 0.5) * 2 * half,
      cy: y - h * (1 - k) + 2,
      c: ["#ffd65a", "#ff5a4e", "#7fd1ff", "#ffffff"][i % 4],
      d: (i * 0.37) % 2,
    };
  });
  return (
    <g>
      {firs([[x, y, h]], "#2f6b47", false, "xt")}
      {lights.map((l, i) => (
        <circle
          key={i}
          className="ss-light"
          cx={l.cx}
          cy={l.cy}
          r="1.5"
          fill={l.c}
          style={{ animationDelay: `${l.d}s` }}
        />
      ))}
      <path className="ss-tree-star" d={starPath(x, y - h - 1, 4)} />
      <rect x={x - 12} y={y - 6} width="8" height="6" fill="#c8323a" />
      <rect x={x + 5} y={y - 5} width="7" height="5" fill="#2f6fb5" />
      <path
        d={`M${x - 8} ${y - 6}v6M${x + 8.5} ${y - 5}v5`}
        stroke="#ffd65a"
        strokeWidth="1"
      />
    </g>
  );
}

/** Ostereier und Hase */
function Easter({ spots }: { spots: Pt[] }) {
  const cols = [
    "#e85a7a",
    "#5aa7e8",
    "#f5c13a",
    "#8ad06a",
    "#b07ae8",
    "#f08a3a",
  ];
  return (
    <g>
      {spots.map(([x, y], i) => (
        <g key={i} transform={`rotate(${(i % 3) * 12 - 12} ${x} ${y})`}>
          <path d={ell(x, y, 4.2, 5.6)} fill={cols[i % cols.length]} />
          <path
            d={`M${x - 4} ${y}q2 -1.6 4 0t4 0`}
            stroke="#fff"
            strokeWidth="1"
            fill="none"
          />
        </g>
      ))}
    </g>
  );
}
function Bunny({ x, y }: { x: number; y: number }) {
  return (
    <g className="ss-bunny" fill="#b89a80">
      <path d={ell(x, y - 7, 9, 7.5)} />
      <path d={circ(x + 8, y - 15, 5)} />
      <path
        d={ell(x + 6.5, y - 25, 1.8, 7)}
        transform={`rotate(-10 ${x + 6.5} ${y - 25})`}
      />
      <path
        d={ell(x + 10, y - 24, 1.8, 6.6)}
        transform={`rotate(12 ${x + 10} ${y - 24})`}
      />
      <path d={circ(x - 9, y - 8, 3)} fill="#fff" />
      <path d={circ(x + 10, y - 16, 0.9)} fill="#3a2a20" />
    </g>
  );
}

/** Blumen in der Wiese (je Art ein Pfad) */
function meadow(
  kind: "fruehling" | "sommer" | "schneegloeckchen",
  area: [number, number, number, number],
  count: number,
  seed: number,
  key: string,
) {
  const r = rng(seed);
  const stem = new Paint();
  const head = new Paint();
  const [x0, y0, x1, y1] = area;
  for (let i = 0; i < count; i++) {
    const x = x0 + r() * (x1 - x0);
    const y = y0 + r() * (y1 - y0);
    const s = 0.7 + ((y - y0) / (y1 - y0)) * 0.7;
    if (kind === "schneegloeckchen") {
      stem.add(
        "#5c9a52",
        `M${n(x)} ${n(y)}q1 ${n(-6 * s)} ${n(2.4 * s)} ${n(-9 * s)}l.6 .4q-1.2 3 -2 8.6z`,
      );
      head.add(
        i % 3 ? "#ffffff" : "#b78be8",
        ell(x + 3 * s, y - 7.6 * s, 1.5 * s, 2.4 * s),
      );
      continue;
    }
    stem.add("#4f8a3f", `M${n(x - 0.4)} ${n(y)}v${n(-9 * s)}h.8v${n(9 * s)}z`);
    if (kind === "fruehling") {
      const c = ["#e8443a", "#f7c531", "#f28ab0", "#ffffff"][i % 4];
      head.add(
        c,
        `M${n(x - 2.6 * s)} ${n(y - 9 * s)}c0 ${n(-4 * s)} ${n(1.4 * s)} ${n(-5 * s)} ${n(2.6 * s)} ${n(-5.4 * s)}c${n(1.2 * s)} ${n(0.4 * s)} ${n(2.6 * s)} ${n(1.4 * s)} ${n(2.6 * s)} ${n(5.4 * s)}z`,
      );
    } else {
      const c = ["#e0362c", "#e0362c", "#4f7fe0", "#ffffff"][i % 4];
      head.add(c, circ(x, y - 9 * s, (c === "#ffffff" ? 1.8 : 2.4) * s));
      if (c === "#ffffff") head.add("#f5c531", circ(x, y - 9 * s, 0.8 * s));
    }
  }
  return [...stem.out(`${key}s`), ...head.out(`${key}h`)];
}

/* ---------------------------------------------------------------- Ein Ort */
const MTN: Pt[] = [
  [-10, 120],
  [35, 74],
  [64, 98],
  [104, 42],
  [140, 88],
  [212, 22],
  [262, 82],
  [326, 38],
  [372, 84],
  [420, 56],
];

function Ort({ season, next, t, holiday, advent, night }: SceneProps) {
  const key: Season | "nacht" = night ? "nacht" : season;
  const p = PAL[key];
  const winter = season === "winter" && !night;
  const snowSoon = next === "winter";
  const forest = Array.from(
    { length: 22 },
    (_, i): [number, number, number] => [
      i * 19 - 4 + (i % 3) * 4,
      176 + (i % 2) * 3 + Math.sin(i) * 3,
      15 + (i % 4) * 4,
    ],
  );
  return (
    <>
      <Mountains
        p={p}
        pts={MTN}
        base={182}
        cap={snowSoon ? p.cap + (1 - p.cap) * t : undefined}
      />
      <path
        fill={p.far}
        d="M-10 178 C 60 164, 120 172, 190 176 S 320 160, 410 170 V 200 H -10 Z"
      />
      {firs(forest, p.forest, winter || (snowSoon && t > 0.5), "fo")}
      <path
        fill={p.lake}
        className={winter ? "ss-lake ice" : "ss-lake"}
        d="M150 192 C 210 184, 330 182, 410 186 V 206 C 330 206, 220 208, 150 200 Z"
      />
      <path
        className="ss-glint"
        d="M200 194h28M260 192h40M330 196h22M240 200h16"
      />
      <path
        fill={p.mid}
        d="M-10 204 C 60 186, 140 196, 210 204 S 340 196, 410 200 V 430 H -10 Z"
      />
      <path
        fill={p.near}
        d="M-10 250 C 80 226, 190 236, 262 252 S 360 246, 410 238 V 430 H -10 Z"
      />
      <Chalet
        x={278}
        y={238}
        w={62}
        snow={winter}
        holiday={night ? null : holiday}
        advent={advent}
        smoke={!night && (season === "winter" || season === "herbst")}
      />
      {holiday === "weihnachten" && !night && (
        <XmasTree x={360} y={244} h={44} />
      )}
      {season === "sommer" && !night && (
        <g>
          {[
            [262, 244],
            [354, 242],
            [370, 246],
          ].map(([x, y], i) => (
            <g key={i}>
              <path d={`M${x} ${y}v-26`} stroke="#4f8a3f" strokeWidth="1.6" />
              <path d={circ(x, y - 28, 7)} fill="#f4b81c" />
              <path d={circ(x, y - 28, 3)} fill="#6b4425" />
            </g>
          ))}
        </g>
      )}
      <path
        fill={p.path}
        d="M150 430 C 200 360, 290 300, 304 240 L 318 240 C 318 300, 262 370, 250 430 Z"
      />
      <path
        fill={p.fore}
        d="M-10 300 C 60 280, 140 284, 196 300 C 170 340, 160 380, 150 430 H -10 Z"
      />
      <path
        fill={p.fore}
        d="M410 280 C 340 284, 300 300, 274 330 C 262 370, 256 400, 250 430 H 410 Z"
      />
      <path
        fill={p.foreShade}
        d="M-10 360 C 50 344, 110 350, 170 366 L 160 430 H -10 Z M410 340 C 350 344, 300 360, 266 384 L 256 430 H 410 Z"
        opacity="0.55"
      />
      <g className="ss-fence">
        <path d="M300 300 L 410 282 M296 316 L 410 298" strokeWidth="2.4" />
        {[300, 330, 360, 390].map((x, i) => (
          <path key={x} d={`M${x} ${302 - i * 5}v-24`} strokeWidth="3.4" />
        ))}
      </g>
      <AppleTree season={key} next={night ? null : next} t={t} />
      {!night &&
        season === "fruehling" &&
        meadow("fruehling", [176, 300, 262, 346], 14, 3, "mf")}
      {!night &&
        season === "fruehling" &&
        meadow("fruehling", [290, 300, 404, 342], 16, 5, "mf2")}
      {!night &&
        season === "sommer" &&
        meadow("sommer", [170, 298, 256, 346], 18, 8, "ms")}
      {!night &&
        season === "sommer" &&
        meadow("sommer", [286, 300, 406, 342], 22, 9, "ms2")}
      {night && meadow("sommer", [160, 300, 405, 346], 18, 8, "mn")}
      {!night && next === "fruehling" && (
        <g style={{ opacity: Math.max(0.35, t) }}>
          {meadow("schneegloeckchen", [170, 300, 404, 346], 26, 12, "sg")}
        </g>
      )}
      {!night && next === "sommer" && (
        <g style={{ opacity: t }}>
          {meadow("sommer", [286, 300, 406, 342], 10, 21, "nx")}
        </g>
      )}
      {!night && season === "herbst" && <Autumn />}
      {winter && <Snowman x={166} y={334} />}
      {!night && holiday === "ostern" && (
        <>
          <Easter
            spots={[
              [36, 330],
              [124, 336],
              [214, 326],
              [318, 318],
              [372, 330],
              [250, 340],
            ]}
          />
          <Bunny x={152} y={332} />
        </>
      )}
    </>
  );
}

function Autumn() {
  const r = rng(51);
  const leaves = new Paint();
  for (let i = 0; i < 60; i++)
    leaves.add(
      ["#d8572a", "#e9a13a", "#b8401a", "#f0c04a"][i % 4],
      ell(r() * 400, 292 + r() * 60, 2.6, 1.4),
    );
  return (
    <g>
      {leaves.out("al")}
      {[
        [322, 318, 13],
        [346, 328, 9],
        [298, 332, 8],
      ].map(([x, y, s], i) => (
        <g key={i}>
          <path d={ell(x, y, s * 1.25, s)} fill="#ef8a24" />
          <path
            d={`M${x} ${y - s}v${s * 2}M${x - s * 0.6} ${y - s * 0.8}q-1 ${s * 0.8} 0 ${s * 1.6}M${x + s * 0.6} ${y - s * 0.8}q1 ${s * 0.8} 0 ${s * 1.6}`}
            stroke="#d06a14"
            strokeWidth="1"
            fill="none"
          />
          <path
            d={`M${x} ${y - s}q1 -4 4 -5`}
            stroke="#5b7a2a"
            strokeWidth="1.8"
            fill="none"
          />
        </g>
      ))}
      {[
        [26, 332],
        [140, 324],
      ].map(([x, y], i) => (
        <g key={i}>
          <rect x={x - 1.6} y={y - 7} width="3.2" height="7" fill="#f4ecd8" />
          <path d={`M${x - 7} ${y - 6}q7 -10 14 0z`} fill="#d8312c" />
          <path
            d={`${circ(x - 3, y - 8.4, 0.9)}${circ(x + 2.4, y - 9, 0.8)}`}
            fill="#fff"
          />
        </g>
      ))}
    </g>
  );
}

function Snowman({ x, y }: { x: number; y: number }) {
  return (
    <g>
      <ellipse cx={x} cy={y + 2} rx="18" ry="4" fill="rgba(120,140,170,.25)" />
      <path
        d={`${circ(x, y - 12, 14)}${circ(x, y - 34, 10)}${circ(x, y - 50, 7.5)}`}
        fill="#fdfeff"
      />
      <path d={`${circ(x - 4, y - 13, 13)}`} fill="#e4edf7" opacity="0.6" />
      <path d={`M${x} ${y - 50}l9 2.4l-9 1.2z`} fill="#f08a24" />
      <path
        d={`${circ(x - 2.6, y - 53, 1)}${circ(x + 2.4, y - 53, 1)}${circ(x, y - 38, 1.2)}${circ(x, y - 31, 1.2)}`}
        fill="#2d2d33"
      />
      <path
        d={`M${x - 7} ${y - 43}h14l-1 4h-12z M${x + 4} ${y - 41}l3 10h-4l-1 -9z`}
        fill="#c8323a"
      />
      <path
        d={`M${x - 8} ${y - 57}h16v2h-16z M${x - 5} ${y - 66}h10v9h-10z`}
        fill="#2d2d33"
      />
      <path
        d={`M${x - 10} ${y - 34}l-14 -9 M${x + 10} ${y - 34}l14 -10`}
        stroke="#6b4428"
        strokeWidth="1.6"
      />
    </g>
  );
}

/* ---------------------------------------------------------------- Vier Szenen */
function Tulips({ holiday }: { holiday: Holiday | null }) {
  const p = PAL.fruehling;
  const rows = [
    "#e8443a",
    "#f7c531",
    "#f28ab0",
    "#ffffff",
    "#b06ad8",
    "#f0843a",
  ];
  const vx = 200;
  const vy = 214;
  return (
    <>
      <Mountains p={p} pts={MTN} base={190} />
      <path
        fill={p.far}
        d="M-10 186 C 80 172, 200 180, 410 176 V 220 H -10 Z"
      />
      {grove(
        Array.from({ length: 12 }, (_, i): [number, number, number] => [
          10 + i * 36,
          210 - (i % 2) * 3,
          12 + (i % 3) * 2,
        ]),
        ["#a8d98a", "#93cc75"],
        4,
        "gr",
        ["#fff", "#ffd2e2", "#ffc0d6"],
      )}
      <Windmill x={318} y={214} />
      <path fill={p.near} d="M-10 214 H 410 V 430 H -10 Z" />
      {rows.map((c, i) => {
        const a = -10 + i * 70;
        const b = a + 70;
        const bot = (x: number) => vx + (x - vx) * 6;
        return (
          <g key={i}>
            <path
              fill="#7cbf5c"
              d={poly([
                [a + 4, vy],
                [b - 4, vy],
                [bot(b - 4), 430],
                [bot(a + 4), 430],
              ])}
            />
            <path
              fill={c}
              className="ss-row"
              opacity="0.45"
              d={poly([
                [a + 10, vy],
                [b - 10, vy],
                [bot(b - 10), 430],
                [bot(a + 10), 430],
              ])}
            />
          </g>
        );
      })}
      {tulipHeads(rows, vx, vy)}
      {meadow("fruehling", [-10, 306, 410, 348], 40, 17, "tu")}
      {holiday === "ostern" && (
        <>
          <Easter
            spots={[
              [60, 334],
              [140, 322],
              [250, 340],
              [330, 326],
            ]}
          />
          <Bunny x={200} y={330} />
        </>
      )}
    </>
  );
}

/** Tulpenköpfe in den Reihen: vorne gross, hinten klein */
function tulipHeads(rows: string[], vx: number, vy: number) {
  const paint = new Paint();
  const r = rng(61);
  for (let k = 1; k <= 14; k++) {
    const f = Math.pow(k / 14, 1.7);
    const y = vy + (430 - vy) * f;
    const s = 0.7 + f * 4.2;
    rows.forEach((c, i) => {
      const a = vx + (-10 + i * 70 + 12 - vx) * (1 + f * 5);
      const b = vx + (-10 + i * 70 + 58 - vx) * (1 + f * 5);
      const step = Math.max(3, s * 2.6);
      for (let x = a; x < b; x += step) {
        const yy = y + (r() - 0.5) * s;
        paint.add(
          c,
          `M${n(x - s)} ${n(yy)}c0 ${n(-1.6 * s)} ${n(0.5 * s)} ${n(-2 * s)} ${n(s)} ${n(-2.2 * s)}c${n(0.5 * s)} ${n(0.2 * s)} ${n(s)} ${n(0.6 * s)} ${n(s)} ${n(2.2 * s)}z`,
        );
      }
    });
  }
  return paint.out("th", { stroke: "rgba(0,0,0,.12)", strokeWidth: 0.3 });
}

function Windmill({ x, y }: { x: number; y: number }) {
  return (
    <g>
      <path
        d={poly([
          [x - 9, y],
          [x + 9, y],
          [x + 6, y - 40],
          [x - 6, y - 40],
        ])}
        fill="#8a5a3a"
      />
      <path d={`M${x - 8} ${y - 40}h16l-8 -9z`} fill="#5d3b2b" />
      <rect x={x - 2.5} y={y - 14} width="5" height="8" fill="#5d3b2b" />
      <g className="ss-sails" style={{ transformOrigin: `${x}px ${y - 40}px` }}>
        {[0, 90, 180, 270].map((a) => (
          <g key={a} transform={`rotate(${a} ${x} ${y - 40})`}>
            <path
              d={`M${x} ${y - 40}v-30`}
              stroke="#4a3426"
              strokeWidth="1.6"
            />
            <path
              d={`M${x + 1} ${y - 46}h7v-23h-7z`}
              fill="#f4efe4"
              stroke="#4a3426"
              strokeWidth="0.6"
            />
          </g>
        ))}
      </g>
      <circle cx={x} cy={y - 40} r="2" fill="#4a3426" />
    </g>
  );
}

function Lake() {
  const p = PAL.sommer;
  return (
    <>
      <Mountains p={p} pts={MTN} base={196} />
      {firs(
        Array.from({ length: 24 }, (_, i): [number, number, number] => [
          i * 18 - 4,
          196 + (i % 2) * 2,
          12 + (i % 4) * 3,
        ]),
        p.forest,
        false,
        "lf",
      )}
      <path
        className="ss-lake"
        fill={p.lake}
        d="M-10 196 H 410 V 300 C 300 290, 120 296, -10 306 Z"
      />
      <path
        className="ss-glint"
        d="M40 214h40M120 222h60M220 210h50M300 232h44M80 246h50M200 256h70M320 262h40M30 276h40M150 282h50"
      />
      <g className="ss-boat">
        <path d="M246 252h44l-6 8h-32z" fill="#f4efe4" />
        <path d="M268 250v-40l18 38z" fill="#fff" />
        <path d="M266 250v-34l-14 32z" fill="#e85a4e" />
      </g>
      <path
        fill="#efd9a8"
        d="M-10 300 C 120 290, 300 286, 410 294 V 340 H -10 Z"
      />
      <path
        fill={p.fore}
        d="M-10 330 C 100 318, 300 316, 410 324 V 430 H -10 Z"
      />
      <path fill="#a7744a" d="M300 290h110v8h-110z" />
      <path
        d="M306 298v16M330 298v18M356 298v18M382 298v18M406 298v18"
        stroke="#7a5233"
        strokeWidth="3"
      />
      <g>
        <path d="M120 316v-30" stroke="#8a6a4a" strokeWidth="1.6" />
        <path d="M94 290q26 -16 52 0z" fill="#e85a7a" />
        <path d="M107 290q13 -16 26 0z" fill="#fff" opacity="0.9" />
        <rect x="100" y="312" width="38" height="5" rx="2" fill="#5aa7e8" />
      </g>
      {meadow("sommer", [-10, 332, 410, 350], 36, 27, "ls")}
      <g stroke="#6b8a3a" strokeWidth="1.6" fill="none">
        {Array.from({ length: 14 }, (_, i) => (
          <path
            key={i}
            d={`M${8 + i * 6} 352q${(i % 3) - 1} -24 ${(i % 4) - 2} -${40 + (i % 3) * 8}`}
          />
        ))}
      </g>
      {[16, 34, 52, 70].map((x, i) => (
        <rect
          key={x}
          x={x + (i % 2) * 3}
          y={300 - (i % 3) * 6}
          width="4"
          height="12"
          rx="2"
          fill="#6b4425"
        />
      ))}
    </>
  );
}

function Forest() {
  const p = PAL.herbst;
  const cols = [
    "#e0892c",
    "#cf5a24",
    "#f0b23a",
    "#b8471f",
    "#d99a3a",
    "#8a6a2a",
  ];
  return (
    <>
      <Mountains p={p} pts={MTN} base={180} />
      {grove(
        Array.from({ length: 16 }, (_, i): [number, number, number] => [
          i * 27,
          196 + (i % 2) * 4,
          13 + (i % 3) * 3,
        ]),
        ["#c99a52", "#d6ad62", "#b8864a"],
        9,
        "g1",
      )}
      <path
        fill={p.mid}
        d="M-10 200 C 100 190, 300 194, 410 198 V 430 H -10 Z"
      />
      {firs(
        [
          [24, 260, 64],
          [372, 250, 70],
          [330, 262, 50],
        ],
        "#3f5f3a",
        false,
        "hf",
      )}
      {grove(
        [
          [70, 262, 26],
          [140, 248, 22],
          [210, 256, 28],
          [280, 246, 24],
        ],
        cols,
        13,
        "g2",
      )}
      <path
        fill={p.path}
        d="M170 430 C 190 360, 200 300, 206 262 L 216 262 C 222 300, 246 360, 270 430 Z"
      />
      <path
        fill={p.fore}
        d="M-10 300 C 80 290, 150 296, 186 310 C 176 350, 168 390, 166 430 H -10 Z M410 296 C 330 296, 270 306, 236 318 C 248 360, 262 400, 272 430 H 410 Z"
      />
      {grove(
        [
          [40, 340, 40],
          [366, 344, 44],
        ],
        cols,
        19,
        "g3",
      )}
      <Autumn />
    </>
  );
}

function Village({
  holiday,
  advent,
}: {
  holiday: Holiday | null;
  advent: number;
}) {
  const p = PAL.winter;
  return (
    <>
      <Mountains p={p} pts={MTN} base={186} />
      {firs(
        Array.from({ length: 26 }, (_, i): [number, number, number] => [
          i * 16,
          196 + (i % 2) * 3,
          16 + (i % 4) * 4,
        ]),
        p.forest,
        true,
        "vf",
      )}
      <path
        fill={p.mid}
        d="M-10 200 C 100 188, 280 196, 410 194 V 430 H -10 Z"
      />
      <g>
        <rect x="196" y="176" width="16" height="40" fill="#e9e2d4" />
        <path d="M194 178l10 -26l10 26z" fill="#5d3b2b" />
        <path d="M196 176l8 -21l8 21z" fill="#fbfdff" opacity="0.8" />
        <circle
          cx="204"
          cy="190"
          r="3.4"
          fill="#f4efe4"
          stroke="#5d3b2b"
          strokeWidth="0.8"
        />
        <rect x="200" y="200" width="8" height="16" fill="#6b4428" />
      </g>
      <Chalet
        x={60}
        y={240}
        w={56}
        snow
        holiday={holiday}
        advent={advent}
        smoke
      />
      <Chalet
        x={270}
        y={232}
        w={50}
        snow
        holiday={holiday}
        advent={advent}
        smoke
      />
      {holiday === "weihnachten" && <XmasTree x={160} y={250} h={48} />}
      <path
        fill={p.near}
        d="M-10 250 C 90 236, 220 246, 410 236 V 430 H -10 Z"
      />
      <path
        fill={p.foreShade}
        d="M-10 330 C 120 300, 260 320, 410 300 V 430 H -10 Z"
        opacity="0.6"
      />
      <path
        fill={p.fore}
        d="M-10 344 C 120 318, 260 336, 410 318 V 430 H -10 Z"
      />
      {firs(
        [
          [20, 360, 80],
          [380, 346, 90],
        ],
        p.forest,
        true,
        "vff",
      )}
      <Snowman x={250} y={336} />
      <g>
        <path
          d="M110 338h44l6 -6"
          stroke="#8a4a2a"
          strokeWidth="2.4"
          fill="none"
        />
        <path d="M112 332h40v4h-40z" fill="#c8323a" />
      </g>
    </>
  );
}

/* ---------------------------------------------------------------- Rieseln, Glühwürmchen, Feuerwerk */
const tile = (size: number, body: string) =>
  `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='${size}' height='${size}'>${body}</svg>`)}")`;
const FALL: Record<Season, string> = (() => {
  const r = rng(91);
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length)];
  let snow = "";
  for (let i = 0; i < 30; i++)
    snow += `<circle cx='${n(r() * 240)}' cy='${n(r() * 240)}' r='${n(0.8 + r() * 2.2)}' fill='#fff' opacity='${n(0.6 + r() * 0.4)}'/>`;
  let petals = "";
  for (let i = 0; i < 12; i++)
    petals += `<ellipse cx='${n(r() * 240)}' cy='${n(r() * 240)}' rx='3.4' ry='2' fill='${pick(["#ffd2e2", "#ffc0d6", "#fff"])}' transform='rotate(${n(r() * 180)} ${n(120)} ${n(120)})'/>`;
  let leaves = "";
  for (let i = 0; i < 9; i++) {
    const x = n(r() * 220 + 10);
    const y = n(r() * 220 + 10);
    leaves += `<path d='M${x} ${y}c3 -5 9 -5 11 0c-2 5 -8 5 -11 0z' fill='${pick(["#d8572a", "#e9a13a", "#b8401a", "#f0c04a"])}' transform='rotate(${n(r() * 360)} ${x} ${y})'/>`;
  }
  let motes = "";
  for (let i = 0; i < 14; i++)
    motes += `<circle cx='${n(r() * 240)}' cy='${n(r() * 240)}' r='${n(0.8 + r() * 1.2)}' fill='#fff8d8' opacity='.8'/>`;
  return {
    winter: tile(240, snow),
    fruehling: tile(240, petals),
    herbst: tile(240, leaves),
    sommer: tile(240, motes),
  };
})();

const RAIN = (() => {
  const r = rng(17);
  let d = "";
  for (let i = 0; i < 26; i++) {
    const x = n(r() * 200);
    const y = n(r() * 200);
    d += `M${x} ${y}l-2.4 ${n(10 + r() * 8)}`;
  }
  return tile(
    200,
    `<path d='${d}' stroke='#9fb4d0' stroke-width='1.2' stroke-linecap='round' opacity='.75'/>`,
  );
})();

function Fall({ season, opacity }: { season: Season; opacity?: number }) {
  const bg = FALL[season];
  return (
    <>
      <span
        className={`ss-fall ${season}`}
        style={{ backgroundImage: bg, opacity }}
      />
      <span
        className={`ss-fall ${season} b`}
        style={{ backgroundImage: bg, opacity }}
      />
    </>
  );
}

function Fireflies() {
  const r = rng(5);
  return (
    <div className="ss-flies">
      {Array.from({ length: 18 }, (_, i) => (
        <span
          key={i}
          style={{
            left: `${n(r() * 96)}%`,
            top: `${n(48 + r() * 48)}%`,
            animationDelay: `${n(-r() * 8)}s, ${n(-r() * 3)}s`,
            animationDuration: `${n(7 + r() * 6)}s, ${n(2 + r() * 2)}s`,
          }}
        />
      ))}
    </div>
  );
}

function Fireworks() {
  const burst = (c: string) =>
    Array.from({ length: 16 }, (_, i) => {
      const a = (i / 16) * Math.PI * 2;
      return `M${n(50 + Math.cos(a) * 14)} ${n(50 + Math.sin(a) * 14)}L${n(50 + Math.cos(a) * 44)} ${n(50 + Math.sin(a) * 44)}`;
    }).join("") + `|${c}`;
  return (
    <div className="ss-fireworks">
      {[
        burst("#ffd65a"),
        burst("#ff6b8a"),
        burst("#7fd1ff"),
        burst("#b9f27a"),
      ].map((b, i) => {
        const [d, c] = b.split("|");
        return (
          <svg key={i} viewBox="0 0 100 100" className={`fw fw${i}`}>
            <path d={d} stroke={c} strokeWidth="2.6" strokeLinecap="round" />
            <circle cx="50" cy="50" r="5" fill={c} />
          </svg>
        );
      })}
    </div>
  );
}

/* ---------------------------------------------------------------- Ganze Szene */
interface SceneProps {
  season: Season;
  next: Season | null;
  t: number;
  holiday: Holiday | null;
  advent: number;
  night: boolean;
}

export default function SeasonScene({ theme }: { theme: string }) {
  const s = useSeasonState();
  const night = theme === "gluehwurm";
  const vier = theme === "jahreszeiten";
  const season = s.season;
  const land = useMemo((): JSX.Element => {
    const props: SceneProps = {
      season,
      next: s.next,
      t: s.t,
      holiday: s.holiday,
      advent: s.advent,
      night,
    };
    if (!vier) return <Ort {...props} />;
    if (season === "fruehling") return <Tulips holiday={s.holiday} />;
    if (season === "sommer") return <Lake />;
    if (season === "herbst") return <Forest />;
    return <Village holiday={s.holiday} advent={s.advent} />;
  }, [season, s.next, s.t, s.holiday, s.advent, night, vier]);
  // Live-Wetter (nicht in der Glühwürmchen-Nacht): Regen und Schnee ersetzen das Rieseln der Jahreszeit, Laub fällt weiter
  const w = night ? null : (s.weather ?? null);
  const wet = w === "regen" || w === "gewitter";
  const fall: Season | null = night
    ? null
    : w === "schnee"
      ? "winter"
      : wet && season !== "herbst"
        ? null
        : season;
  const cloudy = w && w !== "klar" && w !== "nebel";
  return (
    <div className={`season ${vier ? "vier" : "ort"}${night ? " night" : ""}`}>
      <span className="ss-sky" />
      <span className="ss-stars" />
      <span className="ss-sun" />
      <span className="ss-clouds" />
      {cloudy && <span className="ss-clouds more" />}
      {s.holiday === "silvester" && <Fireworks />}
      <svg
        className="ss-land"
        viewBox="0 0 400 430"
        preserveAspectRatio="xMidYMax slice"
      >
        {land}
      </svg>
      <span className="ss-tint" />
      {fall && <Fall season={fall} />}
      {!night && s.next === "winter" && fall !== "winter" && (
        <Fall season="winter" opacity={s.t} />
      )}
      {wet && (
        <>
          <span className="ss-rain" style={{ backgroundImage: RAIN }} />
          <span className="ss-rain b" style={{ backgroundImage: RAIN }} />
        </>
      )}
      {w === "nebel" && (
        <>
          <span className="ss-fog" />
          <span className="ss-fog b" />
        </>
      )}
      {w === "gewitter" && <span className="ss-flash" />}
      {night && <Fireflies />}
    </div>
  );
}
