// Sortieren-Knopf (Regel 12): angetippte Fotos ab der höchsten Zahl im Ordner neu nummerieren.
// Fotos, die sonst zwischen den Nummern stünden – den neuen und den schon vorhandenen (z. B. „9MDID_JJD.png“
// zwischen 9.png und 10.png) –, bekommen „Foto_“ vorne dran und rutschen damit hinter alle Zahlen (Regel 16).
import { isInTheWay, numberRange, outOfTheWayName } from "../../supabase/functions/_shared/aufzaehlung";
import { maxNumber, splitExt } from "./naming";

export interface SortRename {
  id: string;
  from: string;
  to: string;
  /** nummer = angetippt und nummeriert, dazwischen = lag zwischen den neuen Nummern */
  reason: "nummer" | "dazwischen";
}

/**
 * @param ordered angetippte Fotos in der gewünschten Reihenfolge (nur diese werden nummeriert)
 * @param others alle übrigen Fotos im Ordner (auch markierte, aber nicht angetippte) – behalten ihren Namen,
 *               ausser sie stehen zwischen den Nummern (vorhandenen oder neuen)
 */
export function planSort(
  ordered: { id: string; name: string }[],
  others: { id: string; name: string }[],
): SortRename[] {
  if (!ordered.length) return [];
  const start = maxNumber(others.map((o) => o.name)) + 1;
  const numbered: SortRename[] = ordered.map((f, i) => ({
    id: f.id,
    from: f.name,
    to: `${start + i}${splitExt(f.name).ext}`,
    reason: "nummer",
  }));

  // Bereich der Aufzählung danach: vorhandene Zahlen im Ordner und die neuen Nummern
  const range = numberRange([...others.map((o) => o.name), ...numbered.map((n) => n.to)]);
  const taken = new Set([...others.map((o) => o.name), ...numbered.map((n) => n.to)].map((n) => n.toLowerCase()));
  const between: SortRename[] = others
    .filter((o) => isInTheWay(o.name, range))
    .map((o) => ({ id: o.id, from: o.name, to: outOfTheWayName(o.name, taken), reason: "dazwischen" }));
  return [...numbered, ...between];
}
