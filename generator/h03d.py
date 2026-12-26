"""
3D-Ansichten der zusammengesetzten Modelle
Standard: Z-Buffer-Raster (verdeckte Flaechen exakt), Kanten aus Teilegrenzen, Gravuren nur sichtbar.
Alternativ Vektor-Maleralgorithmus (H03D_VEKTOR=1), der bei verschachtelten Flaechen falsch sortieren kann.
Taxis Instruments
"""
import os
import numpy as np
import math
import cairocffi as cairo
from shapely.geometry import box as _box

HOLZ = (0.93, 0.84, 0.66)
GLAS = (0.30, 0.38, 0.45)
LINIE = (0.45, 0.30, 0.15)
LICHT = (-0.45, -0.65, 0.75)

def _norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1
    return tuple(c / l for c in v)

def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def _rings(g):
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon": continue
        yield list(p.exterior.coords), [list(i.coords) for i in p.interiors]

def kamera(phi, elev=28):
    p, e = math.radians(phi), math.radians(elev)
    c = (-math.sin(p) * math.cos(e), -math.cos(p) * math.cos(e), math.sin(e))
    r = (math.cos(p), -math.sin(p), 0.0)
    u = _cross(c, r)
    return c, r, u

def flaechen(teile, cam):
    c, r, u = cam
    L = _norm(tuple(0.55 * c[i] - 0.45 * r[i] + (0.6 if i == 2 else 0) for i in range(3)))
    out = []
    for t in teile:
        if not t.pose: continue
        f = t.pose
        polys = []
        for ext, ints in ([(list(g.exterior.coords), [list(i.coords) for i in g.interiors])
                           for g in getattr(t.outer, "geoms", [t.outer]) if g.geom_type == "Polygon"]):
            holes = ints + [list(h.exterior.coords) for h in t.holes if h.geom_type == "Polygon"] + \
                    [list(p.exterior.coords) for h in t.holes if h.geom_type == "MultiPolygon" for p in h.geoms]
            polys.append(([f(*p) for p in ext], [[f(*p) for p in h] for h in holes]))
        if not polys: continue
        o = t.outer
        ob = o.bounds
        oc = o.intersection(_box(ob[0] - 1, 0, ob[2] + 1, ob[3] + 1)) if ob[1] < -0.5 else o   # Laschen ignorieren
        og = max(getattr(oc, "geoms", [oc]), key=lambda g: g.area) if not oc.is_empty else o
        pts = [f(*p) for p in og.exterior.coords] if og.geom_type == "Polygon" else polys[0][0]
        cen = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
        cx, cy = t.outer.centroid.x, t.outer.centroid.y
        p0, px, py = f(cx, cy), f(cx + 1, cy), f(cx, cy + 1)
        n = _norm(_cross(tuple(a - b for a, b in zip(px, p0)), tuple(a - b for a, b in zip(py, p0))))
        if _dot(n, c) < 0: n = tuple(-v for v in n)
        hell = 0.62 + 0.38 * max(0.0, _dot(n, L))
        sichtbar = (t.aussen is None) or _dot(t.aussen, c) > 0
        eng = [[f(*p) for p in l] for l in t.engrave] if sichtbar else []
        out.append(dict(tiefe=_dot(cen, c), polys=polys, hell=hell, mat=t.mat, eng=eng, p0=p0, n=n, opts=pts))
    return ordnen(out, cam)

