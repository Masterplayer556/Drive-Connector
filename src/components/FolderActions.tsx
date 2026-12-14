import { lazy, Suspense, useEffect, useState } from "react";
import { offerUndo, undoFolderMove, undoFolderRename } from "../lib/undo";
import { useAiEnabled } from "../ai/flag"; // KI-SUCHE
import { tagsOf, useTags } from "../lib/tags";
import { isOfflineFolder } from "../lib/offline";
import { customHue, FOLDER_HUES, hueOf, setFolderHue, useFolderColors } from "../lib/folderColors";
import { moveLogicalFolder, PartialFolderError, renameLogicalFolder, SEALED_MESSAGE } from "../lib/folders";
import { childPath, validFolderName } from "../lib/naming";
import { crossesSealed } from "../lib/placement";
import type { Account, LogicalFolder } from "../lib/types";
import Icon from "./Icon";
import PathPicker from "./PathPicker";
import { useUI } from "./ui";

const TagSheet = lazy(() => import("./TagSheet"));
const FolderAiSheet = lazy(() => import("../ai/FolderAiSheet")); // KI-SUCHE
const OfflineSheet = lazy(() => import("./OfflineSheet"));

/** Menü beim Gedrückthalten eines Ordners: öffnen, Farbe, umbenennen, verschieben, ZIP, löschen. */
export default function FolderActions({
  folder,
  accounts,
  protectedFolder,
  onOpen,
  onZip,
  onDelete,
  onChanged,
  onClose,
}: {
  folder: LogicalFolder;
  accounts: Account[];
  /** Bereichsordner (Archiv/Privat) dürfen nicht umbenannt, verschoben oder gelöscht werden */
  protectedFolder: boolean;
  onOpen: () => void;
  onZip: () => void;
  onDelete: () => void;
  onChanged: () => void;
  onClose: () => void;
}) {
  const ui = useUI();
  useFolderColors();
  const [picking, setPicking] = useState(false);
  const [tagging, setTagging] = useState(false);
  const [aiOpen, setAiOpen] = useState(false); // KI-SUCHE
  const [offlineOpen, setOfflineOpen] = useState(false);
  const ai = useAiEnabled(); // KI-SUCHE
  useTags();
  const folderTagCount = new Set(folder.parts.flatMap((p) => tagsOf(p).map((t) => t.toLowerCase()))).size;
  // Die ersten Augenblicke nach dem Öffnen keine Berührungen annehmen (Finger liegt evtl. noch auf)
  const [armed, setArmed] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setArmed(true), 400);
    return () => clearTimeout(t);
  }, []);
  const [busy, setBusy] = useState(false);
  const current = customHue(folder.key);
  const parentKey = folder.key.split("/").slice(0, -1).join("/");

  const rename = async () => {
    const name = await ui.prompt({
      title: "Ordner umbenennen",
      message: `„${folder.path}“ – wird in allen Konten umbenannt`,
      placeholder: "Neuer Name",
      initial: folder.name,
      confirmLabel: "Umbenennen",
      validate: (v) => (v === folder.name ? "Gleicher Name" : validFolderName(v)),
    });
    if (!name) return;
    setBusy(true);
    try {
      const change = await renameLogicalFolder(folder, name);
      offerUndo(`„${folder.name}“ → „${name}“ umbenannt`, undoFolderRename(folder, name, change));
      onChanged();
      onClose();
    } catch (e) {
      // Nur ein Teil umbenannt: das Geänderte lässt sich trotzdem rückgängig machen
      if (e instanceof PartialFolderError) {
        offerUndo(`„${folder.name}“ teilweise umbenannt`, undoFolderRename(folder, name, e.change));
        onChanged();
      }
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      setBusy(false);
    }
  };

  const color = async (hue: number | null) => {
    try {
      await setFolderHue(folder.key, hue);
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    }
  };

  if (tagging) {
    return (
      <Suspense fallback={null}>
        <TagSheet items={folder.parts} title={folder.name} onClose={() => setTagging(false)} />
      </Suspense>
    );
  }
  if (aiOpen) {
    return (
      <Suspense fallback={null}>
        <FolderAiSheet folder={folder} accounts={accounts} onClose={() => setAiOpen(false)} />
      </Suspense>
    );
  }
  if (offlineOpen) {
    return (
      <Suspense fallback={null}>
        <OfflineSheet folder={folder} onClose={() => setOfflineOpen(false)} />
      </Suspense>
    );
  }
  if (picking) {
    return (
      <PathPicker
        subtitle={`„${folder.name}“ verschieben nach …`}
        exclude={folder.key}
        check={(c) =>
          c.key === parentKey ? "Liegt schon hier" : crossesSealed(folder.path, childPath(c.path, folder.name)) ? SEALED_MESSAGE : null
        }
        confirmLabel={(c) => `Nach „${c.key ? c.name : "Drive"}“ verschieben`}
        onCancel={() => setPicking(false)}
        onPick={async (target) => {
          setBusy(true);
          try {
            const change = await moveLogicalFolder(folder, target, accounts);
            offerUndo(`„${folder.name}“ nach „${target.path || "Drive"}“ verschoben`, undoFolderMove(folder, target, change));
            onChanged();
            onClose();
          } catch (e) {
            if (e instanceof PartialFolderError) {
              offerUndo(`„${folder.name}“ teilweise verschoben`, undoFolderMove(folder, target, e.change));
              onChanged();
            }
            ui.toast(e instanceof Error ? e.message : String(e), "error");
            setBusy(false);
          }
        }}
        busy={busy}
      />
    );
  }

  return (
    <>
      <div className="sheet-backdrop" onClick={() => armed && onClose()} />
      <div className="sheet folder-actions" style={{ pointerEvents: armed ? undefined : "none" }}>
        <div className="sheet-grip" />
        <div className="sheet-head">
          <div className="row" style={{ gap: 12, minWidth: 0 }}>
            <span className="folder-icon" style={{ ["--h" as string]: hueOf(folder.key, folder.name) }}>
              <Icon name="folder" size={20} />
            </span>
            <div style={{ minWidth: 0 }}>
              <h2 className="ellipsis">{folder.name}</h2>
              <div className="muted small ellipsis">
                {folder.path}
                {folder.parts.length > 1 ? ` · ${folder.parts.length} Konten` : ""}
              </div>
            </div>
          </div>
          <button className="icon-btn" onClick={onClose} aria-label="Schliessen">
            <Icon name="x" />
          </button>
        </div>
        <div className="sheet-body stack">
          <div className="swatches" role="radiogroup" aria-label="Ordnerfarbe">
            <button className={`swatch auto ${current === null ? "on" : ""}`} onClick={() => color(null)} aria-label="Standardfarbe (aus dem Namen)" title="Standard: feste Farbe aus dem Ordnernamen">
              <Icon name="x" size={14} />
            </button>
            {FOLDER_HUES.map((h) => (
              <button
                key={h}
                className={`swatch ${current === h ? "on" : ""}`}
                style={{ ["--h" as string]: h }}
                onClick={() => color(h)}
                aria-label={`Farbe ${h}`}
              />
            ))}
          </div>
          <div className="action-list">
            <button className="action" onClick={onOpen}>
              <Icon name="chevronRight" size={18} /> Öffnen
            </button>
            <button className="action" onClick={() => setTagging(true)}>
              <Icon name="tag" size={18} /> Tags & Merkzeichen
              {folderTagCount > 0 && <span className="faint small" style={{ marginLeft: "auto" }}>{folderTagCount}</span>}
            </button>
            {/* KI-SUCHE */}
            {ai && (
              <button className="action" onClick={() => setAiOpen(true)}>
                <Icon name="sparkles" size={18} /> KI: Name & passende Fotos
              </button>
            )}
            {!protectedFolder && (
              <>
                <button className="action" onClick={rename} disabled={busy}>
                  <Icon name="pencil" size={18} /> Umbenennen
                </button>
                <button className="action" onClick={() => setPicking(true)} disabled={busy}>
                  <Icon name="move" size={18} /> Verschieben
                </button>
              </>
            )}
            <button className="action" onClick={onZip}>
              <Icon name="download" size={18} /> Als ZIP sichern
            </button>
            <button className="action" onClick={() => setOfflineOpen(true)}>
              <Icon name="cloud" size={18} /> Offline verfügbar
              {isOfflineFolder(folder.key) && <span className="faint small" style={{ marginLeft: "auto" }}>aktiv</span>}
            </button>
            {!protectedFolder && (
              <button className="action danger" onClick={onDelete} disabled={busy}>
                <Icon name="trash" size={18} /> Löschen
              </button>
            )}
          </div>
          {busy && <div className="spinner" style={{ alignSelf: "center" }} />}
        </div>
      </div>
    </>
  );
}
