# -*- coding: utf-8 -*-
"""
zinken - findet Stossverbindungen zwischen ebenen Teilen eines aufgebauten Modells und ergaenzt
Zapfen/Schlitze (T-Stoss, Teil steht mitten auf einer Flaeche) bzw. Fingerzinken (Eckstoss am Rand).
Taxis Instruments

Ablauf: Modell erzeugen -> Layout (Posen) -> verbinde(teile) -> 3D-Ansicht / Export / FreeCAD.
Regeln (bewusst vorsichtig):
  - nur ebene Teile mit Lage im Raum, keine 3D-Dummys, keine Daecher/Fenster/Tueren/Schilder
  - Teil A steht mit einer geraden Kante (>= 8 mm) rechtwinklig auf einer Flaeche von Teil B
  - bereits verzapfte/gezinkte Stoesse werden erkannt und nicht doppelt bearbeitet
  - Schlitze nur dort, wo B volles Material hat (Abstand zu Loechern/Oeffnungen >= 0,6 mm)
"""
import math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import h0lib

AUSNAHMEN = ("Dach", "Fenster", "Tuer", "Tor ", "Rolltor", "Holztor", "Schild", "Gravur", "Glas", "Rahmen",
             "Behang", "Spitze", "Wimpel", "Pferd", "Seilschuh", "Kufe", "Zahnrad", "Ritzel", "Zahnkranz",
             "Fuehrungsscheibe", "Distanzscheibe", "Stellring", "Lagersitz", "Lagerdeckel", "Rolle", "Gondel")
MIN_KANTE = 8.0
RAND = 0.6

def _v(a, b): return [a[i] - b[i] for i in range(3)]
def _dot(a, b): return sum(a[i] * b[i] for i in range(3))
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def _norm(a):
    l = math.sqrt(_dot(a, a)) or 1.0
    return [c / l for c in a]

class Rahmen:
    """Affine Lage eines Teils: P = p0 + u*ex + v*ey, Dicke entlang ez von lo bis hi."""
    def __init__(self, t):
        f = t.pose; b = t.outer.bounds
        p0, px, py = f(0, 0), f(1, 0), f(0, 1)
        ex, ey = _v(px, p0), _v(py, p0)
        for x, y in ((b[0], b[1]), (b[2], b[3]), (b[0], b[3]), (b[2], b[1])):
            q = f(x, y); r = [p0[i] + x * ex[i] + y * ey[i] for i in range(3)]
            if max(abs(q[i] - r[i]) for i in range(3)) > 1e-3: raise ValueError("nicht affin")
        self.p0, self.ex, self.ey = p0, ex, ey
        self.ez = _norm(_cross(ex, ey))
        d = h0lib.dicke(t)
        if t.aussen is not None:
            a = list(t.aussen) + [0.0] * (3 - len(t.aussen))
            sg = (1 if a[2] > 0.3 else -1) * (1 if _dot(self.ez, a) >= 0 else -1)
            self.lo, self.hi = (0.0, d) if sg > 0 else (-d, 0.0)
        else:
            self.lo, self.hi = -d / 2, d / 2
        self.d = d
        # Inverse fuer Projektion in die Teilebene (ex, ey nicht zwingend orthonormal)
        g11, g12, g22 = _dot(ex, ex), _dot(ex, ey), _dot(ey, ey)
        self.det = g11 * g22 - g12 * g12; self.g = (g11, g12, g22)
    def welt(self, u, v, w=0.0):
        return [self.p0[i] + u * self.ex[i] + v * self.ey[i] + w * self.ez[i] for i in range(3)]
    def lokal(self, P):
        r = _v(P, self.p0); a, b = _dot(r, self.ex), _dot(r, self.ey); g11, g12, g22 = self.g
        return ((g22 * a - g12 * b) / self.det, (g11 * b - g12 * a) / self.det, _dot(r, self.ez))

def _material(t):
    g = t.outer
    for h in t.holes: g = g.difference(h)
    return g

def _kanten(poly):
    for g in getattr(poly, "geoms", [poly]):
        cs = list(g.exterior.coords)
        if g.exterior.is_ccw is False: cs = cs[::-1]          # gegen den Uhrzeigersinn: Material links
        for a, b in zip(cs, cs[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) >= MIN_KANTE: yield a, b

def _bbox3(t, R):
    b = t.outer.bounds
    pts = [R.welt(x, y, w) for x in (b[0], b[2]) for y in (b[1], b[3]) for w in (R.lo, R.hi)]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]

