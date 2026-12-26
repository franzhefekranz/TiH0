"""Faltnetze fuer die Karton-Fertigung (dritte Kategorie neben 1,5 mm und 3 mm).

Statt jedes Teil einzeln mit Fingerzinken zu schneiden, werden Platten, die im Modell an einer Kante
zusammenstossen, zu zusammenhaengenden Netzen abgewickelt. An den Faltkanten entsteht eine Falzlinie
(Ebene FALZ: perforierter Schnitt oder Ritzlinie), auf Wunsch zusaetzlich eine Nut auf der Rueckseite
(Breite = Materialstaerke) fuer saubere 90-Grad-Kanten in dickem Karton. Kanten, die im Netz nicht
zusammenhaengen, bekommen Klebelaschen.

Ablauf:  panels() -> kanten() -> abwickeln() (Spannbaum, Ueberlappungspruefung, Aufteilen auf Plattengroesse)
         -> netz_teile() liefert Teil-Objekte fuer den normalen Export.
Taxis Instruments
"""
import math
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

import h0lib
from h0lib import Teil, FL, _wie
import zinken

AUSNAHMEN = ("Achse", "Welle", "Zahnrad", "Ritzel", "Kugellager", "Stellring", "Lager", "Fensterrahmen", "Tuer ",
             "Rolltor", "Holztor", "Tor ", "Schild", "Leuchte ", "signal ", "Boot ", "Gondel", "Rad", "Scheibe",
             "Seil", "Servo", "Leibung", "Feder", "Kufe", "Speiche", "Zinne")
MIN_KANTE = 8.0


def _norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


def _dot(a, b): return sum(x * y for x, y in zip(a, b))
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _sub(a, b): return tuple(x - y for x, y in zip(a, b))


class Panel:
    def __init__(self, t, R):
        self.t, self.R = t, R
        a = tuple(t.aussen) + ((0.0,) if len(t.aussen) == 2 else ())
        self.ow = R.hi if _dot(R.ez, a) > 0 else R.lo           # Aussenseite
        self.n_out = R.ez if self.ow == R.hi else tuple(-c for c in R.ez)
        c = t.outer.centroid
        self.c2 = (c.x, c.y)
        self.c3 = R.welt(c.x, c.y, (R.lo + R.hi) / 2)
        self.Q = R.welt(c.x, c.y, self.ow)
        self.h = _dot(self.n_out, self.Q)


def panels(teile):
    out = []
    for t in teile:
        if getattr(t, "nur3d", False) or t.pose is None or t.aussen is None: continue
        if h0lib.ist_3mm(t) or t.schnitt: continue
        if any(a in t.name for a in AUSNAHMEN): continue
        if t.outer.is_empty or t.outer.geom_type != "Polygon" or t.outer.area < 60: continue
        try: out.append(Panel(t, zinken.Rahmen(t)))
        except Exception: continue
    return out


def _schnittgerade(A, B):
    d = _cross(A.n_out, B.n_out)
    if math.sqrt(_dot(d, d)) < 0.17: return None             # fast parallel (< ~10 Grad)
    d = _norm(d)
    n1, n2, h1, h2 = A.n_out, B.n_out, A.h, B.h
    n11, n22, n12 = _dot(n1, n1), _dot(n2, n2), _dot(n1, n2)
    det = n11 * n22 - n12 * n12
    c1, c2 = (h1 * n22 - h2 * n12) / det, (h2 * n11 - h1 * n12) / det
    P0 = tuple(c1 * n1[i] + c2 * n2[i] for i in range(3))
    return P0, d


