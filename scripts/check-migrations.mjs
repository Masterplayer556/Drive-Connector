// Prüft, ob jede Datei in supabase/migrations auch in der Datenbank eingespielt ist (Vergleich über den Namen –
// die Versionsnummern in der Datenbank weichen ab, weil Migrationen über das Dashboard bzw. MCP eingespielt
// werden). Fehlt eine, gibt es eine Warnung im GitHub-Lauf (kein Abbruch). Braucht SUPABASE_ACCESS_TOKEN.
import { readdirSync } from "node:fs";

const ref = process.env.SUPABASE_PROJECT_REF;
const token = process.env.SUPABASE_ACCESS_TOKEN;
if (!token || !ref) {
  console.log("::warning::SUPABASE_ACCESS_TOKEN fehlt – Migrationen nicht geprüft");
  process.exit(0);
}

const res = await fetch(`https://api.supabase.com/v1/projects/${ref}/database/migrations`, {
  headers: { Authorization: `Bearer ${token}` },
});
if (!res.ok) {
  console.log(`::warning::Migrationen nicht abrufbar (${res.status})`);
  process.exit(0);
}
const remote = new Set((await res.json()).map((m) => String(m.name ?? "").toLowerCase()));
// Ältere Migrationen, die nachweislich wirken, aber ohne Eintrag in der Historie eingespielt wurden
const KNOWN_WITHOUT_HISTORY = new Set(["init", "duplicate_ignores", "drop_share_tokens"]);

const missing = readdirSync("supabase/migrations")
  .filter((f) => f.endsWith(".sql"))
  .map((f) => f.replace(/^\d+_/, "").replace(/\.sql$/, ""))
  .filter((name) => !remote.has(name.toLowerCase()) && !KNOWN_WITHOUT_HISTORY.has(name));

if (missing.length) {
  for (const m of missing) console.log(`::warning::Migration „${m}“ ist in der Datenbank nicht eingespielt`);
} else {
  console.log("Alle Migrationen sind eingespielt.");
}
