import { useEffect, useRef, useState } from "react";
import Donut from "../components/Donut";
import Icon from "../components/Icon";
import Segmented from "../components/Segmented";
import StorageBar from "../components/StorageBar";
import Topbar from "../components/Topbar";
import { useUI } from "../components/ui";
import { AREA_LABEL, ROLES } from "../lib/areas";
import { invalidateAll } from "../lib/cache";
import { markLoggedIn, setAccountRole, syncAccounts } from "../lib/db";
import { formatBytes, formatDateTime } from "../lib/format";
import { clearParams } from "../lib/route";
import { callFunction } from "../lib/supabase";
import { accountColor } from "../lib/theme";
import type { Account, Role } from "../lib/types";
import { fetchGrowth, healthOf } from "../lib/health";
import { inactivityOf } from "../lib/inactivity";
import { adoptOrphans, fetchOrphans, orphanPath, type Orphan } from "../lib/orphans";
import { fetchDuplicateFolders, mergeDuplicateFolders, type DuplicateFolder } from "../lib/folderMerge";

/** Ampel pro Konto: Zugriff, letzter Abgleich, Füllstand und wann es beim aktuellen Tempo voll ist. */
function HealthLight({ account, added30, ready }: { account: Account; added30: number; ready: boolean }) {
  const [open, setOpen] = useState(false);
  const h = healthOf(account, added30);
  const label = h.level === "ok" ? "Alles gut" : h.level === "warn" ? "Achtung" : "Problem";
  const forecast = h.daysToFull === null ? "Wächst gerade nicht" : `Beim aktuellen Tempo in ~${h.daysToFull} Tagen voll`;
  return (
    <button
      type="button"
      className={`health-light ${h.level} ${ready ? "" : "pending"}`}
      onClick={() => setOpen((o) => !o)}
      aria-label={`Gesundheit: ${label}`}
    >
      <span className="lamp" />
      {open && (
        <span className="health-pop glass">
          <strong>{label}</strong>
          {(h.reasons.length ? h.reasons : ["Zugriff gültig, Abgleich aktuell"]).map((r) => (
            <span key={r}>{r}</span>
          ))}
          <span className="faint">{forecast}</span>
        </span>
      )}
    </button>
  );
}

/**
 * Dateien ohne Ordner (bei Google ohne Elternordner): in der App unsichtbar, belegen aber Speicher.
 * Ein Tipp holt sie in „<Bereich>/Ohne Ordner“ desselben Kontos.
 */
function OrphanHint({ account, accounts, files, onDone }: { account: Account; accounts: Account[]; files: Orphan[]; onDone: () => void }) {
  const ui = useUI();
  const [done, setDone] = useState<number | null>(null);
  const bytes = files.reduce((s, f) => s + Number(f.size ?? 0), 0);
  const path = orphanPath(account);
  const run = async () => {
    const ok = await ui.confirm({
      title: `${files.length.toLocaleString("de-CH")} Dateien in „${path}“ holen?`,
      message:
        "Diese Dateien gehören dir, liegen bei Google aber in keinem Ordner (z. B. weil ein fremder Ordner gelöscht wurde) – darum zeigt die App sie nirgends. Sie werden nur in einen Ordner gehängt, nichts wird kopiert oder gelöscht.",
      confirmLabel: "In Ordner holen",
    });
    if (!ok) return;
    setDone(0);
    try {
      const r = await adoptOrphans(account, accounts, files, setDone);
      if (r.failed.length) ui.toast(`${r.ok} geholt, ${r.failed.length} nicht: ${r.failed[0]}`, "error");
      else ui.toast(`${r.ok} Dateien liegen jetzt in „${path}“`, "ok");
      invalidateAll();
      onDone();
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      setDone(null);
    }
  };
  return (
    <div className="banner warn" style={{ margin: 0 }}>
      <Icon name="alert" size={18} />
      <span style={{ flex: 1 }}>
        {files.length.toLocaleString("de-CH")} Dateien ({formatBytes(bytes)}) ohne Ordner – in der App unsichtbar
      </span>
      <button className="btn small" disabled={done !== null} onClick={run}>
        {done !== null ? `${done} / ${files.length}` : "In Ordner holen"}
      </button>
    </div>
  );
}

