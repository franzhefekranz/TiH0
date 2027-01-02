#!/usr/bin/env python3
# TiH0 - Laserschnitt-Modelle in H0
# Copyright (c) 2026 Taxis Instruments
"""Farbige Druckvorlagen zum Bekleben (A4, Massstab 1:1).

Fuer jedes sichtbare Teil mit Oberflaeche (Wand, Giebel, Dach, Tuer, Tor, Fensterrahmen ...) entsteht ein
farbiger Aufkleber in der Form des Teils. Die Fugen (Klinker, Ziegel, Bretter ...) liegen genau wie die
Gravur, Fachwerkbalken sind gefuellt, Fenster- und Tueroeffnungen sind als Schnittlinie markiert.

  python3 werkzeuge/druckvorlagen.py                 # alle Modelle, 1,5 mm
  python3 werkzeuge/druckvorlagen.py Kirche Bahnhof  # nur diese
  python3 werkzeuge/druckvorlagen.py --t 3           # Masse fuer den 3-mm-Satz

Ergebnis: ausgabe_druck_<t>mm/<Modell>_Druckvorlage_A4.pdf
Drucken mit 100 % (nicht "an Seite anpassen"), am besten auf selbstklebendes Papier oder mattes Fotopapier;
die 50-mm-Messlinie auf jeder Seite zeigt, ob der Massstab stimmt.
"""
import argparse, math, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "generator"))

import cairocffi as cairo
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

PT = 72 / 25.4                      # Punkte je mm
A4 = (210.0, 297.0)
RAND, KOPF, FUSS, ABST, TEXT = 10.0, 14.0, 8.0, 3.0, 2.6

# Farben je Oberflaeche: Grundfarbe, Fugenfarbe, Fugenbreite mm
FARBEN = {
    "klinker":    ("#9b4a34", "#d8d0c2", 0.16),
    "ziegel":     ("#a94b30", "#6d2c1b", 0.14),
    "schiefer":   ("#4b535c", "#808a94", 0.12),
    "naturstein": ("#a59a86", "#5e5446", 0.14),
    "putz":       ("#e4d9c0", "#c9bda2", 0.10),
    "glatt":      ("#cdcdcd", "#a8a8a8", 0.10),
    "bretter":    ("#8a6038", "#4e341f", 0.14),
    "bohlen":     ("#7d5733", "#4e341f", 0.14),
    "blech":      ("#8f969c", "#c6cbcf", 0.14),
    "trapez":     ("#8f969c", "#c6cbcf", 0.14),
    "beton":      ("#b4b2ab", "#8c8a83", 0.12),
    "platten":    ("#bebbb3", "#8c8a83", 0.12),
    "pappe":      ("#3b3b3d", "#5e5e62", 0.12),
    "grosstafel": ("#d3cec1", "#8e8a80", 0.14),
}
FACHWERK = "#4a2f1c"                 # Balken (Flaechengravur)
GEFACH = "#efe8d8"                   # Putz zwischen den Balken
NAMEN = [                            # Teile ohne eigene Oberflaechenart: Farbe nach dem Namen
    (r"Fensterrahmen|Fenster", ("#f3f2ec", "#b9b7ad", 0.10)),
    (r"Rolltor", ("#9aa0a6", "#c8ccd0", 0.14)),
    (r"Holztor|Tuer|Tor\b", ("#5c3c25", "#3a2515", 0.14)),
    (r"Dach", FARBEN["ziegel"]),
]
AUSLASSEN = re.compile(r"Bodenplatte|Stuetzgiebel|Zwischendecke|Elektronik|Achse|Lager|Motor|Servo|Sensor")


def farbe(hexs):
    h = hexs.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