def kandidaten(teile):
    """Liefert Liste von Stoessen (A, B, Daten)."""
    tt = []
    for t in teile:
        if getattr(t, "nur3d", False) or t.pose is None or getattr(t, "keine_zinken", False): continue
        if any(k in t.name for k in AUSNAHMEN): continue
        if t.outer.area < 40: continue
        try: R = Rahmen(t)
        except Exception: continue
        tt.append((t, R, _bbox3(t, R), _material(t)))
    out = []
    for A, RA, bbA, matA in tt:
        for B, RB, bbB, matB in tt:
            if A is B: continue
            if any(bbA[1][i] < bbB[0][i] - 0.5 or bbB[1][i] < bbA[0][i] - 0.5 for i in range(3)): continue
            if abs(_dot(RA.ez, RB.ez)) > 0.06: continue                  # nur rechtwinklig
            if _dringt_ein(A, RA, B, RB) or _dringt_ein(B, RB, A, RA): continue   # schon gezinkt/verzapft/gekreuzt
            for a, b in _kanten(A.outer):
                P0, P1 = RA.welt(*a), RA.welt(*b)
                e = _norm(_v(P1, P0))
                if abs(_dot(e, RB.ez)) > 0.06: continue
                # Innenrichtung von A an dieser Kante (in A-Ebene, links der Kante)
                ei = [b[0] - a[0], b[1] - a[1]]; ln = math.hypot(*ei); ni = (-ei[1] / ln, ei[0] / ln)
                din = _norm([ni[0] * RA.ex[i] + ni[1] * RA.ey[i] for i in range(3)])
                s_in = _dot(din, RB.ez)
                if abs(s_in) < 0.9: continue                               # A muss von B wegzeigen
                for k in (0.25, 0.5, 0.75):                                 # Mitte der A-Dicke auf der Kante
                    pass
                # Kante (Mitte der A-Dicke) in B-Koordinaten
                wA = (RA.lo + RA.hi) / 2
                Q0 = [P0[i] + wA * RA.ez[i] for i in range(3)]; Q1 = [P1[i] + wA * RA.ez[i] for i in range(3)]
                u0, v0, w0 = RB.lokal(Q0); u1, v1, w1 = RB.lokal(Q1)
                if abs(w0 - w1) > 0.3: continue
                flaeche = RB.hi if s_in > 0 else RB.lo                       # A steht auf dieser Seite von B
                if abs(w0 - flaeche) > 0.35: continue
                seg = LineString([(u0, v0), (u1, v1)])
                ueber = seg.intersection(B.outer)
                if ueber.is_empty or ueber.length < MIN_KANTE: continue
                # Breite des A-Bands in B (Dicke von A, projiziert)
                ez2 = (_dot(RA.ez, RB.ex) * 0, 0)
                pa = RB.lokal([P0[i] + RA.lo * RA.ez[i] for i in range(3)]); pb = RB.lokal([P0[i] + RA.hi * RA.ez[i] for i in range(3)])
                out.append(dict(A=A, B=B, RA=RA, RB=RB, a=a, b=b, ni=ni, s_in=s_in, ueber=ueber,
                                band=((pa[0], pa[1]), (pb[0], pb[1])), seg=((u0, v0), (u1, v1)), matA=matA, matB=matB))
    return _konflikte(out)

def _konflikte(out):
    """Zwei Teile, die von beiden Seiten an derselben Stelle auf B stossen (z. B. Wand oben und Sockelwand
    unten auf einer Bodenplatte), wuerden in dieselben Schlitze zinken. Dann gewinnt das obere Teil."""
    weg = set()
    for i, c in enumerate(out):
        for j in range(i + 1, len(out)):
            d = out[j]
            if d["B"] is not c["B"] or (c["s_in"] > 0) == (d["s_in"] > 0): continue
            sc, sd = LineString(c["seg"]), LineString(d["seg"])
            if sc.distance(sd) > 2.5: continue
            if sc.buffer(2.5).intersection(sd).length < MIN_KANTE: continue
            zc = sum(c["RA"].welt(*c["A"].outer.centroid.coords[0])[2:3]); zd = sum(d["RA"].welt(*d["A"].outer.centroid.coords[0])[2:3])
            weg.add(id(d) if zc >= zd else id(c))
    return [c for c in out if id(c) not in weg]