/** Ordner, die es im selben Konto mehrfach gibt – ein Knopf führt sie zusammen. */
function DuplicateFoldersHint({ groups, onDone }: { groups: DuplicateFolder[]; onDone: () => void }) {
  const ui = useUI();
  const [status, setStatus] = useState<string | null>(null);
  const extra = groups.reduce((n, g) => n + g.drive_ids.length - 1, 0);
  const run = async () => {
    const ok = await ui.confirm({
      title: "Doppelte Ordner zusammenführen?",
      message: `${groups.map((g) => `„${g.path}“ (${g.drive_ids.length}×)`).join(", ")}. Der Inhalt kommt jeweils in den Ordner mit dem meisten Inhalt (im selben Konto, nichts wird kopiert), die leeren Doppel in den Papierkorb.`,
      confirmLabel: "Zusammenführen",
    });
    if (!ok) return;
    setStatus("Starte …");
    try {
      const r = await mergeDuplicateFolders(setStatus);
      if (r.failed.length) ui.toast(`${r.merged} zusammengeführt, Fehler: ${r.failed[0]}`, "error");
      else ui.toast(`${r.merged} doppelte Ordner zusammengeführt (${r.moved} Einträge verschoben)`, "ok");
      invalidateAll();
      onDone();
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      setStatus(null);
    }
  };
  return (
    <div className="banner warn">
      <Icon name="folder" size={18} />
      <span style={{ flex: 1 }}>
        {status ?? `${extra} Ordner gibt es doppelt im selben Konto (z. B. „${groups[0].path}“)`}
      </span>
      <button className="btn small" disabled={status !== null} onClick={run}>
        Zusammenführen
      </button>
    </div>
  );
}

/** Google-Login für genau dieses Konto (Kontoauswahl mit vorausgefüllter Adresse), danach Drive. */
const googleLoginUrl = (email: string) =>
  `https://accounts.google.com/AccountChooser?${new URLSearchParams({ Email: email, continue: "https://drive.google.com/drive/my-drive" })}`;

/**
 * Erinnerung gegen das Löschen inaktiver Konten: wann zuletzt selbst eingeloggt, Link zum Einloggen und
 * „Heute eingeloggt“ zum Bestätigen. Ob die Zugriffe der App bei Google als Aktivität zählen, ist unklar.
 */