class Aufkleber:
    """Ein Teil als 2D-Aufkleber in Teil-Koordinaten (mm)."""

    def __init__(self, q):
        from h0lib import FL, TX
        self.name = q.name
        outer = getattr(q, "outer0", q.outer)
        holes = getattr(q, "holes0", q.holes)
        # Zapfen und Zinken am Rand weglassen: Aussenkontur "oeffnen" (entfernt Vorspruenge bis ca. 2 mm)
        ext = unary_union([Polygon(p.exterior) for p in polys(outer.buffer(0))])
        g = ext.buffer(-1.05, join_style=2).buffer(1.05, join_style=2)
        if g.is_empty or g.area < 0.6 * ext.area: g = ext
        g = g.intersection(ext)
        for p in polys(outer.buffer(0)):
            for r in p.interiors: g = g.difference(Polygon(r))
        for h in holes:
            g = g.difference(h)
        self.form = g.buffer(0)
        self.loecher = unary_union([h for h in holes if not h.is_empty]) if holes else Polygon()
        self.art = q.textur
        self.fugen = [l for l in q.engrave if not isinstance(l, FL)]
        self.kurz = q.name.split(" - ", 1)[-1] if " - " in q.name else q.name
        ringe = [Polygon(l) for l in q.engrave if isinstance(l, FL) and len(l) > 3 and tuple(l[0]) == tuple(l[-1])]
        self.balken = Polygon()
        if ringe:                                        # Flaechen (Fachwerk): Ringe gerade/ungerade fuellen
            acc = Polygon()
            for r in ringe:
                r = r.buffer(0)
                acc = acc.symmetric_difference(r)
            self.balken = acc.intersection(self.form)
        # weitere Oberflaechen im selben Teil (z. B. Natursteinsockel unter Fachwerk): eigene Farbflaeche
        arten = {}
        for l in self.fugen:
            if isinstance(l, TX) and l.art: arten.setdefault(l.art, []).append(l)
        haupt = None if not self.balken.is_empty else self.art
        self.zonen = []
        for art, ls in arten.items():
            if art == haupt or art not in FARBEN: continue
            xs = [c[0] for l in ls for c in l]; ys = [c[1] for l in ls for c in l]
            x0, y0, x1, y1 = self.form.bounds
            zb = box(x0, min(ys) - 0.6, x1, max(ys) + 0.6)
            if min(ys) - y0 < 3: zb = box(x0, y0, x1, max(ys) + 0.6)          # Sockel: bis zur Unterkante
            self.zonen.append((zb.intersection(self.form), FARBEN[art][0]))
        self.farben = self._farben()

    def _farben(self):
        if not self.balken.is_empty:                     # Fachwerk: helle Gefache, Sockel als eigene Zone
            return (GEFACH, "#c9bda2", 0.10)
        if self.art in FARBEN:
            return FARBEN[self.art]
        for muster, f in NAMEN:
            if re.search(muster, self.name):
                return f
        if not self.balken.is_empty:
            return (GEFACH, "#c9bda2", 0.10)
        return None

    def druckbar(self):
        return self.farben is not None and not self.form.is_empty and not AUSLASSEN.search(self.name)

    def bounds(self):
        return self.form.bounds


def zeichne(ctx, a, dx, dy, drehen, clip=None, label=None):
    """Aufkleber a an (dx, dy) zeichnen (mm, y nach unten); drehen = 90 Grad; clip = Ausschnitt in Teil-Koordinaten."""
    x0, y0, x1, y1 = (clip or a.form).bounds
    tf = lambda x, y: ((dx + (y - y0), dy + (x - x0)) if drehen else (dx + (x - x0), dy + (y1 - y)))
    form = a.form if clip is None else a.form.intersection(clip)

    def pfad(g):
        for p in polys(g):
            for ring in [p.exterior] + list(p.interiors):
                pts = [tf(*c) for c in ring.coords]
                ctx.move_to(*pts[0])
                for pt in pts[1:]: ctx.line_to(*pt)
                ctx.close_path()

    gf, ff, fw = a.farben
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    pfad(form); ctx.clip()
    pfad(form); ctx.set_source_rgb(*farbe(gf)); ctx.fill()
    for zone, zf in a.zonen:
        pfad(zone); ctx.set_source_rgb(*farbe(zf)); ctx.fill()
    if not a.balken.is_empty:
        pfad(a.balken); ctx.set_source_rgb(*farbe(FACHWERK)); ctx.fill()
    ctx.set_source_rgb(*farbe(ff)); ctx.set_line_width(fw); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    for l in a.fugen:
        pts = [tf(*c) for c in l]
        ctx.move_to(*pts[0])
        for pt in pts[1:]: ctx.line_to(*pt)
    ctx.stroke()
    ctx.restore()
    # Schnittlinien: Umriss durchgehend, Oeffnungen gestrichelt
    ctx.set_source_rgb(0.15, 0.15, 0.15); ctx.set_line_width(0.12); ctx.set_dash([])
    for p in polys(form):
        pfad(Polygon(p.exterior))
    ctx.stroke()
    ctx.set_dash([0.8, 0.6])
    for p in polys(form):
        for r in p.interiors:
            pts = [tf(*c) for c in r.coords]
            ctx.move_to(*pts[0])
            for pt in pts[1:]: ctx.line_to(*pt)
            ctx.close_path()
    ctx.stroke(); ctx.set_dash([])
    if label:
        w = (y1 - y0) if drehen else (x1 - x0)
        h = (x1 - x0) if drehen else (y1 - y0)
        ctx.set_source_rgb(0.35, 0.35, 0.35); ctx.set_font_size(1.8)
        ctx.move_to(dx, dy + h + 2.0); ctx.show_text(label[:int(max(8, w / 0.9))])