def _kante_in(P, P0, d, tol):
    """Randabschnitt der Platte P parallel zur Geraden (P0, d) in Abstand <= tol.
       Liefert (t0, t1, Abstand) mit t = Parameter entlang d, Abstand > 0 = innen."""
    R = P.R
    a = R.lokal(P0)[:2]; b = R.lokal(tuple(P0[i] + 100 * d[i] for i in range(3)))[:2]
    ux, uy = (b[0] - a[0]) / 100, (b[1] - a[1]) / 100          # Richtung im Plattensystem (Laenge ~1)
    nx, ny = -uy, ux
    if (P.c2[0] - a[0]) * nx + (P.c2[1] - a[1]) * ny < 0: nx, ny = -nx, -ny   # Normale zeigt ins Innere
    ring = list(P.t.outer.exterior.coords)
    ts, ds = [], []
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        sx, sy = x1 - x0, y1 - y0; L = math.hypot(sx, sy)
        if L < 0.8 or abs(sx * uy - sy * ux) / L > 0.06: continue   # nicht parallel
        dist0 = (x0 - a[0]) * nx + (y0 - a[1]) * ny; dist1 = (x1 - a[0]) * nx + (y1 - a[1]) * ny
        if max(abs(dist0), abs(dist1)) > tol: continue
        ts += [(x0 - a[0]) * ux + (y0 - a[1]) * uy, (x1 - a[0]) * ux + (y1 - a[1]) * uy]
        ds.append((dist0 + dist1) / 2 * L)
    if not ts: return None
    return min(ts), max(ts), sum(ds) / max(1e-9, sum(abs(t1 - t0) for t0, t1 in zip(ts[::2], ts[1::2]))), (a, (ux, uy), (nx, ny))


class Kante:
    pass


def kanten(ps):
    tol = h0lib.T + 0.35
    out = []
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            A, B = ps[i], ps[j]
            if math.dist(A.c3, B.c3) > (A.t.outer.length + B.t.outer.length) / 2: continue
            g = _schnittgerade(A, B)
            if g is None: continue
            P0, d = g
            ka = _kante_in(A, P0, d, tol); kb = _kante_in(B, P0, d, tol)
            if ka is None or kb is None: continue
            t0, t1 = max(ka[0], kb[0]), min(ka[1], kb[1])
            if t1 - t0 < MIN_KANTE: continue
            k = Kante()
            k.A, k.B, k.P0, k.d, k.t0, k.t1 = A, B, P0, d, t0, t1
            k.gap = {id(A): ka[2], id(B): kb[2]}
            k.lin = {id(A): ka[3], id(B): kb[3]}
            k.L = t1 - t0
            out.append(k)
    return out


def _punkt(k, P, t):
    a, u, _ = k.lin[id(P)]
    return (a[0] + u[0] * t, a[1] + u[1] * t)


def _streifen(k, P):
    """Bereich zwischen Plattenrand und Faltlinie (Platte bis zur Aussenkante verlaengern) bzw.
       Halbebene zum Abschneiden, falls die Platte ueber die Linie hinausragt."""
    a, u, n = k.lin[id(P)]
    p0, p1 = _punkt(k, P, k.t0), _punkt(k, P, k.t1)
    g = max(0.0, k.gap[id(P)]) + 0.05
    strip = Polygon([p0, p1, (p1[0] + n[0] * g, p1[1] + n[1] * g), (p0[0] + n[0] * g, p0[1] + n[1] * g)])
    R = 1e4
    half = Polygon([(a[0] - u[0] * R, a[1] - u[1] * R), (a[0] + u[0] * R, a[1] + u[1] * R),
                    (a[0] + u[0] * R + n[0] * R, a[1] + u[1] * R + n[1] * R), (a[0] - u[0] * R + n[0] * R, a[1] - u[1] * R + n[1] * R)])
    return strip, half


def _affin(M, pts):
    a, b, c, d, e, f = M
    return [(a * x + b * y + c, d * x + e * y + f) for x, y in pts]


def _mgeom(M, g):
    a, b, c, d, e, f = M
    return affinity.affine_transform(g, [a, b, d, e, c, f])


