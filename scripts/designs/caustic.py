# Lichtnetz (Kaustik) für den Boden des Pool-Designs – physikalisch berechnet und nahtlos kachelbar.
# Senkrechtes Licht fällt durch eine wellige Wasseroberfläche (Summe periodischer Wellen), wird an jeder Stelle
# je nach Neigung abgelenkt und auf dem Boden gesammelt: wo sich die Strahlen bündeln, entstehen die hellen Linien.
# Ergebnis: pool_caustic.png (weiss, Helligkeit im Alphakanal, 16 Stufen als Palette → klein).
# Aufruf (einmalig, braucht numpy und Pillow): python3 scripts/designs/caustic.py
import pathlib

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).with_name("pool_caustic.png")


def caustic(seed=3, n=256, sub=6, waves=40, strength=0.045, kmax=7):
    rng = np.random.default_rng(seed)
    m = n * sub
    y, x = np.mgrid[0:m, 0:m] / m
    gx = np.zeros((m, m))
    gy = np.zeros((m, m))
    for _ in range(waves):
        while True:  # ganzzahlige Wellenvektoren → die Oberfläche (und damit das Netz) kachelt nahtlos
            kx, ky = rng.integers(-kmax, kmax + 1, 2)
            k = np.hypot(kx, ky)
            if 2 <= k <= kmax:
                break
        amp = rng.uniform(0.5, 1) / k**1.6
        c = np.cos(2 * np.pi * (kx * x + ky * y) + rng.uniform(0, 2 * np.pi)) * amp * 2 * np.pi
        gx += c * kx
        gy += c * ky
    # Ablenkung proportional zur Neigung, Treffer auf dem Boden zählen
    bx = (x + strength * gx / 10) % 1
    by = (y + strength * gy / 10) % 1
    hits, _, _ = np.histogram2d(by.ravel(), bx.ravel(), bins=n, range=[[0, 1], [0, 1]])
    hits /= hits.mean()
    # leicht weichzeichnen (periodisch)
    hits = (hits + np.roll(hits, 1, 0) + np.roll(hits, -1, 0) + np.roll(hits, 1, 1) + np.roll(hits, -1, 1)) / 5
    return np.clip((hits - 0.5) / 2.2, 0, 1)


if __name__ == "__main__":
    levels = 16
    idx = np.round(caustic() * (levels - 1)).astype(np.uint8)
    img = Image.fromarray(idx, "P")
    img.putpalette([236, 255, 248] * levels)
    alpha = bytes(round(i / (levels - 1) * 255) for i in range(levels))
    img.save(OUT, "PNG", optimize=True, transparency=alpha)
    print(OUT, OUT.stat().st_size, "Bytes")
