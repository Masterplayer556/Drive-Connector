import { useEffect, useState } from "react";
import Icon from "../components/Icon";
import Ring from "../components/Ring";
import Segmented from "../components/Segmented";
import Topbar from "../components/Topbar";
import { useUI } from "../components/ui";
import { invalidateAll } from "../lib/cache";
import { guardSummary, lastGuardReport, moveOutOfTheWay, runGuardCheck, type GuardReport } from "../lib/aufzaehlungCheck";
import { fetchGuardMode, saveGuardMode, type GuardMode } from "../lib/db";
import { formatDateTime } from "../lib/format";
import { navigate } from "../lib/route";
import { useKeepAwake } from "../lib/wakelock";

/** Aufzählungs-Schutz (Regel 16): steht etwas zwischen den nummerierten Fotos eines Ordners? */
export default function AufzaehlungView() {
  const ui = useUI();
  const [report, setReport] = useState<GuardReport | null>(lastGuardReport);
  const [mode, setMode] = useState<GuardMode | null>(null);
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState<{ done: number; total: number } | null>(null);
  useKeepAwake(progress !== null);

  useEffect(() => {
    fetchGuardMode()
      .then(setMode)
      .catch(() => setMode("auto"));
  }, []);

  const changeMode = async (m: GuardMode) => {
    const before = mode;
    setMode(m);
    try {
      await saveGuardMode(m);
      ui.toast(m === "auto" ? "Nachts wird automatisch umbenannt" : "Nachts wird nur gemeldet", "ok");
    } catch (e) {
      setMode(before);
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    }
  };

  const check = async () => {
    setBusy(true);
    try {
      const r = await runGuardCheck();
      setReport(r);
      ui.toast(r.total ? guardSummary(r) : "Alle Aufzählungen in Ordnung", r.total ? "error" : "ok");
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      setBusy(false);
    }
  };

  const repair = async () => {
    if (!report?.total) return;
    const ok = await ui.confirm({
      title: `${report.total} Foto${report.total === 1 ? "" : "s"} umbenennen?`,
      message:
        "Sie bekommen „Foto_“ vorne dran und stehen danach hinter allen Nummern. Der alte Name wird in der Beschreibung " +
        "gespeichert, jeder Schritt steht im Protokoll und lässt sich rückgängig machen.",
      confirmLabel: "Umbenennen",
    });
    if (!ok) return;
    setProgress({ done: 0, total: report.total });
    try {
      const r = await moveOutOfTheWay(report.findings, (done, total) => setProgress({ done, total }));
      invalidateAll();
      setReport(lastGuardReport());
      if (r.errors.length) ui.toast(`${r.renamed} umbenannt, ${r.errors.length} fehlgeschlagen: ${r.errors[0]}`, "error");
      else ui.toast(`${r.renamed} Foto${r.renamed === 1 ? "" : "s"} aus dem Weg genommen`, "ok");
    } finally {
      setProgress(null);
    }
  };

  return (
    <div className="view page-forward">
      <Topbar
        eyebrow="Ordnung"
        title="Aufzählungen"
        left={
          <button className="icon-btn" onClick={() => navigate("mehr")} aria-label="Zurück">
            <Icon name="chevronLeft" />
          </button>
        }
      />
      <p className="muted pad small">
        In Ordnern mit nummerierten Fotos (1, 2, 3 … und 1a, 3b, 4e …) darf sich nichts zwischen die Nummern
        schieben – etwa „12_Tafel.png“ oder „1d25cf91….PNG“ zwischen 12 und 13. Beim Hochladen, Verschieben und Sortieren passt die App das sofort an:
        solche Fotos bekommen „Foto_“ vorne dran und stehen hinter allen Nummern. Jede Nacht prüft sie zusätzlich jeden
        Ordner – auch Fotos, die über die Google-Drive-App dazukamen.
      </p>

      <section className={`card glass seal-status ${report ? (report.total ? "bad" : "ok") : ""}`}>
        <span className="seal-icon">
          <Icon name={report && report.total ? "alert" : report ? "checkCircle" : "sortNum"} size={26} />
        </span>
        <div style={{ flex: 1, minWidth: 0 }}>
          <strong>{report ? guardSummary(report) : "Noch nicht geprüft"}</strong>
          <div className="muted small">{report ? `Zuletzt geprüft ${formatDateTime(report.at)}` : "Tippe auf „Jetzt prüfen“"}</div>
        </div>
      </section>

      <div className="section-title">
        <span>Nachts</span>
      </div>
      <div className="stack pad">
        <Segmented
          options={[
            { value: "auto", label: "Automatisch umbenennen" },
            { value: "melden", label: "Nur melden" },
          ]}
          value={mode}
          onChange={changeMode}
        />
        <p className="faint small" style={{ margin: 0 }}>
          {mode === "melden"
            ? "Der Nacht-Job schreibt nur ins Protokoll, welche Fotos zwischen den Nummern stehen. Aufräumen kannst du hier."
            : "Der Nacht-Job benennt solche Fotos selbst um und schreibt jeden Schritt ins Protokoll."}
        </p>
      </div>

      {progress ? (
        <div className="stack pad" style={{ alignItems: "center" }}>
          <Ring value={progress.done} total={progress.total} label="umbenannt" />
        </div>
      ) : (
        <div className="stack pad">
          <button className="btn primary block" disabled={busy} onClick={check}>
            {busy ? <span className="spinner" /> : <Icon name="sortNum" size={18} />} Jetzt prüfen
          </button>
          {report && report.total > 0 && (
            <button className="btn block" disabled={busy} onClick={repair}>
              <Icon name="pencil" size={18} /> Alle {report.total} umbenennen
            </button>
          )}
        </div>
      )}

      {report && report.findings.length > 0 && (
        <>
          <div className="section-title">
            <span>Zwischen den Nummern</span>
            <span className="faint">{report.total}</span>
          </div>
          {report.findings.map((f) => (
            <div key={f.key} className="list glass" style={{ marginBottom: 12 }}>
              <div className="list-item">
                <span className="li-icon" style={{ background: "linear-gradient(135deg,#fbbf24,#f97316)" }}>
                  <Icon name="folder" size={17} />
                </span>
                <span className="li-text">
                  <span className="ellipsis" style={{ display: "block" }}>
                    {f.path || "Drive"}
                  </span>
                  <small>
                    {f.renames.length} Foto{f.renames.length === 1 ? "" : "s"}
                  </small>
                </span>
              </div>
              {f.renames.slice(0, 30).map((r) => (
                <div key={`${r.file.account_id}|${r.file.drive_id}`} className="list-item">
                  <span className="li-text">
                    <span className="ellipsis" style={{ display: "block" }}>
                      {r.from}
                    </span>
                    <small className="ellipsis" style={{ display: "block" }}>
                      → {r.to}
                    </small>
                  </span>
                </div>
              ))}
              {f.renames.length > 30 && (
                <div className="list-item">
                  <span className="li-text faint small">… und {f.renames.length - 30} weitere</span>
                </div>
              )}
            </div>
          ))}
        </>
      )}
    </div>
  );
}
