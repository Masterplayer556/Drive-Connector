import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { fetchItemsBetween, searchItems, searchTextInPhotos } from "../lib/db";
import { inRange, parseWhen } from "../ai/query";
import { allTags, taggedItems, tagHits, useTags } from "../lib/tags";
import { TagDots } from "./TagDots";
import { SelectCheck, SelectionBar, SelectToggle, useSelection } from "./Selection";
import { hueOf, useFolderColors } from "../lib/folderColors";
import type { Account, Item } from "../lib/types";
import Icon from "./Icon";
import Thumb from "./Thumb";
import { useAiEnabled } from "../ai/flag"; // KI-SUCHE
import SearchModeMenu, { useSearchMode } from "../ai/SearchModeMenu"; // KI-SUCHE

const Viewer = lazy(() => import("./Viewer"));
const AiSearchResults = lazy(() => import("../ai/AiSearchResults")); // KI-SUCHE

/** Suche über alle Konten (#8): Ordner und Fotos nach Name oder Pfad, mit KI oder nach Text im Bild. */
/**
 * Namenssuche mit Zeitfilter: „Tafel gestern“, „März 2025“, „Z: 3.2.–10.2.“ (siehe parseWhen). Ohne weiteren
 * Text kommen alle Fotos aus dem Zeitraum.
 */
async function nameSearch(term: string): Promise<Item[]> {
  const { rest, when } = parseWhen(term);
  if (!when) return searchItems(term);
  if (rest.length < 2) return fetchItemsBetween(when.from, when.to);
  return (await searchItems(rest, 500)).filter((it) => it.is_folder || inRange(it, when));
}

