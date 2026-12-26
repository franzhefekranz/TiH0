# -*- coding: utf-8 -*-
"""Achsen fuer drehende Teile: bohrt automatisch alle Platten, die eine Achse kreuzt,
setzt Stellringe aus Restholz und zeichnet die Achse (Messing-/Stahlstab) in der 3D-Ansicht.

  achse(teile, "Windrad Rotorwelle", P, richtung, laenge, d=3.0, fest=("Rotor", "Nabe"))

  P, richtung, laenge : Anfangspunkt, Richtung und Laenge der Achse (mm, Weltkoordinaten)
  d                   : Stabdurchmesser (3 mm Stahl-/Messingstab, 2 mm oder 1 mm Messingdraht)
  fest                : Teile (Namensteile), in denen der Stab festsitzt (Bohrung = d, einkleben);
                        alle anderen gekreuzten Platten sind Lager (Bohrung = d + SPIEL)
  stellringe          : Abstaende ab P, an denen ein Stellring (Scheibe mit Bohrung d) sitzt
"""
import math
from shapely.geometry import Point, box
import h0lib
from h0lib import Teil
import zinken

SPIEL = 0.25           # Lagerspiel (Bohrung = d + SPIEL); Laserfuge macht das Loch noch ~0,1 mm groesser
STUECKLISTE = []       # (Modell/Achse, d, Laenge) fuer README/Konsole

def _dot(a, b): return sum(a[i] * b[i] for i in range(3))
def _norm(a):
    l = math.sqrt(_dot(a, a)); return [x / l for x in a]

def _quer(r):
    """Zwei Einheitsvektoren senkrecht zu r."""
    h = (0, 0, 1) if abs(r[2]) < 0.9 else (1, 0, 0)
    a = _norm([r[1] * h[2] - r[2] * h[1], r[2] * h[0] - r[0] * h[2], r[0] * h[1] - r[1] * h[0]])
    b = [r[1] * a[2] - r[2] * a[1], r[2] * a[0] - r[0] * a[2], r[0] * a[1] - r[1] * a[0]]
    return a, b

def stab3d(name, P0, P1, r, n=12):
    """Nur 3D: Stab von P0 nach P1 (FreeCAD: echter Zylinder ueber den rolle-Marker)."""
    ax = _norm([P1[i] - P0[i] for i in range(3)]); a, b = _quer(ax); out = []
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        Q = lambda t, P: [P[k] + r * (math.cos(t) * a[k] + math.sin(t) * b[k]) for k in range(3)]
        B0, B1, T0, T1 = Q(t0, P0), Q(t1, P0), Q(t0, P1), Q(t1, P1)
        f = lambda u, v, B0=B0, B1=B1, T0=T0, T1=T1: tuple((B0[k] + (B1[k] - B0[k]) * u) * (1 - v) + (T0[k] + (T1[k] - T0[k]) * u) * v for k in range(3))
        tm = (t0 + t1) / 2
        t = Teil(f"{name} 3D {i}", box(0, 0, 1, 1)); t.pose = f; t.nur3d = True; t.mat = "metall"
        t.aussen = tuple(math.cos(tm) * a[k] + math.sin(tm) * b[k] for k in range(3)); out.append(t)
    out[0].rolle = (tuple(P0), tuple(P1), r)
    return out

def _scheibe_pose(P, r):
    a, b = _quer(r)
    return lambda x, y, P=P, a=a, b=b: tuple(P[k] + x * a[k] + y * b[k] for k in range(3)), tuple(r)

def achse(teile, name, P, richtung, laenge, d=3.0, fest=(), stellringe=(), ring_r=None, melden=True, ohne=()):
    r = _norm(richtung); P1 = [P[k] + laenge * r[k] for k in range(3)]
    gebohrt = []; platten = []
    for t in teile:
        if getattr(t, "nur3d", False) or t.pose is None: continue
        if any(o in t.name for o in ohne): continue
        try: R = zinken.Rahmen(t)
        except Exception: continue
        if abs(_dot(R.ez, r)) < 0.85: continue                 # Platte nicht quer zur Achse
        # Schnittpunkt der Achse mit der Plattenmitte
        wm = (R.lo + R.hi) / 2
        Q0 = R.welt(0, 0, wm)
        s = _dot([Q0[k] - P[k] for k in range(3)], R.ez) / _dot(r, R.ez)
        if s < -0.01 or s > laenge + 0.01: continue
        X = [P[k] + s * r[k] for k in range(3)]
        u, v, _ = R.lokal(X)
        if not t.outer.buffer(-0.3).contains(Point(u, v)): continue
        dd = d if any(f in t.name for f in fest) else d + SPIEL
        neu = Point(u, v).buffer(dd / 2, 32)
        alt = [h for h in t.holes if h.contains(Point(u, v)) and h.area < math.pi * (d / 2 + 3) ** 2]
        t.holes = [h for h in t.holes if h not in alt] + [neu]
        rest = t.outer.difference(neu)
        steg = t.outer.exterior.distance(Point(u, v)) - dd / 2
        if steg < 0.8 and melden: print(f"  WARNUNG {name}: nur {steg:.1f} mm Steg um die Bohrung in {t.name}")
        gebohrt.append((t.name, dd))
        sl = [_dot([R.welt(0, 0, w_)[k] - P[k] for k in range(3)], R.ez) / _dot(r, R.ez) for w_ in (R.lo, R.hi)]
        platten.append((min(sl), max(sl)))
    teile += stab3d(f"{name} - Achse", P, P1, d / 2)
    rr = ring_r or d / 2 + 2.5
    for i, s in enumerate(stellringe, 1):
        X = [P[k] + s * r[k] for k in range(3)]
        t = Teil(f"{name} - Stellring {i}", Point(0, 0).buffer(rr, 32), [Point(0, 0).buffer(d / 2, 32)])
        t.pose, t.aussen = _scheibe_pose(X, r)
        try:                                           # Ring nicht in eine gebohrte Platte schieben
            Rr = zinken.Rahmen(t); k_ = _dot(Rr.ez, r)
            a0, a1 = sorted((s + Rr.lo * k_, s + Rr.hi * k_))
            for _ in range(6):                         # wiederholen, falls der Ring in die naechste Platte rutscht
                frei = True
                for p0, p1 in sorted(platten):
                    if a0 < p1 - 0.02 and a1 > p0 + 0.02:
                        ds = (p1 + 0.05 - a0) if (a0 + a1) / 2 >= (p0 + p1) / 2 else (p0 - 0.05 - a1)
                        s += ds; a0 += ds; a1 += ds; frei = False
                X = [P[k] + s * r[k] for k in range(3)]
                t.pose, t.aussen = _scheibe_pose(X, r)
                if frei: break
        except Exception:
            pass
        teile.append(t)
    STUECKLISTE.append((name, d, round(laenge, 1)))
    if melden:
        print(f"  Achse {name}: d={d} L={laenge:.0f} mm, gebohrt: " + ", ".join(f"{n} ({dd:.2f})" for n, dd in gebohrt))
    return gebohrt
