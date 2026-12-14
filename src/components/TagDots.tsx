// Merkzeichen und Tag-Zeichen auf Vorschaubildern und Ordnerzeilen (klein, gehört zum Start der App).
import { markerColor, tagsOf } from "../lib/tags";
import type { Item } from "../lib/types";
import Icon from "./Icon";

/** Kleine Punkte (Merkzeichen) und ein Tag-Zeichen (andere Tags) auf dem Vorschaubild. */
export function TagDots({ item }: { item: Item }) {
  const tags = tagsOf(item);
  if (!tags.length) return null;
  const colors = tags.map(markerColor).filter((c): c is string => !!c);
  const plain = tags.length - colors.length;
  return (
    <span className="tag-dots" aria-label={`Tags: ${tags.join(", ")}`}>
      {colors.slice(0, 4).map((c) => (
        <i key={c} style={{ background: c }} />
      ))}
      {plain > 0 && <Icon name="tag" size={11} />}
    </span>
  );
}

/** Merkzeichen und Tag-Zeichen eines Ordners (über alle Konten-Teile), in der Ordnerzeile. */
export function FolderTagDots({ parts }: { parts: Item[] }) {
  const tags = [...new Map(parts.flatMap(tagsOf).map((t) => [t.toLowerCase(), t])).values()];
  if (!tags.length) return null;
  const colors = tags.map(markerColor).filter((c): c is string => !!c);
  const plain = tags.length - colors.length;
  return (
    <span className="tag-dots inline" aria-label={`Tags: ${tags.join(", ")}`}>
      {colors.slice(0, 4).map((c) => (
        <i key={c} style={{ background: c }} />
      ))}
      {plain > 0 && <Icon name="tag" size={11} />}
    </span>
  );
}
