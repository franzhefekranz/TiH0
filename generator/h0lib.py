"""
h0lib - Laserschnitt-Generator fuer Modellbahn-Gebaeude (Standard H0 1:87)
Taxis Instruments

rot  / Layer CUT     = schneiden
blau / Layer ENGRAVE = gravieren / ritzen
Alle Masse in mm.
"""
import math, os, random
from shapely.geometry import Polygon, LineString, box, Point
from shapely.prepared import prep
from shapely.ops import unary_union
from shapely import affinity

# ---------------- globale Parameter ----------------
M        = 87       # Massstab (87 = H0, 120 = TT, 160 = N)
T        = 1.5      # Materialstaerke
KERF     = 0.10     # Laser-Schnittbreite
FINGER   = 8.0      # Ziel-Zinkenbreite
PLATTE   = (400, 380)   # Plattengroesse mm: grösste Platte, die auf dem Wabentisch befestigt werden kann
ABSTAND  = 3.0

def mm(real_mm):
    """Vorbildmass in mm -> Modellmass in mm"""
    return real_mm / M

class FL(list):
    """Gravurlinie, die zu einer Flaechengravur gehoert (Schraffur + Umriss),
       z. B. Fachwerkbalken. Export auf eigene Ebene FLAECHE (gruen)."""

def fl(lines):
    return [FL(l) for l in lines]

class TX(list):
    """Gravurlinie einer Oberflaeche (Fuge von Klinker, Ziegel, Brettern ...); art = Oberflaechenart.
       Wird fuer die farbigen Druckvorlagen gebraucht (werkzeuge/druckvorlagen.py)."""
    art = None

def _tx(line, art):
    l = TX(line); l.art = art
    return l

def _wie(alt, neu):
    if isinstance(alt, FL): return FL(neu)
    if isinstance(alt, TX): return _tx(neu, alt.art)
    return list(neu)

_ART_LETZTE = [None]       # Oberflaeche des letzten textur()-Aufrufs (fuer Putz/glatt ohne Linien)

class Teil:
    def __init__(self, name, outer, holes=(), engrave=()):
        self.name, self.outer = name, outer
        self.holes, self.engrave = list(holes), [_wie(l, l) for l in engrave]
        arten = [l.art for l in self.engrave if isinstance(l, TX)]
        self.textur = max(set(arten), key=arten.count) if arten else _ART_LETZTE[0]
        _ART_LETZTE[0] = None
        self.pose = None      # f(x, y) -> (X, Y, Z) fuer die 3D-Ansicht
        self.aussen = None    # Aussennormale (Gravur nur aussen sichtbar)
        self.mat = "holz"
        self.schnitt = []     # offene Schnittlinien (z. B. Biegeschlitze)

def setze(t, f, aussen=None, mat=None):
    t.pose, t.aussen = f, aussen
    if mat: t.mat = mat
    return t

def gruppe(teile, prefix):
    return [t for t in teile if t.name.startswith(prefix + " - ")]

def platziere(teile, dx=0.0, dy=0.0, dz=0.0, drehung=0.0):
    c, s = math.cos(math.radians(drehung)), math.sin(math.radians(drehung))
    for t in teile:
        if not t.pose: continue
        f = t.pose
        t.pose = lambda x, y, f=f: (lambda p: (p[0] * c - p[1] * s + dx, p[0] * s + p[1] * c + dy, p[2] + dz))(f(x, y))
        if t.aussen:
            a = t.aussen; t.aussen = (a[0] * c - a[1] * s, a[0] * s + a[1] * c, a[2])
    return teile

def frange(a, b, s):
    v = a
    while v <= b + 1e-9:
        yield v; v += s

def n_finger(length):
    n = max(3, round(length / FINGER))
    return n if n % 2 else n + 1

GERADE_KANTEN = False

