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
  python3 werkzeuge/druckvorlagen.py --variante bunt # nur die farbige Variante (Standard: beide)

Zwei Varianten: "natur" (Putz hell, wie gebaut) und "bunt" (farbig verputzte Fassaden, weisse Fensterfaschen,
dunkler Sockel, farbige Tueren, wechselnde Dach- und Klinkerfarben je Gebaeude). In beiden Varianten sind
Schilder, Markisen, Reklame und Container beschriftet (Ladennamen, Gasthaus, Supermarkt, Tankstelle, Kino ...).
Alle Namen und Logos sind frei erfunden.

Ergebnis: ausgabe_druck_<t>mm/<Modell>_Druckvorlage_A4.pdf und <Modell>_Druckvorlage_A4_bunt.pdf
Drucken mit 100 % (nicht "an Seite anpassen"), am besten auf selbstklebendes Papier oder mattes Fotopapier;
die 50-mm-Messlinie auf jeder Seite zeigt, ob der Massstab stimmt.
"""
import argparse, math, os, re, sys, zlib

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

# ---- Variante "bunt": Farben je Gebaeude (Gebaeude = Namensteil vor " - ")
PUTZ_BUNT = ["#e9c46a", "#dba58f", "#b8cf9f", "#a8c4d8", "#e8d5a6", "#cf9470", "#f1e3b3", "#c6b2d0", "#d9b98a", "#9fc2b5"]
GEFACH_BUNT = ["#f0e9d9", "#f2e3bf", "#eed8cf", "#e2e8d4", "#f5efe0"]
BALKEN_BUNT = ["#4a2f1c", "#6b2a1f", "#3e3a33", "#5a3a22"]
TUER_BUNT = ["#2f5d3a", "#7a2a22", "#2d4a6b", "#5c3c25", "#3f5f5f"]
ZIEGEL_BUNT = ["#a94b30", "#8e3b28", "#b8643a", "#7d3426"]
KLINKER_BUNT = ["#9b4a34", "#7e3a2a", "#b9894f", "#8a5a3c"]
FASCHE = "#f5f2ea"                   # weisse Fensterfaschen auf farbigem Putz
SOCKEL = "#8e8a82"                   # dunkler Putzsockel

# ---- Container: Farbe, Reederei (frei erfunden), Textfarbe
CONTAINER = [("#1f4e8c", "TAXIS LINES", "#ffffff"), ("#b03a2e", "NORDWIND", "#ffffff"),
             ("#2e7d4f", "OSTSEE CARGO", "#ffffff"), ("#d9822b", "WESTKAP", "#ffffff"),
             ("#6d6f73", "LEUCHTFEUER", "#ffffff"), ("#d8b232", "HAFENTRANS", "#1d1d1d"),
             ("#7b2f5b", "TAXIS LINES", "#ffffff"), ("#35606e", "NORDWIND", "#ffffff")]

# ---- Schilder, Markisen, Reklame: (Modell-Regex, Teil-Regex, Angabe). Namen frei erfunden.
#  text:     Grund, Schrift, Text, Rahmen     streifen: Farbe 1, Farbe 2 (Markisen, 3 mm wie die Gravur)
#  fassade:  Schriftzug auf die Wand mit der Tuer: Gebaeude, Text, Schrift, Band (oder None)
#  logo:     runde Reklame (Tankstelle)       zapf: Zapfsaeule     plakat: Kinoplakat
SCHILDER = [
    (r"^Laeden$", r"^Dorfladen - Schild$", ("text", "#2f5d3a", "#f3ead2", "DORFLADEN", "#c9a227")),
    (r"^Laeden$", r"^Dorfladen - Markise", ("streifen", "#2f7d46", "#f4f1e6")),
    (r"^Laeden$", r"^Baeckerei - Schild$", ("text", "#f1e3b3", "#6b3a1c", "BÄCKEREI", "#6b3a1c")),
    (r"^Laeden$", r"^Baeckerei - Markise", ("streifen", "#c8892b", "#f4f1e6")),
    (r"^Laeden$", r"^Metzgerei - Schild$", ("text", "#8e1f1f", "#ffffff", "METZGEREI", "#ffffff")),
    (r"^Laeden$", r"^Metzgerei - Markise", ("streifen", "#b3261e", "#f4f1e6")),
    (r"^Baeckerei$", r"^Baeckerei - Schild$", ("text", "#6b3a1c", "#f1e3b3", "BÄCKEREI · KONDITOREI", "#c9a227")),
    (r"^Baeckerei$", r"^Baeckerei - Markise", ("streifen", "#d27a2c", "#f4f1e6")),
    (r"^Eckhaus", r"Schild Laden$", ("text", "#1f3b5c", "#f3ead2", "KOLONIALWAREN", "#c9a227")),
    (r"^Eckhaus", r"Markise", ("streifen", "#2d5d9b", "#f4f1e6")),
    (r"^Gasthaus$", r"Wirtshausschild$", ("wirtshaus", "#f1e3b3", "#2f5d3a", "ZUR LINDE")),
    (r"^Gasthaus$", r"^Gasthaus - Traufwand|^Gasthaus - Giebel", ("fassade", "Gasthaus", "GASTHAUS ZUR LINDE", "#2f4f2a", None)),
    (r"^Supermarkt$", r"Pylon Schild$", ("markt",)),
    (r"^Supermarkt$", r"Pylon Mast$", ("text", "#c62828", "#ffffff", "", None)),
    (r"^Supermarkt$", r"^Supermarkt - Traufwand|^Supermarkt - Giebel", ("fassade", "Supermarkt", "FRISCHMARKT", "#ffffff", "#c62828")),
    (r"^Supermarkt$", r"Wagenbox Seite", ("text", "#c62828", "#ffffff", "WAGEN", None)),
    (r"^Tankstelle$", r"^Vordach - Blende", ("tankblende",)),
    (r"^Tankstelle$", r"^Vordach - Dach$", ("text", "#eceff1", "#eceff1", "", None)),
    (r"^Tankstelle$", r"^Schild - [AB]$", ("logo", "#1565c0", "#ffffff", "TANK", "#f9c80e")),
    (r"^Tankstelle$", r"^Zapfsaeule \d+ - Lage [14]$", ("zapf", "#1565c0", "#f9c80e")),
    (r"^Tankstelle$", r"^Kassenhaus - (Traufwand|Giebel)", ("fassade", "Kassenhaus", "SHOP · KASSE", "#ffffff", "#1565c0")),
    (r"^Tankstelle$", r"^Werkstatt - (Traufwand|Giebel)", ("fassade", "Werkstatt", "WERKSTATT", "#ffffff", "#1565c0")),
    (r"^Autowerkstatt", r"Werkstatt - Schild$", ("text", "#1a3e6e", "#ffffff", "KFZ-MEISTERBETRIEB", "#f9c80e")),
    (r"^Kino$", r"Leuchtschild$", ("kino", "#1d1d1f", "#f9d25a", "LICHTSPIELE")),
    (r"^Kino$", r"Plakatkasten 1$", ("plakat", "#27384f", "#f2c14e", "NEBEL ÜBER DEM STELLWERK")),
    (r"^Kino$", r"Plakatkasten 2$", ("plakat", "#7a2a22", "#f4e9d0", "DIE DAMPFLOK-BANDE")),
    (r"^Hotel$", r"^Hotel - Schild$", ("senkrecht", "#1f3b5c", "#f3ead2", "HOTEL", "#c9a227")),
    (r"^Schule_Post", r"Post - Schild$", ("text", "#f0c419", "#1d1d1d", "POSTAMT", None)),
    (r"^Riesenrad$", r"Kassenhaus Schild$", ("text", "#b3261e", "#ffffff", "KASSE", "#f9c80e")),
    (r"^Gleiswaage$", r"Waaghaus - Schild$", ("text", "#1f3b5c", "#ffffff", "GLEISWAAGE", None)),
    (r"^Bahnmeisterei$", r"Bahnmeisterei - Schild$", ("text", "#1f3b5c", "#ffffff", "BAHNMEISTEREI", None)),
    (r"^CarSystem_Ladestation$", r"Ladedach - Blende$", ("text", "#2e7d4f", "#ffffff", "LADESTATION", None)),
]
CONTAINER_TEIL = re.compile(r"^Container (\d+) - (Traufwand|Giebel|Dach)")


def schild_fuer(modell, teil):
    for mr, tr, spec in SCHILDER:
        if re.search(mr, modell) and re.search(tr, teil):
            return spec
    return None


def dunkler(hexs, f=0.8):
    r, g, b = farbe(hexs)
    return "#%02x%02x%02x" % tuple(int(max(0, min(1, c * f)) * 255) for c in (r, g, b))


def farbe(hexs):
    h = hexs.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


class Aufkleber:
    """Ein Teil als 2D-Aufkleber in Teil-Koordinaten (mm)."""

    def __init__(self, q, modell=""):
        from h0lib import FL, TX
        self.name = q.name
        self.modell = modell
        self.haus = q.name.split(" - ", 1)[0] if " - " in q.name else ""
        self.nr = 0                                      # Gebaeudenummer im Modell (setzt modell())
        self.schild = schild_fuer(modell, q.name)
        m = CONTAINER_TEIL.search(q.name)
        self.container = int(m.group(1)) if m else None
        self.marken = list(getattr(q, "marken", []))     # Klebemarken fuer Fenster, Schilder ...
        self.ringe_eng = [Polygon(l) for l in q.engrave if len(l) > 3 and tuple(l[0]) == tuple(l[-1])]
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
        sichtbar = self.farben is not None or self.schild is not None
        return sichtbar and not self.form.is_empty and not AUSLASSEN.search(self.name)

    def ist_wand(self):
        return re.search(r" - (Traufwand|Giebel)", self.name) is not None

    def farben_fuer(self, bunt):
        """(Grundfarbe, Fugenfarbe, Fugenbreite, Balkenfarbe) fuer die Variante."""
        balken = FACHWERK
        if self.container is not None:
            c = CONTAINER[(self.container - 1) % len(CONTAINER)][0]
            return (c, dunkler(c, 0.72), 0.14, balken)
        sp = self.schild
        if sp and sp[0] in ("text", "streifen", "wirtshaus", "logo", "zapf", "kino", "plakat", "senkrecht"):
            g = sp[1] if sp[0] != "streifen" else sp[2]
            return (g, g, 0.0, balken)
        if sp and sp[0] in ("markt", "tankblende"):
            return ("#ffffff", "#ffffff", 0.0, balken)
        f = self.farben
        if f is None: return ("#e0e0e0", "#c0c0c0", 0.1, balken)
        if not bunt: return f + (balken,)
        k = self.nr + zlib.crc32(self.modell.encode()) % 97
        if not self.balken.is_empty:
            return (GEFACH_BUNT[k % len(GEFACH_BUNT)], "#c9bda2", 0.10, BALKEN_BUNT[k % len(BALKEN_BUNT)])
        if self.art in ("putz", "glatt") and self.ist_wand():
            g = PUTZ_BUNT[k % len(PUTZ_BUNT)]
            return (g, dunkler(g, 0.86), f[2], balken)
        if self.art == "ziegel" or (self.art is None and re.search(r"Dach", self.name)):
            g = ZIEGEL_BUNT[k % len(ZIEGEL_BUNT)]
            return (g, dunkler(g, 0.62), f[2], balken)
        if self.art == "klinker":
            g = KLINKER_BUNT[k % len(KLINKER_BUNT)]
            return (g, f[1], f[2], balken)
        if self.art is None and re.search(r"Holztor|Tuer|Tor\b", self.name) and not re.search(r"Rolltor", self.name):
            g = TUER_BUNT[k % len(TUER_BUNT)]
            return (g, dunkler(g, 0.65), f[2], balken)
        return f + (balken,)

    def bereich(self):
        """Innere Schildflaeche: groesster geschlossener Gravurring, sonst die ganze Form."""
        r = [p for p in self.ringe_eng if p.is_valid and p.area > 4]
        return max(r, key=lambda p: p.area).bounds if r else self.form.bounds

    def bounds(self):
        return self.form.bounds


def zeichne(ctx, a, dx, dy, drehen, clip=None, label=None, bunt=False):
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

    gf, ff, fw, bf = a.farben_fuer(bunt)
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    pfad(form); ctx.clip()
    pfad(form); ctx.set_source_rgb(*farbe(gf)); ctx.fill()
    fx0, fy0, fx1, fy1 = a.form.bounds
    putzwand = bunt and a.ist_wand() and a.art in ("putz", "glatt") and a.balken.is_empty and a.container is None
    if putzwand and not a.zonen:                         # dunkler Sockel
        pfad(box(fx0, fy0, fx1, fy0 + 4.0).intersection(a.form)); ctx.set_source_rgb(*farbe(SOCKEL)); ctx.fill()
    for zone, zf in a.zonen:
        pfad(zone); ctx.set_source_rgb(*farbe(zf)); ctx.fill()
    if putzwand:                                         # weisse Faschen um Fenster und Tueren
        fa = Polygon()
        for p in polys(a.form):
            for r in p.interiors:
                ri = Polygon(r)
                fa = fa.union(ri.buffer(1.1, join_style=2).difference(ri))
        tueren = box(*a.form.bounds).difference(a.form.buffer(1.05, join_style=2).buffer(-1.05, join_style=2))
        for p in polys(tueren.buffer(0)):
            if p.area > 20 and p.bounds[1] < fy0 + 0.5:
                fa = fa.union(p.buffer(1.1, join_style=2).difference(p))
        pfad(fa.intersection(a.form)); ctx.set_source_rgb(*farbe(FASCHE)); ctx.fill()
    if bunt and not a.balken.is_empty and a.ist_wand():   # massives Erdgeschoss unter dem Fachwerk
        by0 = a.balken.bounds[1]
        if by0 - fy0 > 8:
            k = a.nr + zlib.crc32(a.modell.encode()) % 97
            eg = box(fx0, fy0, fx1, by0).intersection(a.form)
            for zone, zf in a.zonen: eg = eg.difference(zone)
            pfad(eg); ctx.set_source_rgb(*farbe(PUTZ_BUNT[k % len(PUTZ_BUNT)])); ctx.fill()
            for zone, zf in a.zonen:
                pfad(zone); ctx.set_source_rgb(*farbe(zf)); ctx.fill()
    if not a.balken.is_empty:
        pfad(a.balken); ctx.set_source_rgb(*farbe(bf)); ctx.fill()
    if fw > 0:
        ctx.set_source_rgb(*farbe(ff)); ctx.set_line_width(fw); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        for l in a.fugen:
            if a.schild and a.schild[0] == "streifen": continue
            pts = [tf(*c) for c in l]
            ctx.move_to(*pts[0])
            for pt in pts[1:]: ctx.line_to(*pt)
        ctx.stroke()
    if a.marken:                                         # Klebemarken: wo Fensterrahmen, Schilder ... hinkommen
        ctx.set_source_rgba(0, 0, 0, 0.45); ctx.set_line_width(0.1); ctx.set_dash([0.5, 0.5])
        for l in a.marken:
            if len(l) < 2: continue
            pts = [tf(*c) for c in l]
            ctx.move_to(*pts[0])
            for pt in pts[1:]: ctx.line_to(*pt)
        ctx.stroke(); ctx.set_dash([])
    # Schilder, Schriftzuege, Container-Beschriftung im Teil-Koordinatensystem
    if a.schild or a.container is not None:
        ctx.save()
        if drehen: ctx.transform(cairo.Matrix(0, 1, 1, 0, dx - y0, dy - x0))
        else: ctx.transform(cairo.Matrix(1, 0, 0, -1, dx - x0, dy + y1))
        beschriften(ctx, a)
        ctx.restore()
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


def _schrift(ctx, fett=True):
    ctx.select_font_face("sans-serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if fett else cairo.FONT_WEIGHT_NORMAL)


def textbreite(ctx, s, cap, fett=True):
    _schrift(ctx, fett); ctx.set_font_size(cap / 0.72)
    return ctx.text_extents(s)[4]


def text(ctx, s, cx, cy, cap, f, maxw=None, fett=True):
    """Text mittig bei (cx, cy) in Teil-Koordinaten (y nach oben), Versalhoehe cap mm."""
    if not s: return
    w = textbreite(ctx, s, cap, fett)
    if maxw and w > maxw:
        cap *= maxw / w; w = maxw
    _schrift(ctx, fett); ctx.set_font_size(cap / 0.72)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1, -1)
    ctx.move_to(-w / 2, cap / 2); ctx.set_source_rgb(*farbe(f)); ctx.show_text(s)
    ctx.restore()


def rrechteck(ctx, x0, y0, x1, y1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    ctx.new_sub_path()
    ctx.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); ctx.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    ctx.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def fuellen(ctx, f):
    ctx.set_source_rgb(*farbe(f)); ctx.fill()


def freies_band(form, hb, rand=1.2):
    """Breitester rechteckiger Wandstreifen der Hoehe hb ohne Oeffnungen: (Breite, Mitte x, Unterkante y)."""
    er = form.buffer(-rand, join_style=2)
    x0, y0, x1, y1 = form.bounds
    best, ziel = None, y0 + 0.45 * (y1 - y0)
    y = y0 + 5.0                                          # ueber dem Sockel
    while y + hb <= y1 - rand:
        for p in polys(box(x0, y, x1, y + hb).intersection(er)):
            bx = p.bounds
            w = bx[2] - bx[0]
            if bx[3] - bx[1] < hb - 0.01 or p.area < 0.98 * w * hb: continue
            k = (round(w / 2), -abs(y + hb / 2 - ziel))
            if best is None or k > best[0]: best = (k, w, (bx[0] + bx[2]) / 2, y)
        y += 0.5
    return best[1:] if best else None


def tuerwand(alle, haus):
    """Die Wand eines Gebaeudes mit der groessten Tueroeffnung an der Unterkante (Strassenseite)."""
    kand = [a for a in alle if a.haus == haus and a.ist_wand()]
    def tuer(a):
        x0, y0, x1, y1 = a.form.bounds
        s = box(x0, y0, x1, y0 + 2)
        return s.area - s.intersection(a.form).area
    return max(kand, key=lambda a: (tuer(a), a.form.area)) if kand else None


def beschriften(ctx, a):
    sp = a.schild
    x0, y0, x1, y1 = a.form.bounds
    w, h = x1 - x0, y1 - y0
    if a.container is not None:
        c, name, tf_ = CONTAINER[(a.container - 1) % len(CONTAINER)]
        nummer = f"TIXU {100000 + 7 * a.container:06d} {a.container % 10}"
        if "Traufwand" in a.name:
            text(ctx, name, x0 + w / 2, y0 + h * 0.55, min(h * 0.28, 8), tf_, maxw=w * 0.7)
            text(ctx, nummer, x1 - 14, y1 - 3, 1.3, tf_, fett=False)
        elif "Giebel B" in a.name:                       # Tueren mit Verschlussstangen
            ctx.set_line_width(0.35); ctx.set_source_rgb(*farbe(dunkler(c, 0.55)))
            ctx.move_to(x0 + w / 2, y0 + 1); ctx.line_to(x0 + w / 2, y1 - 1); ctx.stroke()
            ctx.set_line_width(0.5); ctx.set_source_rgb(*farbe("#d0d0d0"))
            for fx in (0.2, 0.38, 0.62, 0.8):
                ctx.move_to(x0 + w * fx, y0 + 1.5); ctx.line_to(x0 + w * fx, y1 - 1.5); ctx.stroke()
                rrechteck(ctx, x0 + w * fx - 0.5, y0 + h * 0.42, x0 + w * fx + 1.6, y0 + h * 0.48, 0.2); fuellen(ctx, "#d0d0d0")
            text(ctx, name, x0 + w * 0.5, y1 - 4.5, 1.6, tf_, maxw=w * 0.42)
            text(ctx, nummer, x0 + w * 0.75, y1 - 2.4, 0.9, tf_, fett=False, maxw=w * 0.4)
        return
    art = sp[0]
    if art == "text":
        _, g, f, s, rahmen = sp
        bx0, by0, bx1, by1 = a.bereich()
        if rahmen:
            ctx.set_line_width(0.35); rrechteck(ctx, x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, 0.6)
            ctx.set_source_rgb(*farbe(rahmen)); ctx.stroke()
        text(ctx, s, (bx0 + bx1) / 2, (by0 + by1) / 2, min((by1 - by0) * 0.55, 6), f, maxw=(bx1 - bx0) * 0.86)
    elif art == "senkrecht":                             # Buchstaben untereinander (Hotel)
        _, g, f, s, rahmen = sp
        if rahmen:
            ctx.set_line_width(0.35); rrechteck(ctx, x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, 0.6)
            ctx.set_source_rgb(*farbe(rahmen)); ctx.stroke()
        n = len(s); schritt = (h - 4) / n
        for i, ch in enumerate(s):
            text(ctx, ch, x0 + w / 2, y1 - 2 - schritt * (i + 0.5), min(schritt * 0.62, w * 0.6), f)
    elif art == "streifen":                              # Markise: 3-mm-Streifen wie die Gravur
        _, f1, f2 = sp
        k = 0; x = 0.0
        while x < x1:
            if k % 2 == 0 and x + 3 > x0:
                ctx.rectangle(x, y0 - 1, 3, h + 2); fuellen(ctx, f1)
            x += 3; k += 1
    elif art == "wirtshaus":                             # Ausleger schwarz, Schildtafel mit Text
        _, g, f, s = sp
        ctx.rectangle(x0 - 1, y0 - 1, w + 2, h + 2); fuellen(ctx, "#1d1d1d")
        bx0, by0, bx1, by1 = a.bereich()
        rrechteck(ctx, bx0 - 0.6, by0 - 0.6, bx1 + 0.6, by1 + 0.6, 0.8); fuellen(ctx, "#c9a227")
        rrechteck(ctx, bx0, by0, bx1, by1, 0.6); fuellen(ctx, g)
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        ctx.arc(cx, cy + 1.2, 1.5, 0, 2 * math.pi); fuellen(ctx, "#4f7a3a")   # Lindenblatt
        text(ctx, "ZUR", cx, cy - 1.6, 0.9, f, maxw=bx1 - bx0 - 1)
        text(ctx, "LINDE", cx, cy - 3.2, 1.2, f, maxw=bx1 - bx0 - 1)
    elif art == "fassade":
        if getattr(a, "zug_ziel", False):
            _, haus, s, f, band = sp
            schriftzug(ctx, a, s, f, band)
    elif art == "markt":                                 # Pylon-Schild Supermarkt
        ctx.rectangle(x0 - 1, y0 - 1, w + 2, h + 2); fuellen(ctx, "#c62828")
        rrechteck(ctx, x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5, 1.5); fuellen(ctx, "#ffffff")
        ctx.arc(x0 + w / 2, y0 + h * 0.6, min(w, h) * 0.24, 0, 2 * math.pi); fuellen(ctx, "#2e7d32")
        text(ctx, "M", x0 + w / 2, y0 + h * 0.6, min(w, h) * 0.22, "#ffffff")
        text(ctx, "FRISCHMARKT", x0 + w / 2, y0 + h * 0.2, 2.2, "#c62828", maxw=w - 5)
    elif art == "tankblende":                            # Vordachblende: Farbband mit Schrift
        ctx.rectangle(x0 - 1, y0 - 1, w + 2, h + 2); fuellen(ctx, "#1565c0")
        ctx.rectangle(x0 - 1, y0 + h * 0.12, w + 2, h * 0.12); fuellen(ctx, "#f9c80e")
        for i in range(3):
            cx = x0 + w * (i + 0.5) / 3
            text(ctx, ["TANKSTELLE", "SHOP", "WASCHANLAGE"][i], cx, y0 + h * 0.6, h * 0.42, "#ffffff", maxw=w / 3 - 6)
    elif art == "logo":                                  # runde Reklame am Mast
        _, g, f, s, ring = sp
        ctx.rectangle(x0 - 1, y0 - 1, w + 2, h + 2); fuellen(ctx, "#9aa0a6")
        bx0, by0, bx1, by1 = a.bereich()
        cx, cy, r = (bx0 + bx1) / 2, (by0 + by1) / 2, (bx1 - bx0) / 2
        ctx.arc(cx, cy, r + 2, 0, 2 * math.pi); fuellen(ctx, g)
        ctx.set_line_width(0.9); ctx.arc(cx, cy, r - 0.3, 0, 2 * math.pi); ctx.set_source_rgb(*farbe(ring)); ctx.stroke()
        text(ctx, s, cx, cy, r * 0.5, f, maxw=r * 1.6)
    elif art == "zapf":                                  # Zapfsaeule: Korpus, Anzeige, Logo
        _, g, f = sp
        ctx.rectangle(x0, y0 + 1.5, w, 3); fuellen(ctx, "#3a3a3a")
        for l in a.ringe_eng:
            bx = l.bounds
            if (bx[1] + bx[3]) / 2 < 18:                  # Anzeige (unten), sonst Logo (oben)
                ctx.rectangle(bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1]); fuellen(ctx, "#1c2a1c")
                text(ctx, "1,79", (bx[0] + bx[2]) / 2, bx[1] + 3.4, 0.9, "#7cff7c", fett=False)
                text(ctx, "48,21", (bx[0] + bx[2]) / 2, bx[1] + 1.6, 0.9, "#7cff7c", fett=False)
            else:                                        # Logo oben
                c = ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)
                ctx.arc(c[0], c[1], (bx[2] - bx[0]) / 2, 0, 2 * math.pi); fuellen(ctx, "#ffffff")
                ctx.arc(c[0], c[1], (bx[2] - bx[0]) / 2 - 0.5, 0, 2 * math.pi); fuellen(ctx, f)
        text(ctx, "SUPER", x0 + w / 2, y0 + 16.5, 0.9, "#ffffff", maxw=w - 2)
    elif art == "kino":                                  # Leuchtschild mit Gluehbirnenrand
        _, g, f, s = sp
        for i in range(int(w / 2.2)):
            for yy in (y0 + 1.2, y1 - 1.2):
                ctx.arc(x0 + 1.5 + i * 2.2, yy, 0.45, 0, 2 * math.pi); fuellen(ctx, "#fff3c4")
        text(ctx, s, x0 + w / 2, y0 + h / 2, h * 0.42, f, maxw=w - 8)
    elif art == "plakat":                                # erfundenes Filmplakat
        _, g, f, s = sp
        ctx.rectangle(x0 + 1, y0 + 1, w - 2, h - 2); fuellen(ctx, g)
        ctx.arc(x0 + w / 2, y0 + h * 0.58, w * 0.24, 0, 2 * math.pi); fuellen(ctx, f)
        ctx.rectangle(x0 + 2, y0 + h * 0.36, w - 4, 1.2); fuellen(ctx, dunkler(g, 0.5))
        worte = s.split(" ")
        mitte = (len(worte) + 1) // 2
        text(ctx, " ".join(worte[:mitte]), x0 + w / 2, y0 + h * 0.24, 1.0, f, maxw=w - 3)
        text(ctx, " ".join(worte[mitte:]), x0 + w / 2, y0 + h * 0.15, 1.0, f, maxw=w - 3)
        text(ctx, "AB DONNERSTAG", x0 + w / 2, y0 + 2.5, 0.6, "#ffffff", fett=False, maxw=w - 3)


def schriftzug(ctx, a, s, f, band):
    """Schriftzug auf eine Fassade: groesste Schrift, die in einen freien Wandstreifen passt."""
    if getattr(a, "_zug", None) is None:
        best = None
        flaeche = a.form.difference(a.balken.buffer(0.8)) if not a.balken.is_empty else a.form
        bereiche = [flaeche.intersection(c) for c in getattr(a, "_streifen", None) or [None] if c is not None] or [flaeche]
        kand = []
        for hb in [x * 0.5 for x in range(24, 5, -1)]:
            for f_ in bereiche:
                fb = freies_band(f_, hb)
                if fb: kand.append((hb, fb))
        for hb, fb in kand:
            wb, cx, yb = fb
            cap = min(0.6 * hb, 0.6 * hb * (0.82 * wb) / max(1e-6, textbreite(ctx, s, 0.6 * hb)))
            if best is None or cap > best[0] + 0.05: best = (cap, cx, yb + hb / 2, hb)
        a._zug = best or False
    if not a._zug: return
    cap, cx, cy, hb = a._zug
    if band:
        tw = textbreite(ctx, s, cap)
        rrechteck(ctx, cx - tw / 2 - 2.2, cy - hb * 0.42, cx + tw / 2 + 2.2, cy + hb * 0.42, 0.8); fuellen(ctx, band)
    text(ctx, s, cx, cy, cap, f)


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


def modell(name, t, ordner, varianten=("natur", "bunt")):
    import h0lib, h0_modelle as M
    h0lib.T = t; M.T = t
    teile = M.aufbauen(name)
    auf = [Aufkleber(q, name) for q in teile if q.pose and not getattr(q, "nur3d", False)]
    auf = [a for a in auf if a.druckbar()]
    if not auf:
        return None
    haeuser = []
    for a in auf:                                        # Gebaeude nummerieren (Farbe je Gebaeude)
        if a.haus not in haeuser: haeuser.append(a.haus)
        a.nr = haeuser.index(a.haus)
    for a in auf:                                        # Schriftzug nur auf die Tuerwand
        if a.schild and a.schild[0] == "fassade":
            w = tuerwand(auf, a.schild[1])
            if w is not None: w.zug_ziel = True
    erg = []
    for v in varianten:
        erg.append(_pdf(name, t, ordner, auf, v == "bunt"))
    return erg[0][0], len(auf), erg[0][1], [e[0] for e in erg]


def _pdf(name, t, ordner, auf, bunt):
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
            a._streifen = getattr(a, "_streifen", []) + [cl]
            cb = cl.intersection(a.form).bounds
            stuecke.append((cb[2] - cb[0], cb[3] - cb[1], (a, cl.intersection(box(*a.bounds())), f"{a.kurz} ({i + 1}/{n}, 5 mm ueberlappen)")))
    seiten = verteilen(stuecke, bw, bh)
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, f"{name}_Druckvorlage_A4{'_bunt' if bunt else ''}.pdf")
    surf = cairo.PDFSurface(pfad, A4[0] * PT, A4[1] * PT)
    ctx = cairo.Context(surf); ctx.scale(PT, PT)
    ctx.select_font_face("sans-serif")
    for nr, seite in enumerate(seiten, 1):
        ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_font_size(4.2)
        ctx.select_font_face("sans-serif")
        ctx.move_to(RAND, RAND + 2)
        ctx.show_text(f"{name} - Druckvorlage zum Bekleben" + (" (farbig)" if bunt else ""))
        ctx.set_font_size(2.4); ctx.set_source_rgb(0.35, 0.35, 0.35)
        ctx.move_to(RAND, RAND + 6.5)
        ctx.show_text(f"Massstab 1:1 fuer {t:g} mm Material - mit 100 % drucken (nicht anpassen). "
                      f"Gestrichelt: Oeffnungen ausschneiden, fein grau: Klebemarken. Seite {nr}/{len(seiten)}")
        # 50-mm-Messlinie
        ctx.set_line_width(0.3); ctx.set_source_rgb(0, 0, 0)
        xm = A4[0] - RAND - 50
        ctx.move_to(xm, RAND + 1); ctx.line_to(xm + 50, RAND + 1)
        for k in range(6): ctx.move_to(xm + 10 * k, RAND); ctx.line_to(xm + 10 * k, RAND + 2)
        ctx.stroke(); ctx.set_font_size(2.2); ctx.move_to(xm + 17, RAND + 4.6); ctx.show_text("50 mm")
        ctx.move_to(RAND, A4[1] - RAND + 2); ctx.set_font_size(2.2); ctx.set_source_rgb(0.45, 0.45, 0.45)
        ctx.show_text("TiH0 - Taxis Instruments")
        for x, y, dr, (a, clip, label) in seite:
            ctx.select_font_face("sans-serif")
            zeichne(ctx, a, RAND + x, RAND + KOPF + y, dr, clip, label, bunt)
        ctx.show_page()
    surf.finish()
    return pfad, len(seiten)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modelle", nargs="*")
    ap.add_argument("--t", type=float, default=1.5)
    ap.add_argument("--ordner", default=None)
    ap.add_argument("--variante", choices=["natur", "bunt", "beide"], default="beide")
    a = ap.parse_args()
    var = ("natur", "bunt") if a.variante == "beide" else (a.variante,)
    import h0_modelle as M
    namen = a.modelle or list(M.MODELLE)
    ordner = a.ordner or os.path.join(HIER, "..", f"ausgabe_druck_{a.t:g}mm")
    for n in namen:
        try:
            r = modell(n, a.t, ordner, var)
        except Exception as e:
            print(f"{n}: FEHLER {e}"); continue
        if r: print(f"{n}: {r[1]} Aufkleber auf {r[2]} Seite(n)")
        else: print(f"{n}: keine Oberflaechen zum Bekleben")


if __name__ == "__main__":
    main()