def ordnen(fl, cam):
    """Maleralgorithmus mit Ebenentest (Newell) statt nur Schwerpunkt-Tiefe."""
    import heapq
    c, r, u = cam
    for d in fl:
        pts = d["opts"]
        sx = [_dot(p, r) for p in pts]; sy = [_dot(p, u) for p in pts]
        d["bb"] = (min(sx), min(sy), max(sx), max(sy))
        d["pts"] = pts
    def vorn(a, b, eps=0.05):
        """True wenn alle Punkte von b auf der Kameraseite der Ebene von a liegen."""
        return all(_dot(tuple(p[i] - a["p0"][i] for i in range(3)), a["n"]) >= -eps for p in b["pts"])
    n = len(fl)
    nach = [[] for _ in range(n)]; grad = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            A, B = fl[i], fl[j]
            if A["bb"][2] < B["bb"][0] or B["bb"][2] < A["bb"][0] or A["bb"][3] < B["bb"][1] or B["bb"][3] < A["bb"][1]:
                continue
            bv, av = vorn(A, B), vorn(B, A)
            if bv and not av: nach[i].append(j); grad[j] += 1
            elif av and not bv: nach[j].append(i); grad[i] += 1
            elif not av and not bv:
                bh = all(_dot(tuple(p[k] - A["p0"][k] for k in range(3)), A["n"]) <= 0.05 for p in B["pts"])
                ah = all(_dot(tuple(p[k] - B["p0"][k] for k in range(3)), B["n"]) <= 0.05 for p in A["pts"])
                if bh and not ah: nach[j].append(i); grad[i] += 1
                elif ah and not bh: nach[i].append(j); grad[j] += 1
    heap = [(fl[i]["tiefe"], i) for i in range(n) if grad[i] == 0]
    heapq.heapify(heap); erledigt = [False] * n; out = []
    while len(out) < n:
        if not heap:                                   # Zyklus: weitesten Rest nehmen
            k = min((fl[i]["tiefe"], i) for i in range(n) if not erledigt[i])[1]
            grad[k] = 0; heapq.heappush(heap, (fl[k]["tiefe"], k))
        _, i = heapq.heappop(heap)
        if erledigt[i]: continue
        erledigt[i] = True; out.append(fl[i])
        for j in nach[i]:
            grad[j] -= 1
            if grad[j] == 0 and not erledigt[j]: heapq.heappush(heap, (fl[j]["tiefe"], j))
    return out

def zeichne(ctx, teile, phi, x0, y0, w, h, elev=28):
    cam = kamera(phi, elev)
    c, r, u = cam
    fl = flaechen(teile, cam)
    proj = lambda p: (_dot(p, r), -_dot(p, u))
    xs, ys = [], []
    for d in fl:
        for ext, _ in d["polys"]:
            for p in ext:
                a, b = proj(p); xs.append(a); ys.append(b)
    if not xs: return
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    sc = min(w / bw, h / bh) * 0.92
    ox = x0 + (w - bw * sc) / 2 - min(xs) * sc
    oy = y0 + (h - bh * sc) / 2 - min(ys) * sc
    P = lambda p: (lambda q: (ox + q[0] * sc, oy + q[1] * sc))(proj(p))
    lw = max(0.35, sc * 0.12)
    for d in fl:
        basis = {"seil": (0.15, 0.15, 0.15), "servo": (0.30, 0.50, 0.85), "metall": (0.62, 0.64, 0.68), "weiss": (0.95, 0.95, 0.95)}.get(d["mat"], HOLZ)
        col = tuple(v * d["hell"] for v in basis)
        for ext, holes in d["polys"]:
            ctx.new_path()
            for ring in [ext] + holes:
                q = [P(p) for p in ring]
                ctx.move_to(*q[0])
                for pt in q[1:]: ctx.line_to(*pt)
                ctx.close_path()
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            ctx.set_source_rgb(*col); ctx.fill_preserve()
            ctx.set_source_rgb(*LINIE); ctx.set_line_width(lw); ctx.stroke()
            if d["mat"] == "fenster":
                for ring in holes:
                    q = [P(p) for p in ring]
                    ctx.move_to(*q[0])
                    for pt in q[1:]: ctx.line_to(*pt)
                    ctx.close_path()
                ctx.set_source_rgb(*GLAS); ctx.fill()
        if d["eng"]:
            ctx.set_source_rgba(*LINIE, 0.55); ctx.set_line_width(lw * 0.45)
            for l in d["eng"]:
                q = [P(p) for p in l]
                ctx.move_to(*q[0])
                for pt in q[1:]: ctx.line_to(*pt)
            ctx.stroke()

# ---------------- Z-Buffer-Raster ----------------
_CACHE = {}

def _maske(pts_list, bw, bh, x0, y0, linie=None):
    """Polygon(e) (Pixelkoordinaten) als Maske bw x bh ab (x0, y0); linie = Strichbreite fuer Linien."""
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, bw)
    surf = cairo.ImageSurface(cairo.FORMAT_A8, bw, bh)
    ctx = cairo.Context(surf); ctx.set_antialias(cairo.ANTIALIAS_NONE)
    ctx.translate(-x0, -y0)
    for ring in pts_list:
        ctx.move_to(*ring[0])
        for q in ring[1:]: ctx.line_to(*q)
        if linie is None: ctx.close_path()
    if linie is None:
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.fill()
    else:
        ctx.set_line_width(linie); ctx.stroke()
    surf.flush()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(bh, st)[:, :bw]
    return a > 127