def finger_pts(p0, p1, tab_even, n=None):
    """Zinkenkante von p0 nach p1 (Umlauf gegen Uhrzeigersinn, innen = links)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln * T, dx / ln * T
    n = n or n_finger(ln)
    pts = []
    if GERADE_KANTEN:                                   # Karton-Faltsatz: glatte Kante statt Zinken (stumpfer Stoss)
        o = 0 if tab_even else 1
        return [(p0[0] + nx * o, p0[1] + ny * o), (p1[0] + nx * o, p1[1] + ny * o)]
    for i in range(n):
        o = 0 if ((i % 2 == 0) == tab_even) else 1
        a = (p0[0] + dx * i / n + nx * o, p0[1] + dy * i / n + ny * o)
        b = (p0[0] + dx * (i + 1) / n + nx * o, p0[1] + dy * (i + 1) / n + ny * o)
        pts += [a, b]
    return pts

def geoms(g):
    return getattr(g, "geoms", [g])

def clip_lines(lines, area, inset=0.0):
    a = area.buffer(-inset) if inset else area
    out = []
    for ln in lines:
        g = a.intersection(ln)
        for seg in geoms(g):
            if seg.geom_type == "LineString" and seg.length > 0.4:
                out.append(list(seg.coords))
            elif seg.geom_type == "MultiLineString":
                out += [list(s.coords) for s in seg.geoms if s.length > 0.4]
    return out

def ring_lines(g):
    out = []
    for p in geoms(g):
        if p.is_empty: continue
        if p.geom_type == "Polygon":
            out.append(list(p.exterior.coords))
        elif p.geom_type in ("LineString", "LinearRing"):
            out.append(list(p.coords))
    return out

# ---------------- Texturen ----------------
def textur(area, art, sockel=None):
    """Gravurlinien fuer eine Flaeche (als TX markiert, damit die Oberflaechenart bekannt bleibt)."""
    _ART_LETZTE[0] = art
    return [_tx(l, art) for l in _textur(area, art, sockel)]

def _textur(area, art, sockel=None):
    if area.is_empty: return []
    a = area.buffer(-0.4, join_style=2)
    if a.is_empty: return []
    x0, y0, x1, y1 = a.bounds
    hl = lambda y: LineString([(x0 - 1, y), (x1 + 1, y)])
    vl = lambda x: LineString([(x, y0 - 1), (x, y1 + 1)])
    if art == "blech":                       # Trapezblech 200 mm
        if sockel: a = a.difference(box(x0 - 1, y0 - 1, x1 + 1, sockel + 0.4))
        return clip_lines([vl(x) for x in frange(x0 + 1, x1, mm(200))], a)
    if art == "bretter":                     # Holzverschalung 150 mm
        return clip_lines([vl(x) for x in frange(x0 + 1, x1, mm(150))], a)
    if art == "beton":                       # Schalungsfugen
        return clip_lines([hl(y) for y in frange(y0 + mm(1250), y1, mm(1250))], a)
    if art in ("trapez", "bohlen"):
        return clip_lines([vl(x) for x in frange(x0 + mm(200), x1, mm(200))], a)
    if art == "platten":                     # Beton-Bahnsteigplatten
        return clip_lines([vl(x) for x in frange(x0 + mm(750), x1, mm(750))] +
                          [hl(y) for y in frange(y0 + mm(750), y1, mm(750))], a)
    if art == "pappe":                       # Dachpappe 1 m Bahnen
        return clip_lines([vl(x) for x in frange(x0 + mm(1000), x1, mm(1000))], a)
    if art == "naturstein":                  # Quader-/Bruchsteinmauerwerk
        rnd, out, pa, y = random.Random(7), [], prep(a), y0
        while y < y1:
            y2 = y + rnd.uniform(2.0, 3.2)
            out += clip_lines([hl(y2)], a)
            x = x0 + rnd.uniform(0, 3)
            while x < x1:
                seg = LineString([(x, y), (x + rnd.uniform(-0.6, 0.6), y2)])
                if pa.contains(seg): out.append(list(seg.coords))
                x += rnd.uniform(3, 6)
            y = y2
        return out
    if art in ("klinker", "ziegel", "schiefer"):
        reihe, stein = {"klinker": (1.0, 2.9), "ziegel": (mm(330), mm(220)), "schiefer": (mm(200), mm(300))}[art]
        out, pa, k = [], prep(a), 0
        for y in frange(y0 + reihe, y1, reihe):
            out += clip_lines([hl(y)], a)
            off = (k % 2) * stein / 2
            for x in frange(x0 + off, x1, stein):
                seg = LineString([(x, y - reihe), (x, y)])
                if pa.contains(seg): out.append(list(seg.coords))
            k += 1
        return out
    if art == "grosstafel":                  # Plattenbau: Tafelfugen je Geschoss (2,8 m) und Achse (3,6 m)
        out = clip_lines([hl(y) for y in frange(y0 + (sockel or 0) + mm(2800), y1, mm(2800))], a)
        out += clip_lines([LineString([(x, y0 - 1), (x, y1 + 1)]) for x in frange(x0 + mm(3600), x1, mm(3600))], a)
        return out
    return []          # "putz", "glatt"

# ---------------- Oeffnungen ----------------
def oeffnung(x, y, w, h, art="fenster", bogen=False, cols=None, rows=None):
    """x = Mitte, y = Unterkante. art: fenster | tuer | tor | holztor | offen"""
    return dict(x=x, y=y, w=w, h=h, art=art, bogen=bogen, cols=cols, rows=rows)

def reihe(laenge, n, y, w, h, rand=None, **kw):
    """n gleichmaessig verteilte Oeffnungen auf einer Wand."""
    gap = (laenge - n * w) / (n + 1)
    return [oeffnung(gap + w / 2 + i * (w + gap), y, w, h, **kw) for i in range(n)]

def oeff_shape(o):
    x0, x1 = o["x"] - o["w"] / 2, o["x"] + o["w"] / 2
    y0, y1 = o["y"], o["y"] + o["h"]
    if not o["bogen"]:
        return box(x0, y0, x1, y1)
    rise = o["w"] * 0.22                      # Segmentbogen
    yr = y1 - rise
    R = (o["w"] ** 2 / 4 + rise ** 2) / (2 * rise)
    c = Point(o["x"], y1 - R).buffer(R, 96)
    return unary_union([box(x0, y0, x1, yr), c.intersection(box(x0, yr - 0.01, x1, y1))]).convex_hull

def zubehoer(o, shape, nr):
    """Einsatzteil hinter der Oeffnung."""
    art = o["art"]
    if art == "offen": return None
    rand = 2.5
    outer = shape.buffer(rand, join_style=2)
    if art == "fenster":
        cols = o["cols"] or max(1, round(o["w"] / 9))
        rows = o["rows"] or max(1, round(o["h"] / 9))
        steg = 0.9
        inner = shape.buffer(-steg, join_style=2)
        x0, y0, x1, y1 = shape.bounds
        bars = [box(x0 + (x1 - x0) * c / cols - steg / 2, y0, x0 + (x1 - x0) * c / cols + steg / 2, y1) for c in range(1, cols)]
        bars += [box(x0, y0 + (y1 - y0) * r / rows - steg / 2, x1, y0 + (y1 - y0) * r / rows + steg / 2) for r in range(1, rows)]
        panes = inner.difference(unary_union(bars)) if bars else inner
        holes = [p for p in geoms(panes) if p.area > 0.5]
        return Teil(f"Fensterrahmen {nr}", outer, holes, [])
    x0, y0, x1, y1 = shape.bounds
    if art == "tor":                          # Rolltor
        eng = clip_lines([LineString([(x0 - 1, y), (x1 + 1, y)]) for y in frange(y0 + 1.2, y1, 1.2)], shape)
        return Teil(f"Rolltor {nr}", outer, [], eng)
    if art == "holztor":                      # zweifluegeliges Brettertor
        eng = clip_lines([LineString([(x, y0 - 1), (x, y1 + 1)]) for x in frange(x0 + 1.6, x1, 1.6)], shape)
        mx = (x0 + x1) / 2
        eng += [[(mx - 0.3, y0), (mx - 0.3, y1)]]
        eng += clip_lines([LineString([(x0, y0 + 3), (mx - 1, y0 + (y1 - y0) * 0.6)]),
                           LineString([(x1, y0 + 3), (mx + 1, y0 + (y1 - y0) * 0.6)])], shape.buffer(-1.0))
        return Teil(f"Holztor {nr}", outer, [], eng)
    if art == "tuer":
        eng = ring_lines(shape.buffer(-1.5, join_style=2))
        eng += [[(x1 - 2.2, y0 + o["h"] * 0.45), (x1 - 2.2, y0 + o["h"] * 0.52)]]
        return Teil(f"Tuer {nr}", outer, [], eng)

# ---------------- Fachwerk ----------------
def schraffur(g, abstand=0.3):
    if g.is_empty: return []
    x0, y0, x1, y1 = g.bounds
    return fl(clip_lines([LineString([(x0 - 1, y), (x1 + 1, y)]) for y in frange(y0 + abstand / 2, y1, abstand)], g))

def flaeche(g, abstand=0.3):
    """Flaechengravur: Schraffur plus Umrisse, alles auf Ebene FLAECHE."""
    return schraffur(g, abstand) + fl([list(r.coords) for p in geoms(g) if p.geom_type == "Polygon" for r in [p.exterior] + list(p.interiors)])

def fachwerk(poly, w, h, r, levels, shapes, b=None, feld=None):
    """Balken als Flaechen: Schwellen/Raehme, Staender, Riegel, Streben, Giebel."""
    b = b or mm(200); feld = feld or mm(1100)
    bal = []
    for i, y in enumerate(levels):
        if i == 0: bal.append(box(0, y, w, y + b))
        elif i == len(levels) - 1: bal.append(box(0, y - b, w, y))
        else: bal.append(box(0, y - b, w, y + b))
    for y0, y1 in zip(levels[:-1], levels[1:]):
        ya, yb = y0 + b, y1 - b
        wins = [s.bounds for s in shapes if s.bounds[3] > ya + 0.5 and s.bounds[1] < yb - 0.5]
        posts = {b / 2 + T, w - b / 2 - T}
        for x0, _, x1, _ in wins: posts |= {x0 - b / 2, x1 + b / 2}
        posts = sorted(posts)
        voll = []
        for p, q in zip(posts[:-1], posts[1:]):
            inwin = any(x0 >= p - 0.1 and x1 <= q + 0.1 for x0, _, x1, _ in wins)
            n = 0 if inwin else int((q - p) // feld)
            voll += [p + (q - p) * k / (n + 1) for k in range(n + 1)]
        voll.append(posts[-1]); posts = sorted(set(round(v, 3) for v in voll))
        for p in posts: bal.append(box(p - b / 2, ya, p + b / 2, yb))
        for k, (p, q) in enumerate(zip(posts[:-1], posts[1:])):
            win = [wb for wb in wins if wb[0] >= p - 0.1 and wb[2] <= q + 0.1]
            if win:
                _, wy0, _, wy1 = win[0]
                if wy0 - b > ya + 0.5: bal.append(box(p, wy0 - b, q, wy0))
                if wy1 + b < yb - 0.5: bal.append(box(p, wy1, q, wy1 + b))
                continue
            ym = (ya + yb) / 2
            if k == 0:
                bal.append(LineString([(q, ya), (p, yb)]).buffer(b / 2, cap_style=2))
            elif k == len(posts) - 2:
                bal.append(LineString([(p, ya), (q, yb)]).buffer(b / 2, cap_style=2))
            else:
                bal.append(box(p, ym - b / 2, q, ym + b / 2))
    if r > 0:
        tri = Polygon([(0, h), (w, h), (w / 2, h + r)])
        bal.append(tri.difference(tri.buffer(-b, join_style=2)).difference(box(-1, -1, w + 1, h)))
        yk = h + r * 0.45
        bal.append(box(0, yk - b / 2, w, yk + b / 2).intersection(tri))
        for x in (w / 2, w * 0.27, w * 0.73):
            st = box(x - b / 2, h, x + b / 2, h + r).intersection(tri)
            if not any(st.intersects(s.buffer(0.3)) for s in shapes): bal.append(st)
    g = unary_union(bal).intersection(poly)
    for s in shapes: g = g.difference(s)
    g = g.difference(box(-1, -1, T + 0.3, 999)).difference(box(w - T - 0.3, -1, w + 1, 999))
    return flaeche(g)

# ---------------- Wand ----------------
def wand(name, w, h, tab, oeff=(), wandtextur="putz", giebel_r=0, sockel=None, linien=(), oben=None, fw=None, sockel_t="naturstein"):
    """Wand mit Zinken an beiden Seitenkanten. giebel_r>0 -> Giebeldreieck oben.
       oben: eigene Liste Punkte fuer die Oberkante (von rechts nach links)."""
    pts = finger_pts((w, 0), (w, h), tab)
    if oben: pts += oben
    elif giebel_r > 0: pts += [(w, h), (w / 2, h + giebel_r), (0, h)]
    pts += finger_pts((0, h), (0, 0), tab)
    poly = Polygon(pts).buffer(0)
    holes, extra, area = [], [], poly
    for i, o in enumerate(oeff):
        s = oeff_shape(o)
        if s.bounds[1] <= 0.01: poly = poly.difference(s)
        else: holes.append(s)
        area = area.difference(s.buffer(1.2, join_style=2))
        if o["bogen"] and wandtextur == "klinker":      # Rollschicht ueber dem Bogen
            arc = s.buffer(1.2).exterior.intersection(box(-1, s.bounds[3] - o["w"] * 0.22, w + 1, h + 99))
            extra += clip_lines([arc], poly)
            area = area.difference(s.buffer(1.6))
        if wandtextur in ("putz", "glatt", "fachwerk") and o["art"] == "fenster":   # Fensterbank
            x0, y0, x1, _ = s.bounds
            extra.append([(x0 - 0.8, y0 - 0.7), (x1 + 0.8, y0 - 0.7)])
    area = area.difference(box(-1, -1, T + 0.5, 999)).difference(box(w - T - 0.5, -1, w + 1, 999))
    if wandtextur == "fachwerk":
        eng = fachwerk(poly, w, h, giebel_r, fw, [oeff_shape(o) for o in oeff]) + extra
        eng += textur(area.intersection(box(-1, -1, w + 1, fw[0])), sockel_t)
    else:
        eng = textur(area, wandtextur, sockel) + extra
    la = poly.difference(box(-1, -1, T + 0.5, 999)).difference(box(w - T - 0.5, -1, w + 1, 999))
    for o in oeff: la = la.difference(oeff_shape(o).buffer(0.8, join_style=2))
    for y in ([sockel] if sockel else []) + list(linien):
        eng += clip_lines([LineString([(0, y), (w, y)])], la, 0.3)
    return Teil(name, poly, holes, eng), [(o, oeff_shape(o)) for o in oeff]

def rahmen_zuschnitt(z, wl):
    """Rahmen/Tor innen hinter einer Wandoeffnung (Wandkoordinaten): nicht unter die Wand-Unterkante
       (Bodenplatte) und nicht in Nachbarwaende bzw. deren Rahmen ragen lassen."""
    if not z: return z
    rr = 2.1 * T; b = z.outer.bounds
    k = box(rr, 0, wl - rr, 1e4)
    if b[1] < 0 or b[0] < rr or b[2] > wl - rr:
        z.outer = z.outer.intersection(k)
        z.holes = [h for h in (h_.intersection(k) for h_ in z.holes) if not h.is_empty]
        z.engrave = [l for l in z.engrave if all(k.buffer(0.01).contains(Point(p_)) for p_ in l)]
    return z if not z.outer.is_empty else None

# ---------------- Gebaeude (Kasten mit Sattel- oder Flachdach) ----------------
def gebaeude(name, L, B, H, neigung=0, wand_t="putz", dach_t="ziegel", seite_a=(), seite_b=(),
             giebel_a=(), giebel_b=(), ueberstand=3.0, boden=True, dach=True, sockel=None, linien=(),
             fw=None, sockel_t="naturstein"):
    """L = Laenge (Traufseiten), B = Breite (Giebelseiten), H = Traufhoehe, aussen."""
    teile, zub = [], []
    r = (B / 2) * math.tan(math.radians(neigung)) if neigung else 0
    zb = T if boden else 0.0
    posen = {
        "Traufwand A": (lambda x, y: (x, 0.0, y + zb), (0, -1, 0)),
        "Traufwand B": (lambda x, y: (L - x, B, y + zb), (0, 1, 0)),
        "Giebel A":    (lambda x, y: (0.0, B - x, y + zb), (-1, 0, 0)),
        "Giebel B":    (lambda x, y: (L, x, y + zb), (1, 0, 0)),
    }
    for nm, oe, wl, tab, rr in (("Traufwand A", seite_a, L, True, 0), ("Traufwand B", seite_b, L, True, 0),
                                ("Giebel A", giebel_a, B, False, r), ("Giebel B", giebel_b, B, False, r)):
        t, z = wand(nm, wl, H, tab, oe, wand_t, rr, sockel, linien, fw=fw, sockel_t=sockel_t)
        f, n = posen[nm]; setze(t, f, n); teile.append(t)
        zub += [(o, sh, f, n, wl) for o, sh in z]
    u = ueberstand
    if dach:
        if neigung:
            a = math.radians(neigung); ca, sa = math.cos(a), math.sin(a)
            # First: Dach A endet so, dass seine obere Kante unter Dach B liegt; Dach B laeuft darueber.
            sa_ = min((B / 2) / ca - T * math.cos(2 * a) / math.sin(2 * a), (B / 2) / ca)   # steil: Unterkante bis First
            sb_ = (B - (sa_ * ca - T * sa)) / ca
            for nm, ss in (("Dach A", sa_), ("Dach B", sb_)):
                p = box(0, 0, L + 2 * u, ss + u)
                t = Teil(nm, p, [], textur(p, dach_t))
                if nm == "Dach A":
                    setze(t, lambda x, y: (x - u, (y - u) * ca, zb + H + (y - u) * sa), (0, -sa, ca))
                else:
                    setze(t, lambda x, y: (L + u - x, B - (y - u) * ca, zb + H + (y - u) * sa), (0, sa, ca))
                teile.append(t)
            if r > 6: teile.append(Teil("Dach-Stuetzgiebel", Polygon([(T, 0), (B - T, 0), (B / 2, r - T * 1.2)]).buffer(0), [], []))
        else:
            p = box(0, 0, L + 2 * u, B + 2 * u)
            teile.append(setze(Teil("Dach", p, [], textur(p, dach_t)), lambda x, y: (x - u, y - u, zb + H), (0, 0, 1)))
    if boden:
        teile.append(setze(Teil("Bodenplatte", box(0, 0, L, B), led_loecher(name, L, B), []), lambda x, y: (x, y, 0.0), (0, 0, 1)))
    nr = 1
    belegt = {}                                        # je Wand: schon gesetzte Rahmen (Wandkoordinaten)
    for o, sh, f, n, wl in zub:
        z = zubehoer(o, sh, nr)
        if z and id(f) in belegt and z.outer.intersects(belegt[id(f)]):   # Nachbarrahmen nicht ueberlappen
            z.outer = z.outer.difference(belegt[id(f)].buffer(0.05))
            if z.outer.geom_type == "MultiPolygon": z.outer = max(z.outer.geoms, key=lambda g_: g_.area)
            z.engrave = [l for l in z.engrave if all(z.outer.buffer(0.05).contains(Point(p_)) for p_ in l)]
        if z: belegt[id(f)] = z.outer.union(belegt[id(f)]) if id(f) in belegt else z.outer
        if z:                                          # Rahmen/Tore innen hinter der Oeffnung: nicht in Bodenplatte
            b = z.outer.bounds                         # oder die Nachbarwaende ragen lassen
            rr = 2.1 * T                               # frei von Nachbarwand und deren Rahmen
            k = box(rr, 0, wl - rr, 1e4)
            if b[1] < 0 or b[0] < rr or b[2] > wl - rr:
                z.outer = z.outer.intersection(k)
                z.holes = [h.intersection(k) for h in z.holes]
                z.holes = [h for h in z.holes if not h.is_empty]
                z.engrave = [l for l in z.engrave if all(k.buffer(0.01).contains(Point(p_)) for p_ in l)]
        if z and not z.outer.is_empty:
            minx, miny = z.outer.bounds[:2]
            verschiebe(z, -minx, -miny)
            setze(z, lambda x, y, f=f, n=n, mx=minx, my=miny: tuple(fi - ni * T * 1.05 for fi, ni in zip(f(x + mx, y + my), n)),
                  n, "fenster" if z.name.startswith("Fenster") else "holz")
            teile.append(z); nr += 1
    return [umbenennen(t, name) for t in teile]

def dach_anschluss(teile, name, ende="anfang", u=3.0, rest=0.0):
    """Dachueberstand eines Anbaus auf der Seite kappen, an der er an ein anderes Gebaeude stoesst.
       ende="anfang": Giebel A (x = 0), "ende": Giebel B (x = L). rest = verbleibender Ueberstand."""
    for t in teile:
        if not t.name.startswith(name + " - Dach"): continue
        x0, y0, x1, y1 = t.outer.bounds
        L2 = x1 - x0                                    # = L + 2u
        a = t.name.endswith("Dach B")                   # Dach B ist in x gespiegelt
        if (ende == "anfang") != a: k = box(x0 + u - rest, y0 - 1, x1 + 1, y1 + 1)
        else: k = box(x0 - 1, y0 - 1, x1 - u + rest, y1 + 1)
        t.outer = t.outer.intersection(k)
        t.engrave = [l for l in t.engrave if all(k.contains(Point(p_)) for p_ in l)]
    return teile

# Gebaeudebeleuchtung: Bohrungen fuer normale LEDs (3 oder 5 mm) in der Bodenplatte, von unten eingesteckt
LICHT = dict(an=True, led=3.0, abstand=60.0, rand=12.0,
             ohne=("Sockel", "Schornstein", "Kamin", "Pfeiler", "Rauchabzug", "Unterbau", "Fundament", "Tunnel"))
# led = LED-Durchmesser (3 oder 5 mm; der Kragen liegt unter der Bodenplatte), abstand = je etwa so viele mm eine LED
def led_loecher(name, L, B):
    p = LICHT
    if not p["an"] or any(o in name for o in p["ohne"]) or min(L, B) < 2 * p["rand"]: return []
    nx = max(1, round((L - 2 * p["rand"]) / p["abstand"]) + 1) if L > 2 * p["rand"] + 10 else 1
    ny = 2 if B > 2 * p["abstand"] else 1
    xs = [L / 2] if nx == 1 else [p["rand"] + (L - 2 * p["rand"]) * i / (nx - 1) for i in range(nx)]
    ys = [B / 2] if ny == 1 else [B / 3, 2 * B / 3]
    return [Point(x, y).buffer(p["led"] / 2 + 0.1, 32) for x in xs for y in ys]

def umbenennen(t, prefix):
    t.name = f"{prefix} - {t.name}"; return t

def verschiebe(t, dx, dy):
    t.outer = affinity.translate(t.outer, dx, dy)
    t.holes = [affinity.translate(h, dx, dy) for h in t.holes]
    t.engrave = [_wie(l, [(x + dx, y + dy) for x, y in l]) for l in t.engrave]
    t.schnitt = [[(x + dx, y + dy) for x, y in l] for l in t.schnitt]
    if getattr(t, "falz", None): t.falz = [[(x + dx, y + dy) for x, y in l] for l in t.falz]
    if getattr(t, "nut", None): t.nut = [affinity.translate(g, dx, dy) for g in t.nut]
    return t

# ---------------- Turm (4 Waende, optional konisch) ----------------
def turm(name, wu, wo, h, wand_t="klinker", loecher=None, seiten=None):
    """Quadratischer Turm/Schornstein, unten wu, oben wo (aussen)."""
    teile = []
    d = (wu - wo) / 2
    for i, (nm, tab) in enumerate((("Seite A", True), ("Seite A", True), ("Seite B", False), ("Seite B", False))):
        if seiten: loecher = seiten[i]
        pts = finger_pts((wu, 0), (wu - d, h), tab) + finger_pts((d, h), (0, 0), tab)
        poly = Polygon(pts).buffer(0)
        holes = loecher(wu, wo, h) if loecher else []
        area = poly
        for hl in holes: area = area.difference(hl.buffer(0.8))
        inner = Polygon([(T + 0.5, 0), (wu - T - 0.5, 0), (wu - d - T - 0.5, h), (d + T + 0.5, h)])
        eng = textur(area.intersection(inner), wand_t)
        teile.append(Teil(f"{name} - {nm}", poly, holes, eng))
    k = lambda y: d * y / h
    posen = [(lambda x, y: (x, k(y), y), (0, -1, 0)), (lambda x, y: (wu - x, wu - k(y), y), (0, 1, 0)),
             (lambda x, y: (k(y), wu - x, y), (-1, 0, 0)), (lambda x, y: (wu - k(y), x, y), (1, 0, 0))]
    for t, (f, n) in zip(teile, posen): setze(t, f, n)
    return teile

def rahmen(name, aussen, innen):
    return Teil(name, box(0, 0, aussen, aussen), [box((aussen - innen) / 2, (aussen - innen) / 2,
                                                    (aussen + innen) / 2, (aussen + innen) / 2)], [])

def fachwerk_konisch(rand=2.2, feld=14.0, stab=1.4):
    """Fachwerk-Loecher fuer konische Tuerme (Stahlgittermast)."""
    def f(wu, wo, h):
        d = (wu - wo) / 2
        if wo - 2 * (T + rand) < 1.5 or wu - 2 * (T + rand) < 1.5: return []
        inner = Polygon([(T + rand, rand), (wu - T - rand, rand), (wu - d - T - rand, h - rand), (d + T + rand, h - rand)])
        n = max(1, round((h - 2 * rand) / feld))
        fh = (h - 2 * rand - (n - 1) * stab) / n
        out = []
        for i in range(n):
            y0 = rand + i * (fh + stab)
            cell = inner.intersection(box(0, y0, wu, y0 + fh))
            x0, _, x1, _ = cell.bounds
            diag = LineString([(x0, y0), (x1, y0 + fh)] if i % 2 == 0 else [(x1, y0), (x0, y0 + fh)]).buffer(stab / 2)
            out += [g for g in geoms(cell.difference(diag)) if g.area > 2]
        return out
    return f

def fachwerk_loecher(breite, hoehe, rand=2.2, feld=14.0, stab=1.4):
    """Loecher fuer eine Stahlfachwerk-Wand (Diagonalen)."""
    def f(wu, wo, h):
        x0, x1 = T + rand, wu - T - rand
        n = max(1, round((h - 2 * rand) / feld))
        fh = (h - 2 * rand - (n - 1) * stab) / n
        out = []
        for i in range(n):
            y0 = rand + i * (fh + stab)
            cell = box(x0, y0, x1, y0 + fh)
            diag = LineString([(x0, y0), (x1, y0 + fh)] if i % 2 == 0 else [(x1, y0), (x0, y0 + fh)]).buffer(stab / 2)
            out += [g for g in geoms(cell.difference(diag)) if g.area > 2]
        return out
    return f

# ---------------- Biegeholz (Living Hinge) ----------------
OHNE_GRAVUR = False    # True = Lasersatz nur mit Schnitten (zum Bekleben); Biegerillen fuer Finnkarton bleiben
BIEGUNG = "schlitze"   # "rillen" = Kerbbiegung fuer Finnkarton: Gravurrillen statt Durchbruechen

def biege_rechteck(name, breite, hoehe, laenge=16.0, luecke=3.0, abstand=1.1, rand=2.0):
    """Rechteck mit versetzten Schlitzen parallel zur Hoehe -> laesst sich um einen Zylinder biegen.
       Bei BIEGUNG == "rillen": durchgehende Gravurrillen (Innenseite!), fuer Finnkarton."""
    t = Teil(name, box(0, 0, breite, hoehe))
    if BIEGUNG == "rillen":
        t.engrave = fl([[(x, 0.3), (x, hoehe - 0.3)] for x in frange(rand, breite - rand, abstand * 1.4)])
        t.innen_rillen = True
        return t
    k = 0
    for x in frange(rand, breite - rand, abstand):
        off = 0 if k % 2 == 0 else (laenge + luecke) / 2
        y = -off
        while y < hoehe:
            a, b = max(y, 0.0), min(y + laenge, hoehe)
            if k % 2 == 0: a, b = max(a, rand), min(b, hoehe - rand) if y + laenge < hoehe else b
            if b - a > 1.0: t.schnitt.append([(x, a), (x, b)])
            y += laenge + luecke
        k += 1
    return t

def biege_kegel(name, r1, r2, h, laenge=14.0, luecke=3.0, abstand=1.1, teile=1):
    """Abwicklung eines Kegelstumpfs (r1 unten > r2 oben) als Ringsektor mit radialen Biegeschlitzen."""
    s_ = math.hypot(h, r1 - r2)
    R1 = r1 * s_ / (r1 - r2); R2 = R1 - s_
    th = 2 * math.pi * r1 / R1 / teile
    n = 96
    pts = [(R1 * math.cos(th * i / n), R1 * math.sin(th * i / n)) for i in range(n + 1)] + \
          [(R2 * math.cos(th * i / n), R2 * math.sin(th * i / n)) for i in range(n, -1, -1)]
    t = Teil(name, Polygon(pts))
    m = int(th * R2 / abstand)
    if BIEGUNG == "rillen":
        t.engrave = fl([[(R2 * math.cos(th * k / m) * 1.0 + 0.3 * math.cos(th * k / m), R2 * math.sin(th * k / m) + 0.3 * math.sin(th * k / m)),
                         ((R1 - 0.3) * math.cos(th * k / m), (R1 - 0.3) * math.sin(th * k / m))] for k in range(1, m, 1)])
        t.innen_rillen = True
        return t
    for k in range(1, m):
        a = th * k / m
        off = 0 if k % 2 == 0 else (laenge + luecke) / 2
        r = R2 - off
        while r < R1:
            ra, rb = max(r, R2 + (1.5 if k % 2 == 0 else 0)), min(r + laenge, R1 - (1.5 if k % 2 == 0 else 0))
            if rb - ra > 1.0:
                t.schnitt.append([(ra * math.cos(a), ra * math.sin(a)), (rb * math.cos(a), rb * math.sin(a))])
            r += laenge + luecke
    return t

def scheibe(name, r, loch=0.0):
    g = Point(0, 0).buffer(r, 96)
    return Teil(name, g, [Point(0, 0).buffer(loch, 32)] if loch else [], [])

def zylinder3d(name, cx, cy, z0, r1, r2, h, n=24, deckel=True):
    """Nur fuer die 3D-Ansicht: Mantel aus n Facetten (Zylinder/Kegelstumpf)."""
    out = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        B0 = (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z0); B1 = (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z0)
        T0 = (cx + r2 * math.cos(a0), cy + r2 * math.sin(a0), z0 + h); T1 = (cx + r2 * math.cos(a1), cy + r2 * math.sin(a1), z0 + h)
        f = lambda u, v, B0=B0, B1=B1, T0=T0, T1=T1: tuple((B0[k] + (B1[k] - B0[k]) * u) * (1 - v) + (T0[k] + (T1[k] - T0[k]) * u) * v for k in range(3))
        am = (a0 + a1) / 2
        t = Teil(f"{name} 3D {i}", box(0, 0, 1, 1)); t.pose = f; t.nur3d = True
        t.aussen = (math.cos(am), math.sin(am), (r1 - r2) / max(h, 1e-6)); out.append(t)
    out[0].zyl = (cx, cy, z0, r1, r2, h)
    if deckel:
        t = Teil(f"{name} 3D Deckel", Point(0, 0).buffer(r2, n)); t.nur3d = True; t.zyl_deckel = True
        t.pose = lambda x, y: (cx + x, cy + y, z0 + h); t.aussen = (0, 0, 1); out.append(t)
    return out

def quader3d(name, x0, y0, z0, dx, dy, dz, mat="holz"):
    """Nur 3D: Quader (6 Flaechen fuer die Ansicht); FreeCAD baut daraus einen echten Koerper."""
    out = []
    P = lambda x, y, z: (x0 + x, y0 + y, z0 + z)
    faces = [((0, 0, 0), (dx, 0, 0), (0, 0, dz), (0, -1, 0)), ((0, dy, 0), (dx, 0, 0), (0, 0, dz), (0, 1, 0)),
             ((0, 0, 0), (0, dy, 0), (0, 0, dz), (-1, 0, 0)), ((dx, 0, 0), (0, dy, 0), (0, 0, dz), (1, 0, 0)),
             ((0, 0, 0), (dx, 0, 0), (0, dy, 0), (0, 0, -1)), ((0, 0, dz), (dx, 0, 0), (0, dy, 0), (0, 0, 1))]
    for i, (o, u, v, n) in enumerate(faces):
        lu = math.sqrt(sum(c * c for c in u)); lv = math.sqrt(sum(c * c for c in v))
        t = Teil(f"{name} 3D {i}", box(0, 0, lu, lv)); t.nur3d = True; t.mat = mat
        t.pose = lambda a, b, o=o, u=u, v=v, lu=lu, lv=lv: P(o[0] + u[0] * a / lu + v[0] * b / lv, o[1] + u[1] * a / lu + v[1] * b / lv, o[2] + u[2] * a / lu + v[2] * b / lv)
        t.aussen = n
        if i == 0: t.quader = (x0, y0, z0, dx, dy, dz)
        else: t.quader_teil = True
        out.append(t)
    return out

# ---------------- Packen & Export ----------------
def kerf(t):
    k = KERF / 2
    if k <= 0: return
    t.outer = t.outer.buffer(k, join_style=2, mitre_limit=3)
    t.holes = [h.buffer(-k, join_style=2, mitre_limit=3) for h in t.holes]

def normalize(t):
    W, H = PLATTE
    minx, miny, maxx, maxy = t.outer.bounds
    w, h = maxx - minx, maxy - miny
    if (w > W - 2 * ABSTAND or h > H - 2 * ABSTAND) and h <= W - 2 * ABSTAND and w <= H - 2 * ABSTAND:
        t.outer = affinity.rotate(t.outer, 90, origin=(0, 0))
        t.holes = [affinity.rotate(g, 90, origin=(0, 0)) for g in t.holes]
        t.engrave = [_wie(l, [(-y, x) for x, y in l]) for l in t.engrave]
        t.schnitt = [[(-y, x) for x, y in l] for l in t.schnitt]
        if getattr(t, "falz", None): t.falz = [[(-y, x) for x, y in l] for l in t.falz]
        if getattr(t, "nut", None): t.nut = [affinity.rotate(g, 90, origin=(0, 0)) for g in t.nut]
    elif w > W - 2 * ABSTAND or h > H - 2 * ABSTAND:
        print(f"  WARNUNG: {t.name} passt nicht auf die Platte ({w:.0f} x {h:.0f} mm)")
    minx, miny = t.outer.bounds[:2]
    verschiebe(t, -minx, -miny)

def packen(teile):
    W, H = PLATTE
    teile = sorted(teile, key=lambda t: -t.outer.bounds[3])
    platten, sheets = [], []
    for t in teile:
        w, h = t.outer.bounds[2], t.outer.bounds[3]
        placed = False
        for si, sh in enumerate(sheets):
            for shelf in sh["shelves"]:
                if h <= shelf[1] and shelf[2] + w <= W - ABSTAND:
                    platten[si].append((t, shelf[2], shelf[0])); shelf[2] += w + ABSTAND; placed = True; break
            if not placed and sh["ytop"] + h <= H - ABSTAND:
                sh["shelves"].append([sh["ytop"], h, 2 * ABSTAND + w])
                platten[si].append((t, ABSTAND, sh["ytop"])); sh["ytop"] += h + ABSTAND; placed = True
            if placed: break
        if not placed:
            sheets.append({"shelves": [[ABSTAND, h, 2 * ABSTAND + w]], "ytop": 2 * ABSTAND + h})
            platten.append([(t, ABSTAND, ABSTAND)])
    return platten

FALZ_STRICH, FALZ_STEG = 3.0, 1.2    # Perforation an Faltkanten (FALZ_STEG = 0: durchgehende Ritzlinie)

def svg_id(name, vergeben):
    """Eindeutige, gueltige SVG-ID aus dem Teilenamen (gleiche Namen bekommen _2, _3 ...)."""
    import re, unicodedata
    b = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    b = re.sub(r"[^A-Za-z0-9]+", "_", b).strip("_") or "Teil"
    if not b[0].isalpha(): b = "T_" + b
    n = vergeben.get(b, 0) + 1; vergeben[b] = n
    return b if n == 1 else f"{b}_{n}"

def _xml(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def svg_gruppe(gid, name, ebenen):
    """Ein Teil als Gruppe; ebenen = [(Pfade, Farbe)] in Laser-Reihenfolge (Gravur vor Schnitt)."""
    innen = "".join(f'<path stroke="{farbe}" d="{d}"/>' for pfade, farbe in ebenen for d in pfade)
    return (f'<g id="{gid}" inkscape:label="{_xml(name)}" fill="none" stroke-width="0.1">'
            f'<title>{_xml(name)}</title>{innen}</g>\n')

def svg_datei(W, H, inhalt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'width="{W:g}mm" height="{H:g}mm" viewBox="0 0 {W:g} {H:g}">\n'
            '<!-- Farben = Ebenen: gruen FLAECHE, blau ENGRAVE, magenta FALZ, rot CUT. Jedes Teil ist eine eigene Gruppe. -->\n'
            + inhalt + '</svg>\n')

def falz_striche(l):
    (x0, y0), (x1, y1) = l[0], l[-1]
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-6: return []
    if FALZ_STEG <= 0: return [((x0, y0), (x1, y1))]
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    out, s = [], FALZ_STEG / 2
    while s < L - FALZ_STEG / 2:
        e = min(s + FALZ_STRICH, L - FALZ_STEG / 2)
        out.append(((x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)))
        s = e + FALZ_STEG
    return out

def rings(poly):
    for g in geoms(poly):
        if g.is_empty: continue
        yield list(g.exterior.coords)
        for i in g.interiors: yield list(i.coords)

ZUB_NAMEN = ("Boot ", "Leuchte ", "Schwellenrost", "Rahmenwange", "Seilhalter", "Bordscheibe", "Anlaufscheibe", "Stellarm", "Pferd", "Riesenrad - Antrieb ", "Fuehrungsscheibe", "Seilschuh", "Fuehrung", "Schalterhalter", "Fensterrahmen", "Rolltor", "Holztor", "Tuer ", "Gondel", "Mantel", "Kuppel ")
Z3_NAMEN = ("Antrieb - Ritzel", "Antrieb - Zahnrad", "Riesenrad - Antrieb Zahnkranz", "Riesenrad - Antrieb Ritzel")
G3 = 3.0   # Zahnraeder und tragende Teile immer aus 3 mm
SPERRHOLZ_PLATTEN = True   # bei 1,5 mm: filigrane/belastete Teile auf eigene Platten "_Sperrholz_1.5mm" (Rest: Finnkarton)
def ist_3mm(t):
    """Zahnraeder und tragende/beanspruchte Teile (Attribut trag=True): bei duennerem Material aus 3 mm."""
    return getattr(t, "trag", False) or any(t.name.endswith(z) or t.name.startswith(z) for z in Z3_NAMEN)

# Teile, die bei 1,5 mm Finnkarton besser aus 1,5-mm-Sperrholz gelasert werden (filigran oder belastet)
SPERRHOLZ_NAMEN = ("Fachwerk", "Gelaender", "Mast", "Leuchte ", "signal ", "Schwellenrost", "Rahmenwange", "Radkranz",
                   "Speiche", "Fluegel", "Rotor", "Stellarm", "Seilschuh", "Kufe", "Laufwerk", "Zugseilklemme", "Querjoch",
                   "Ausleger", "Strebe", "Bock", "Pfosten", "Zaun", "Oberleitung", "Schute", "Seilhalter", "Bordscheibe",
                   "Stellring", "Lagersitz", "Lagerdeckel", "Seilscheibe", "Antriebsscheibe", "Umlenkscheibe", "Spannscheibe",
                   "Grundplatte", "Fahrbahn", "Pfeiler", "Laufsteg", "Boot", "Riemen", "Stuetze", "Treppe", "Leiter")
def ist_sperrholz(t):
    """Bei Finnkarton (1,5 mm) besser aus Sperrholz: filigrane oder mechanisch belastete Teile."""
    return not ist_3mm(t) and any(z in t.name for z in SPERRHOLZ_NAMEN)
def ist_zubehoer(t):
    return not ist_3mm(t) and (getattr(t, "duenn", False) or any(z in t.name + " " for z in ZUB_NAMEN))
def dicke(t):
    """Tatsaechliche Materialstaerke eines Teils."""
    if ist_3mm(t): return G3
    if T > 1.6 and ist_zubehoer(t): return 1.5
    return T

def export(modell, teile, ordner="ausgabe"):
    """Bei T > 1.5 werden Fenster/Tore auf eigene Platten (aus duennem Material) gelegt;
    Zahnraeder und tragende Teile kommen bei duennerem Material auf eigene 3-mm-Sperrholzplatten,
    bei 1,5 mm filigrane/belastete Teile auf eigene Sperrholz-Platten (Hauptplatten: Finnkarton)."""
    z3 = [t for t in teile if ist_3mm(t) and not getattr(t, "nur3d", False)]
    if z3 and T < 2.9:
        rest = [t for t in teile if not ist_3mm(t)]
        return export(modell, rest, ordner) + _export(modell, z3, ordner, "_Sperrholz_3mm")
    if T < 1.6 and SPERRHOLZ_PLATTEN:
        sh = [t for t in teile if ist_sperrholz(t) and not getattr(t, "nur3d", False)]
        if sh and len(sh) < len([t for t in teile if not getattr(t, "nur3d", False)]):
            rest = [t for t in teile if not ist_sperrholz(t)]
            return _export(modell, rest, ordner) + _export(modell, sh, ordner, "_Sperrholz_1.5mm")
    if T > 1.6:
        zub = [t for t in teile if ist_zubehoer(t)]
        rest = [t for t in teile if not ist_zubehoer(t)]
        d = _export(modell, rest, ordner)
        if [t for t in zub if not getattr(t, "nur3d", False)]: d += _export(modell, zub, ordner, "_Fenster_Gondeln_1.5mm")
        return d
    return _export(modell, teile, ordner)

def _export(modell, teile, ordner, suffix=""):
    teile = [t for t in teile if not getattr(t, "nur3d", False)]
    for t in teile: kerf(t); normalize(t)
    platten = packen(teile)
    W, H = PLATTE
    os.makedirs(os.path.join(ordner, modell), exist_ok=True)
    dateien = []
    for nr, items in enumerate(platten, 1):
        base = os.path.join(ordner, modell, f"{modell}{suffix}_Platte{nr}")
        gruppen, nut = [], []          # SVG: eine Gruppe je Teil (einzeln verschiebbar); nut: (Name, Ringe) fuer die Rueckseite
        import ezdxf   # nur fuer den DXF-Export noetig (nicht in FreeCAD)
        doc = ezdxf.new("R2010"); doc.header["$INSUNITS"] = 4
        doc.layers.add("CUT", color=1); doc.layers.add("ENGRAVE", color=5); doc.layers.add("FLAECHE", color=3)
        doc.layers.add("FALZ", color=6)
        msp = doc.modelspace()
        namen = {}
        for t, dx, dy in items:
            cut, eng, fla, falz, tnut = [], [], [], [], []
            ph = t.outer.bounds[3]
            sv = lambda p: f"{p[0] + dx:.3f},{dy + ph - p[1]:.3f}"
            oy = H - dy - ph
            for g in [t.outer] + t.holes:
                for ring in rings(g):
                    cut.append("M" + " L".join(sv(p) for p in ring) + " Z")
                    msp.add_lwpolyline([(x + dx, y + oy) for x, y in ring[:-1]], close=True, dxfattribs={"layer": "CUT"})
            for l in t.schnitt:
                cut.append("M" + " L".join(sv(p) for p in l))
                msp.add_lwpolyline([(x + dx, y + oy) for x, y in l], dxfattribs={"layer": "CUT"})
            for l in getattr(t, "falz", []):                     # Faltkanten: Perforation (Schnitt mit Stegen)
                for a_, b_ in falz_striche(l):
                    falz.append("M" + sv(a_) + " L" + sv(b_))
                    msp.add_line((a_[0] + dx, a_[1] + oy), (b_[0] + dx, b_[1] + oy), dxfattribs={"layer": "FALZ"})
            for g in getattr(t, "nut", []):                       # Nuten fuer die Rueckseite (gespiegelt)
                for ring in rings(g):
                    tnut.append([(W - (x + dx), y + oy) for x, y in ring])
            marken = [_wie(l, l) for l in getattr(t, "marken", [])] if OHNE_GRAVUR else []   # Klebemarken
            for l in ([] if OHNE_GRAVUR and not getattr(t, "innen_rillen", False) else t.engrave) + marken:
                ziel, lay = (fla, "FLAECHE") if isinstance(l, FL) else (eng, "ENGRAVE")
                ziel.append("M" + " L".join(sv(p) for p in l))
                msp.add_lwpolyline([(x + dx, y + oy) for x, y in l], dxfattribs={"layer": lay})
            gid = svg_id(t.name, namen)
            gruppen.append(svg_gruppe(gid, t.name, [(fla, "#00a000"), (eng, "#0000ff"), (falz, "#ff00ff"), (cut, "#ff0000")]))
            if tnut: nut.append((gid, t.name, tnut))
        open(base + ".svg", "w").write(svg_datei(W, H, "".join(gruppen)))
        if nut:                                                  # Rueckseite: Platte um die senkrechte Achse wenden
            d2 = ezdxf.new("R2010"); d2.header["$INSUNITS"] = 4; d2.layers.add("NUT", color=3)
            m2 = d2.modelspace()
            ng = []
            for gid, name, rr in nut:
                hat = []
                for r in rr:
                    pg = Polygon(r)
                    hat += [list(l) for l in clip_lines([LineString([(pg.bounds[0] - 1, yy), (pg.bounds[2] + 1, yy)]) for yy in frange(pg.bounds[1] + 0.1, pg.bounds[3], 0.2)], pg)]
                pfade = ["M" + " L".join(f"{x:.3f},{H - y:.3f}" for x, y in r) + "Z" for r in rr] + \
                        ["M" + " L".join(f"{x:.3f},{H - y:.3f}" for x, y in l) for l in hat]
                ng.append(svg_gruppe(gid, name + " (Rueckseite)", [(pfade, "#00a000")]))
                for r in rr: m2.add_lwpolyline(r, close=True, dxfattribs={"layer": "NUT"})
                for l in hat: m2.add_lwpolyline(l, dxfattribs={"layer": "NUT"})
            rahmen = f'<g id="RAHMEN" fill="none" stroke="#999999" stroke-width="0.1"><path d="M0,0 L{W},0 L{W},{H} L0,{H} Z"/></g>\n'
            open(base + "_Rueckseite.svg", "w").write(svg_datei(W, H, "".join(ng) + rahmen))
            d2.saveas(base + "_Rueckseite.dxf")
        doc.saveas(base + ".dxf")
        dateien.append(base + ".svg")
        print(f"  Platte {nr}: {len(items)} Teile")
    return dateien
