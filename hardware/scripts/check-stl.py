"""Controllo di un STL: volume, ingombri, chiusura, pezzi separati.

Serve a verificare quello che si manda a JLC3DP: il file deve essere un solido
chiuso (ogni lato condiviso da due triangoli) e possibilmente un pezzo solo.
"""

import struct
import sys
from collections import defaultdict


def load(path):
    with open(path, "rb") as f:
        blob = f.read()
    if len(blob) > 84:
        n = struct.unpack("<I", blob[80:84])[0]
        if len(blob) == 84 + 50 * n:
            tris = []
            for i in range(n):
                vals = struct.unpack("<12fH", blob[84 + 50 * i:134 + 50 * i])
                tris.append((vals[3:6], vals[6:9], vals[9:12]))
            return tris
    tris = []
    cur = []
    for line in blob.decode("ascii", "ignore").splitlines():
        parts = line.split()
        if parts[:1] == ["vertex"]:
            cur.append(tuple(float(v) for v in parts[1:4]))
            if len(cur) == 3:
                tris.append(tuple(cur))
                cur = []
    return tris


def main(path):
    tris = load(path)
    edges = defaultdict(int)
    verts = {}
    for a, b, c in tris:
        for p in (a, b, c):
            verts.setdefault(tuple(round(v, 4) for v in p), len(verts))
        for p, q in ((a, b), (b, c), (c, a)):
            k = tuple(sorted((tuple(round(v, 4) for v in p), tuple(round(v, 4) for v in q))))
            edges[k] += 1

    vol = 0.0
    for a, b, c in tris:
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1])
                - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0

    xs = [p[0] for t in tris for p in t]
    ys = [p[1] for t in tris for p in t]
    zs = [p[2] for t in tris for p in t]

    bad = [e for e, k in edges.items() if k != 2]

    # pezzi separati: unione dei vertici per lato
    parent = list(range(len(verts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for e in edges:
        i, j = find(verts[e[0]]), find(verts[e[1]])
        if i != j:
            parent[i] = j
    parts = len({find(i) for i in range(len(verts))})

    print(f"{path}")
    print(f"  triangoli      {len(tris)}")
    print(f"  vertici        {len(verts)}")
    print(f"  bbox mm        {max(xs) - min(xs):.2f} x {max(ys) - min(ys):.2f} x {max(zs) - min(zs):.2f}")
    print(f"  min            {min(xs):.2f} {min(ys):.2f} {min(zs):.2f}")
    print(f"  volume         {abs(vol) / 1000:.2f} cm3")
    print(f"  lati aperti    {len(bad)}")
    print(f"  pezzi          {parts}")
    if bad:
        print("  PRIMO LATO NON CONDIVISO", bad[0])


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