function LoginReminder({ account, onMarked }: { account: Account; onMarked: () => Promise<void> }) {
  const ui = useUI();
  const [busy, setBusy] = useState(false);
  const idle = inactivityOf(account);
  const date = idle.since ? new Date(idle.since).toLocaleDateString("de-CH") : "unbekannt";
  const color = idle.level === "bad" ? "var(--red)" : idle.level === "warn" ? "var(--amber)" : undefined;
  const mark = async () => {
    setBusy(true);
    try {
      await markLoggedIn(account.id);
      await onMarked();
      ui.toast(`${account.email}: Login vermerkt`, "ok");
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="stack" style={{ gap: 6 }}>
      <div className="row between" style={{ gap: 8, flexWrap: "wrap" }}>
        <span className="small muted" style={color ? { color } : undefined}>
          Selbst eingeloggt: {account.last_login_at ? date : `beim Verbinden (${date})`}
        </span>
        <span className="row" style={{ gap: 6 }}>
          <a className="btn small ghost" href={googleLoginUrl(account.email)} target="_blank" rel="noopener noreferrer">
            Einloggen
          </a>
          <button className="btn small" onClick={mark} disabled={busy}>
            {busy ? <span className="spinner" /> : "Heute eingeloggt"}
          </button>
        </span>
      </div>
      {idle.text && (
        <span className="small" style={{ color }}>
          {idle.text}
        </span>
      )}
    </div>
  );
}

export default function KontenView({
  accounts,
  params,
  reload,
}: {
  accounts: Account[];
  params: URLSearchParams;
  reload: () => Promise<void>;
}) {
  const ui = useUI();
  const [busy, setBusy] = useState<string | null>(null);
  const [growth, setGrowth] = useState<Map<string, number> | null>(null);
  useEffect(() => {
    fetchGrowth().then(setGrowth).catch(() => setGrowth(new Map()));
  }, [accounts]);
  const [dupFolders, setDupFolders] = useState<DuplicateFolder[]>([]);
  const loadDupFolders = () => fetchDuplicateFolders().then(setDupFolders).catch(() => undefined);
  useEffect(() => {
    void loadDupFolders();
  }, [accounts]);
  const [orphans, setOrphans] = useState<Map<string, Orphan[]>>(new Map());
  const loadOrphans = () => fetchOrphans().then(setOrphans).catch(() => undefined);
  useEffect(() => {
    void loadOrphans();
  }, [accounts]);
  const handled = useRef(false);

  const sync = async (ids?: string[]) => {
    setBusy("Synchronisiere …");
    try {
      const results = await syncAccounts(ids);
      const failed = results.filter((r) => r.error);
      if (failed.length) ui.toast(failed.map((f) => `${f.email}: ${f.error}`).join("\n"), "error");
      else {
        const changes = results.reduce((s, r) => s + (r.changed ?? 0), 0);
        ui.toast(changes ? `${changes} Änderungen übernommen` : "Alles aktuell", "ok");
      }
      invalidateAll();
      await reload();
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      setBusy(null);
    }
  };

  // Rückkehr vom Google-Login
  useEffect(() => {
    if (handled.current) return;
    const connected = params.get("verbunden");
    const failed = params.get("fehler");
    if (!connected && !failed) return;
    handled.current = true;
    clearParams("konten");
    // Den Text aus der Adresse nur zeigen, wenn dieses Gerät eben selbst „Konto verbinden“ gestartet hat –
    // sonst könnte ein fremder Link beliebigen Text als Fehlermeldung der App anzeigen (Phishing)
    const own = connectStartedRecently();
    if (failed) ui.toast(own ? failed.slice(0, 300) : "Verbinden mit Google fehlgeschlagen", "error");
    else {
      ui.toast(own ? `${connected} verbunden` : "Konto verbunden", "ok");
      void sync();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params]);

  const connect = async () => {
    setBusy("Weiterleitung zu Google …");
    try {
      const { url } = await callFunction<{ url: string }>("google-connect", {
        returnTo: window.location.origin + window.location.pathname,
      });
      try {
        localStorage.setItem(CONNECT_KEY, String(Date.now()));
      } catch {
        /* ohne Speicher: dann eben die allgemeine Meldung */
      }
      window.location.href = url;
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
      setBusy(null);
    }
  };

  const changeRole = async (a: Account, role: Role) => {
    if (a.role === role) return;
    try {
      await setAccountRole(a.id, role);
      await reload();
      ui.toast(`${a.email} → ${AREA_LABEL[role]}`, "ok");
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    }
  };

  const active = accounts.filter((a) => a.status === "active");
  const total = active.reduce((s, a) => s + (a.quota_limit ?? 0), 0);
  const used = active.reduce((s, a) => s + (a.quota_usage ?? 0), 0);

  return (
    <div className="view page-fade">
      <Topbar
        eyebrow={`${accounts.length} verbunden`}
        title="Konten"
        right={
          <button className="icon-btn" disabled={!!busy} onClick={() => sync()} aria-label="Synchronisieren">
            {busy ? <span className="spinner" /> : <Icon name="refresh" />}
          </button>
        }
      />

      {accounts.length > 0 && (
        <section className="card glass enter">
          <div className="hero">
            <Donut
              size={112}
              total={total}
              segments={accounts.map((a, i) => ({
                value: a.status === "active" ? a.quota_usage ?? 0 : 0,
                color: accountColor(i),
                label: a.email,
              }))}
            />
            <div className="hero-info">
              <div className="muted small">Gesamtspeicher</div>
              <div className="hero-big">{formatBytes(total)}</div>
              <div className="muted small">{formatBytes(Math.max(0, total - used))} frei</div>
            </div>
          </div>
        </section>
      )}

      {dupFolders.length > 0 && <DuplicateFoldersHint groups={dupFolders} onDone={() => void loadDupFolders()} />}

      <div className="stagger">
        {accounts.map((a, i) => (
          <section key={a.id} className="card glass account-card" style={{ ["--i" as string]: i }}>
            <div className="account-head">
              <div className="avatar" style={{ background: accountColor(i) }}>
                {a.email.slice(0, 1).toUpperCase()}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div className="ellipsis" style={{ fontWeight: 600 }}>
                  {a.email}
                </div>
                <span className={`status-pill ${a.status === "error" ? "err" : ""}`}>
                  {a.status === "error" ? "Fehler" : `Sync ${formatDateTime(a.last_sync_at)}`}
                </span>
              </div>
              <HealthLight account={a} added30={growth?.get(a.id) ?? 0} ready={!!growth} />
            </div>
            <StorageBar used={a.quota_usage ?? 0} total={a.quota_limit ?? 0} color={accountColor(i)} />
            <div className="row between">
              <span className="muted small">Bereich</span>
              <Segmented
                value={a.role}
                onChange={(r) => changeRole(a, r)}
                options={ROLES.map((r) => ({ value: r, label: AREA_LABEL[r] }))}
              />
            </div>
            <LoginReminder account={a} onMarked={reload} />
            {a.status === "active" && (orphans.get(a.id)?.length ?? 0) > 0 && (
              <OrphanHint account={a} accounts={accounts} files={orphans.get(a.id)!} onDone={() => void loadOrphans()} />
            )}
            {a.status === "error" && (
              <>
                <div className="error small">{a.status_message ?? "Fehler"}</div>
                <button className="btn small" onClick={connect}>
                  <Icon name="link" size={16} /> Neu verbinden
                </button>
              </>
            )}
          </section>
        ))}
      </div>

      <div className="stack pad" style={{ marginTop: 8 }}>
        <button className="btn primary block" disabled={!!busy} onClick={connect}>
          {busy === "Weiterleitung zu Google …" ? <span className="spinner" /> : <Icon name="plus" size={19} />}
          Konto verbinden
        </button>
        <p className="faint small" style={{ textAlign: "center" }}>
          Google zeigt „nicht überprüft“ → „Erweitert“ → „Weiter zu Drive Pool“ und das Drive-Häkchen setzen.
        </p>
      </div>
    </div>
  );
}

/** Merker: auf diesem Gerät wurde „Konto verbinden“ gestartet (für die Meldung nach der Rückkehr von Google) */
const CONNECT_KEY = "drivepool-connect-started";

function connectStartedRecently(): boolean {
  try {
    const at = Number(localStorage.getItem(CONNECT_KEY));
    localStorage.removeItem(CONNECT_KEY);
    return at > 0 && Date.now() - at < 30 * 60_000;
  } catch {
    return false;
  }
}
