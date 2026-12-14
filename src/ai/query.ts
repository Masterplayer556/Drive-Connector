// KI-SUCHE: Filter im Suchtext. Reine Funktionen (getestet).
//   „O: Ferien Strand“ oder „O: "Ferien 2024" Strand“ → nur im Ordner „Ferien“ (inkl. Unterordner)
//   „Video Strand“, „Videos vom Geburtstag“      → nur Videos
//   „Tafel gestern“, „letzte Woche“, „März 2025“, „2024“, „Z: 3.2.–10.2.“ → nur aus diesem Zeitraum

export interface ParsedQuery {
  /** Was die KI suchen soll (ohne Filter). Kann leer sein, z. B. bei „O: Ferien“ allein. */
  text: string;
  /** Ordnername (oder Teil davon / Pfad wie „Ferien/2024“), sonst null */
  folder: string | null;
  /** Nur Videos? */
  video: boolean;
  /** Eigener Tag / Merkzeichen („#Ferien“, „#Rot“), sonst null */
  tag: string | null;
  /** Zeitraum (Aufnahme- bzw. Hochladedatum), sonst null */
  when: TimeRange | null;
}

/** Zeitraum in Ortszeit: von (inklusive) bis (exklusive), in Millisekunden. */
export interface TimeRange {
  from: number;
  to: number;
  /** Zum Anzeigen, z. B. „März 2025“ */
  label: string;
}

const MONTHS: Record<string, number> = {
  januar: 0, jan: 0, februar: 1, feb: 1, märz: 2, maerz: 2, marz: 2, mär: 2, april: 3, apr: 3, mai: 4, juni: 5, jun: 5,
  juli: 6, jul: 6, august: 7, aug: 7, september: 8, sept: 8, sep: 8, oktober: 9, okt: 9, november: 10, nov: 10, dezember: 11, dez: 11,
};
const MONTH_LABEL = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"];

const day = (y: number, m: number, d: number) => new Date(y, m, d).getTime();
/** Montag der Woche, in der `t` liegt (Wochenbeginn Montag) */
const mondayOf = (t: Date) => day(t.getFullYear(), t.getMonth(), t.getDate() - ((t.getDay() + 6) % 7));

/**
 * Zeitangabe aus dem Suchtext herauslösen. Erkannt werden: heute, gestern, vorgestern, diese/letzte Woche,
 * diesen/letzten Monat, dieses/letztes Jahr, ein Monat (mit oder ohne Jahr – ohne: der letzte, der schon
 * begonnen hat), ein Jahr (2000–2099), ein Datum (3.2.2025) und „Z: 3.2.–10.2.“ (Jahr optional).
 */
export function parseWhen(raw: string, now = new Date()): { rest: string; when: TimeRange | null } {
  const y = now.getFullYear();
  const today = day(y, now.getMonth(), now.getDate());
  let when: TimeRange | null = null;
  const take = (re: RegExp, make: (m: RegExpMatchArray) => TimeRange | null) => {
    if (when) return;
    const m = raw.match(re);
    if (!m) return;
    const r = make(m);
    if (!r) return;
    when = r;
    raw = raw.replace(re, " ");
  };
  const dateOf = (d: string, mo: string, yy?: string) => {
    const year = yy ? (yy.length === 2 ? 2000 + Number(yy) : Number(yy)) : y;
    const t = day(year, Number(mo) - 1, Number(d));
    return Number.isNaN(t) ? null : t;
  };
  const fmt = (t: number) => new Date(t).toLocaleDateString("de-CH");
  // Z: 3.2.–10.2. / Z: 3.2.2025-10.2.2025 / Z: 3.2.
  take(/(?:^|\s)(?:z|zeit|datum)\s*:\s*(\d{1,2})\.(\d{1,2})\.(\d{2,4})?\s*(?:[-–—]|bis)\s*(\d{1,2})\.(\d{1,2})\.(\d{2,4})?/i, (m) => {
    const a = dateOf(m[1], m[2], m[3] ?? m[6]);
    const b = dateOf(m[4], m[5], m[6] ?? m[3]);
    return a !== null && b !== null && b >= a ? { from: a, to: b + 86_400_000, label: `${fmt(a)}–${fmt(b)}` } : null;
  });
  take(/(?:^|\s)(?:z|zeit|datum)\s*:\s*(\d{1,2})\.(\d{1,2})\.(\d{2,4})?/i, (m) => {
    const a = dateOf(m[1], m[2], m[3]);
    return a === null ? null : { from: a, to: a + 86_400_000, label: fmt(a) };
  });
  take(/(?:^|\s)(\d{1,2})\.(\d{1,2})\.(\d{4})(?=\s|$)/, (m) => {
    const a = dateOf(m[1], m[2], m[3]);
    return a === null ? null : { from: a, to: a + 86_400_000, label: fmt(a) };
  });
  take(/(?:^|\s)vorgestern(?=\s|$)/i, () => ({ from: today - 2 * 86_400_000, to: today - 86_400_000, label: "vorgestern" }));
  take(/(?:^|\s)gestern(?=\s|$)/i, () => ({ from: today - 86_400_000, to: today, label: "gestern" }));
  take(/(?:^|\s)heute(?=\s|$)/i, () => ({ from: today, to: today + 86_400_000, label: "heute" }));
  take(/(?:^|\s)(diese|letzte|vorletzte)\s+woche(?=\s|$)/i, (m) => {
    const back = { diese: 0, letzte: 1, vorletzte: 2 }[m[1].toLowerCase() as "diese"] ?? 0;
    const from = mondayOf(now) - back * 7 * 86_400_000;
    return { from, to: from + 7 * 86_400_000, label: `${m[1].toLowerCase()} Woche` };
  });
  take(/(?:^|\s)(diesen|letzten)\s+monat(?=\s|$)/i, (m) => {
    const back = m[1].toLowerCase() === "letzten" ? 1 : 0;
    const mo = now.getMonth() - back;
    return { from: day(y, mo, 1), to: day(y, mo + 1, 1), label: `${m[1].toLowerCase()} Monat` };
  });
  take(/(?:^|\s)(dieses|letztes)\s+jahr(?=\s|$)/i, (m) => {
    const year = m[1].toLowerCase() === "letztes" ? y - 1 : y;
    return { from: day(year, 0, 1), to: day(year + 1, 0, 1), label: String(year) };
  });
  // Monat mit oder ohne Jahr: „März 2025“, „im märz“
  take(/(?:^|\s)(?:im\s+)?(januar|jan|februar|feb|märz|maerz|marz|mär|april|apr|mai|juni|jun|juli|jul|august|aug|september|sept|sep|oktober|okt|november|nov|dezember|dez)\.?(?:\s+(20\d{2}))?(?=\s|$)/i, (m) => {
    const mo = MONTHS[m[1].toLowerCase()];
    // Ohne Jahr: der letzte solche Monat, der schon begonnen hat
    const year = m[2] ? Number(m[2]) : mo <= now.getMonth() ? y : y - 1;
    return { from: day(year, mo, 1), to: day(year, mo + 1, 1), label: `${MONTH_LABEL[mo]} ${year}` };
  });
  take(/(?:^|\s)(?:im\s+jahr\s+)?(20\d{2})(?=\s|$)/i, (m) => {
    const year = Number(m[1]);
    return { from: day(year, 0, 1), to: day(year + 1, 0, 1), label: String(year) };
  });
  return { rest: raw.replace(/\s+/g, " ").trim(), when };
}

