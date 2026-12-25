"""Zerlegt STL-Teile in Laser-Schichten (Schnitt in Schichtmitte) -> JSON fuer h0_modelle.py.
Aufruf: python3 stl_zu_laser.py ausgabe.json name=datei.stl ..."""
import sys, json, numpy as np, trimesh
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union
def schnitt(m, z):
    s = m.section([0, 0, 1], [0, 0, z])
    if s is None: return Polygon()
    g = Polygon()
    for d in s.discrete:
        if len(d) < 4: continue
        p = Polygon(d[:, :2]).buffer(0)
        g = g.symmetric_difference(p)
    return g.buffer(0)
def zerlege(pfad, dicken=(1.5, 3.0), glaetten=True):
    m = trimesh.load(pfad)
    teile = [m]   # ganze Datei schichten (auch mehrere Koerper auf gleicher Hoehe)
    out = {}
    for T in dicken:
        koerper = []
        for k in teile:
            z0, z1 = k.bounds[0][2], k.bounds[1][2]; h = z1 - z0
            n = max(1, int(round(h / T + 0.01)))
            lagen = []
            for i in range(n):
                za, zb = z0 + h * i / n, z0 + h * (i + 1) / n
                # Material, das in mind. der Haelfte der Schicht vorhanden ist: Schnitt bei 1/3 und 2/3, vereinigt
                g = unary_union([schnitt(k, za + (zb - za) * f) for f in (0.3, 0.7)])
                g = g.simplify(0.02).buffer(0)
                if glaetten:
                    g = g.buffer(-0.25).buffer(0.25)     # Splitter < 0,5 mm entfernen (nicht laserbar)
                    g = unary_union([q for q in getattr(g, "geoms", [g]) if q.area >= 15.0])   # lose Kleinstteile weg
                if g.area > 0.5: lagen.append(mapping(g))
            koerper.append(dict(z0=float(z0), h=float(h), lagen=lagen))
        out[str(T)] = koerper
    return out
if __name__ == "__main__":
    daten = {}
    for a in sys.argv[2:]:
        name, pfad = a.split("=", 1)
        daten[name] = zerlege(pfad, glaetten=not name.startswith("arm"))
    json.dump(daten, open(sys.argv[1], "w"))
    for n, d in daten.items():
        print(n, {T: [len(k["lagen"]) for k in v] for T, v in d.items()})