def verteilen(stuecke, bw, bh):
    """Regalverfahren: stuecke = [(w, h, obj)], liefert Seiten mit [(x, y, drehen, obj)]."""
    seiten, seite, x, y, zh = [], [], 0.0, 0.0, 0.0
    for w, h, obj in sorted(stuecke, key=lambda s: -max(s[0], s[1])):
        # liegend oder stehend, was in die Zeile passt (Hoehe inkl. Beschriftung)
        opts = [(w, h, False), (h, w, True)]
        opts = [o for o in opts if o[0] <= bw and o[1] + TEXT <= bh] or [opts[0]]
        ww, hh, dr = min(opts, key=lambda o: (o[1] > zh and zh > 0, o[1]))
        if x + ww > bw:
            x, y, zh = 0.0, y + zh + ABST, 0.0
        if y + hh + TEXT > bh:
            seiten.append(seite); seite, x, y, zh = [], 0.0, 0.0, 0.0
        seite.append((x, y, dr, obj))
        x += ww + ABST; zh = max(zh, hh + TEXT)
    if seite: seiten.append(seite)
    return seiten


def modell(name, t, ordner):
    import h0lib, h0_modelle as M
    h0lib.T = t; M.T = t
    teile = M.aufbauen(name)
    auf = [Aufkleber(q) for q in teile if q.pose and not getattr(q, "nur3d", False)]
    auf = [a for a in auf if a.druckbar()]
    if not auf:
        return None
    bw, bh = A4[0] - 2 * RAND, A4[1] - RAND - KOPF - FUSS
    stuecke = []
    for a in auf:
        x0, y0, x1, y1 = a.bounds(); w, h = x1 - x0, y1 - y0
        passt = (w <= bw and h + TEXT <= bh) or (h <= bw and w + TEXT <= bh)
        if passt:
            stuecke.append((w, h, (a, None, a.kurz)))
            continue
        # zu gross fuer A4: in Streifen mit 5 mm Ueberlappung teilen
        lang = w >= h
        L = w if lang else h
        maxl = max(bw, bh - TEXT) - 2
        n = math.ceil((L - 5) / (maxl - 5))
        schritt = (L - 5) / n + 5
        for i in range(n):
            s0 = i * (schritt - 5)
            cl = box(x0 + s0, y0 - 1, x0 + s0 + schritt, y1 + 1) if lang else box(x0 - 1, y0 + s0, x1 + 1, y0 + s0 + schritt)
            cb = cl.intersection(a.form).bounds
            stuecke.append((cb[2] - cb[0], cb[3] - cb[1], (a, cl.intersection(box(*a.bounds())), f"{a.kurz} ({i + 1}/{n}, 5 mm ueberlappen)")))
    seiten = verteilen(stuecke, bw, bh)
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, f"{name}_Druckvorlage_A4.pdf")
    surf = cairo.PDFSurface(pfad, A4[0] * PT, A4[1] * PT)
    ctx = cairo.Context(surf); ctx.scale(PT, PT)
    ctx.select_font_face("sans-serif")
    for nr, seite in enumerate(seiten, 1):
        ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_font_size(4.2)
        ctx.move_to(RAND, RAND + 2); ctx.show_text(f"{name} - Druckvorlage zum Bekleben")
        ctx.set_font_size(2.4); ctx.set_source_rgb(0.35, 0.35, 0.35)
        ctx.move_to(RAND, RAND + 6.5)
        ctx.show_text(f"Massstab 1:1 fuer {t:g} mm Material - mit 100 % drucken (nicht anpassen). "
                      f"Gestrichelt: Oeffnungen ausschneiden. Seite {nr}/{len(seiten)}")
        # 50-mm-Messlinie
        ctx.set_line_width(0.3); ctx.set_source_rgb(0, 0, 0)
        xm = A4[0] - RAND - 50
        ctx.move_to(xm, RAND + 1); ctx.line_to(xm + 50, RAND + 1)
        for k in range(6): ctx.move_to(xm + 10 * k, RAND); ctx.line_to(xm + 10 * k, RAND + 2)
        ctx.stroke(); ctx.set_font_size(2.2); ctx.move_to(xm + 17, RAND + 4.6); ctx.show_text("50 mm")
        ctx.move_to(RAND, A4[1] - RAND + 2); ctx.set_font_size(2.2); ctx.set_source_rgb(0.45, 0.45, 0.45)
        ctx.show_text("TiH0 - Taxis Instruments")
        for x, y, dr, (a, clip, label) in seite:
            zeichne(ctx, a, RAND + x, RAND + KOPF + y, dr, clip, label)
        ctx.show_page()
    surf.finish()
    return pfad, len(auf), len(seiten)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modelle", nargs="*")
    ap.add_argument("--t", type=float, default=1.5)
    ap.add_argument("--ordner", default=None)
    a = ap.parse_args()
    import h0_modelle as M
    namen = a.modelle or list(M.MODELLE)
    ordner = a.ordner or os.path.join(HIER, "..", f"ausgabe_druck_{a.t:g}mm")
    for n in namen:
        try:
            r = modell(n, a.t, ordner)
        except Exception as e:
            print(f"{n}: FEHLER {e}"); continue
        if r: print(f"{n}: {r[1]} Aufkleber auf {r[2]} Seite(n)")
        else: print(f"{n}: keine Oberflaechen zum Bekleben")


if __name__ == "__main__":
    main()
