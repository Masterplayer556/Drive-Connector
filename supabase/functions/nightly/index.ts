// Nächtlicher Job (#13), gestartet von pg_cron in der Datenbank:
// alle Konten abgleichen, Aufzählungen prüfen (Regel 16), Papierkorb nach Einstellung leeren,
// abgelaufene Teilen-Links entfernen, Speicherverlauf für die Statistik festhalten.
// Zugang nur mit dem Geheimnis aus der Datenbank.
import { adminClient } from "../_shared/auth.ts";
import { describeOriginal, guardFolder } from "../_shared/aufzaehlung.ts";
import { DRIVE, getAccessToken, gfetch } from "../_shared/google.ts";
import { errorResponse, HttpError, json } from "../_shared/http.ts";
import { runRebalance } from "../_shared/rebalance.ts";
import { type Account, syncAccount } from "../_shared/sync.ts";

const DEADLINE_MS = 110_000; // Supabase beendet Funktionen nach 150 s

Deno.serve(async (req) => {
  const started = Date.now();
  const step = (name: string) => console.log(`[nightly] ${name} nach ${Date.now() - started} ms`);
  const timeLeft = () => DEADLINE_MS - (Date.now() - started);
  try {
    const admin = adminClient();
    const secret = req.headers.get("x-cron-secret") ?? "";
    const { data: allowed } = await admin.rpc("check_cron_secret", { p_secret: secret });
    if (allowed !== true) throw new HttpError(403, "Nicht erlaubt");
    step("Zugang geprüft");

    const { data: owner } = await admin.from("app_owner").select("user_id").maybeSingle();
    if (!owner) return json({ skipped: "kein Besitzer" });
    const ownerId: string = owner.user_id;

    const { data: accounts } = await admin
      .from("accounts")
      .select("id, owner_id, email, changes_page_token")
      .eq("owner_id", ownerId)
      .eq("status", "active");

    // 1. Abgleich
    let changed = 0;
    const failed: string[] = [];
    const unfinished: string[] = [];
    // Konten, deren Index heute Nacht nicht ganz aktuell ist – dort benennt der Aufzählungs-Schutz nichts um
    const stale = new Set<string>();
    // Dazu Konten ohne Zugriff (Status Fehler): werden gar nicht abgeglichen, ihr Index ist also veraltet
    const { data: inactive } = await admin.from("accounts").select("id").eq("owner_id", ownerId).neq("status", "active");
    for (const a of inactive ?? []) stale.add(a.id as string);
    for (const acc of (accounts ?? []) as Account[]) {
      if (timeLeft() < 20_000) {
        failed.push(`${acc.email}: übersprungen (Zeitlimit)`);
        stale.add(acc.id);
        continue;
      }
      try {
        const r = await syncAccount(admin, acc, false, {
          deadline: started + DEADLINE_MS - 25_000,
          log: (m) => step(`${acc.email}: ${m}`),
        });
        changed += r.changed;
        if (r.more) {
          unfinished.push(acc.email);
          stale.add(acc.id);
        }
        step(`Abgleich ${acc.email}: ${r.mode}, ${r.changed} Änderungen`);
      } catch (e) {
        failed.push(`${acc.email}: ${e instanceof Error ? e.message : String(e)}`);
        stale.add(acc.id);
      }
    }
    step("Abgleich fertig");
    // Fehlt die Spalte order_guard noch (Migration nicht eingespielt), nicht auch das Papierkorb-Leeren verlieren
    let { data: settings, error: settingsError } = await admin
      .from("settings")
      .select("trash_auto_days, order_guard")
      .eq("owner_id", ownerId)
      .maybeSingle();
    if (settingsError) {
      const r = await admin.from("settings").select("trash_auto_days").eq("owner_id", ownerId).maybeSingle();
      settings = r.data ? { ...r.data, order_guard: null } : null;
    }

    // 1b. Aufzählungs-Schutz (Regel 16): in jedem Ordner mit Nummern prüfen, ob Fotos ohne reine Zahl
    //     zwischen den Nummern stehen – und sie mit „Foto_“ vorne aus dem Weg nehmen (oder nur melden).
    let guardRenamed = 0;
    let guardFound = 0;
    let guardSkipped = 0;
    if (timeLeft() > 40_000) {
      try {
        const r = await guardAufzaehlungen(admin, ownerId, settings?.order_guard === "melden", stale, () => timeLeft() > 30_000);
        guardRenamed = r.renamed;
        guardFound = r.found;
        guardSkipped = r.skipped;
        failed.push(...r.errors);
      } catch (e) {
        failed.push(`Aufzählungen: ${e instanceof Error ? e.message : String(e)}`);
      }
    }
    step("Aufzählungen fertig");

    // 2. Papierkorb nach Einstellung leeren
    let purged = 0;
    if (settings?.trash_auto_days) {
      const cutoff = Date.now() - settings.trash_auto_days * 86_400_000;
      for (const acc of (accounts ?? []) as Account[]) {
        try {
          const { token } = await getAccessToken(admin, acc.id);
          // „trashedTime“ füllt Google laut Doku nur bei geteilten Ablagen – sonst zählt, wann wir den Eintrag
          // zum ersten Mal im Papierkorb gesehen haben (trash_seen, wie in der App)
          const { data: seenRows } = await admin.from("trash_seen").select("drive_id, seen_at").eq("account_id", acc.id);
          const seen = new Map((seenRows ?? []).map((r) => [r.drive_id as string, r.seen_at as string]));
          const inTrash = new Set<string>();
          let complete = false;
          // Nach „trashedTime“ lässt Google nicht suchen (kein gültiger Suchbegriff → Fehler 400).
          // Deshalb wie in der App: ganzen Papierkorb auflisten und hier nach dem Datum filtern.
          let pageToken: string | undefined;
          do {
            const p = new URLSearchParams({
              q: "trashed = true and 'me' in owners",
              fields: "nextPageToken,files(id,explicitlyTrashed,trashedTime)",
              pageSize: "1000",
            });
            if (pageToken) p.set("pageToken", pageToken);
            const r = await gfetch<{ nextPageToken?: string; files: { id: string; explicitlyTrashed?: boolean; trashedTime?: string }[] }>(
              token,
              `${DRIVE}/files?${p}`,
            );
            const listed = r.files.filter((x) => x.explicitlyTrashed !== false);
            for (const f of listed) inTrash.add(f.id);
            const fresh = listed.filter((x) => !x.trashedTime && !seen.has(x.id));
            if (fresh.length) {
              await admin
                .from("trash_seen")
                .upsert(fresh.map((x) => ({ owner_id: ownerId, account_id: acc.id, drive_id: x.id })), {
                  onConflict: "account_id,drive_id",
                  ignoreDuplicates: true,
                });
            }
            const since = (x: { id: string; trashedTime?: string }) => {
              const t = Date.parse(x.trashedTime ?? seen.get(x.id) ?? "");
              return Number.isNaN(t) ? null : t;
            };
            const old = listed.filter((x) => {
              const t = since(x);
              return t !== null && t < cutoff;
            });
            for (const f of old) {
              if (timeLeft() < 10_000) break;
              const res = await fetch(`${DRIVE}/files/${f.id}`, {
                method: "DELETE",
                headers: { Authorization: `Bearer ${token}` },
                signal: AbortSignal.timeout(15_000),
              }).catch(() => null);
              if (res?.ok) {
                purged++;
                inTrash.delete(f.id);
              }
            }
            pageToken = r.nextPageToken;
            complete = !pageToken;
          } while (pageToken && timeLeft() > 10_000);
          // Nicht mehr im Papierkorb (wiederhergestellt oder endgültig gelöscht) → vergessen
          if (complete) {
            const gone = [...seen.keys()].filter((id) => !inTrash.has(id));
            for (let i = 0; i < gone.length; i += 200) {
              await admin.from("trash_seen").delete().eq("account_id", acc.id).in("drive_id", gone.slice(i, i + 200));
            }
          }
        } catch (e) {
          failed.push(`Papierkorb ${acc.email}: ${e instanceof Error ? e.message : String(e)}`);
        }
      }
    }

    step("Papierkorb fertig");
    // 3. Abgelaufene Teilen-Links entfernen
    let expired = 0;
    const { data: shares } = await admin
      .from("shares")
      .select("id, account_id, drive_id, permission_id")
      .eq("owner_id", ownerId)
      .lt("expires_at", new Date().toISOString());
    for (const s of shares ?? []) {
      try {
        const { token } = await getAccessToken(admin, s.account_id);
        const res = await fetch(`${DRIVE}/files/${s.drive_id}/permissions/${s.permission_id}`, {
          method: "DELETE",
          headers: { Authorization: `Bearer ${token}` },
          signal: AbortSignal.timeout(15_000),
        });
        if (res.ok || res.status === 404) {
          await admin.from("shares").delete().eq("id", s.id);
          expired++;
        }
      } catch {
        /* nächste Nacht erneut */
      }
    }

    step("Links fertig");
    // 3b. Offene Rebalancing-Pläne in Teilschritten weiterführen (Warteschlange)
    let rebalanceMore = false;
    if (timeLeft() > 25_000) {
      try {
        const r = await runRebalance(admin, ownerId, started + DEADLINE_MS - 15_000, (m) => step(m));
        rebalanceMore = r.more;
      } catch (e) {
        failed.push(`Rebalancing: ${e instanceof Error ? e.message : String(e)}`);
      }
    }
    step("Rebalancing fertig");
    // 4. Speicherverlauf (ein Eintrag pro Tag)
    const { data: accs } = await admin.from("accounts").select("quota_usage, quota_limit").eq("owner_id", ownerId).eq("status", "active");
    const { count } = await admin
      .from("items")
      .select("drive_id", { count: "exact", head: true })
      .eq("owner_id", ownerId)
      .eq("is_folder", false)
      .not("path", "is", null);
    await admin.from("usage_snapshots").upsert({
      owner_id: ownerId,
      day: new Date().toISOString().slice(0, 10),
      usage: (accs ?? []).reduce((s, a) => s + Number(a.quota_usage ?? 0), 0),
      quota: (accs ?? []).reduce((s, a) => s + Number(a.quota_limit ?? 0), 0),
      files: count ?? 0,
    });

    const parts = [`${changed} Änderungen`];
    if (guardRenamed) parts.push(`${guardRenamed} Foto${guardRenamed === 1 ? "" : "s"} aus Aufzählungen genommen`);
    if (guardFound > guardRenamed) {
      const open = guardFound - guardRenamed;
      parts.push(`${open} Foto${open === 1 ? " steht" : "s stehen"} zwischen Nummern${guardSkipped ? " (Konto nicht ganz abgeglichen)" : ""}`);
    }
    if (purged) parts.push(`${purged} aus dem Papierkorb gelöscht`);
    if (expired) parts.push(`${expired} abgelaufene Links entfernt`);
    if (rebalanceMore) parts.push("Rebalancing läuft weiter");
    if (unfinished.length) parts.push(`noch nicht fertig: ${unfinished.join(", ")} (geht beim nächsten Abgleich weiter)`);
    await admin.from("activity_log").insert({
      owner_id: ownerId,
      kind: failed.length ? "error" : "sync",
      message: `Nächtlicher Abgleich: ${parts.join(", ")}`,
      details: failed.length ? { fehler: failed } : null,
    });

    step("fertig");
    return json({ changed, guardRenamed, guardFound, purged, expired, failed, unfinished, ms: Date.now() - started });
  } catch (e) {
    return errorResponse(e);
  }
});

