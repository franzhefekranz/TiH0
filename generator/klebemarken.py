# TiH0 - Laserschnitt-Modelle in H0
# Copyright (c) 2026 Taxis Instruments
"""Klebemarken: wo Fensterrahmen, Tueren, Tore, Schilder, Markisen, Vordaecher ... auf eine Wand kommen.

Aus der Einbaulage (pose) jedes Anbauteils wird seine Auflageflaeche auf der Wand bestimmt und als Umriss
im Teil-Koordinatensystem der Wand gespeichert (wand.marken = [[(x, y), ...], ...]).
Teile, die flach auf der Wand liegen, ergeben ihren Umriss; Teile, die quer stehen (Konsolen, Markisen),
ergeben die Linie, an der sie die Wand beruehren.
"""
import math, re

from shapely.geometry import Polygon, LineString, MultiPoint
from shapely.ops import unary_union

import h0lib

ANBAU = re.compile(r"Fensterrahmen|Fenster\b|Tuer|Tor\b|Tor \d|Rolltor|Holztor|Schild|Markise|Vordach(?!stuetze)|"
                   r"Konsole|Plakat|Ablage|Balkon|Gesims|Fensterladen|Laden \d|Uhr|Wappen|Briefkasten")
WAND = re.compile(r"Traufwand|Giebel|Seitenwand|Wandfeld|Rueckwand|Frontwand|Stirnwand|Laengswand")
TOL = 0.6                                  # mm Abstand zur Wandflaeche, der noch als "liegt auf" gilt


def _affin(f, b):
    p0, px, py = f(0, 0), f(1, 0), f(0, 1)
    ex = [px[i] - p0[i] for i in range(3)]; ey = [py[i] - p0[i] for i in range(3)]
    for x, y in ((b[0], b[1]), (b[2], b[3]), (b[0], b[3]), (b[2], b[1])):
        q = f(x, y); r = [p0[i] + x * ex[i] + y * ey[i] for i in range(3)]
        if max(abs(q[i] - r[i]) for i in range(3)) > 1e-3: return None
    return p0, ex, ey


def _rahmen(t):
    """Lokales Koordinatensystem eines Teils: p0, ex, ey, ez (Einheitsnormale), z-Bereich der Platte."""
    if t.pose is None: return None
    a = _affin(t.pose, t.outer.bounds)
    if a is None: return None
    p0, ex, ey = a
    ez = [ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0]]
    n = math.sqrt(sum(c * c for c in ez))
    if n < 1e-9: return None
    ez = [c / n for c in ez]
    T = h0lib.dicke(t)
    if t.aussen is not None:
        au = tuple(t.aussen) + ((0.0,) if len(t.aussen) == 2 else ())
        d = T if au[2] > 0.3 else -T
        if sum(ez[i] * au[i] for i in range(3)) < 0: d = -d
        z = (min(0.0, d), max(0.0, d))
    else:
        z = (-T / 2, T / 2)
    return p0, ex, ey, ez, z


def _loese(r, w):
    """Weltpunkt w -> (a, b, c) im Rahmen r (ex, ey nicht unbedingt orthogonal)."""
    p0, ex, ey, ez, _ = r
    v = [w[i] - p0[i] for i in range(3)]
    # 3x3-Gleichungssystem [ex ey ez] * (a, b, c) = v  (Cramer)
    m = [[ex[0], ey[0], ez[0]], [ex[1], ey[1], ez[1]], [ex[2], ey[2], ez[2]]]
    def det(q):
        return (q[0][0] * (q[1][1] * q[2][2] - q[1][2] * q[2][1]) - q[0][1] * (q[1][0] * q[2][2] - q[1][2] * q[2][0])
                + q[0][2] * (q[1][0] * q[2][1] - q[1][1] * q[2][0]))
    D = det(m)
    if abs(D) < 1e-12: return None
    erg = []
    for k in range(3):
        q = [row[:] for row in m]
        for i in range(3): q[i][k] = v[i]
        erg.append(det(q) / D)
    return erg


def _welt(r, a, b, c):
    p0, ex, ey, ez, _ = r
    return [p0[i] + a * ex[i] + b * ey[i] + c * ez[i] for i in range(3)]


def _randpunkte(g, schritt=1.0):
    pts = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon": continue
        ring = list(p.exterior.coords)
        for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / schritt))
            pts += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return pts


def berechne(teile):
    """Setzt wand.marken fuer alle Waende; liefert die Anzahl der Marken."""
    waende = []
    for w in teile:
        if WAND.search(w.name) and not getattr(w, "nur3d", False):
            r = _rahmen(w)
            if r: waende.append((w, r, getattr(w, "outer0", w.outer).buffer(0.5)))
    for w, _, _ in waende: w.marken = []
    if not waende: return 0
    n = 0
    for t in teile:
        if not ANBAU.search(t.name) or WAND.search(t.name) or getattr(t, "nur3d", False): continue
        rt = _rahmen(t)
        if rt is None: continue
        g = getattr(t, "outer0", t.outer)
        rand = _randpunkte(g)
        if len(rand) < 3: continue
        haus = t.name.split(" - ", 1)[0] if " - " in t.name else None
        for w, rw, wform in waende:
            if haus and " - " in w.name and w.name.split(" - ", 1)[0] != haus: continue
            zlo, zhi = rw[4]
            for zt in rt[4]:                         # beide Flaechen des Anbauteils
                lok = []
                for x, y in rand:
                    q = _loese(rw, _welt(rt, x, y, zt))
                    if q is None: continue
                    if min(abs(q[2] - zlo), abs(q[2] - zhi)) < TOL: lok.append((q[0], q[1]))
                if len(lok) < 2: continue
                if len(lok) >= 0.9 * len(rand):      # liegt flach auf: echter Umriss
                    try:
                        fp = Polygon(lok).buffer(0)
                    except Exception:
                        fp = MultiPoint(lok).convex_hull
                else:                                # steht quer: Beruehrlinie
                    fp = MultiPoint(lok).convex_hull
                if fp.is_empty: continue
                if fp.geom_type == "Polygon" and fp.area > 1.0:
                    if fp.intersection(wform).area < 0.8 * fp.area: continue
                    linien = [list(p.exterior.coords) for p in getattr(fp, "geoms", [fp]) if p.geom_type == "Polygon"]
                    if fp.area < 3 * fp.length:      # sehr schmal (Kante einer quer stehenden Platte): Mittellinie
                        mr = fp.minimum_rotated_rectangle
                        c = list(mr.exterior.coords)
                        e1, e2 = (c[0], c[1]), (c[1], c[2])
                        lang = e1 if math.dist(*e1) >= math.dist(*e2) else e2
                        kurz = e2 if lang is e1 else e1
                        dx, dy = (kurz[1][0] - kurz[0][0]) / 2, (kurz[1][1] - kurz[0][1]) / 2
                        linien = [[(lang[0][0] + dx, lang[0][1] + dy), (lang[1][0] + dx, lang[1][1] + dy)]]
                elif fp.length > 2.0:
                    ln = fp if fp.geom_type == "LineString" else fp.boundary
                    if ln.intersection(wform).length < 0.8 * ln.length: continue
                    linien = [list(ln.coords)] if ln.geom_type == "LineString" else []
                else:
                    continue
                linien = [l for l in linien if len(l) >= 2]
                if linien:
                    w.marken += linien; n += 1
                    break
    return n