def raster(teile, phi, w, h, ppt=4.0, elev=28):
    key = (id(teile), len(teile), phi, round(w, 2), round(h, 2), ppt)
    if key in _CACHE: return _CACHE[key]
    cam = kamera(phi, elev); c, r, u = cam
    fl = flaechen(teile, cam)
    proj = lambda p: (_dot(p, r), -_dot(p, u))
    xs, ys = [], []
    for d in fl:
        for ext, _ in d["polys"]:
            for p in ext:
                a, b = proj(p); xs.append(a); ys.append(b)
    Wp, Hp = int(w * ppt), int(h * ppt)
    col = np.ones((Hp, Wp, 3), np.float32)
    if not xs:
        _CACHE[key] = (col, Wp, Hp); return _CACHE[key]
    bw_, bh_ = (max(xs) - min(xs)) or 1, (max(ys) - min(ys)) or 1
    sc = min(w / bw_, h / bh_) * 0.92 * ppt
    ox = (Wp - bw_ * sc) / 2 - min(xs) * sc; oy = (Hp - bh_ * sc) / 2 - min(ys) * sc
    P = lambda p: (lambda q: (ox + q[0] * sc, oy + q[1] * sc))(proj(p))
    zb = np.full((Hp, Wp), -np.inf, np.float32)
    idb = np.full((Hp, Wp), -1, np.int32)
    farben = {"seil": (0.15, 0.15, 0.15), "servo": (0.30, 0.50, 0.85), "metall": (0.62, 0.64, 0.68), "weiss": (0.95, 0.95, 0.95)}
    def flaeche(rings_w, farbe, k, dz=0.0):
        ext = rings_w[0]
        q = [[P(p) for p in ring] for ring in rings_w]
        e2 = q[0]
        A = 0.5 * sum(e2[i][0] * e2[i - 1][1] - e2[i - 1][0] * e2[i][1] for i in range(len(e2)))
        if abs(A) < 0.6: return                         # Flaeche steht hochkant zur Kamera
        x0 = max(0, int(min(p[0] for p in e2)) - 1); x1 = min(Wp, int(max(p[0] for p in e2)) + 2)
        y0 = max(0, int(min(p[1] for p in e2)) - 1); y1 = min(Hp, int(max(p[1] for p in e2)) + 2)
        if x1 <= x0 or y1 <= y0: return
        m = _maske(q, x1 - x0, y1 - y0, x0, y0)
        if not m.any(): return
        # Tiefe als Ebene ueber den Bildkoordinaten (Ausgleichsrechnung ueber die Randpunkte)
        M_ = np.array([[px, py, 1.0] for px, py in e2]); z_ = np.array([_dot(p, c) for p in ext])
        try: kf, *_ = np.linalg.lstsq(M_, z_, rcond=None)
        except Exception: return
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        tief = (kf[0] * gx + kf[1] * gy + kf[2] - dz).astype(np.float32)
        sub = zb[y0:y1, x0:x1]
        ok = m & (tief > sub)
        sub[ok] = tief[ok]
        col[y0:y1, x0:x1][ok] = farbe
        idb[y0:y1, x0:x1][ok] = k
    for k, d in enumerate(fl):
        basis = farben.get(d["mat"], HOLZ)
        f_ = np.array([v * d["hell"] for v in basis], np.float32)
        for ext, holes in d["polys"]:
            flaeche([ext] + holes, f_, k)
            if d["mat"] == "fenster":                    # Glas hinter dem Rahmen
                for hring in holes:
                    flaeche([hring], np.array(GLAS, np.float32), -2, dz=0.08)
    # Gravuren: nur dort, wo die eigene Flaeche sichtbar ist
    lin = np.array(LINIE, np.float32)
    for k, d in enumerate(fl):
        if not d["eng"]: continue
        q = [[P(p) for p in l] for l in d["eng"] if len(l) > 1]
        if not q: continue
        x0 = max(0, int(min(p[0] for l in q for p in l)) - 2); x1 = min(Wp, int(max(p[0] for l in q for p in l)) + 3)
        y0 = max(0, int(min(p[1] for l in q for p in l)) - 2); y1 = min(Hp, int(max(p[1] for l in q for p in l)) + 3)
        if x1 <= x0 or y1 <= y0: continue
        m = _maske(q, x1 - x0, y1 - y0, x0, y0, linie=max(1.0, ppt * 0.18)) & (idb[y0:y1, x0:x1] == k)
        blk = col[y0:y1, x0:x1]
        blk[m] = blk[m] * 0.45 + lin * 0.55
    # Kanten: Grenzen zwischen Teilen und zum Hintergrund
    kante = np.zeros((Hp, Wp), bool)
    kante[:, 1:] |= idb[:, 1:] != idb[:, :-1]; kante[1:, :] |= idb[1:, :] != idb[:-1, :]
    kante[:, :-1] |= kante[:, 1:].copy(); kante[:-1, :] |= kante[1:, :].copy()     # etwas kraeftiger
    hint = (idb == -1)
    kante &= ~(hint & np.roll(hint, 1, 0) & np.roll(hint, 1, 1))
    col[kante] = col[kante] * 0.15 + lin * 0.85
    _CACHE[key] = (col, Wp, Hp)
    return _CACHE[key]