def _transform(q0, q1, s0, s1, spiegeln):
    """2D-Abbildung q0->s0, q1->s1 (Drehung, bei spiegeln mit Spiegelung)."""
    if spiegeln:
        q0, q1 = (q0[0], -q0[1]), (q1[0], -q1[1])
    aq = math.atan2(q1[1] - q0[1], q1[0] - q0[0]); as_ = math.atan2(s1[1] - s0[1], s1[0] - s0[0])
    r = as_ - aq; c, s = math.cos(r), math.sin(r)
    tx = s0[0] - (c * q0[0] - s * q0[1]); ty = s0[1] - (s * q0[0] + c * q0[1])
    if spiegeln:
        return (c, s, tx, s, -c, ty)        # erst y spiegeln, dann drehen
    return (c, -s, tx, s, c, ty)


class Netz:
    def __init__(self):
        self.glieder = []    # (Panel, M, oben_normal)
        self.falz = []       # [(p0, p1)] in Netzkoordinaten
        self.nut = []        # Polygone (Rueckseite, Netzkoordinaten)
        self.kanten = []     # benutzte Baumkanten
        self.laschen = []


def _umriss(P, M, baumkanten):
    g = P.t.outer
    for k in baumkanten:
        if k.A is P or k.B is P:
            strip, half = _streifen(k, P)
            g = g.union(strip).intersection(half)
    return _mgeom(M, g)


def abwickeln(ps, ks, maxw, maxh):
    """Spannbaeume ueber die Kanten (lange Kanten zuerst), ohne Ueberlappung im Netz."""
    nb = {id(p): [] for p in ps}
    for k in ks:
        nb[id(k.A)].append(k); nb[id(k.B)].append(k)
    frei = {id(p): p for p in ps}
    netze = []
    mitte = tuple(sum(p.c3[i] for p in ps) / max(1, len(ps)) for i in range(3)) if ps else (0, 0, 0)
    while frei:
        root = max(frei.values(), key=lambda p: p.t.outer.area)
        del frei[id(root)]
        N = Netz()
        # Oberseite des Netzes = Aussenseite des Modells (bei der Bodenplatte also unten)
        oben = root.n_out if _dot(root.n_out, _sub(root.c3, mitte)) >= 0 else tuple(-c for c in root.n_out)
        M = (1, 0, 0, 0, 1, 0) if _dot(oben, root.R.ez) > 0 else (-1, 0, 0, 0, 1, 0)
        N.glieder.append([root, M, oben])
        umr = {id(root): _umriss(root, M, [])}
        kand = sorted(nb[id(root)], key=lambda k: -k.L)
        while kand:
            k = kand.pop(0)
            if id(k.A) in frei and id(k.B) not in frei: P, C = k.B, k.A
            elif id(k.B) in frei and id(k.A) not in frei: P, C = k.A, k.B
            else: continue
            gl = next((g for g in N.glieder if g[0] is P), None)
            if gl is None: continue
            _, MP, obenP = gl
            # Oben-Normale des Kinds: zeigt zur Elternplatte wie die des Elternteils zum Kind
            sP = _dot(obenP, _sub(C.c3, P.Q))
            nC = C.n_out
            obenC = nC if (_dot(nC, _sub(P.c3, C.Q)) > 0) == (sP > 0) else tuple(-c for c in nC)
            spiegeln = not (_dot(obenC, C.R.ez) > 0)
            s0, s1 = _affin(MP, [_punkt(k, P, k.t0), _punkt(k, P, k.t1)])
            q0, q1 = _punkt(k, C, k.t0), _punkt(k, C, k.t1)
            MC = _transform(q0, q1, s0, s1, spiegeln)
            # Pruefen: Kind liegt auf der anderen Seite der Faltlinie als das Elternteil
            cP = _affin(MP, [P.c2])[0]; cC = _affin(MC, [C.c2])[0]
            seite = lambda p: (s1[0] - s0[0]) * (p[1] - s0[1]) - (s1[1] - s0[1]) * (p[0] - s0[0])
            if seite(cP) * seite(cC) > 0: continue                      # Faltung nicht abwickelbar
            uC = _umriss(C, MC, [k])
            uP = _umriss(P, MP, [kk for kk in N.kanten if kk.A is P or kk.B is P] + [k])   # Eltern an der Linie gekappt
            test = dict(umr); test[id(P)] = uP
            # Ueberlappung mit bereits gesetzten Platten (nur Flaeche > 0.5 mm2)
            if any(uC.intersection(u).area > 0.5 for u in test.values()): continue
            # Plattengroesse
            alle = unary_union(list(test.values()) + [uC])
            if not _passt(alle, maxw, maxh): continue
            del frei[id(C)]
            N.glieder.append([C, MC, obenC]); N.kanten.append(k)
            umr[id(C)] = uC
            umr[id(P)] = uP
            delta = math.acos(max(-1.0, min(1.0, abs(_dot(P.n_out, C.n_out)))))   # Faltwinkel (90 Grad bei Kastenecken)
            nut_kind = k.gap[id(C)] >= k.gap[id(P)]      # Nut an das stumpf stossende Teil
            ref = cC if nut_kind else cP
            N.falz.append((s0, s1, sP < 0, delta, ref))  # sP<0: Kind liegt unten -> Bergfalte, Nut hinten
            kand += sorted(nb[id(C)], key=lambda kk: -kk.L)
            kand.sort(key=lambda kk: -kk.L)
        N.umr = umr
        netze.append(N)
    return netze


