// Aufzählungs-Schutz (Regel 16): alle Ordner prüfen, Bericht merken, Fotos aus dem Weg räumen.
import { describeOriginal } from "../../supabase/functions/_shared/aufzaehlung";
import { findInTheWay, type GuardFinding } from "./aufzaehlung";
import { fetchNumberedFolderFiles, syncAccounts, writeLog, writeLogs, type GuardRow } from "./db";
import { updateItem } from "./google";
import { offerUndo, undoFileRenames } from "./undo";
import type { LogInput } from "./db";
import type { Item } from "./types";

// Bericht auf dem Gerät gemerkt, wie der Prüfbericht der Abschottung
export interface GuardReport {
  at: string;
  /** Anzahl Fotos, die zwischen den Nummern stehen */
  total: number;
  findings: GuardFinding<GuardRow>[];
}

const REPORT_KEY = "drivepool.guardReport";

export function lastGuardReport(): GuardReport | null {
  try {
    return JSON.parse(localStorage.getItem(REPORT_KEY) ?? "null");
  } catch {
    return null;
  }
}

function storeReport(r: GuardReport) {
  try {
    localStorage.setItem(REPORT_KEY, JSON.stringify(r));
  } catch {
    /* ignorieren */
  }
}

export function guardSummary(r: GuardReport): string {
  if (!r.total) return "Alle Aufzählungen in Ordnung ✓";
  const folders = r.findings.length;
  return `${r.total} Foto${r.total === 1 ? " steht" : "s stehen"} zwischen den Nummern (${folders} Ordner)`;
}

/** Alle Ordner mit Nummern prüfen (gleiche Regel wie der Nacht-Job). */
export async function runGuardCheck(): Promise<GuardReport> {
  const findings = findInTheWay(await fetchNumberedFolderFiles());
  const report: GuardReport = {
    at: new Date().toISOString(),
    total: findings.reduce((n, f) => n + f.renames.length, 0),
    findings,
  };
  storeReport(report);
  await writeLog(
    "check",
    `Aufzählungen geprüft: ${report.total ? guardSummary(report) : "alles in Ordnung"}`,
    report.total ? { ordner: findings.slice(0, 50).map((f) => `${f.path} (${f.renames.length})`) } : undefined,
  );
  return report;
}

/**
 * Fotos aus dem Weg räumen: „Foto_“ vorne dran, alter Name in die Beschreibung, Eintrag im Protokoll,
 * danach abgleichen und „Rückgängig“ anbieten.
 */
export async function moveOutOfTheWay(
  findings: GuardFinding[],
  onProgress?: (done: number, total: number) => void,
): Promise<{ renamed: number; errors: string[] }> {
  const steps = findings.flatMap((f) => f.renames.map((r) => ({ ...r, folder: f.path })));
  const logs: LogInput[] = [];
  const errors: string[] = [];
  const done: Item[] = [];
  let i = 0;
  for (const s of steps) {
    try {
      await updateItem(s.file.account_id, s.file.drive_id, { name: s.to, description: describeOriginal(s.file.description, s.from) });
      logs.push({ kind: "rename", message: `„${s.from}“ → „${s.to}“ (stand zwischen den Nummern)`, details: { ordner: s.folder } });
      done.push(s.file as Item);
    } catch (e) {
      errors.push(`${s.from}: ${e instanceof Error ? e.message : String(e)}`);
    }
    onProgress?.(++i, steps.length);
  }
  await writeLogs(logs).catch(() => undefined);
  if (done.length) {
    await syncAccounts([...new Set(done.map((d) => d.account_id))]).catch(() => undefined);
    offerUndo(`${done.length} Foto${done.length === 1 ? "" : "s"} aus der Aufzählung genommen`, undoFileRenames(done));
  }
  // Bericht nachführen: Erledigtes fällt weg
  const last = lastGuardReport();
  if (last && done.length) {
    const gone = new Set(done.map((d) => `${d.account_id}|${d.drive_id}`));
    const findingsLeft = last.findings
      .map((f) => ({ ...f, renames: f.renames.filter((r) => !gone.has(`${r.file.account_id}|${r.file.drive_id}`)) }))
      .filter((f) => f.renames.length);
    storeReport({ ...last, findings: findingsLeft, total: findingsLeft.reduce((n, f) => n + f.renames.length, 0) });
  }
  return { renamed: done.length, errors };
}