def _streifen(R, R2, lo, hi, bb):
    """Bereich in der Ebene von R, in dem der Abstand zur Ebene R2 zwischen lo und hi liegt."""
    from shapely.geometry import box as _box
    p = R.welt(0, 0); c0 = _dot(_v(p, R2.p0), R2.ez); c1 = _dot(R.ex, R2.ez); c2 = _dot(R.ey, R2.ez)
    x0, y0, x1, y1 = bb
    rect = _box(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
    pts = []
    import itertools
    # Clip des Rechtecks mit zwei Halbebenen c0 + c1 u + c2 v >= lo und <= hi
    poly = list(rect.exterior.coords)[:-1]
    def clip(poly, f):
        out = []
        for i in range(len(poly)):
            P, Q = poly[i], poly[(i + 1) % len(poly)]
            fp, fq = f(P), f(Q)
            if fp >= 0: out.append(P)
            if (fp >= 0) != (fq >= 0):
                tt_ = fp / (fp - fq); out.append((P[0] + (Q[0] - P[0]) * tt_, P[1] + (Q[1] - P[1]) * tt_))
        return out
    poly = clip(poly, lambda q: c0 + c1 * q[0] + c2 * q[1] - lo)
    if len(poly) >= 3: poly = clip(poly, lambda q: hi - (c0 + c1 * q[0] + c2 * q[1]))
    return Polygon(poly) if len(poly) >= 3 else Polygon()

def _dringt_ein(A, RA, B, RB):
    """Ragt Material von A in die Dicke von B hinein (innerhalb der Umrissflaeche von B)?"""
    st = _streifen(RA, RB, RB.lo + 0.15, RB.hi - 0.15, A.outer.bounds)
    if st.is_empty: return False
    teil = A.outer.intersection(st)
    if teil.area < 0.4: return False
    # nur zaehlen, wenn dieser Bereich auch im Umriss von B liegt
    for g in getattr(teil, "geoms", [teil]):
        if g.area < 0.2: continue
        c = g.representative_point(); P = RA.welt(c.x, c.y, (RA.lo + RA.hi) / 2)
        u, v, w = RB.lokal(P)
        if B.outer.convex_hull.buffer(0.5).contains(Point(u, v)): return True
    return False

def _stuecke(ueber):
    gs = [g for g in getattr(ueber, "geoms", [ueber]) if g.geom_type == "LineString" and g.length >= MIN_KANTE]
    return gs

def verbinde(teile, ausgabe=None, anwenden=True):
    """Ergaenzt Zapfen/Schlitze bzw. Fingerzinken. Liefert Statistik."""
    stat = dict(zapfen=0, zinken=0, vorhanden=0, ohne_platz=0)
    F = getattr(h0lib, "FINGER", 8.0)
    erledigt = set()
    for k in kandidaten(teile):
        A, B, RA, RB = k["A"], k["B"], k["RA"], k["RB"]
        key = (id(A), id(B), round(k["a"][0], 1), round(k["a"][1], 1))
        if key in erledigt: continue
        erledigt.add(key)
        (ba0, ba1) = k["band"]
        # Richtung quer zur Kante in B (Dickenrichtung von A)
        qx, qy = ba1[0] - ba0[0], ba1[1] - ba0[1]
        for st in _stuecke(k["ueber"]):
            (x0, y0), (x1, y1) = st.coords[0], st.coords[-1]
            L = st.length; ux, uy = (x1 - x0) / L, (y1 - y0) / L
            # Mittellinie der A-Dicke in B liegt auf st; Band: st +/- halbe Dicke quer
            def band_rect(s0, s1, extra=0.0):
                h = 0.5
                p = [(x0 + ux * s0 + (-h - extra) * qx * 0 + qx * (-0.5) , 0)]
                c0 = (x0 + ux * s0, y0 + uy * s0); c1 = (x0 + ux * s1, y0 + uy * s1)
                return Polygon([(c0[0] - qx / 2, c0[1] - qy / 2), (c1[0] - qx / 2, c1[1] - qy / 2),
                                (c1[0] + qx / 2, c1[1] + qy / 2), (c0[0] + qx / 2, c0[1] + qy / 2)])
            band = band_rect(0, L)
            matB = k["matB"]
            # schon verbunden? (Band in B bereits teilweise ausgespart)
            frei = band.difference(matB).area / max(band.area, 1e-6)
            # A ragt schon in B hinein?
            if frei > 0.15:
                stat["vorhanden"] += 1; continue
            if _ragt_hinein(k, st):
                stat["vorhanden"] += 1; continue
            # Eckstoss (Band am Rand von B) oder T-Stoss (Band mitten in B)?
            innen = band.buffer(RAND).difference(matB).area < 0.05
            rand = not innen
            # Zapfen verteilen
            n = max(1, int(round((L - 4) / (2 * F))))
            lt = min(F * 0.75, (L - 4) / (2 * n - 1)) if n > 1 else min(F * 0.75, max(3.0, (L - 4) * 0.5))
            if lt < 2.5: stat["ohne_platz"] += 1; continue
            zap_A, slots_B = [], []
            for i in range(n):
                sm = 2 + (L - 4) * (i + 0.5) / n
                s0, s1 = sm - lt / 2, sm + lt / 2
                sl = band_rect(s0, s1)
                if innen:
                    if not sl.buffer(RAND).difference(matB).area < 0.05: continue
                else:
                    if sl.difference(matB).area > 0.3 * sl.area: continue
                    sl = _bis_zum_rand(sl, matB, qx, qy)
                slots_B.append(sl)
                zap_A.append(_zapfen_A(k, x0 + ux * s0, y0 + uy * s0, x0 + ux * s1, y0 + uy * s1))
            zap_A = [z for z in zap_A if z is not None]
            if not slots_B or len(zap_A) != len(slots_B):
                stat["ohne_platz"] += 1; continue
            if anwenden:
                A.outer = unary_union([A.outer] + zap_A)
                if innen: B.holes += slots_B
                else: B.outer = B.outer.difference(unary_union(slots_B))
                k["matB"] = _material(B)
            stat["zapfen" if innen else "zinken"] += len(slots_B)
            if ausgabe is not None: ausgabe.append((A.name, B.name, "Zapfen" if innen else "Zinken", len(slots_B), round(L, 1)))
    return stat

def _bis_zum_rand(sl, matB, qx, qy):
    """Schlitz am Rand von B bis ueber den Rand verlaengern (offene Ausklinkung = Fingerzinke)."""
    c = sl.centroid
    q = math.hypot(qx, qy) or 1
    for s in (1, -1):
        test = Point(c.x + s * qx / q * (q / 2 + 1.0), c.y + s * qy / q * (q / 2 + 1.0))
        if not matB.buffer(0.05).contains(test):
            return unary_union([sl, _verschiebe(sl, s * qx / q * 1.5, s * qy / q * 1.5)]).convex_hull
    return sl

def _verschiebe(p, dx, dy):
    from shapely import affinity
    return affinity.translate(p, dx, dy)

def _zapfen_A(k, bu0, bv0, bu1, bv1):
    """Zapfen an A: Kante von A zwischen den B-Punkten, Tiefe = Dicke von B (durchgehend)."""
    A, RA, RB = k["A"], k["RA"], k["RB"]
    wA = (RA.lo + RA.hi) / 2
    # B-Punkte (auf der Flaeche von B) zurueck in A-Koordinaten
    fl = RB.hi if k["s_in"] > 0 else RB.lo
    P0 = RB.welt(bu0, bv0, fl); P1 = RB.welt(bu1, bv1, fl)
    a0 = RA.lokal(P0); a1 = RA.lokal(P1)
    ni = k["ni"]; tief = RB.d
    c0, c1 = (a0[0], a0[1]), (a1[0], a1[1])
    z = Polygon([c0, c1, (c1[0] - ni[0] * tief, c1[1] - ni[1] * tief), (c0[0] - ni[0] * tief, c0[1] - ni[1] * tief)])
    return z if z.area > 0.5 else None

def _ragt_hinein(k, st):
    A, RA, RB = k["A"], k["RA"], k["RB"]
    ni = k["ni"]; fl = RB.hi if k["s_in"] > 0 else RB.lo
    (x0, y0), (x1, y1) = st.coords[0], st.coords[-1]
    treffer = 0; n = 7
    for i in range(n):
        f = (i + 0.5) / n
        P = RB.welt(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, fl)
        a = RA.lokal(P)
        q = Point(a[0] - ni[0] * RB.d * 0.5, a[1] - ni[1] * RB.d * 0.5)
        if A.outer.contains(q): treffer += 1
    return treffer >= 2

if __name__ == "__main__":
    import sys
    sys.argv = sys.argv[:1] + sys.argv[1:]
    import h0_modelle as M
    namen = sys.argv[1:] or list(M.MODELLE)
    for n in namen:
        t = M.MODELLE[n]()
        if n in M.LAYOUT: M.LAYOUT[n](t)
        aus = []
        s = verbinde(t, aus, anwenden=False)
        print(f"{n:32s} Zapfen {s['zapfen']:3d}  Zinken {s['zinken']:3d}  schon verbunden {s['vorhanden']:3d}  ohne Platz {s['ohne_platz']:3d}")


def _gruppe_von(t):
    return t.name.split(" - ")[0] if " - " in t.name else t.name


def ueberstaende_kappen(teile, tiefe=9.0, schritt=0.25):
    """Dachueberstaende (Platten '... - Dach', '- Dach A', '- Dach B'), die in Teile eines anderen
    Gebaeudes ragen (Anbau an Giebel, Turm neben dem Dach), am betroffenen Ende kappen.
    Gekappt wird nur innerhalb der ersten `tiefe` mm vom Plattenende."""
    from shapely.prepared import prep
    andere = []
    for t in teile:
        if getattr(t, "nur3d", False) or t.pose is None: continue
        try: andere.append((t, Rahmen(t), _bbox3(t, Rahmen(t)), prep(t.outer)))
        except Exception: pass
    for t in teile:
        if getattr(t, "nur3d", False) or t.pose is None: continue
        letztes = t.name.split(" - ")[-1]
        if letztes not in ("Dach", "Dach A", "Dach B"): continue
        try: R = Rahmen(t)
        except Exception: continue
        g = _gruppe_von(t); bb = _bbox3(t, R)
        kand = [(o, Ro, po) for o, Ro, bo, po in andere if _gruppe_von(o) != g and o is not t and
                not any(bb[1][i] < bo[0][i] or bo[1][i] < bb[0][i] for i in range(3))]
        if not kand: continue
        x0, y0, x1, y1 = t.outer.bounds
        wm = [R.lo + (R.hi - R.lo) * f for f in (0.1, 0.5, 0.9)]
        def treffer(x, kk):
            for k in range(13):
                y = y0 + (y1 - y0) * (k + 0.5) / 13
                if not t.outer.contains(Point(x, y)): continue
                for w in wm:
                    P = R.welt(x, y, w)
                    for o, Ro, po in kk:
                        u, v, ww = Ro.lokal(P)
                        if Ro.lo + 0.05 < ww < Ro.hi - 0.05 and po.contains(Point(u, v)): return True
            return False
        neu = t.outer
        for seite in (0, 1):
            schnitt = None
            for kk in kand:                            # je Nachbarteil getrennt: erste Trefferzone vom Rand her
                innen = None; d = 0.0; luecke = 0.0
                while d <= tiefe + 2:
                    x = x0 + d if seite == 0 else x1 - d
                    if treffer(x, [kk]): innen = d; luecke = 0.0
                    elif innen is not None:
                        luecke += schritt
                        if luecke >= 1.0: break
                    d += schritt
                if innen is not None and innen <= tiefe:
                    schnitt = max(schnitt or 0.0, innen)
            if schnitt is None: continue
            c = schnitt + schritt
            k = box(x0 + c, y0 - 1, x1 + 1, y1 + 1) if seite == 0 else box(x0 - 1, y0 - 1, x1 - c, y1 + 1)
            neu = neu.intersection(k)
        if neu is not t.outer:
            t.outer = neu
            t.engrave = [l for l in t.engrave if all(neu.buffer(0.05).contains(Point(p)) for p in l)]


def ueberlappungen_aufloesen(teile, zelle=0.25, max_anteil=0.2, melden=False):
    """Ebene Teile, die sich an Ecken/Stoessen durchdringen (beide laufen bis in die Ecke), stumpf
    stossen lassen: bei einem der beiden wird der Bereich entfernt, der im anderen Teil liegt.
    Gekuerzt wird das Teil, bei dem weniger wegfaellt; nur kleine Randbereiche (< max_anteil der Flaeche).
    Laeuft vor verbinde(), damit die neuen Stumpfstoesse noch Zinken/Zapfen bekommen."""
    from shapely.prepared import prep
    tt = []
    for t in teile:
        if getattr(t, "nur3d", False) or t.pose is None or t.outer.is_empty: continue
        try: R = Rahmen(t)
        except Exception: continue
        tt.append([t, R, _bbox3(t, R)])
    def material(t):
        g = t.outer
        for h in t.holes: g = g.difference(h)
        return g
    def zellen_in(A, RA, B, RB, bbB):
        """Zellen (Quadrate in A-Koordinaten), deren Punkte im Volumen von B liegen."""
        # Huellquader von B in A-Koordinaten
        pts = [RB.welt(x, y, w) for x in (B.outer.bounds[0], B.outer.bounds[2]) for y in (B.outer.bounds[1], B.outer.bounds[3]) for w in (RB.lo, RB.hi)]
        uv = [RA.lokal(p)[:2] for p in pts]
        ub = box(min(u for u, _ in uv) - 0.3, min(v for _, v in uv) - 0.3, max(u for u, _ in uv) + 0.3, max(v for _, v in uv) + 0.3)
        reg = A.outer.intersection(ub)
        if reg.is_empty or reg.area < zelle * zelle: return None
        mB = prep(material(B)); mA = prep(material(A))
        x0, y0, x1, y1 = reg.bounds
        ws = [RA.lo + (RA.hi - RA.lo) * f for f in (0.05, 0.5, 0.95)]
        hits = []
        nx, ny = int((x1 - x0) / zelle) + 1, int((y1 - y0) / zelle) + 1
        if nx * ny > 40000: return None
        for i in range(nx):
            for j in range(ny):
                u, v = x0 + (i + 0.5) * zelle, y0 + (j + 0.5) * zelle
                if not mA.contains(Point(u, v)): continue
                for w in ws:
                    a, b, c = RB.lokal(RA.welt(u, v, w))
                    if RB.lo + 0.02 < c < RB.hi - 0.02 and mB.contains(Point(a, b)):
                        hits.append(box(u - zelle / 2, v - zelle / 2, u + zelle / 2, v + zelle / 2)); break
        if not hits: return None
        return unary_union(hits)
    n = 0
    for i in range(len(tt)):
        for j in range(i + 1, len(tt)):
            A, RA, bbA = tt[i]; B, RB, bbB = tt[j]
            if any(bbA[1][k] < bbB[0][k] + 0.05 or bbB[1][k] < bbA[0][k] + 0.05 for k in range(3)): continue
            if abs(_dot(RA.ez, RB.ez)) > 0.97: continue               # parallel: kein Eckstoss
            cA = zellen_in(A, RA, B, RB, bbB); cB = zellen_in(B, RB, A, RA, bbA)
            if cA is None and cB is None: continue
            opt = []
            for X, cX in ((A, cA), (B, cB)):
                if cX is None: continue
                cut = cX.buffer(0.02, join_style=2)
                rest = X.outer.difference(cut)
                if rest.is_empty: continue
                stuecke = [g for g in getattr(rest, "geoms", [rest]) if g.area > 0.5]
                if len(stuecke) != 1: continue                       # wuerde das Teil zerteilen
                weg = X.outer.area - stuecke[0].area
                if weg > max_anteil * X.outer.area: continue
                opt.append((weg, X, stuecke[0]))
            if not opt: continue
            weg, X, rest = min(opt, key=lambda o: o[0])
            X.outer = rest
            X.holes = [h for h in (h_.intersection(rest) for h_ in X.holes) if not h.is_empty and h.area > 0.01]
            X.engrave = [l for l in X.engrave if all(rest.buffer(0.05).contains(Point(p)) for p in l)]
            for e in tt:                                               # Huellquader aktualisieren
                if e[0] is X: e[2] = _bbox3(X, e[1])
            n += 1
            if melden: print(f"  Stoss: {X.name} um {weg:.1f} mm2 gekuerzt")
    return n