type Admin = ReturnType<typeof adminClient>;

interface GuardRow {
  account_id: string;
  drive_id: string;
  name: string;
  parent_key: string;
  path: string;
  description: string | null;
}

/**
 * Aufzählungs-Schutz für alle Ordner. `reportOnly` = nur melden (Einstellung „Nur melden“).
 * Ordner mit einem Teil in einem nicht ganz abgeglichenen Konto werden nur gezählt, nicht umbenannt
 * (sonst könnte ein noch unbekannter Name doppelt vergeben werden).
 */
async function guardAufzaehlungen(
  admin: Admin,
  ownerId: string,
  reportOnly: boolean,
  stale: Set<string>,
  hasTime: () => boolean,
): Promise<{ found: number; renamed: number; skipped: number; errors: string[] }> {
  // Alle Fotos aus Ordnern mit Nummern, seitenweise
  const rows: GuardRow[] = [];
  for (let from = 0; ; from += 1000) {
    const { data, error } = await admin.rpc("numbered_folder_files", { p_owner: ownerId }).range(from, from + 999);
    if (error) throw new Error(error.message);
    rows.push(...((data ?? []) as GuardRow[]));
    if (!data || data.length < 1000) break;
  }
  const byFolder = new Map<string, GuardRow[]>();
  for (const r of rows) {
    const list = byFolder.get(r.parent_key);
    if (list) list.push(r);
    else byFolder.set(r.parent_key, [r]);
  }

  let found = 0;
  let renamed = 0;
  let skipped = 0;
  const errors: string[] = [];
  const logs: { owner_id: string; kind: string; message: string; details: unknown }[] = [];
  const report: string[] = [];
  const tokens = new Map<string, string>();

  for (const files of byFolder.values()) {
    const steps = guardFolder(files);
    if (!steps.length) continue;
    found += steps.length;
    const folder = files[0].path.replace(/\/[^/]*$/, "");
    if (reportOnly || files.some((f) => stale.has(f.account_id))) {
      if (!reportOnly) skipped += steps.length;
      report.push(`${folder}: ${steps.map((s) => s.from).slice(0, 10).join(", ")}${steps.length > 10 ? " …" : ""}`);
      continue;
    }
    for (const s of steps) {
      if (!hasTime()) break;
      try {
        let token = tokens.get(s.file.account_id);
        if (!token) {
          token = (await getAccessToken(admin, s.file.account_id)).token;
          tokens.set(s.file.account_id, token);
        }
        const description = describeOriginal(s.file.description, s.from);
        await gfetch(token, `${DRIVE}/files/${s.file.drive_id}?fields=id`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name: s.to, description }),
        });
        // Index gleich nachführen (der nächste Abgleich bestätigt es)
        await admin
          .from("items")
          .update({ name: s.to, path: `${s.file.path.replace(/\/[^/]*$/, "")}/${s.to}`, description })
          .eq("account_id", s.file.account_id)
          .eq("drive_id", s.file.drive_id);
        renamed++;
        logs.push({
          owner_id: ownerId,
          kind: "rename",
          message: `„${s.from}“ → „${s.to}“ (stand zwischen den Nummern, Nacht-Job)`,
          details: { ordner: folder },
        });
      } catch (e) {
        errors.push(`Aufzählung ${folder}/${s.from}: ${e instanceof Error ? e.message : String(e)}`);
      }
    }
  }

  for (let i = 0; i < logs.length; i += 200) await admin.from("activity_log").insert(logs.slice(i, i + 200));
  if (report.length) {
    await admin.from("activity_log").insert({
      owner_id: ownerId,
      kind: "check",
      message: reportOnly
        ? `Aufzählungen geprüft: ${found} Foto${found === 1 ? " steht" : "s stehen"} zwischen den Nummern (nur gemeldet)`
        : `Aufzählungen: ${skipped} Foto${skipped === 1 ? "" : "s"} nicht umbenannt – Konto nicht ganz abgeglichen, nächste Nacht erneut`,
      details: { ordner: report.slice(0, 50) },
    });
  }
  return { found, renamed, skipped, errors };
}
