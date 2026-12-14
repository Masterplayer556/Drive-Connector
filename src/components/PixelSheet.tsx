// „Nicht sicher gleich“: die Stellen, an denen sich zwei Fotos am meisten unterscheiden, vergrössert
// nebeneinander. Mit dem Auge entscheiden – gleich (darf weg) oder verschieden (bleibt, raus aus der Gruppe).
import { useEffect, useMemo, useState } from "react";
import { reps, type PairStatus } from "../lib/lookVerify";
import { pairCrops, pairPreviews } from "../lib/pixelRun";
import type { Spot } from "../lib/pixelVerify";
import type { Item } from "../lib/types";
import Icon from "./Icon";

type Shots = { kind: "spots"; urls: [string, string][] } | { kind: "whole"; urls: [string, string] } | { kind: "error" };

function Pair({
  refItem,
  other,
  spots,
  decided,
  onDecide,
  onView,
}: {
  refItem: Item;
  other: Item;
  spots: Spot[];
  decided?: boolean;
  onDecide: (same: boolean) => void;
  onView: (it: Item) => void;
}) {
  const [shots, setShots] = useState<Shots | null>(null);
  useEffect(() => {
    let alive = true;
    const made: string[] = [];
    const url = (b: Blob) => {
      const u = URL.createObjectURL(b);
      made.push(u);
      return u;
    };
    (async () => {
      try {
        if (spots.length) {
          const crops = await pairCrops(refItem, other, spots);
          if (alive) setShots({ kind: "spots", urls: crops.map(([a, b]) => [url(a), url(b)]) });
        } else {
          const [a, b] = await pairPreviews(refItem, other);
          if (alive) setShots({ kind: "whole", urls: [url(a), url(b)] });
        }
      } catch {
        if (alive) setShots({ kind: "error" });
      }
    })();
    return () => {
      alive = false;
      made.forEach((u) => URL.revokeObjectURL(u));
    };
  }, [refItem, other, spots]);

  const heads = (
    <div className="pixel-heads small">
      <button className="link" onClick={() => onView(refItem)}>
        Bestes <Icon name="eye" size={13} />
      </button>
      <button className="link" onClick={() => onView(other)}>
        {other.name} <Icon name="eye" size={13} />
      </button>
    </div>
  );

  return (
    <section className="card stack pixel-pair" style={{ gap: 10 }}>
      {heads}
      {!shots ? (
        <div className="row small muted" style={{ gap: 8 }}>
          <span className="spinner" /> Stellen werden geladen …
        </div>
      ) : shots.kind === "error" ? (
        <p className="small muted" style={{ margin: 0 }}>
          Die Fotos liessen sich nicht laden – mit dem Auge oben gross vergleichen.
        </p>
      ) : shots.kind === "whole" ? (
        <>
          <p className="small muted" style={{ margin: 0 }}>
            Unterschied über das ganze Bild (z. B. Helligkeit, Farbe oder leicht verschoben):
          </p>
          <div className="pixel-crops whole">
            <img src={shots.urls[0]} alt="Bestes" />
            <img src={shots.urls[1]} alt="Kopie" />
          </div>
        </>
      ) : (
        <>
          <p className="small muted" style={{ margin: 0 }}>
            {shots.urls.length === 1 ? "Die Stelle" : `Die ${shots.urls.length} Stellen`} mit dem grössten Unterschied, vergrössert (links das
            beste, rechts die Kopie):
          </p>
          {shots.urls.map(([a, b], i) => (
            <div key={i} className="pixel-crops">
              <img src={a} alt={`Stelle ${i + 1}, bestes`} />
              <img src={b} alt={`Stelle ${i + 1}, Kopie`} />
            </div>
          ))}
        </>
      )}
      {decided === undefined ? (
        <div className="row" style={{ gap: 8 }}>
          <button className="btn small block" onClick={() => onDecide(false)}>
            Verschieden – behalten
          </button>
          <button className="btn small block danger" onClick={() => onDecide(true)}>
            Gleich – Kopie darf weg
          </button>
        </div>
      ) : (
        <span className="small muted">
          {decided ? "✓ Als gleich markiert – die Kopie ist zum Löschen vorausgewählt." : "Als verschieden markiert – beide bleiben."}
        </span>
      )}
    </section>
  );
}

export default function PixelSheet({
  group,
  status,
  spots,
  onDecide,
  onView,
  onClose,
}: {
  group: { items: Item[] };
  status: Record<string, PairStatus>;
  spots: (refMd5: string, otherMd5: string) => Spot[];
  onDecide: (refMd5: string, otherMd5: string, same: boolean) => void;
  onView: (it: Item) => void;
  onClose: () => void;
}) {
  // Beim Öffnen festhalten, welche Paare zu vergleichen sind (die Gruppe ändert sich mit jedem Entscheid)
  const [pairs] = useState(() => {
    const [ref, ...rest] = reps(group.items);
    return rest.filter((o) => status[o.md5!] === "unsure").map((o) => ({ ref, other: o, spots: spots(ref.md5!, o.md5!) }));
  });
  const [decided, setDecided] = useState<Record<string, boolean>>({});
  const left = useMemo(() => pairs.filter((p) => decided[p.other.md5!] === undefined).length, [pairs, decided]);

  return (
    <>
      <div className="sheet-backdrop" onClick={onClose} />
      <div className="sheet" role="dialog" aria-label="Unterschied ansehen">
        <div className="sheet-grip" />
        <div className="sheet-head">
          <div style={{ minWidth: 0 }}>
            <div className="muted small">{left ? `${left} noch zu entscheiden` : "Alles entschieden"}</div>
            <h2>Unterschied ansehen</h2>
          </div>
          <button className="icon-btn" onClick={onClose} aria-label="Schliessen">
            <Icon name="x" />
          </button>
        </div>
        <div className="sheet-body">
          <p className="small muted" style={{ margin: 0 }}>
            Diese Fotos sind sich sehr ähnlich, aber beim Vergleich Bildpunkt für Bildpunkt nicht sicher gleich – z. B. weil eine Kopie stark
            komprimiert ist oder sich an einer kleinen Stelle etwas unterscheidet. Schau dir die markierten Stellen an.
          </p>
          {pairs.map((p) => (
            <Pair
              key={p.other.md5}
              refItem={p.ref}
              other={p.other}
              spots={p.spots}
              decided={decided[p.other.md5!]}
              onView={onView}
              onDecide={(same) => {
                setDecided((d) => ({ ...d, [p.other.md5!]: same }));
                onDecide(p.ref.md5!, p.other.md5!, same);
              }}
            />
          ))}
          {pairs.length === 0 && <p className="small muted">Nichts mehr zu vergleichen.</p>}
          <button className="btn primary block" onClick={onClose}>
            Fertig
          </button>
        </div>
      </div>
    </>
  );
}