/** Liegt das Foto im Zeitraum? Zählt das Aufnahmedatum, ohne dieses das Hochladedatum bei Google. */
export function inRange(it: { taken_at?: string | null; created_time?: string | null }, when: TimeRange): boolean {
  const t = Date.parse(it.taken_at ?? it.created_time ?? "");
  return !Number.isNaN(t) && t >= when.from && t < when.to;
}

const VIDEO_WORDS = new Set(["video", "videos", "film", "filme", "filmli", "clip", "clips"]);
// Füllwörter, die nach dem Entfernen von „Video“ übrig bleiben würden („Videos vom …“)
const LEFTOVER = new Set(["vom", "von", "mit", "im", "am", "of", "from", "with", "the", "a", "an"]);

export function parseQuery(raw: string, now = new Date()): ParsedQuery {
  let folder: string | null = null;
  // O: oder Ordner: – Name in Anführungszeichen (mit Leerzeichen) oder ein Wort
  let rest = raw.replace(/(^|\s)(?:o|ordner|folder)\s*:\s*(?:["“„«]([^"“”«»]+)["”“»]|(\S+))/i, (_m, pre: string, quoted?: string, word?: string) => {
    folder = (quoted ?? word ?? "").trim() || null;
    return pre;
  });

  // #Tag – in Anführungszeichen mit Leerzeichen: #"Ferien 2024"
  let tag: string | null = null;
  rest = rest.replace(/(^|\s)#(?:["“„«]([^"“”«»]+)["”“»]|([^\s#]+))/, (_m, pre: string, quoted?: string, word?: string) => {
    tag = (quoted ?? word ?? "").trim() || null;
    return pre;
  });

  // Zeitangabe erst nach Ordner und Tag – ein Jahr im Ordnernamen („O: "Ferien 2024"“) ist kein Zeitraum
  const parsedWhen = parseWhen(rest, now);
  const when = parsedWhen.when;
  rest = parsedWhen.rest;

  let video = false;
  const words = rest.split(/\s+/).filter(Boolean);
  const kept = words.filter((w) => {
    if (VIDEO_WORDS.has(w.toLowerCase().replace(/[^\p{L}]/gu, ""))) {
      video = true;
      return false;
    }
    return true;
  });
  // „Videos vom Strand“ → „Strand“ (Füllwort am Anfang weg)
  while (video && kept.length > 1 && LEFTOVER.has(kept[0].toLowerCase())) kept.shift();
  if (video && kept.length === 1 && LEFTOVER.has(kept[0].toLowerCase())) kept.shift();
  rest = kept.join(" ");

  return { text: rest.trim(), folder, video, tag, when };
}

/** Liegt die Datei (Pfad „A/B/datei.jpg“) in einem Ordner, der zum Suchbegriff passt? Unterordner zählen mit. */
export function inFolder(path: string | null, folder: string): boolean {
  if (!path) return false;
  const dir = path.slice(0, Math.max(0, path.lastIndexOf("/"))).toLowerCase();
  const term = folder.toLowerCase().replace(/^\/+|\/+$/g, "");
  if (!dir || !term) return false;
  // Mit „/“: als Pfadstück suchen, sonst: ein Ordnername enthält den Begriff
  if (term.includes("/")) return `/${dir}/`.includes(`/${term}/`) || dir.includes(term);
  return dir.split("/").some((seg) => seg.includes(term));
}