export default function SearchSheet({
  accounts,
  onOpenPath,
  onClose,
}: {
  accounts: Account[];
  onOpenPath: (path: string) => void;
  onClose: () => void;
}) {
  useFolderColors();
  const [q, setQ] = useState("");
  const [results, setResults] = useState<Item[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [viewer, setViewer] = useState<number | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const seq = useRef(0);
  const ai = useAiEnabled(); // KI-SUCHE
  const [mode, setMode] = useSearchMode(); // KI-SUCHE: mit KI oder nach Namen
  const [includePrivate, setIncludePrivate] = useState(false); // KI-SUCHE: private Konten nur auf Wunsch
  const kiMode = ai && mode === "ki"; // KI-SUCHE
  // Text im Bild (Drive liest Text in Fotos selbst) – private Konten nur auf Wunsch, wie bei der KI-Suche
  const textMode = mode === "text";
  const [textError, setTextError] = useState<string | null>(null);
  useTags();
  const tags = allTags();
  const sel = useSelection();
  // „#Ferien“ in der Namenssuche: alle Fotos mit diesem Tag
  // Tags ohne „#“: passt die Suche zu einem Tag, oben einen Knopf dafür zeigen
  const hits = tagHits(q, tags);
  const tagQuery = !kiMode && !textMode && q.trim().startsWith("#") ? q.trim().slice(1).replace(/^["“„«]|["”“»]$/g, "").trim() : null;
  // KI-Namen („Luca“, „Pikachu“) wie Tags: „@Luca“ zeigt alle so benannten Fotos, ohne „@“ ein Knopf dafür
  const [names, setNames] = useState<{ tag: string; count: number; color: null }[]>([]);
  useEffect(() => {
    if (!ai) return;
    let alive = true;
    void import("../ai/search")
      .then((m) => m.allNames())
      .then((all) => alive && setNames(all.filter((n) => n.count > 0).map((n) => ({ tag: n.label, count: n.count, color: null }))))
      .catch(() => undefined);
    return () => {
      alive = false;
    };
  }, [ai]);
  const nameHits = ai && !kiMode && !textMode ? tagHits(q, names, "@") : [];
  const nameQuery = ai && !kiMode && !textMode && q.trim().startsWith("@") ? q.trim().slice(1).replace(/^["“„«]|["”“»]$/g, "").trim() : null;
  // Nach Löschen/Umbenennen/Verschieben in der Foto-Ansicht neu suchen
  const [rev, setRev] = useState(0);

  useEffect(() => {
    setTimeout(() => input.current?.focus(), 150);
  }, []);

  useEffect(() => {
    const term = q.trim();
    setTextError(null);
    if ((term.length < (textMode ? 3 : 2) && !tagQuery && !nameQuery) || kiMode || tagQuery === "" || nameQuery === "") {
      setResults(null);
      setBusy(false);
      return;
    }
    const n = ++seq.current;
    setBusy(true);
    // Text im Bild fragt jedes Konto bei Google ab – erst suchen, wenn eine Weile nicht mehr getippt wird
    const exclude = new Set(accounts.filter((a) => !includePrivate && (a.role === "privat" || a.role === "claude")).map((a) => a.id));
    const t = setTimeout(() => {
      (textMode
        ? searchTextInPhotos(term, accounts, exclude).then((r) => {
            if (n === seq.current && r.failed.length) setTextError(`Nicht alle Konten durchsucht: ${r.failed.join(" · ")}`);
            return r.items;
          })
        : tagQuery
          ? taggedItems(tagQuery)
          : nameQuery
            ? import("../ai/search").then((m) => m.namedItems(nameQuery))
            : nameSearch(term)
      )
        .then((r) => n === seq.current && setResults(r))
        .catch((e) => {
          if (n !== seq.current) return;
          setResults([]);
          if (textMode) setTextError(e instanceof Error ? e.message : String(e));
        })
        .finally(() => n === seq.current && setBusy(false));
    }, textMode ? 600 : 220);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q, kiMode, textMode, includePrivate, rev]);

  // Ordner aus mehreren Konten zusammenführen
  const folders = [...new Map((results ?? []).filter((r) => r.is_folder).map((r) => [(r.path ?? "").toLowerCase(), r])).values()];
  const files = (results ?? []).filter((r) => !r.is_folder);

  return (
    <>
      <div className="sheet-backdrop" onClick={onClose} />
      <div className="sheet search-sheet">
        <div className="sheet-grip" />
        <div className="search-bar">
          <div className="search-field glass">
            <Icon name="search" size={18} />
            <input
              ref={input}
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder={kiMode ? "Foto beschreiben" : textMode ? "Text auf dem Foto" : "Fotos und Ordner suchen"} // KI-SUCHE
              enterKeyHint="search"
              autoCapitalize="off"
              autoCorrect="off"
            />
            {busy && <span className="spinner" style={{ width: 16, height: 16 }} />}
          </div>
          {/* KI-SUCHE */}
          <SearchModeMenu
            mode={kiMode || mode !== "ki" ? mode : "name"}
            onMode={setMode}
            ai={ai}
            includePrivate={includePrivate}
            onIncludePrivate={setIncludePrivate}
          />
          <button className="btn ghost small" onClick={onClose}>
            Fertig
          </button>
        </div>
        <div className="sheet-body">
          {hits.length > 0 && (
            <div className="tag-chips tag-hits">
              {hits.map((h) => (
                <button key={h.tag} className="tag-chip on" onClick={() => setQ(h.query)}>
                  <Icon name="tag" size={13} /> {h.tag} <span className="faint">{h.count}</span>
                </button>
              ))}
              <span className="faint small">Nur Fotos mit diesem Tag</span>
            </div>
          )}
          {nameHits.length > 0 && (
            <div className="tag-chips tag-hits">
              {nameHits.map((h) => (
                <button key={h.tag} className="tag-chip on" onClick={() => setQ(h.query)}>
                  <Icon name="user" size={13} /> {h.tag} <span className="faint">{h.count}</span>
                </button>
              ))}
              <span className="faint small">Nur Fotos mit diesem Namen</span>
            </div>
          )}
          {/* KI-SUCHE: im KI-Modus nur die KI-Treffer */}
          {kiMode ? (
            <>
              {q.trim().length < 3 && (
                <p className="muted small" style={{ textAlign: "center", marginTop: 24 }}>
                  Beschreibe das Foto auf Englisch – z. B. „dog in the snow“ oder „worksheet with a table“.
                  {!includePrivate && " Private Fotos sind ausgeblendet."}
                  <br />
                  „O: Ferien beach“ sucht nur im Ordner „Ferien“, „Video beach“ nur Videos. Eigene Tags: „#Ferien beach“.
                </p>
              )}
              {q.trim().length < 3 && tags.length > 0 && (
                <TagChips tags={tags} onPick={(t) => setQ(`#${t.includes(" ") ? `"${t}"` : t}`)} />
              )}
              <Suspense fallback={null}>
                <AiSearchResults query={q} accounts={accounts} includePrivate={includePrivate} />
              </Suspense>
            </>
          ) : textMode && results === null ? (
            <p className="muted small" style={{ textAlign: "center", marginTop: 24 }}>
              Sucht Text, der auf den Fotos steht – z. B. „Pythagoras“ auf einem Arbeitsblatt oder an der Wandtafel. Google
              erkennt den Text selbst; ganz neue Fotos findet es erst nach einer Weile.
              {!includePrivate && " Private Fotos sind ausgeblendet."}
              <br />
              Wortgruppen in Anführungszeichen, z. B. „"erster Weltkrieg"“.
            </p>
          ) : results === null ? (
            <>
              <p className="muted small" style={{ textAlign: "center", marginTop: 24 }}>
                Mindestens 2 Zeichen – z. B. „Mathe“, „2024“ oder „IMG_45“. Eigene Tags mit „#“, z. B. „#Ferien“.
                {names.length > 0 && ` Namen mit „@“, z. B. „@${names[0].tag}“.`}
              </p>
              {tags.length > 0 && <TagChips tags={tags} onPick={(t) => setQ(`#${t.includes(" ") ? `"${t}"` : t}`)} />}
              {names.length > 0 && <TagChips tags={names} prefix="@" onPick={(t) => setQ(`@${t.includes(" ") ? `"${t}"` : t}`)} />}
            </>
          ) : results.length === 0 ? (
            <div className="empty">
              <div className="empty-icon">
                <Icon name="search" size={30} />
              </div>
              <strong>Nichts gefunden</strong>
              {textMode && textError && <span className="error small">{textError}</span>}
            </div>
          ) : (
            <>
              {folders.length > 0 && (
                <>
                  <div className="section-title" style={{ padding: "4px 0" }}>
                    <span>Ordner</span>
                    <span>{folders.length}</span>
                  </div>
                  <div className="stack" style={{ gap: 8 }}>
                    {folders.slice(0, 20).map((f) => (
                      <button
                        key={f.path}
                        className="folder"
                        style={{ ["--h" as string]: hueOf((f.path ?? "").toLowerCase(), f.name) }}
                        onClick={() => {
                          onOpenPath(f.path!);
                          onClose();
                        }}
                      >
                        <span className="folder-icon">
                          <Icon name="folder" size={18} />
                        </span>
                        <span style={{ minWidth: 0 }}>
                          <div className="folder-name">{f.name}</div>
                          <div className="folder-meta ellipsis">{f.path}</div>
                        </span>
                      </button>
                    ))}
                  </div>
                </>
              )}
              {files.length > 0 && (
                <>
                  <div className="section-title" style={{ padding: "4px 0" }}>
                    <span>{tagQuery ? `#${tagQuery}` : nameQuery ? `@${nameQuery}` : textMode ? "Text im Bild" : "Fotos"}</span>
                    <span className="row" style={{ gap: 10 }}>
                      <SelectToggle sel={sel} />
                      {files.length}
                    </span>
                  </div>
                  {textMode && textError && <p className="error small">{textError}</p>}
                  <div className="grid stagger">
                    {files.map((f, i) => (
                      <button
                        key={`${f.account_id}|${f.drive_id}`}
                        className={`cell ${sel.has(f) ? "selected" : ""}`}
                        style={{ ["--i" as string]: i }}
                        onClick={() => (sel.on ? sel.toggle(f) : setViewer(i))}
                      >
                        <Thumb item={f} />
                        <TagDots item={f} />
                        <SelectCheck sel={sel} item={f} />
                        <span className="cell-name">{f.name}</span>
                          {f.mime_type?.startsWith("video/") && (
                            <span className="cell-play">
                              <Icon name="play" size={14} />
                            </span>
                          )}
                      </button>
                    ))}
                  </div>
                  <SelectionBar sel={sel} items={files} />
                </>
              )}
            </>
          )}
        </div>
      </div>
      {viewer !== null && files[viewer] && (
        <Suspense fallback={null}>
          <Viewer
            items={files}
            index={viewer}
            accounts={accounts}
            onIndex={setViewer}
            onClose={() => setViewer(null)}
            onChanged={() => setRev((r) => r + 1)}
          />
        </Suspense>
      )}
    </>
  );
}

/** Alle eigenen Tags zum Antippen (Merkzeichen als Farbpunkt). */
function TagChips({
  tags,
  prefix = "#",
  onPick,
}: {
  tags: { tag: string; count: number; color: string | null }[];
  /** „@“ für KI-Namen */
  prefix?: string;
  onPick: (tag: string) => void;
}) {
  return (
    <div className="tag-chips" style={{ justifyContent: "center", marginTop: 12 }}>
      {tags.map((t) => (
        <button key={t.tag} className="tag-chip" onClick={() => onPick(t.tag)}>
          {t.color ? <i className="tag-chip-dot" style={{ background: t.color }} /> : prefix}
          {t.tag} <span className="faint">{t.count}</span>
        </button>
      ))}
    </div>
  );
}