def _passt(g, W, H):
    r = g.minimum_rotated_rectangle
    if r.geom_type != "Polygon": return True
    c = list(r.exterior.coords)
    a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    lo, hi = min(a, b), max(a, b)
    return (hi <= max(W, H) and lo <= min(W, H))


def _lasche(p0, p1, n, tiefe=5.0):
    L = math.dist(p0, p1)
    if L < 6: return None
    tiefe = min(tiefe, L / 3); e = min(tiefe, L / 4)
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    a = (p0[0] + ux * 0.6, p0[1] + uy * 0.6); b = (p1[0] - ux * 0.6, p1[1] - uy * 0.6)
    return Polygon([a, b, (b[0] - ux * e + n[0] * tiefe, b[1] - uy * e + n[1] * tiefe),
                    (a[0] + ux * e + n[0] * tiefe, a[1] + uy * e + n[1] * tiefe)])


def laschen(netze, ks, maxw=1e9, maxh=1e9):
    """Kanten, die nicht als Faltkante genutzt werden: Klebelasche am stumpf stossenden Teil."""
    wo = {}
    for N in netze:
        for g in N.glieder: wo[id(g[0])] = (N, g)
    benutzt = {id(k) for N in netze for k in N.kanten}
    for k in ks:
        if id(k) in benutzt: continue
        # Lasche an das Teil, das im Modell stumpf an das andere stoesst (groesserer Abstand zur Aussenkante)
        X = k.A if k.gap[id(k.A)] >= k.gap[id(k.B)] else k.B
        N, (P, M, _) = wo[id(X)]
        a, u, n = k.lin[id(X)]
        g = max(0.0, k.gap[id(X)])
        p0 = (a[0] + u[0] * k.t0 + n[0] * g, a[1] + u[1] * k.t0 + n[1] * g)
        p1 = (a[0] + u[0] * k.t1 + n[0] * g, a[1] + u[1] * k.t1 + n[1] * g)
        las = _lasche(p0, p1, (-n[0], -n[1]))
        if las is None: continue
        lw = _mgeom(M, las)
        if any(lw.intersection(uu).area > 0.3 for uu in N.umr.values()): continue
        if any(lw.intersection(l).area > 0.3 for l in N.laschen): continue
        if not _passt(unary_union(list(N.umr.values()) + N.laschen + [lw]), maxw, maxh): continue   # Platte nicht sprengen
        N.laschen.append(lw)
        q0, q1 = _affin(M, [p0, p1])
        N.falz.append((q0, q1, False, 0.0, None))      # Laschenfalz: keine Nut