def zeichne_raster(ctx, teile, phi, x0, y0, w, h, elev=28, ppt=3.0):
    col, Wp, Hp = raster(teile, phi, w, h, ppt, elev)
    k = 2                                               # 2x2 mitteln (Kantenglaettung)
    Hk, Wk = Hp // k * k, Wp // k * k
    c2 = col[:Hk, :Wk].reshape(Hk // k, k, Wk // k, k, 3).mean(axis=(1, 3))
    b8 = (np.clip(c2, 0, 1) * 255).astype(np.uint8)
    hh, ww = b8.shape[:2]
    buf = np.zeros((hh, ww, 4), np.uint8); buf[..., 0] = b8[..., 2]; buf[..., 1] = b8[..., 1]; buf[..., 2] = b8[..., 0]; buf[..., 3] = 255
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_RGB24, ww)
    if st != ww * 4:
        pad = np.zeros((hh, st), np.uint8); pad[:, :ww * 4] = buf.reshape(hh, ww * 4); data = bytearray(pad.tobytes())
    else:
        data = bytearray(buf.tobytes())
    img = cairo.ImageSurface.create_for_data(data, cairo.FORMAT_RGB24, ww, hh, st)
    ctx.save(); ctx.translate(x0, y0); ctx.scale(w / ww, h / hh)
    ctx.set_source_surface(img, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()

def seite(ctx, titel, teile, W, H, info=""):
    ctx.set_source_rgb(1, 1, 1); ctx.paint()
    ctx.set_source_rgb(0.2, 0.2, 0.2)
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(H * 0.035); ctx.move_to(W * 0.03, H * 0.06); ctx.show_text(titel)
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(H * 0.018); ctx.move_to(W * 0.03, H * 0.095); ctx.show_text(info)
    ctx.move_to(W * 0.03, H * 0.975); ctx.show_text("Ansicht vorn links")
    ctx.move_to(W * 0.53, H * 0.975); ctx.show_text("Ansicht hinten rechts")
    ctx.move_to(W * 0.80, H * 0.06); ctx.show_text("Taxis Instruments")
    z = zeichne if os.environ.get("H03D_VEKTOR") else zeichne_raster
    z(ctx, teile, 38, W * 0.02, H * 0.11, W * 0.47, H * 0.84)
    z(ctx, teile, 218, W * 0.51, H * 0.11, W * 0.47, H * 0.84)

def ansichten(titel, teile, pdf_pfad, png_pfad=None, platte=(400, 300), info=""):
    W, H = platte[0] * 72 / 25.4, platte[1] * 72 / 25.4
    surf = cairo.PDFSurface(pdf_pfad, W, H)
    seite(cairo.Context(surf), titel, teile, W, H, info); surf.finish()
    if png_pfad:
        k = 1400 / W
        img = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * k), int(H * k))
        ctx = cairo.Context(img); ctx.scale(k, k)
        seite(ctx, titel, teile, W, H, info); img.write_to_png(png_pfad)
    _CACHE.clear()                                      # Rasterbilder nicht ueber Modelle hinweg aufheben