def netz_teile(modell, teile, nut=True):
    """Ersetzt die abwickelbaren Platten durch Netze. Rueckgabe: (Teile fuer den Export, Statistik)."""
    W, H = h0lib.PLATTE
    maxw, maxh = W - 2 * h0lib.ABSTAND - 2, H - 2 * h0lib.ABSTAND - 2
    ps = panels(teile)
    ks = kanten(ps)
    netze = abwickeln(ps, ks, maxw, maxh)
    laschen(netze, ks, maxw, maxh)
    ersetzt = set()
    neu = []
    stat = dict(teile=len([t for t in teile if not getattr(t, "nur3d", False)]), platten=len(ps), kanten=len(ks), netze=0,
                in_netzen=0, laschen=0, groesstes=(0.0, 0.0), falzen=0)
    for nr, N in enumerate(sorted(netze, key=lambda N: -len(N.glieder)), 1):
        if len(N.glieder) < 2: continue
        outer = unary_union([g.buffer(0.03, join_style=2) for g in list(N.umr.values()) + N.laschen]).buffer(-0.03, join_style=2)
        if outer.geom_type == "MultiPolygon": outer = max(outer.geoms, key=lambda g: g.area)
        holes, eng = [], []
        for P, M, _ in N.glieder:
            holes += [_mgeom(M, h) for h in P.t.holes]
            eng += [_wie(l, _affin(M, l)) for l in P.t.engrave]
            ersetzt.add(id(P.t))
        t = Teil(f"{modell} - Faltnetz {nr}", outer, holes, eng)
        t.falz = [[f[0], f[1]] for f in N.falz]
        t.nut = []
        if nut:
            T = h0lib.T
            for p0, p1, berg, delta, ref in N.falz:
                if not berg or ref is None: continue
                w = T * math.tan(delta / 2)                   # Nutbreite: 90 Grad -> T
                if w < 0.2: continue
                L = math.dist(p0, p1); ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
                nx, ny = -uy, ux
                if (ref[0] - p0[0]) * nx + (ref[1] - p0[1]) * ny < 0: nx, ny = -nx, -ny
                for sgn in (1, -1):                           # bevorzugt am stumpf stossenden Teil
                    r = Polygon([p0, p1, (p1[0] + sgn * nx * w, p1[1] + sgn * ny * w), (p0[0] + sgn * nx * w, p0[1] + sgn * ny * w)])
                    if r.buffer(-0.05).within(outer.buffer(0.01)):
                        t.nut.append(r); break
        # Ausrichtung: gerade lassen, wenn es so auf die Platte passt, sonst kleinstes umschliessendes Rechteck
        b0 = outer.bounds
        gerade = (max(b0[2] - b0[0], b0[3] - b0[1]) <= max(maxw, maxh) and min(b0[2] - b0[0], b0[3] - b0[1]) <= min(maxw, maxh))
        if not gerade:
            r = outer.minimum_rotated_rectangle
            c = list(r.exterior.coords)
            ang = math.degrees(math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]))
            if abs(ang) > 0.01: _drehen(t, -ang)
        b = t.outer.bounds
        neu.append(t)
        stat["netze"] += 1; stat["in_netzen"] += len(N.glieder); stat["laschen"] += len(N.laschen)
        stat["falzen"] += len(N.kanten)
        gw, gh = b[2] - b[0], b[3] - b[1]
        if gw * gh > stat["groesstes"][0] * stat["groesstes"][1]: stat["groesstes"] = (max(gw, gh), min(gw, gh))
    rest = [t for t in teile if id(t) not in ersetzt]
    return neu + rest, stat


def _drehen(t, ang):
    o = (0, 0)
    t.outer = affinity.rotate(t.outer, ang, origin=o)
    t.holes = [affinity.rotate(h, ang, origin=o) for h in t.holes]
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rot = lambda l: [(c * x - s * y, s * x + c * y) for x, y in l]
    t.engrave = [_wie(l, rot(l)) for l in t.engrave]
    t.falz = [rot(l) for l in t.falz]
    t.nut = [affinity.rotate(g, ang, origin=o) for g in t.nut]
