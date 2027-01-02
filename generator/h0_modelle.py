#!/usr/bin/env python3
"""
H0-Gebaeude fuer 1,5 mm Bambus-MDF - Taxis Instruments
Aufruf:  python3 h0_modelle.py            -> alle Modelle
         python3 h0_modelle.py Stellwerk  -> nur eines
Masse ueber mm(<Vorbild in mm>) - Massstab in h0lib.M aendern.
"""
import sys, math, os
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from h0lib import *
from shapely.geometry import Point
from shapely import affinity
import drehteile
import h0lib

# ---------- Hilfen ----------
def rampe(name, L, B, H_oben, wand_t="klinker", top_t="bohlen", schraege=50.0, treppe=True):
    """Lade- oder Bahnsteigrampe: Oberkante auf H_oben ueber Grund."""
    h = H_oben - T
    teile = []
    for nm in ("Front", "Rueckwand"):
        teile.append(wand(nm, L, h, True, (), wand_t)[0])
    for nm in ("Stirn A", "Stirn B"):
        teile.append(wand(nm, B, h, False, (), wand_t)[0])
    p = box(0, 0, L, B)
    eng = textur(p, top_t) + [[(0, B - mm(800)), (L, B - mm(800))]]   # Sicherheitslinie/Kante
    teile.append(Teil("Abdeckung", p, [], eng))
    for i in range(max(1, int(L // 60))):
        teile.append(Teil(f"Rippe {i+1}", box(0, 0, B - 2 * T - 0.2, h - 0.2)))
    if schraege:
        sl = math.hypot(schraege, H_oben)
        p = box(0, 0, sl, B); teile.append(Teil("Schraege", p, [], textur(p, top_t)))
        for i in (1, 2):
            tri = Polygon([(0, 0), (schraege, 0), (0, h)])
            teile.append(Teil(f"Schraege Seite {i}", tri, [], textur(tri, wand_t)))
    if treppe:
        n = max(2, round(H_oben / T))
        for i in range(n):
            st = Teil(f"Treppe Stufe {i+1}", box(0, 0, mm(1400), mm(280) * (n - i)))
            setze(st, lambda x, y, i=i: (L * 0.6 + x, -y, i * T + T), (0, 0, 1))
            teile.append(st)
    sl_ = math.hypot(schraege, H_oben) if schraege else 1
    for t in teile:
        nm = t.name
        if nm == "Front": setze(t, lambda x, y: (x, 0.0, y), (0, -1, 0))
        elif nm == "Rueckwand": setze(t, lambda x, y: (L - x, B, y), (0, 1, 0))
        elif nm == "Stirn A": setze(t, lambda x, y: (0.0, B - x, y), (-1, 0, 0))
        elif nm == "Stirn B": setze(t, lambda x, y: (L, x, y), (1, 0, 0))
        elif nm == "Abdeckung": setze(t, lambda x, y: (x, y, H_oben - T), (0, 0, 1))
        elif nm == "Schraege": setze(t, lambda x, y: (-schraege + x * schraege / sl_, y, x * H_oben / sl_), (-H_oben, 0, schraege))
        elif nm == "Schraege Seite 1": setze(t, lambda x, y: (-x, 0.0, y), (0, -1, 0))
        elif nm == "Schraege Seite 2": setze(t, lambda x, y: (-x, B, y), (0, 1, 0))
    return [umbenennen(t, name) for t in teile]

def bahnsteig_stuetze(hoehe, ausladung, quer):
    """Kreuzgesteckte Gussstuetze mit Kopfbuegen. Teil A Schlitz unten, Teil B Schlitz oben."""
    pw, s = max(4.0, T + 2.5), T
    def form(beam, slot_unten):
        g = unary_union([box(-pw / 2, 0, pw / 2, hoehe),
                         box(-beam / 2, hoehe - 2.5, beam / 2, hoehe),
                         box(-pw, 0, pw, 2.0),                                       # Fuss
                         LineString([(0, hoehe * 0.7), (-beam / 2 + 1, hoehe - 1.5)]).buffer(0.8),
                         LineString([(0, hoehe * 0.7), (beam / 2 - 1, hoehe - 1.5)]).buffer(0.8)])
        sl = box(-s / 2, -1, s / 2, hoehe / 2) if slot_unten else box(-s / 2, hoehe / 2, s / 2, hoehe + 1)
        return g.difference(sl)
    return form(ausladung, True), form(quer, False)

# ---------- Modelle ----------
def werkhalle(klinker=False):
    L, B, H = mm(24000), mm(12000), mm(7000)
    fw, fh = mm(3000), mm(2000)
    sa = reihe(L, 6, H - fh - mm(1200), fw, fh, cols=3, rows=2)
    wt = "klinker" if klinker else "blech"
    return gebaeude("Werkhalle", L, B, H, 15, wt, "trapez", sa, sa,
                    [oeffnung(B / 2, 0, mm(4000), mm(4500), "tor")],
                    [oeffnung(B * .25, 0, mm(1000), mm(2100), "tuer"),
                     oeffnung(B * .65, H - fh - mm(1200), fw, fh, cols=3, rows=2)],
                    sockel=mm(1000))

def lokschuppen():
    L, B, H = mm(25000), mm(10500), mm(6500)
    fen = reihe(L, 5, mm(2300), mm(1800), mm(2600), bogen=True, cols=3, rows=3)
    tore = [oeffnung(B / 2 + d, 0, mm(4000), mm(5000), "holztor", bogen=True) for d in (-mm(2250), mm(2250))]
    hinten = [oeffnung(B / 2 + d, mm(2300), mm(1800), mm(2600), bogen=True, cols=3, rows=3) for d in (-mm(2250), mm(2250))]
    return gebaeude("Lokschuppen", L, B, H, 20, "klinker", "pappe", fen, fen, tore, hinten,
                    ueberstand=3, boden=False, sockel=mm(800))

def kesselhaus():
    L, B, H = mm(16000), mm(12000), mm(10000)
    fen = reihe(L, 4, mm(2000), mm(2400), mm(4500), bogen=True, cols=3, rows=5)
    t = gebaeude("Kesselhaus", L, B, H, 20, "klinker", "pappe", fen, fen,
                 [oeffnung(B / 2, 0, mm(3500), mm(4200), "holztor", bogen=True)],
                 [oeffnung(B / 2, mm(2000), mm(3000), mm(5000), bogen=True, cols=4, rows=6)],
                 sockel=mm(800), linien=(mm(8500),))
    wu, wo, h = mm(2600), mm(1800), mm(26000)
    t += turm("Schornstein", wu, wo, h, "klinker")
    for i in range(3): t.append(Teil(f"Schornstein - Kopfkranz {i+1}", *rahmen_args(wo + 2 + i * 1.5, wo + 0.3)))
    for i in range(2): t.append(Teil(f"Schornstein - Fussring {i+1}", *rahmen_args(wu + 6, wu + 0.3)))
    t.append(Teil("Schornstein - Fussplatte", box(0, 0, wu + 6, wu + 6)))
    for f in (0.25, 0.5, 0.75):
        w = wu - (wu - wo) * f - 2 * T - 0.2
        t.append(Teil(f"Schornstein - Spant {f:.2f}", box(0, 0, w, w)))
    return t

def rahmen_args(aussen, innen):
    r = rahmen("", aussen, innen); return r.outer, r.holes

def silo():
    L = B = mm(8000); H = mm(20000)
    zb = mm(6500)                                   # Unterkante Verladebruecke
    bl, bb, bh = mm(6000), mm(2600), mm(2600)        # Bruecke
    fenster = [oeffnung(L * .78, y, mm(900), mm(1200), cols=1, rows=2) for y in frange(mm(2500), H - mm(2500), mm(3000))]
    t = gebaeude("Silo", L, B, H, 0, "beton", "pappe",
                 [oeffnung(L / 2, zb, bb, bh + 2 * T, "offen")], fenster,
                 [oeffnung(B / 2, 0, mm(1200), mm(2300), "tuer")], [],
                 ueberstand=1.5, sockel=None)
    t += gebaeude("Siloaufbau", mm(6000), mm(4500), mm(3000), 0, "blech", "pappe",
                  reihe(mm(6000), 3, mm(900), mm(1500), mm(1200), cols=2, rows=1), [],
                  [oeffnung(mm(2250), 0, mm(1000), mm(2100), "tuer")], [], ueberstand=1.5, boden=False)
    t += gebaeude("Verladebruecke", bl, bb, bh, 0, "blech", "pappe",
                  reihe(bl, 3, mm(1000), mm(1200), mm(1000), cols=2, rows=1),
                  reihe(bl, 3, mm(1000), mm(1200), mm(1000), cols=2, rows=1),
                  [oeffnung(bb / 2, 1.0, bb - 2 * T - 3, bh - 3, "offen")], [], ueberstand=1.0)
    t += turm("Stuetzturm", 25, 25, zb, "glatt", fachwerk_loecher(25, zb))
    t.append(Teil("Stuetzturm - Kopfplatte", box(0, 0, 25, 25)))
    t.append(Teil("Stuetzturm - Fussplatte", box(0, 0, 29, 29)))
    return t

def laderampe():
    t = rampe("Laderampe", mm(18000), mm(4000), mm(1100), "klinker", "bohlen")
    return t

def stellwerk():
    L, B, H = mm(10000), mm(5500), mm(7000)
    og = mm(4400); eg = mm(1200)
    a = reihe(L, 4, og, mm(1600), mm(1500), cols=3, rows=2) + reihe(L, 3, eg, mm(1000), mm(1200), cols=2, rows=2)
    b = reihe(L, 2, og, mm(1200), mm(1300), cols=2, rows=2) + reihe(L, 2, eg, mm(1000), mm(1200), cols=2, rows=2)
    ga = [oeffnung(B * .3, mm(200), mm(1000), mm(2200), "tuer"), oeffnung(B / 2, og, mm(1200), mm(1300), cols=2, rows=2)]
    gb = [oeffnung(B / 2, og, mm(1200), mm(1300), cols=2, rows=2), oeffnung(B / 2, eg, mm(1000), mm(1200), cols=2, rows=2)]
    return gebaeude("Stellwerk", L, B, H, 35, "klinker", "ziegel", a, b, ga, gb,
                    ueberstand=5, sockel=mm(700), linien=(mm(3800),))

def einfamilienhaus():
    L, B, H = mm(10000), mm(8000), mm(5800)
    fw, fh = mm(1200), mm(1300)
    eg, og = mm(1000), mm(3800)
    a = [oeffnung(L * .2, eg, fw, fh, cols=2, rows=2), oeffnung(L * .8, eg, fw, fh, cols=2, rows=2),
         oeffnung(L * .5, mm(300), mm(1100), mm(2200), "tuer")] + reihe(L, 3, og, fw, fh, cols=2, rows=2)
    b = reihe(L, 2, eg, fw, fh, cols=2, rows=2) + reihe(L, 2, og, fw, fh, cols=2, rows=2)
    r = (B / 2) * math.tan(math.radians(40))
    g = reihe(B, 2, eg, fw, fh, cols=2, rows=2) + reihe(B, 2, og, fw, fh, cols=2, rows=2) + \
        [oeffnung(B / 2, H + 4, mm(800), mm(1000), cols=1, rows=2)]
    return gebaeude("Einfamilienhaus", L, B, H, 40, "putz", "ziegel", a, b, g, g,
                    ueberstand=4, sockel=mm(500))

def stadthaus():
    L, B, H = mm(12000), mm(10000), mm(10500)
    fw, fh = mm(1100), mm(1600)
    ys = [mm(1000), mm(4000), mm(7000)]
    pos = [.14, .38, .62, .86]
    a = [oeffnung(L * p, y, fw, fh, bogen=True, cols=2, rows=3) for y in ys for p in pos if not (y == ys[0] and p == .38)]
    a.append(oeffnung(L * .38, mm(200), mm(1300), mm(2700), "tuer", bogen=True))
    b = [oeffnung(L * p, y, fw, fh, bogen=True, cols=2, rows=3) for y in ys for p in pos]
    g = [oeffnung(B * p, y, fw, fh, bogen=True, cols=2, rows=3) for y in ys for p in (.3, .7)] + \
        [oeffnung(B / 2, H + 6, mm(900), mm(1200), bogen=True, cols=1, rows=2)]
    return gebaeude("Stadthaus", L, B, H, 45, "klinker", "ziegel", a, b, g, g,
                    ueberstand=3, sockel=mm(700), linien=(mm(3500), mm(6500), mm(9500)))

def bahnhof():
    L, B, H = mm(16000), mm(10000), mm(7500)
    eg, og = mm(800), mm(4300)
    def front(tuer):
        o = [oeffnung(L * p, eg, mm(1200), mm(2200), bogen=True, cols=2, rows=3) for p in (.12, .3, .7, .88)]
        o.append(oeffnung(L / 2, 0, mm(1400), mm(2900), "tuer", bogen=True) if tuer else
                 oeffnung(L / 2, eg, mm(1200), mm(2200), bogen=True, cols=2, rows=3))
        return o + reihe(L, 5, og, mm(1100), mm(1600), bogen=True, cols=2, rows=3)
    g = [oeffnung(B * p, y, mm(1100), mm(1600), bogen=True, cols=2, rows=3) for y in (eg + 3, og) for p in (.3, .7)]
    t = gebaeude("Bahnhof", L, B, H, 35, "klinker", "ziegel", front(True), front(True), g, g,
                 ueberstand=5, sockel=mm(700), linien=(mm(3800),))
    fl, fb, fh = mm(10000), mm(7000), mm(4000)
    t += gebaeude("Bahnhof Fluegel", fl, fb, fh, 30, "klinker", "ziegel",
                  reihe(fl, 3, mm(800), mm(1200), mm(2200), bogen=True, cols=2, rows=3) ,
                  [oeffnung(fl * p, mm(800), mm(1200), mm(2200), bogen=True, cols=2, rows=3) for p in (.15, .38, .62)] +
                  [oeffnung(fl * .85, 0, mm(1200), mm(2700), "tuer", bogen=True)],
                  [], [oeffnung(fb / 2, mm(800), mm(1200), mm(2200), bogen=True, cols=2, rows=3)],
                  ueberstand=4, sockel=mm(700))
    # Bahnsteigdach mit 4 kreuzgesteckten Stuetzen
    dl, dt, sh = mm(20000), mm(5000), mm(3500)
    p = box(0, 0, dl, dt)
    t.append(Teil("Bahnsteigdach - Dach", p, [], textur(p, "trapez")))
    t.append(Teil("Bahnsteigdach - Traeger", box(0, 0, dl - 10, 3.0)))
    for i in range(4):
        a, b = bahnsteig_stuetze(sh, dt - 6, 14)
        t.append(Teil(f"Bahnsteigdach - Stuetze {i+1}A", a))
        t.append(Teil(f"Bahnsteigdach - Stuetze {i+1}B", b))
    t += rampe("Bahnsteig", mm(20000), mm(4000), mm(760), "klinker", "platten", schraege=40, treppe=False)
    return t

# ---------- neue Modelle ----------
def wasserrad(name, d, breite, n=24, achse=3.0):
    """Oberschlaechtiges Wasserrad: 2 Radscheiben mit Schlitzen, n Schaufeln."""
    R = d / 2; kranz = max(5.0, T + 3.5)
    scheibe = unary_union([Point(0, 0).buffer(R, 128).difference(Point(0, 0).buffer(R - kranz, 128)),
                           Point(0, 0).buffer(5.5, 48)] +
                          [LineString([(0, 0), (R * math.cos(a), R * math.sin(a))]).buffer(0.9)
                           for a in [k * math.pi / 4 for k in range(8)]])
    sl = 3.0
    slots = [affinity.rotate(box(R - kranz + 1, -T / 2, R - kranz + 1 + sl, T / 2), k * 360 / n, origin=(0, 0)) for k in range(n)]
    holes = [Point(0, 0).buffer(achse / 2, 32)] + slots
    t = [Teil(f"{name} - Radscheibe {i}", scheibe, holes, []) for i in (1, 2)]
    hoch = kranz + 4
    for k in range(n):
        body = box(0, 0, breite, hoch)
        y_a = hoch - kranz + 1          # Schlitz radial von R-kranz+1 .. +sl
        tab_l = box(-T - 0.6, y_a, 0, y_a + sl)
        tab_r = box(breite, y_a, breite + T + 0.6, y_a + sl)
        t.append(Teil(f"{name} - Schaufel {k+1}", unary_union([body, tab_l, tab_r])))
    return t

def bock(name, hoehe, breite, achse=3.0):
    """A-Bock mit Achsloch oben."""
    p = Polygon([(0, 0), (breite, 0), (breite / 2 + 3, hoehe), (breite / 2 - 3, hoehe)])
    inner = Polygon([(4, 3), (breite - 4, 3), (breite / 2 + 0.5, hoehe - 9), (breite / 2 - 0.5, hoehe - 9)])
    return Teil(name, p, [inner, Point(breite / 2, hoehe - 4).buffer(achse / 2, 32)], [])

def saegewerk():
    L, B, H = mm(15000), mm(8000), mm(4500)
    offen = reihe(L, 3, 0, mm(3800), mm(3400), art="offen")
    hinten = reihe(L, 4, mm(1400), mm(1500), mm(1000), cols=3, rows=1)
    t = gebaeude("Saegewerk", L, B, H, 25, "bretter", "pappe", offen, hinten,
                 [oeffnung(B / 2, 0, mm(2500), mm(3200), "holztor")],
                 [oeffnung(B / 2, mm(1400), mm(1500), mm(1000), cols=3, rows=1)], boden=True)
    t += gebaeude("Saegewerk Buero", mm(6000), mm(4500), mm(3200), 30, "putz", "ziegel",
                  reihe(mm(6000), 2, mm(900), mm(1000), mm(1200), cols=2, rows=2),
                  [oeffnung(mm(3000), mm(200), mm(1000), mm(2100), "tuer")],
                  [oeffnung(mm(2250), mm(900), mm(1000), mm(1200), cols=2, rows=2)], [], sockel=mm(400))
    t += turm("Saegewerk Schornstein", mm(1400), mm(1000), mm(14000), "klinker")
    t.append(Teil("Saegewerk Schornstein - Fuss", box(0, 0, mm(1400) + 5, mm(1400) + 5)))
    for s in (1, 2):
        for i in range(6):
            p = box(0, 0, mm(5000), mm(1500))
            t.append(Teil(f"Brettstapel {s} - Lage {i+1}", p, [], textur(p, "bretter")))
        for i in range(8):
            t.append(Teil(f"Brettstapel {s} - Stapellatte {i+1}", box(0, 0, mm(1500), T)))
    return t

def wassermuehle():
    L, B, H = mm(12000), mm(9000), mm(6500)
    eg, og = mm(1000), mm(4200)
    fw = [mm(3200), H]
    a = reihe(L, 3, eg, mm(900), mm(1100), cols=2, rows=2) + reihe(L, 4, og, mm(900), mm(1000), cols=2, rows=2)
    b = reihe(L, 2, eg, mm(900), mm(1100), cols=2, rows=2) + reihe(L, 3, og, mm(900), mm(1000), cols=2, rows=2)
    ga = [oeffnung(B / 2, 0, mm(2500), mm(2800), "holztor", bogen=True), oeffnung(B / 2, og, mm(900), mm(1000), cols=2, rows=2),
          oeffnung(B / 2, H + 8, mm(700), mm(900), cols=1, rows=2)]
    gb = reihe(B, 2, eg, mm(900), mm(1100), cols=2, rows=2) + reihe(B, 2, og, mm(900), mm(1000), cols=2, rows=2) + \
         [oeffnung(B / 2, H + 8, mm(700), mm(900), cols=1, rows=2)]
    t = gebaeude("Wassermuehle", L, B, H, 45, "fachwerk", "ziegel", a, b, ga, gb,
                 ueberstand=4, fw=fw, sockel_t="naturstein")
    d, br = mm(5000), mm(1200)
    t += wasserrad("Wasserrad", d, br)
    t.append(bock("Wasserrad - Lagerbock 1", d / 2 + 6, 22))
    t.append(bock("Wasserrad - Lagerbock 2", d / 2 + 6, 22))
    gl, gw, gh = 90, mm(1400), mm(800)            # Gerinne (Holzrinne)
    p = box(0, 0, gl, gw); t.append(Teil("Gerinne - Boden", p, [], textur(p, "bretter")))
    for i in (1, 2):
        p = box(0, 0, gl, gh); t.append(Teil(f"Gerinne - Seite {i}", p, [], textur(p, "bretter")))
    hg = d + 8
    for i in (1, 2):
        t.append(Teil(f"Gerinne - Stuetzbock {i}", Polygon([(0, 0), (gw + 12, 0), (gw + 6, hg), (6, hg)]),
                      [Polygon([(4, 3), (gw + 8, 3), (gw + 4, hg - 4), (8, hg - 4)])], []))
    return t

def kraftwerk():
    L, B, H = mm(20000), mm(12000), mm(9000)
    fen = reihe(L, 5, mm(1500), mm(2400), mm(5500), bogen=True, cols=3, rows=6)
    t = gebaeude("Kraftwerk Maschinenhaus", L, B, H, 20, "klinker", "pappe", fen, fen,
                 [oeffnung(B / 2, mm(1500), mm(3500), mm(6000), bogen=True, cols=4, rows=7)],
                 [oeffnung(B / 2, 0, mm(3500), mm(4200), "holztor", bogen=True)],
                 sockel=mm(800), linien=(mm(7800),))
    kl, kb, kh = mm(12000), mm(10000), mm(11000)
    kf = reihe(kl, 3, mm(2000), mm(2400), mm(6000), bogen=True, cols=3, rows=6)
    t += gebaeude("Kraftwerk Kesselhaus", kl, kb, kh, 20, "klinker", "pappe", kf, kf,
                  [oeffnung(kb / 2, 0, mm(3000), mm(4000), "tor")],
                  [oeffnung(kb / 2, mm(2000), mm(2400), mm(6000), bogen=True, cols=3, rows=6)],
                  sockel=mm(800), linien=(mm(9500),))
    t += gebaeude("Kraftwerk Schalthaus", mm(8000), mm(5000), mm(5000), 0, "klinker", "pappe",
                  reihe(mm(8000), 3, mm(1500), mm(1400), mm(2400), bogen=True, cols=2, rows=3),
                  reihe(mm(8000), 2, mm(1500), mm(1400), mm(2400), bogen=True, cols=2, rows=3),
                  [oeffnung(mm(2500), 0, mm(1200), mm(2600), "tuer", bogen=True)], [],
                  ueberstand=2, sockel=mm(600))
    wu, wo, h = mm(3000), mm(2000), mm(33000)
    t += turm("Kraftwerk Schornstein", wu, wo, h, "klinker")
    for i in range(3): t.append(Teil(f"Kraftwerk Schornstein - Kopfkranz {i+1}", *rahmen_args(wo + 2 + i * 1.5, wo + 0.3)))
    for i in range(2): t.append(Teil(f"Kraftwerk Schornstein - Fussring {i+1}", *rahmen_args(wu + 6, wu + 0.3)))
    t.append(Teil("Kraftwerk Schornstein - Fussplatte", box(0, 0, wu + 6, wu + 6)))
    for f in (0.2, 0.4, 0.6, 0.8):
        w = wu - (wu - wo) * f - 2 * T - 0.2
        t.append(Teil(f"Kraftwerk Schornstein - Spant {f:.1f}", box(0, 0, w, w)))
    return t

def fachwerkhaus():
    L, B, H = mm(11000), mm(8000), mm(6000)
    fw = [mm(600), mm(3200), H]
    eg, og = mm(1400), mm(4100)
    fe = lambda x, y: oeffnung(x, y, mm(900), mm(1200), cols=2, rows=3)
    a = [fe(L * .2, eg), fe(L * .8, eg), oeffnung(L * .5, 0, mm(1100), mm(2700), "tuer")] + [fe(L * p, og) for p in (.2, .5, .8)]
    b = [fe(L * p, y) for p in (.25, .75) for y in (eg, og)]
    g = [fe(B * p, y) for p in (.3, .7) for y in (eg, og)] + [oeffnung(B / 2, H + 9, mm(700), mm(900), cols=1, rows=2)]
    return gebaeude("Fachwerkhaus", L, B, H, 50, "fachwerk", "ziegel", a, b, g, g,
                    ueberstand=4, fw=fw, sockel_t="naturstein")

# ---------- Hochhaus, Wasserturm, Brueckenstellwerk, Seilbahn ----------
def nur3d(name, f, laenge, dicke=0.6):
    t = Teil(name, box(0, -dicke / 2, laenge, dicke / 2)); t.pose = f; t.mat = "seil"; t.nur3d = True
    return t

def seil(name, P, Q):
    d = [Q[i] - P[i] for i in range(3)]; l = math.sqrt(sum(v * v for v in d))
    u_ = [v / l for v in d]
    return nur3d(name, lambda x, y: (P[0] + x * u_[0], P[1] + x * u_[1], P[2] + x * u_[2] + y), l)

def hochhaus(max_hoehe=390.0):
    import h0lib, drehteile
    L, B = mm(24000), mm(14000)
    fh, attika, aufb = mm(3000), mm(700), mm(2500)
    verfuegbar = max_hoehe - 3 * T - aufb            # Boden + Dach + Dach Aufbau
    n = int((verfuegbar - attika) // fh)
    H = n * fh + attika
    band = lambda w, y: oeffnung(w / 2, y, w - mm(2400), mm(1500), cols=max(2, round((w - mm(2400)) / 9)), rows=1)
    def seite(w, eingang):
        o = []
        for i in range(n):
            y = i * fh + mm(900)
            if i == 0 and eingang:
                bw = (w - mm(4000)) / 2 - mm(2400)
                o.append(oeffnung(mm(1200) + bw / 2, y, bw, mm(1500), cols=max(2, round(bw / 9)), rows=1))
                o.append(oeffnung(w - mm(1200) - bw / 2, y, bw, mm(1500), cols=max(2, round(bw / 9)), rows=1))
                o.append(oeffnung(w / 2, 0, mm(3600), mm(2600), "fenster", cols=4, rows=2))
            else:
                o.append(band(w, y))
        return o
    lin = tuple(i * fh for i in range(1, n))
    t = gebaeude("Hochhaus", L, B, H, 0, "putz", "pappe", seite(L, True), seite(L, False),
                 seite(B, False), seite(B, False), ueberstand=0.5, linien=lin)
    for i in range(3):
        t.append(Teil(f"Hochhaus - Geschossdecke {i+1}", box(0, 0, L - 2 * T - 0.2, B - 2 * T - 0.2)))
    t += gebaeude("Dachaufbau", mm(8000), mm(5000), aufb, 0, "putz", "pappe",
                  reihe(mm(8000), 2, mm(1000), mm(1200), mm(800), cols=2, rows=1), [],
                  [oeffnung(mm(2500), 0, mm(1000), mm(2100), "tuer")], [], ueberstand=0.5, boden=False)
    print(f"  Hochhaus: {n} Geschosse, Gesamthoehe {T + H + T + aufb + T:.1f} mm")
    return t

def pyramide(name, L, B, z, hp, u):
    """4 Dreiecksflaechen fuer ein Zelt-/Pyramidendach."""
    t = []
    A = (L / 2, B / 2, z + hp)
    ecken = [((-u, -u), (L + u, -u)), ((L + u, -u), (L + u, B + u)), ((L + u, B + u), (-u, B + u)), ((-u, B + u), (-u, -u))]
    for k, (p, q) in enumerate(ecken):
        bw = math.hypot(q[0] - p[0], q[1] - p[1])
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z)
        sh = math.sqrt(sum((A[i] - m[i]) ** 2 for i in range(3)))
        e = ((q[0] - p[0]) / bw, (q[1] - p[1]) / bw, 0)
        v = tuple((A[i] - m[i]) / sh for i in range(3))
        tri = Polygon([(0, 0), (bw, 0), (bw / 2, sh)])
        tt = Teil(f"{name} - Dachflaeche {k+1}", tri, [], textur(tri, "ziegel"))
        n_ = (-(v[1] * e[2] - v[2] * e[1]), -(v[2] * e[0] - v[0] * e[2]), -(v[0] * e[1] - v[1] * e[0]))
        setze(tt, lambda x, y, p=p, e=e, v=v: (p[0] + x * e[0] + y * v[0], p[1] + x * e[1] + y * v[1], z + y * v[2]), n_)
        tt._ebene = ((p[0], p[1], z), e, v, n_)
        t.append(tt)
    return grat_kappen(t)

def grat_kappen(flaechen):
    """Walm-/Pyramidenflaechen: jede zweite Flaeche an den Graten so kappen, dass sich die
       Plattendicken nicht durchdringen (wie Waende, die zwischen zwei andere gesetzt werden)."""
    n = len(flaechen)
    def slab(tt):
        P0, e, v, nn = tt._ebene
        ln = math.sqrt(sum(c * c for c in nn)); nn = tuple(c / ln for c in nn)
        s = 1 if nn[2] > 0.3 else -1                   # Konvention wie im 3D-/STEP-Aufbau
        return P0, e, v, nn, (min(0, s * T), max(0, s * T))
    info = [slab(tt) for tt in flaechen]
    for k in range(1, n, 2):
        P0, e, v, nk, (w0, w1) = info[k]
        g = flaechen[k].outer
        for j in ((k - 1) % n, (k + 1) % n):
            Qj, _, _, nj, (wj0, wj1) = info[j]
            c = sum(nk[i] * nj[i] for i in range(3))
            a0 = sum((P0[i] - Qj[i]) * nj[i] for i in range(3))
            ax = sum(e[i] * nj[i] for i in range(3)); ay = sum(v[i] * nj[i] for i in range(3))
            lim = wj0 - max(w0 * c, w1 * c) - 0.02
            # Halbebene a0 + ax*x + ay*y <= lim als grosses Polygon
            x0, y0, x1, y1 = g.bounds; R = 4 * (x1 - x0 + y1 - y0) + 100
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            nl = math.hypot(ax, ay)
            if nl < 1e-9: continue
            ux, uy = ax / nl, ay / nl                    # Richtung zunehmender Funktion
            d = (lim - (a0 + ax * cx + ay * cy)) / nl    # Abstand der Grenzlinie vom Mittelpunkt
            bx, by = cx + ux * d, cy + uy * d
            hp = Polygon([(bx - uy * R, by + ux * R), (bx + uy * R, by - ux * R),
                          (bx + uy * R - ux * R, by - ux * R - uy * R), (bx - uy * R - ux * R, by + ux * R - uy * R)])
            g = g.intersection(hp)
        flaechen[k].outer = g
        flaechen[k].engrave = [l for l in flaechen[k].engrave if all(g.buffer(0.01).contains(Point(p_)) for p_ in l)]
    return flaechen

def wasserturm():
    wu, wo, hs = mm(6000), mm(5400), mm(15000)
    def fenster(wu_, wo_, h):
        out = [box(wu_ / 2 - mm(500), 2, wu_ / 2 + mm(500), 2 + mm(2100))]
        out += [box(wu_ / 2 - mm(400), y, wu_ / 2 + mm(400), y + mm(1200)) for y in frange(mm(4500), h - mm(2500), mm(3500))]
        return out
    t = turm("Turmschaft", wu, wo, hs, "klinker", fenster)
    t.append(setze(Teil("Turmschaft - Kopfplatte", box(0, 0, wo, wo)), lambda x, y: (x + (wu - wo) / 2, y + (wu - wo) / 2, hs), (0, 0, 1)))
    t.append(Teil("Turmschaft - Fussplatte", box(0, 0, wu + 6, wu + 6)))
    for f in (0.3, 0.6):
        w = wu - (wu - wo) * f - 2 * T - 0.2
        t.append(Teil(f"Turmschaft - Spant {f:.1f}", box(0, 0, w, w)))
    L = mm(9000); H = mm(5000)
    fen = reihe(L, 3, mm(2000), mm(1000), mm(1400), cols=2, rows=2)
    t += gebaeude("Behaelterhaus", L, L, H, 0, "bretter", "glatt", fen, fen, fen, fen,
                  dach=False, boden=True, sockel=mm(1500))
    t += pyramide("Behaelterhaus", L, L, T + H, mm(4000), 3.0)
    for k in range(4):
        t.append(Teil(f"Behaelterhaus - Konsole {k+1}", Polygon([(0, 0), (12, 0), (0, 16)])))
    return t

def brueckenstellwerk():
    L, B, H = mm(14000), mm(4000), mm(3200)
    lh, sw = mm(6000), mm(2600)                     # Lichte Hoehe, Stuetzenbreite
    fen = reihe(L, 6, mm(1100), mm(1600), mm(1300), cols=3, rows=2)
    t = gebaeude("Stellwerk", L, B, H, 0, "bretter", "pappe", fen, fen,
                 [oeffnung(B / 2, 0, mm(1000), mm(2100), "tuer")],
                 [oeffnung(B / 2, mm(1100), mm(1600), mm(1300), cols=3, rows=2)], ueberstand=3)
    for k in (1, 2):
        t += turm(f"Stuetze {k}", sw, sw, lh, "glatt", fachwerk_konisch(feld=12))
        t.append(Teil(f"Stuetze {k} - Kopfplatte", box(0, 0, sw, sw)))
    for k in (1, 2):
        p = box(0, 0, L, mm(700))
        t.append(Teil(f"Laengstraeger {k}", p, [], [[(x, mm(350)), (x + 0.01, mm(350))] for x in frange(3, L - 3, 3)] +
                      [[(0, 1.2), (L, 1.2)], [(0, mm(700) - 1.2), (L, mm(700) - 1.2)]]))
    # Treppe parallel zu den Gleisen (laengs Y), Podest vor der Tuer am Giebel A
    t += treppe("Treppe", lh + 1.0 + T, mm(1100))
    t.append(Teil("Treppe - Podest", box(0, 0, 18, B / 2 + 10)))
    for k in (1, 2):
        t.append(Teil(f"Treppe - Podeststuetze {k}", box(0, 0, 3, lh + 1.0)))
    return t

def gondel(nr):
    """Gondel immer aus 1,5 mm."""
    import h0lib
    alt = h0lib.T; h0lib.T = 1.5
    try:
        L, B, H = mm(2200), mm(1600), mm(1900)
        t = gebaeude(f"Gondel {nr}", L, B, H, 0, "glatt", "glatt",
                     reihe(L, 2, mm(900), mm(850), mm(700), art="offen"), reihe(L, 2, mm(900), mm(850), mm(700), art="offen"),
                     [oeffnung(B / 2, mm(900), mm(1000), mm(700), "offen")], [oeffnung(B / 2, mm(900), mm(1000), mm(700), "offen")],
                     ueberstand=0.8)
        hg = 22.0
        g = unary_union([box(-0.9, 0, 0.9, hg), box(-6, 0, 6, 1.5), box(-8, hg, 8, hg + 4),
                         LineString([(-6, 1), (0, 7)]).buffer(0.6), LineString([(6, 1), (0, 7)]).buffer(0.6)])
        eng = [list(Point(x, hg + 2).buffer(1.4, 16).exterior.coords) for x in (-5, 5)]
        t.append(Teil(f"Gondel {nr} - Gehaenge", g, [Point(0, hg + 2).buffer(0.55, 16)], eng))   # Seilloch fuer 0,5-mm-Schnur
    finally:
        h0lib.T = alt
    return t

def seilscheibe(name, d):
    R = d / 2
    s = unary_union([Point(0, 0).buffer(R, 96).difference(Point(0, 0).buffer(R - 3, 96)), Point(0, 0).buffer(4, 32)] +
                    [LineString([(0, 0), (R * math.cos(a), R * math.sin(a))]).buffer(0.8) for a in [k * math.pi / 3 for k in range(6)]])
    return Teil(name, s, [Point(0, 0).buffer(1.5, 24)], [])

def zahnrad(name, z, m=1.0, bohrung=3.0, speichen=False):
    """Evolventen-Stirnrad (Eingriffswinkel 20 Grad), Fusskreis mit kleiner Ausrundung."""
    rp = z * m / 2; ra = rp + m; rf = rp - 1.25 * m; rb = rp * math.cos(math.radians(20))
    def inv(a): return math.tan(a) - a
    a_p = math.acos(rb / rp)
    halb = math.pi / (2 * z) + inv(a_p)          # halbe Zahndicke (Winkel) am Grundkreis-Bezug
    pts = []
    for k in range(z):
        th = 2 * math.pi * k / z
        flanke = []
        for i in range(9):
            r = max(rb, rf) + (ra - max(rb, rf)) * i / 8
            a = math.acos(min(1.0, rb / r)); flanke.append((r, halb - inv(a)))
        links = [(r, th - w) for r, w in flanke]; rechts = [(r, th + w) for r, w in reversed(flanke)]
        if rf < rb: pts.append((rf, th - halb)); 
        pts += links + rechts
        if rf < rb: pts.append((rf, th + halb))
    poly = Polygon([(r * math.cos(a), r * math.sin(a)) for r, a in pts]).buffer(0)
    poly = unary_union([poly, Point(0, 0).buffer(rf, 96)]).buffer(0.15).buffer(-0.15)
    loecher = [Point(0, 0).buffer(bohrung / 2, 32)]
    if speichen and rf > 9:
        for k in range(4):
            a0 = math.pi / 2 * k
            ring = Point(0, 0).buffer(rf - 2.5, 64).difference(Point(0, 0).buffer(5.5, 64))
            sek = Polygon([(0, 0), (30 * math.cos(a0 + 0.25), 30 * math.sin(a0 + 0.25)), (30 * math.cos(a0 + math.pi / 2 - 0.25), 30 * math.sin(a0 + math.pi / 2 - 0.25))])
            loecher.append(ring.intersection(sek).buffer(-0.8).buffer(0.8))
    return Teil(name, poly, loecher, [list(Point(0, 0).buffer(rp, 96).exterior.coords)])

def seilscheibe_lagen(name, d, achse=3.0, nut=1.5):
    """Seilscheibe mit Rillennut aus 3 Lagen: Bord - Kern - Bord."""
    R = d / 2; out = []
    for lage, r in ((1, R + nut), (2, R), (3, R + nut)):
        s = Point(0, 0).buffer(r, 128)
        loe = [Point(0, 0).buffer(achse / 2 + 0.1, 32)]
        if r > 12:
            for k in range(6):
                a0 = k * math.pi / 3
                ring = Point(0, 0).buffer(r - 3.5, 96).difference(Point(0, 0).buffer(5.0, 64))
                sek = Polygon([(0, 0), (40 * math.cos(a0 + 0.18), 40 * math.sin(a0 + 0.18)), (40 * math.cos(a0 + math.pi / 3 - 0.18), 40 * math.sin(a0 + math.pi / 3 - 0.18))])
                loe.append(ring.intersection(sek).buffer(-0.6).buffer(0.6))
        out.append(Teil(f"{name} Lage {lage}", s, loe, []))
    return out

# ======================= SEILBAHN: Pendelbahn mit Trag- und Zugseil =======================
SB = dict(Lt=mm(14000), Bt=mm(10000), Ht=mm(7000), hs=60.0, hst_min=8.0, ueberhoehung=3.0, spur=mm(4000), seil_tr=60.0, zug=12.0, klemme_hub=4.0,
          abst=(170.0, 340.0, 500.0), scheibe=63.0, halt=30.0, halt_berg=36.0, achse=3.0, kufe=28.0,
          ritzel=15, rad=36, modul=1.0, servo=(40.7, 19.7), servo_lochabstand=49.5, servo_lochquer=10.0,
          servo_loch=3.2, servo_achse=10.2, servo_flansch=26.5, servo_horn=18.0, servo_hoehe=42.9,
          schalter=(20.0, 10.2), schalter_lochabstand=9.5, schalter_loch=2.3, kabinen=2, niederhalter=20.0, schwert=5.0,
          laufrolle=dict(d=9.0, d_rille=6.0, breite=4.0, rillenbreite=2.0, bohrung=3.0),
          kugellager=dict(d=3.0, D=10.0, B=4.0, bez="623ZZ"))
# seil_tr = Tragseil ueber Stationsboden an der Einfahrt, zug = Zugseil unter dem Tragseil
# klemme_hub = die Zugseilklemme haelt das Seil so viel hoeher als die Zugseilrollen; das Seil wird
#   am Laufwerk von den Rollen abgehoben, die Klemme faehrt frei ueber die Rollen hinweg
# scheibe = Abstand Scheibenachse - Einfahrtswand, halt = Abstand Laufwerk - Scheibenachse im Halt
# laufrolle = Kaufteil-Seilrolle des Laufwerks: d = aussen, d_rille = Rillengrund, breite, rillenbreite
#   (muss breiter als die 1,5-mm-Kufe sein), bohrung = Achsdurchmesser
# kugellager = Lager der Scheibenwellen (d innen, D aussen, B Breite), je Welle 2 Stueck
# kufe = Laenge der Tragseilschuhe (Kufen); Servo: MG996R 360 Grad; schalter = Mikroschalter (SS-5GL o. ae.)
# ueberhoehung = Seil ueber den Stuetzen hoeher als die Gerade (Seil liegt sicher auf den Kufen)
# niederhalter = Abstand Niederhalterolle - Scheibenachse (Tal): ab dort laeuft das Zugseil waagerecht in die Scheibe
# schwert = Hoehe des Fuehrungsschwerts unter dem Gondelboden (laeuft in der Bodenfuehrung der Stationen)
# hst_min = Mindesthoehe Talsockel (wird erhoeht, wenn der Servo durch den Boden ragt)

L15 = 1.5   # Laufwerk, Kufen, Rollen und Gondeln immer aus 1,5 mm
def TA():
    """Staerke tragender/beanspruchter Teile: bei 1,5-mm-Saetzen 3 mm (eigene Sperrholzplatte), sonst T."""
    return max(T, G3)
def trag(t):
    t.trag = True; return t

def sb_geo():
    """Alle Hoehen und Seillinien der Seilbahn (Stationen: Tal bei x=0, Berg ab x=xab)."""
    p = SB; Lt, Bt = p["Lt"], p["Bt"]; sp = p["spur"] / 2; yc = Bt / 2; d = p["zug"]
    xab = Lt + p["abst"][2]
    g = dict(Lt=Lt, Bt=Bt, sp=sp, yc=yc, d=d, xab=xab)
    g["xa"] = Lt - p["scheibe"]; g["xg"] = xab + p["scheibe"]
    g["xsT"] = Lt - T - 18.0; g["xsB"] = xab + T + 18.0
    m, z1, z2 = p["modul"], p["ritzel"], p["rad"]
    g["ax"] = (z1 + z2) * m / 2 + 0.15
    hst = p["hst_min"]
    for _ in range(6):
        zfT = hst + 2 * T; zfB = p["hs"] + 2 * T
        zsT, zsB = zfT + p["seil_tr"], zfB + p["seil_tr"]
        Lg_ = g["xsB"] - g["xsT"]; S_ = (zsB - zsT) / Lg_; e_ = p["ueberhoehung"]
        P = lambda x: zsT + S_ * (x - g["xsT"]) + 4 * e_ * ((x - g["xsT"]) / Lg_) * (1 - (x - g["xsT"]) / Lg_)
        sup = [(g["xsT"], zsT)] + [(Lt + a, P(Lt + a)) for a in p["abst"][:2]] + [(g["xsB"], zsB)]
        ch = [(sup[i + 1][1] - sup[i][1]) / (sup[i + 1][0] - sup[i][0]) for i in range(3)]
        si = ch[0] + 0.03
        zZt = zsT - d - si * (g["xsT"] - (g["xa"] + p["niederhalter"]))   # waagerechter Einlauf ab Niederhalter
        zrad_o = zZt - 1.5 * T - 0.5 - L15 - 0.3  # Oberkante Zahnrad: darueber obere Fuehrungsscheibe, dann die Scheibe
        zrad_u = zrad_o - G3                     # Zahnrad immer 3 mm
        zbr = zrad_u - L15 - p["servo_horn"]     # Oberkante Servobruecke (Horn - untere Fuehrungsscheibe - Ritzel)
        zservo = zbr - p["servo_flansch"]
        tiefe = zfT - zservo                     # wie weit der Servo unter den Stationsboden ragt
        neu = max(p["hst_min"], tiefe + 1.0 - T)
        if abs(neu - hst) < 0.01: break
        hst = neu
    g.update(hst=hst, zfT=zfT, zfB=zfB, zsT=zsT, zsB=zsB, sup=sup, ch=ch, si=si, zZt=zZt, zZb=zsB - d,
             zrad_o=zrad_o, zrad_u=zrad_u, zbr=zbr, zservo=zservo)
    slopes = [(si, ch[0]), (ch[0], ch[1]), (ch[1], ch[2]), (ch[2], 0.0)]
    g["kufen"] = [(sup[i][0], sup[i][1], slopes[i][0], slopes[i][1]) for i in range(4)]
    tr = [(T, zsT - si * (g["xsT"] - T))] + sup + [(xab + Lt - T, zsB)]
    g["tragseil"] = tr
    g["zugseil"] = [(g["xa"], zZt), (g["xa"] + p["niederhalter"], zZt)] + [(x, z - d) for x, z in sup] + [(g["xg"], zsB - d)]
    g["zj_nh"] = min(zZt - 6.0, zrad_u - 0.5)         # Oberkante Niederhalter-Joch (unter dem Zahnrad)
    def TR(x):
        for (x0, z0), (x1, z1) in zip(tr, tr[1:]):
            if x0 <= x <= x1: return z0 + (z1 - z0) * (x - x0) / (x1 - x0), (z1 - z0) / (x1 - x0)
        return tr[-1][1], 0.0
    g["TR"] = TR
    g["xhT"] = g["xa"] + p["halt"]; g["xhB"] = g["xg"] - p["halt_berg"]
    return g

def kufe_f(a, s_in, s_out, Lk):
    return (s_in + s_out) / 2 * a - (s_in - s_out) / (2 * Lk) * a * a

def seilschuh_teile(P, j, s_in, s_out, d):
    """Tragseilschuh (Kufe) + Futter + Traeger + 2 Zugseilrollen; Koordinaten: a laengs, b ab Tragseilmitte."""
    Lk = SB["kufe"]; h = Lk / 2
    f = lambda a: kufe_f(a, s_in, s_out, Lk)
    A = [h * (2 * i / 24 - 1) for i in range(25)]
    kufe = Polygon([(a, f(a) - 0.4) for a in A] + [(a, f(a) - 5.0) for a in reversed(A)])
    futter = Polygon([(a, f(a) - 2.0) for a in A] + [(a, f(a) - 6.0) for a in reversed(A)])
    A2 = [(h + 3) * (2 * i / 24 - 1) for i in range(25)]
    fc = lambda a: f(max(-h, min(h, a)))
    rz = {s: f(s * 9.0) - d - 0.4 - 3.0 for s in (-1, 1)}
    trg = Polygon([(a, fc(a) - 2.0) for a in A2] + [(a, fc(a) - d - 9.5) for a in reversed(A2)])
    t = [Teil(f"{P} - Seilschuh {j} Kufe", kufe), Teil(f"{P} - Seilschuh {j} Futter", futter),
         Teil(f"{P} - Seilschuh {j} Traeger", trg, [Point(s * 9.0, rz[s]).buffer(0.55, 12) for s in (-1, 1)])]
    for k in (1, 2):
        t.append(Teil(f"{P} - Seilschuh {j} Rolle {k} Bord", Point(0, 0).buffer(3.7, 32), [Point(0, 0).buffer(0.55, 12)]))
        t.append(Teil(f"{P} - Seilschuh {j} Rolle {k} Lauf", Point(0, 0).buffer(3.0, 32), [Point(0, 0).buffer(0.55, 12)]))
    return t, rz

def lw_mass():
    """Masse des Laufwerks aus der Kaufteil-Rolle."""
    r = SB["laufrolle"]
    vr = 0.25 + r["d_rille"] / 2                 # Rollenmitte ueber Tragseilmitte
    uw = r["breite"] / 2 + 0.3 + L15 / 2         # Mitte der Wangen
    return dict(vr=vr, ra=r["d"] / 2, uw=uw, ui=uw - L15 / 2, ua=uw + L15 + 0.5, top=vr + r["d"] / 2 + 1.0)

def laufwerk_teile(nr):
    """Laufwerk mit 2 Kaufteil-Seilrollen auf dem Tragseil, Zugseilklemme, pendelndes Gehaenge."""
    d = SB["zug"]; w = lw_mass(); r = SB["laufrolle"]
    t = []
    ach = [Point(s * 7.0, w["vr"]).buffer(r["bohrung"] / 2 + 0.05, 16) for s in (-1, 1)]
    wange = box(-12, -1, 12, w["top"]).buffer(1.0).buffer(-1.0)
    t.append(Teil(f"Gondel {nr} - Laufwerk Innenwange", wange, ach))
    zk = -(d - SB["klemme_hub"])                         # Hoehe des Zugseils in der Klemme
    aw = unary_union([wange, box(-3.75, zk - 0.25, 3.75, -0.5)])          # Fortsatz sitzt auf dem Klemm-Unterteil
    t.append(Teil(f"Gondel {nr} - Laufwerk Aussenwange", aw, ach + [Point(0, 6.5).buffer(0.55, 12)]))
    # Zugseilklemme: rechteckiges Unterteil (liegt unter dem Fortsatz der Aussenwange), das Zugseil liegt
    # oben darauf. Ein U-Buegel in Seilrichtung (Schenkel vorn und hinten) wird von oben uebergestuelpt:
    # der Steg presst das Seil auf das Unterteil, die Schenkel sitzen stramm an den Stirnseiten.
    ui = w["ui"]; uo = ui + L15; lk = 5.5
    t.append(Teil(f"Gondel {nr} - Zugseilklemme Unterteil", box(-lk, -0.6, lk, uo), [],
                  [[(-lk, 0), (lk, 0)]]))                         # Gravur: Seillage
    ub = box(-lk - L15, zk - 2.25, lk + L15, zk + 1.4).difference(box(-lk, zk - 2.4, lk, zk + 0.1))
    t.append(Teil(f"Gondel {nr} - Zugseilklemme Buegel", ub))     # Innenhoehe = Unterteil + Seil - 0,15 mm
    arm = unary_union([Point(0, 6.5).buffer(3.0, 24), box(-2, -26.0, 2, 6.5)])
    t.append(Teil(f"Gondel {nr} - Gehaengearm", arm, [Point(0, 6.5).buffer(0.55, 12)]))
    t.append(Teil(f"Gondel {nr} - Gehaengefuss", box(-5, -6, w["ua"] + L15 / 2 + 0.5, 6)))
    return t

def sp_mass(g):
    """Masse des Seilspanners in der Bergstation (x in Weltkoordinaten)."""
    sl, sw, bw = 30.0, 40.0, 30.0
    xa = 12.0                                   # Achse ab Schlitten-Anfang
    hb = g["zZb"] - 1.5 * T - 0.5 - T - (g["zfB"] + TA())   # Wangen: Schlitten-Oberkante bis Oberkante Lagerplatte
    xl = g["xg"] - xa - 0.5                     # Fuehrungsleisten ab hier
    ll = sl + 16.0                              # Laenge Leisten (Spannweg ca. 14 mm)
    return dict(sl=sl, sw=sw, bw=bw, xa=xa, hb=hb, xl=xl, ll=ll)

def lager_lagen(tp=None):
    """Anzahl Zusatzringe, damit der Lagersitz (Platte tp + Ringe) mindestens so dick wie das Lager ist."""
    tp = TA() if tp is None else tp
    return max(0, math.ceil((SB["kugellager"]["B"] - tp) / T - 1e-6))

def lagersitz_teile(prefix):
    """Ringe fuer den Lagersitz (Bohrung = Lager-Aussen-Ø, Presssitz) + Deckel, der den Aussenring haelt."""
    D = SB["kugellager"]["D"]; ra = D / 2 + 3.0
    t = [Teil(f"{prefix} Lagersitz {i}", Point(0, 0).buffer(ra, 48), [Point(0, 0).buffer(D / 2, 48)]) for i in range(1, lager_lagen(TA()) + 1)]
    t.append(Teil(f"{prefix} Lagerdeckel", Point(0, 0).buffer(ra, 48), [Point(0, 0).buffer(D / 2 - 1.75, 48)]))
    return t

def seilbahn():
    p = SB; g = sb_geo()
    KL = p["kugellager"]["D"]
    Lt, Bt, Ht, sp, yc, d = g["Lt"], g["Bt"], p["Ht"], g["sp"], g["yc"], g["d"]
    oe = oeffnung(Bt / 2, mm(250), min(Bt - 16, 2 * (sp + 12)), p["seil_tr"] + 16, "offen")
    t = gebaeude("Talstation", Lt, Bt, Ht, 25, "putz", "ziegel",
                 reihe(Lt, 4, mm(1500), mm(1500), mm(2000), cols=2, rows=3), reihe(Lt, 4, mm(1500), mm(1500), mm(2000), cols=2, rows=3),
                 [oeffnung(Bt * .3, 0, mm(1200), mm(2400), "tuer"), oeffnung(Bt * .7, mm(1500), mm(1500), mm(2000), cols=2, rows=3)],
                 [oe], ueberstand=4, sockel=mm(600))
    t += gebaeude("Bergstation", Lt, Bt, Ht, 25, "bretter", "trapez", reihe(Lt, 4, mm(1500), mm(1500), mm(2000), cols=2, rows=3),
                  reihe(Lt, 4, mm(1500), mm(1500), mm(2000), cols=2, rows=3), [oe],
                  [oeffnung(Bt * .3, 0, mm(1200), mm(2400), "tuer"), oeffnung(Bt * .7, mm(1500), mm(1500), mm(2000), cols=2, rows=3)],
                  ueberstand=4, sockel=mm(600))
    t += gebaeude("Bergsockel", Lt, Bt, p["hs"], 0, "naturstein", "glatt",
                  [oeffnung(Lt / 2, 0, mm(1200), mm(2400), "tuer")], [], [], [], ueberstand=0, boden=False)
    t += gebaeude("Talsockel", Lt, Bt, g["hst"], 0, "naturstein", "glatt", [], [], [], [], ueberstand=0, boden=True,
                  dach=False)                            # oben schliesst die Bodenplatte der Talstation
    xa = g["xa"]; xg = g["xg"] - g["xab"]
    a3 = p["achse"] / 2 + 0.15
    kl, kb = p["servo"]
    xs = xa - g["ax"]                                    # Servowelle
    sx0, sx1 = xs + p["servo_achse"] - kl, xs + p["servo_achse"]
    servo_fenster = box(sx0 - 1, yc - kb / 2 - 1, sx1 + 1, yc + kb / 2 + 1)
    for q in t:
        if q.name == "Talstation - Bodenplatte":
            q.holes.append(Point(xa, yc).buffer(p["kugellager"]["D"] / 2 - 1.0, 32))   # Freiloch unter dem Lager
            if g["zservo"] < g["zfT"] + 1.0: q.holes.append(servo_fenster)
        if q.name == "Talsockel - Dach" and g["zservo"] < g["zfT"] + 1.0:
            q.holes.append(servo_fenster)
    # Scheiben
    t += seilscheibe_lagen("Talstation - Antriebsscheibe", p["spur"], p["achse"])
    t += seilscheibe_lagen("Bergstation - Umlenkscheibe", p["spur"], p["achse"])
    # Antriebsbock in der Talstation: Zahnrad direkt unter der Scheibe, Welle in Lagerplatte + Servobruecke + Boden
    m, z1, z2 = p["modul"], p["ritzel"], p["rad"]
    t.append(zahnrad("Antrieb - Ritzel", z1, m, 3.2))
    # Fuehrungsscheiben ober- und unterhalb des Ritzels, greifen 3,5 mm ueber das Zahnrad (seitliche Fuehrung)
    rk2, rf2 = z2 * m / 2 + m, z2 * m / 2 - 1.25 * m
    rfs = min(g["ax"] - (rk2 - 3.5), g["ax"] - (rf2 - 2.5) - 0.8)
    for k in (1, 2):
        t.append(Teil(f"Antrieb - Fuehrungsscheibe {k}", Point(0, 0).buffer(rfs, 48), [Point(0, 0).buffer(1.6, 24)]))
    t.append(zahnrad("Antrieb - Zahnrad", z2, m, p["achse"] + 0.1, speichen=True))
    t.append(Teil("Antrieb - Stellring", Point(0, 0).buffer(4.5, 32), [Point(0, 0).buffer(p["achse"] / 2 + 0.05, 24)]))
    bw = 30.0; la = p["servo_lochabstand"]
    x0 = sx0 - 9.0; xe = xa + 8.0                      # Bock von x0 bis xe (Stationskoordinaten)
    cxs = (sx0 + sx1) / 2 - x0
    br_loch = [box(sx0 - x0 - 0.2, bw / 2 - kb / 2 - 0.2, sx1 - x0 + 0.2, bw / 2 + kb / 2 + 0.2)] + \
              [Point(cxs + sx * la / 2, bw / 2 + sy * p["servo_lochquer"] / 2).buffer(p["servo_loch"] / 2, 16) for sx in (-1, 1) for sy in (-1, 1)] + \
              [Point(xa - x0, bw / 2).buffer(KL / 2, 48)]
    t.append(trag(Teil("Antrieb - Servobruecke", box(0, 0, xe - x0, bw), br_loch, [])))
    t.append(trag(Teil("Antrieb - Lagerplatte", box(0, 0, 16, bw), [Point(8, bw / 2).buffer(KL / 2, 48)])))
    t += lagersitz_teile("Antrieb - oben"); t += lagersitz_teile("Antrieb - unten")
    hw = g["zrad_u"] - T - 0.3 - g["zfT"]               # Wange bis Oberkante Lagerplatte
    zl = hw - TA()                                       # Unterkante Lagerplatte ab Boden
    zb_ = g["zbr"] - g["zfT"] - TA()
    for k in (1, 2):
        wg = box(0, 0, xe - x0, hw).difference(box(8, 3, sx0 - x0 + 6, max(4.0, zb_ - 4)))   # Fenster zum Einsehen/Verkabeln
        t.append(trag(Teil(f"Antrieb - Wange {k}", wg, [],
                      [[(0, zb_), (xe - x0, zb_)], [(xe - x0 - 16, zl), (xe - x0, zl)]])))
    # Seilspanner Bergstation: Schlitten mit Lagerbock fuer die Umlenkscheibe, laeuft zwischen zwei
    # Fuehrungsleisten auf dem Boden; M3-Gewindestange durch die Rueckwand, aussen Druckfeder + Raendelmutter.
    s = sp_mass(g)
    sl, sw, bwk, hb = s["sl"], s["sw"], s["bw"], s["hb"]
    fu = s["xa"] - 8.0                                  # Wangen unten bis an die Schlittenenden verbreitert
    ta = TA()
    sz = [box(xx + 4.0, yy - ta / 2 - 0.05, xx + 8.0, yy + ta / 2 + 0.05)    # Schlitze fuer die Wangenzapfen
          for xx in (-fu + 1.0, 16 + fu - 5.0) for yy in (sw / 2 - bwk / 2 - ta / 2, sw / 2 + bwk / 2 + ta / 2)]
    t.append(trag(Teil("Seilspanner - Schlitten", box(0, 0, sl, sw), [Point(s["xa"], sw / 2).buffer(KL / 2, 48)] + sz,
                  [[(0, (sw - bwk) / 2 - ta / 2), (sl, (sw - bwk) / 2 - ta / 2)], [(0, (sw + bwk) / 2 + ta / 2), (sl, (sw + bwk) / 2 + ta / 2)]])))
    lp = unary_union([box(0, 0, 16, bwk)] + [box(a0, y0, a0 + 4, y0 + ta) for a0 in (3.0, 9.0) for y0 in (-ta, bwk)])   # Zapfen in die Wangen
    t.append(trag(Teil("Seilspanner - Lagerplatte", lp, [Point(8, bwk / 2).buffer(KL / 2, 48)])))
    t += lagersitz_teile("Seilspanner - oben"); t += lagersitz_teile("Seilspanner - unten")
    t.append(Teil("Seilspanner - Stellring", Point(0, 0).buffer(4.5, 32), [Point(0, 0).buffer(p["achse"] / 2 + 0.05, 24)]))
    for k in (1, 2):
        wg = Polygon([(-fu, 0), (16 + fu, 0), (16, hb + 1.0), (0, hb + 1.0)])
        wg = wg.difference(Polygon([(-fu + 6, 4), (16 + fu - 6, 4), (12, hb - 6), (4, hb - 6)]))
        wg = unary_union([wg, box(-fu + 1.0, -ta, -fu + 5.0, 0.01), box(16 + fu - 5.0, -ta, 16 + fu - 1.0, 0.01)])   # Zapfen in den Schlitten
        t.append(trag(Teil(f"Seilspanner - Wange {k}", wg,
                      [box(a0 - 0.05, hb - ta - 0.05, a0 + 4.05, hb + 0.05) for a0 in (3.0, 9.0)])))          # Schlitze fuer die Lagerplatte
    t.append(Teil("Seilspanner - Spannbock", box(-bwk / 2, 0, bwk / 2, 12), [Point(0, 6).buffer(1.65, 24)]))
    # Knotenbleche: Wangen innen gegen Lagerplatte (oben) und Schlitten (unten) abgestuetzt
    kn = 8.0
    for w_ in (1, 2):
        for k in (1, 2):
            t.append(Teil(f"Seilspanner - Knotenblech oben {w_}.{k}", Polygon([(0, 0), (kn, 0), (0, -kn)]).buffer(-0.01)))
            t.append(Teil(f"Seilspanner - Knotenblech unten {w_}.{k}", Polygon([(0, 0), (kn, 0), (0, kn)]).buffer(-0.01)))
    for k in (1, 2):
        t.append(trag(Teil(f"Seilspanner - Distanzleiste {k}", box(0, 0, s["ll"], 4))))
        t.append(Teil(f"Seilspanner - Deckleiste {k}", box(0, 0, s["ll"], 6), [], [[(0, 2), (s["ll"], 2)]]))
    # Stuetzen und Einfahrten: Querjoch + je Strang ein Seilschuh (Kufe + Zugseilrollen)
    kw = 2 * (sp - 0.75 - 2 * L15)
    namen = ["Talstation - Einfahrt", "Stuetze 1", "Stuetze 2", "Bergstation - Einfahrt"]
    for i, (xs_, zs_, s_in, s_out) in enumerate(g["kufen"]):
        P = namen[i]
        if P.startswith("Stuetze"):
            k = int(P[-1]); h = zs_ - 12 - T
            t += turm(P, 26, 12, h, "glatt", fachwerk_konisch(feld=14))
            t.append(Teil(f"{P} - Querjoch", box(0, 0, kw, 8), [box(kw / 2 - 6.15, 4 - 6.15 + 2, kw / 2 + 6.15, 4 + 6.15 - 2)], []))
        else:
            t.append(Teil(f"{P} - Querjoch", box(0, 0, kw, 8)))
            zf = g["zfT"] if i == 0 else g["zfB"]
            hp = zs_ + kufe_f(0, s_in, s_out, p["kufe"]) - 12 - T - zf
            for k in (1, 2):
                t.append(Teil(f"{P} - Pfosten {k}", box(0, 0, 6, hp)))
        for j in (1, 2):
            tt, _ = seilschuh_teile(P, j, s_in if (i < 3 or True) else s_in, s_out, d)
            t += tt
    # Niederhalter Tal: Rolle auf dem Zugseil, damit es waagerecht in die Antriebsscheibe einlaeuft
    hj = g["zZt"] - g["zj_nh"]                          # Joch-Oberkante unter dem Zugseil
    t.append(Teil("Talstation - Niederhalter - Querjoch", box(0, 0, kw, 8)))
    t.append(Teil("Talstation - Niederhalter - Pfosten", box(0, 0, 6, g["zj_nh"] - T - g["zfT"])))
    for j in (1, 2):
        t.append(Teil(f"Talstation - Niederhalter - Seilschuh {j} Traeger", box(-6, -hj - T, 6, 7.5),
                      [Point(0, 3.4).buffer(0.55, 12)]))
        t.append(Teil(f"Talstation - Niederhalter - Seilschuh {j} Rolle Bord", Point(0, 0).buffer(3.7, 32), [Point(0, 0).buffer(0.55, 12)]))
        t.append(Teil(f"Talstation - Niederhalter - Seilschuh {j} Rolle Lauf", Point(0, 0).buffer(3.0, 32), [Point(0, 0).buffer(0.55, 12)]))
    # Bodenfuehrung (Abweiser am Gondelboden): Kanal mit Einlauftrichter auf dem Stationsboden, in den das
    # Fuehrungsschwert unter der Gondel einfaehrt. Am offenen Kanalende steht der Endschalter in Fahrtrichtung:
    # das Schwert drueckt direkt auf den Schalthebel.
    sl_ = p["schalter_lochabstand"]
    for S in ("Talstation", "Bergstation"):
        fm = fuehrung_mass(g, S)
        for j, sg in ((1, -1), (2, 1)):
            for l in range(1, fm["n"] + 1):
                t.append(Teil(f"{S} - Fuehrung {j} Lage {l}", fuehrung_platte(sg)))
            # Halter seitlich neben dem Schalter; Langloecher in Fahrtrichtung zum Einstellen des Schaltpunkts
            t.append(Teil(f"{S} - Fuehrung {j} Schalterhalter", box(-13.0, 0, 0, 22.0),
                          [LineString([(-6.1 - 1.5, zz), (-6.1 + 1.5, zz)]).buffer(p["schalter_loch"] / 2, 12)
                           for zz in (11.0 - sl_ / 2, 11.0 + sl_ / 2)]))
    # Gondeln mit Laufwerk
    for nr in range(1, p["kabinen"] + 1):
        t += [q for q in gondel(nr) if not q.name.endswith("Gehaenge")]
        t += laufwerk_teile(nr)
        t.append(Teil(f"Gondel {nr} - Fuehrungsschwert", box(-12.0, -p["schwert"], 12.0, 0)))
    return t

def sb_gondel_z(g, x):
    """Gondelunterkante unter dem Laufwerk an Position x."""
    z, s = g["TR"](x)
    c = 1 / math.sqrt(1 + s * s)
    zp = z + 6.5 * c                          # Drehpunkt Gehaenge
    return zp - 6.5 - 26.0 - L15 - L15 - mm(1900) - L15

def fuehrung_mass(g, S):
    """Lagenzahl der Bodenfuehrung so, dass das Schwert ca. 1,8 mm eintaucht."""
    zf = g["zfT"] if S == "Talstation" else g["zfB"]
    xh = g["xhT"] if S == "Talstation" else g["xhB"]
    gb = sb_gondel_z(g, xh) - zf                 # Gondelunterkante ueber Boden im Halt
    fu = gb - SB["schwert"]                      # Schwert-Unterkante
    n = max(1, math.ceil((fu + 1.8) / L15 - 1e-6))
    if n * L15 > gb - 0.5:
        print(f"Warnung {S}: Fuehrung ({n * L15:.1f} mm) zu nah am Gondelboden ({gb:.1f} mm)")
    return dict(n=n, gb=gb, fu=fu)

def fuehrung_platte(sg):
    """Fuehrungsplatte: a = ab Schalterseite (Kanal offen) Richtung Einfahrt, b = seitlich."""
    Lp = 34.0; w = 1.05
    pl = box(0, -7.0, Lp, 7.0)
    kan = Polygon([(-0.1, -w), (Lp - 12, -w), (Lp + 0.1, -5.0), (Lp + 0.1, 5.0), (Lp - 12, w), (-0.1, w)])
    return pl.difference(kan)

# ---------- Tunnelportal, Bruecken, Fussgaengerueberfuehrung ----------
GL = dict(gerade=188.3, radius=437.5, winkel=30.0, abstand=77.5, deck_z=75.0, deck_b=50.0)

def bogen_form(w, h, ry=None, x0=0.0):
    """Tunneloeffnung: Rechteck bis Kaempfer + halbe Ellipse (ry=None -> Halbkreis)."""
    rx = w / 2; ry = ry or rx; hs = h - ry
    ell = affinity.scale(Point(0, 0).buffer(1, 96), rx, ry).intersection(box(-rx, 0, rx, ry + 1))
    return unary_union([box(x0, 0, x0 + w, hs + 0.01), affinity.translate(ell, x0 + rx, hs)])

def tunnelportal(name, w, h, ry=None):
    W, Hp = w + 80, h + 32
    op = bogen_form(w, h, ry, 40)
    wand_ = box(0, 0, W, Hp).difference(op)
    band = op.buffer(7, join_style=1).difference(op.buffer(0.01)).intersection(box(0, h - (ry or w / 2) - 0.5, W, Hp))
    eng = textur(wand_.difference(op.buffer(7.6)), "naturstein")
    rx = w / 2; ry_ = ry or rx; cx, cy = 40 + rx, h - ry_
    for k in range(1, 18):                                       # Bogensteine
        a = math.pi * k / 18
        p1 = (cx + rx * math.cos(a), cy + ry_ * math.sin(a))
        p2 = (cx + (rx + 7) * math.cos(a), cy + (ry_ + 7) * math.sin(a))
        eng.append([p1, p2])
    eng += ring_lines(band)
    eng += [[(0, Hp - 6), (W, Hp - 6)]]
    t = [Teil(f"{name} - Stirnwand", wand_, [], eng)]
    for s in (1, 2):
        lw = 70.0
        fl = Polygon([(0, 0), (lw, 0), (lw, 14), (0, Hp - 6)])
        t.append(Teil(f"{name} - Fluegelmauer {s}", fl, [], textur(fl, "naturstein") + [[(0, Hp - 8), (lw, 12)]]))
        fk = Polygon([(0, 0), (lw, 0), (lw, 4), (0, 4)])
        t.append(Teil(f"{name} - Mauerabdeckung {s}", box(0, 0, math.hypot(lw, Hp - 20) + 4, 6)))
    t.append(Teil(f"{name} - Gesims", box(0, 0, W + 8, 10)))
    ring = op.buffer(6, join_style=1).difference(op).intersection(box(0, 0, W, Hp))
    for k in (1, 2, 3):
        t.append(Teil(f"{name} - Roehrenspant {k}", ring))
    return t

def lay_tunnel(t, prefix, x0=0.0, w=None):
    st = finde(t, f"{prefix} - Stirnwand")[0]
    W = st.outer.bounds[2]; Hp = st.outer.bounds[3]
    setze(st, lambda x, y: (x0 + x, 0.0, y), (0, -1, 0))
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    for k in finde(t, f"{prefix} - Fluegelmauer 1"): setze(k, lambda x, y: (x0 + W + x * c, -x * s, y), (s, -c, 0))
    for k in finde(t, f"{prefix} - Fluegelmauer 2"): setze(k, lambda x, y: (x0 - x * c, -x * s, y), (-s, -c, 0))
    for k in finde(t, f"{prefix} - Gesims"): setze(k, lambda x, y: (x0 + x - 4, y - 4, Hp), (0, 0, 1))
    for i, k in enumerate(finde(t, f"{prefix} - Roehrenspant 1") + finde(t, f"{prefix} - Roehrenspant 2") + finde(t, f"{prefix} - Roehrenspant 3")):
        setze(k, lambda x, y, yr=12 + i * 25: (x0 + x, yr, y))

def tunnel1():
    return tunnelportal("Tunnelportal 1-gleisig", 54, 80)

def tunnel2():
    return tunnelportal("Tunnelportal 2-gleisig", 54 + GL["abstand"], 85, ry=42)

def tab_pos(L, step=32.0):
    n = max(2, int((L - 24) // step) + 1)
    return [12 + (L - 32) * i / (n - 1) for i in range(n)]

def fw_traeger(name, L, h, gurt=2.6, stab=1.8, end=3.0):
    inner = box(end, gurt, L - end, h - gurt)
    n = max(2, round((L - 2 * end) / (h - 2 * gurt)))
    xs = [end + (L - 2 * end) * i / n for i in range(n + 1)]
    diags = [LineString([(xs[i], gurt if i % 2 == 0 else h - gurt), (xs[i + 1], h - gurt if i % 2 == 0 else gurt)]).buffer(stab / 2) for i in range(n)]
    holes = [g for g in geoms(inner.difference(unary_union(diags))) if g.area > 1.5]
    outer = unary_union([box(0, 0, L, h)] + [box(x, -T, x + 8, 0.01) for x in tab_pos(L)])
    eng = [[(x, y), (x + 0.01, y)] for y in (gurt / 2, h - gurt / 2) for x in frange(2, L - 2, 2.5)]
    return Teil(name, outer, holes, eng)

def blechtraeger(name, L, h):
    outer = unary_union([box(0, 0, L, h)] + [box(x, -T, x + 8, 0.01) for x in tab_pos(L)])
    eng = [[(x, 1.2), (x + 0.01, 1.2)] for x in frange(1.5, L - 1.5, 2.0)] + \
          [[(x, h - 1.2), (x + 0.01, h - 1.2)] for x in frange(1.5, L - 1.5, 2.0)]
    for x in frange(4, L - 3, 11):
        eng += [[(x, 2), (x, h - 2)], [(x + 1.2, 2), (x + 1.2, h - 2)]]
    eng += [[(0, 2.4), (L, 2.4)], [(0, h - 2.4), (L, h - 2.4)]]
    return Teil(name, outer, [], eng)

def pfeiler(name, laenge, breite, hoehe):
    return gebaeude(name, laenge, breite, hoehe, 0, "naturstein", "glatt", [], [], [], [], ueberstand=2.5,
                    boden=False, linien=(hoehe - 5,))

def bruecke_gerade():
    L, W, z = GL["gerade"], GL["deck_b"], GL["deck_z"]
    hT = 34.0
    sl = [box(x, 2, x + 8, 2 + T) for x in tab_pos(L)] + [box(x, W - 2 - T, x + 8, W - 2) for x in tab_pos(L)]
    p = box(0, 0, L, W)
    t = [Teil("Bruecke - Fahrbahn", p, sl, [[(x, 6), (x, W - 6)] for x in frange(4, L - 4, 6)])]
    t += [fw_traeger(f"Bruecke - Fachwerktraeger {k}", L, hT) for k in (1, 2)]
    for k in range(4):
        t.append(Teil(f"Bruecke - Querriegel {k+1}", box(0, 0, W - 4, 3.0)))
    for k in (1, 2):
        pr = box(0, 0, W - 4 - 2 * T, 12).difference(Point((W - 4 - 2 * T) / 2, 0).buffer((W - 4 - 2 * T) / 2 - 4, 48))
        t.append(Teil(f"Bruecke - Portalrahmen {k}", pr))
    for k in (1, 2):
        t += pfeiler(f"Pfeiler {k}", 30, W + 20, z - T)
    return t

def lay_bruecke_gerade(t):
    L, W, z = GL["gerade"], GL["deck_b"], GL["deck_z"]; hT = 34.0
    for k in finde(t, "Bruecke - Fahrbahn"): setze(k, lambda x, y: (x, y, z), (0, 0, 1))
    for k in finde(t, "Bruecke - Fachwerktraeger 1"): setze(k, lambda x, y: (x, 2.0, z + T + y), (0, -1, 0))
    for k in finde(t, "Bruecke - Fachwerktraeger 2"): setze(k, lambda x, y: (L - x, W - 2.0, z + T + y), (0, 1, 0))
    for i in range(4):
        xq = 6 + (L - 15) * i / 3
        for k in finde(t, f"Bruecke - Querriegel {i+1}"): setze(k, lambda x, y, xq=xq: (xq + y, 2 + x, z + T + hT), (0, 0, 1))
    for i, xe in ((1, 4.0), (2, L - 4.0)):
        for k in finde(t, f"Bruecke - Portalrahmen {i}"): setze(k, lambda x, y, xe=xe: (xe, 2 + T + x, z + T + hT - 12 + y))
    for k, x0 in ((1, -5.0), (2, L - 25.0)):
        platziere(gruppe(t, f"Pfeiler {k}"), x0, -10, 0)

def bruecke_kurve():
    R, W, ang, z = GL["radius"], GL["deck_b"], GL["winkel"], GL["deck_z"]
    seg, hp = 4, 22.0
    a0, a1 = math.radians(90 - ang / 2), math.radians(90 + ang / 2)
    arc = lambda r, n=64: [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    deck = Polygon(arc(R + W / 2) + arc(R - W / 2)[::-1])
    slots, t = [], []
    for side, rp in (("aussen", R + W / 2 - 2 - T / 2), ("innen", R - W / 2 + 2 + T / 2)):
        for k in range(seg):
            b0 = a0 + (a1 - a0) * k / seg; b1 = a0 + (a1 - a0) * (k + 1) / seg
            P = (rp * math.cos(b0), rp * math.sin(b0)); Q = (rp * math.cos(b1), rp * math.sin(b1))
            ln = math.dist(P, Q) - 0.6
            d = ((Q[0] - P[0]) / math.dist(P, Q), (Q[1] - P[1]) / math.dist(P, Q))
            for x in tab_pos(ln, 24):
                sb = box(x, -T / 2, x + 8, T / 2)
                slots.append(affinity.translate(affinity.rotate(sb, math.degrees(math.atan2(d[1], d[0])), origin=(0, 0)), P[0] + d[0] * 0.3, P[1] + d[1] * 0.3))
            tt = blechtraeger(f"Kurvenbruecke - Blechtraeger {side} {k+1}", ln, hp)
            tt.pose = (lambda x, y, P=P, d=d: (P[0] + d[0] * (x + 0.3), P[1] + d[1] * (x + 0.3), z + T + y))
            tt.aussen = (math.cos((b0 + b1) / 2) * (1 if side == "aussen" else -1), math.sin((b0 + b1) / 2) * (1 if side == "aussen" else -1), 0)
            t.append(tt)
    eng = []
    for i in range(1, 40):
        a = a0 + (a1 - a0) * i / 40
        eng.append([((R - W / 2 + 6) * math.cos(a), (R - W / 2 + 6) * math.sin(a)), ((R + W / 2 - 6) * math.cos(a), (R + W / 2 - 6) * math.sin(a))])
    dk = Teil("Kurvenbruecke - Fahrbahn", deck, slots, eng)
    dk.pose = lambda x, y: (x, y, z); dk.aussen = (0, 0, 1)
    t.insert(0, dk)
    for k in (1, 2):
        t += pfeiler(f"Pfeiler {k}", 30, W + 20, z - T)
    return t

def lay_bruecke_kurve(t):
    R, W, ang = GL["radius"], GL["deck_b"], GL["winkel"]
    for k, a in ((1, 90 - ang / 2 + 2.5), (2, 90 + ang / 2 - 2.5)):
        g = gruppe(t, f"Pfeiler {k}")
        platziere(g, -15, -(W + 20) / 2, 0)
        platziere(g, R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), 0, a + 90)

def fussgaenger():
    Ls, Wd, Zd = mm(13000), mm(2500), mm(6500)
    Ld = Ls + 2 * Wd
    hG = mm(1300)
    sl = [box(Wd + x, 1, Wd + x + 8, 1 + T) for x in tab_pos(Ls)] + [box(x, Wd - 1 - T, x + 8, Wd - 1) for x in tab_pos(Ld)]
    t = [Teil("Steg - Gehweg", box(0, 0, Ld, Wd), sl, [[(x, 3), (x, Wd - 3)] for x in frange(2, Ld - 2, mm(250))])]
    t.append(fw_traeger("Steg - Gelaender 1", Ls, hG, gurt=1.6, stab=1.3, end=2))
    t.append(fw_traeger("Steg - Gelaender 2", Ld, hG, gurt=1.6, stab=1.3, end=2))
    for k in (1, 2):
        t.append(Teil(f"Steg - Stirngelaender {k}", box(0, 0, Wd - 2 * T, hG).difference(box(1.2, 1.2, Wd - 2 * T - 1.2, hG - 1.2)).union(box(0, hG / 2 - 0.6, Wd - 2 * T, hG / 2 + 0.6))))
    for k in (1, 2):
        t += turm(f"Turm {k}", Wd, Wd, Zd, "glatt", fachwerk_konisch(rand=2.0, feld=12))
        t.append(Teil(f"Turm {k} - Kopfplatte", box(T, T, Wd - T, Wd - T)))     # zwischen den Turmwaenden
    for k in (1, 2):
        t += treppe(f"Treppe {k}", Zd + T, Wd - 2 * T - 1)
    return t

def lay_fussgaenger(t):
    Ls, Wd, Zd = mm(13000), mm(2500), mm(6500); Ld = Ls + 2 * Wd; hG = mm(1300)
    for k in finde(t, "Steg - Gehweg"): setze(k, lambda x, y: (x, y, Zd), (0, 0, 1))
    for k in finde(t, "Steg - Gelaender 1"): setze(k, lambda x, y: (Wd + x, 1.0, Zd + T + y), (0, -1, 0))
    for k in finde(t, "Steg - Gelaender 2"): setze(k, lambda x, y: (Ld - x, Wd - 1.0, Zd + T + y), (0, 1, 0))
    for k, xs in ((1, 1.0), (2, Ld - 1.0 - T)):
        for p in finde(t, f"Steg - Stirngelaender {k}"): setze(p, lambda a, b, xs=xs: (xs, Wd - T - a, Zd + T + b), (-1, 0, 0) if k == 1 else (1, 0, 0))
    for k, x0 in ((1, 0.0), (2, Ld - Wd)):
        for p in finde(t, f"Turm {k} - Kopfplatte"): setze(p, lambda a, b: (a, b, Zd - T), (0, 0, 1))
        platziere(gruppe(t, f"Turm {k}"), x0, 0, 0)
    hz = Zd + T; n = max(2, round(hz / mm(180))); lauf = (n - 1) * mm(280)
    for k, x0 in ((1, 0.5), (2, Ld - Wd + 0.5)):
        lay_treppe(t, f"Treppe {k}", (x0, -lauf, 0.0), (0, 1, 0), (1, 0, 0), Wd - 2 * T - 1, hz)

# ---------- Kirche, Tankstelle, Baeume, Windrad, Portalkran, Container, Schloss, Stahlwerk ----------
def uhr(t, cx, cy, r):
    t.engrave += [list(Point(cx, cy).buffer(r, 48).exterior.coords), list(Point(cx, cy).buffer(r - 1.2, 48).exterior.coords),
                  [(cx, cy), (cx, cy + r * 0.7)], [(cx, cy), (cx + r * 0.5, cy - r * 0.2)]]
    for k in range(12):
        a = math.pi * 2 * k / 12
        t.engrave.append([(cx + (r - 2.2) * math.cos(a), cy + (r - 2.2) * math.sin(a)), (cx + (r - 3.4) * math.cos(a), cy + (r - 3.4) * math.sin(a))])

def kirche():
    L, B, H = mm(20000), mm(11000), mm(9000)
    fen = reihe(L, 5, mm(2500), mm(1800), mm(5000), bogen=True, cols=2, rows=6)
    t = gebaeude("Kirchenschiff", L, B, H, 50, "naturstein", "ziegel", fen, fen, [],
                 [oeffnung(B / 2, mm(3000), mm(2400), mm(5500), bogen=True, cols=3, rows=6)], ueberstand=4, sockel=mm(800))
    dach_anschluss(t, "Kirchenschiff", "anfang", 4)       # Turm steht am Giebel A
    Lc, Bc, Hc = mm(7000), mm(7500), mm(7500)
    t += gebaeude("Chor", Lc, Bc, Hc, 50, "naturstein", "ziegel", reihe(Lc, 2, mm(2500), mm(1500), mm(4000), bogen=True, cols=2, rows=5),
                  reihe(Lc, 2, mm(2500), mm(1500), mm(4000), bogen=True, cols=2, rows=5), [],
                  [oeffnung(Bc / 2, mm(2500), mm(1500), mm(4000), bogen=True, cols=2, rows=5)], ueberstand=3, sockel=mm(800))
    dach_anschluss(t, "Chor", "anfang", 3)
    wu, h = mm(7000), mm(28000)
    def l(tuer):
        def f(wu_, wo_, hh):
            o = [oeff_shape(oeffnung(wu_ / 2, mm(16000), mm(900), mm(2500), bogen=True))]
            o += [oeff_shape(oeffnung(wu_ / 2 + d, hh - mm(6500), mm(1100), mm(3200), bogen=True)) for d in (-mm(1600), mm(1600))]
            o.append(oeff_shape(oeffnung(wu_ / 2, mm(9000), mm(800), mm(1800), bogen=True)))
            if tuer: o.append(oeff_shape(oeffnung(wu_ / 2, 1.0, mm(2000), mm(3800), bogen=True)))
            return o
        return f
    tu = turm("Kirchturm", wu, wu, h, "naturstein", seiten=[l(False), l(False), l(True), l(False)])
    for s in tu: uhr(s, wu / 2, h - mm(9500), 10)
    t += tu
    t.append(Teil("Kirchturm - Kopfplatte", box(0, 0, wu, wu)))
    t += pyramide("Kirchturm Helm", wu, wu, h + T, mm(14000), 3.0)   # auf der Kopfplatte
    t.append(Teil("Kirchturm - Kirchtuer", oeff_shape(oeffnung(mm(1000) + 2.5, 0, mm(2000) + 5, mm(3800) + 3, bogen=True)), [],
                  [[(mm(1000) + 2.5, 2), (mm(1000) + 2.5, mm(3800))]] + [[(x, 2), (x, mm(3000))] for x in frange(4, mm(2000), 1.6)]))
    return t

def lay_kirche(t):
    L, B, wu, h = mm(20000), mm(11000), mm(7000), mm(28000)
    platziere(gruppe(t, "Chor"), L, (B - mm(7500)) / 2, 0)
    for k in finde(t, "Kirchturm - Kopfplatte"): setze(k, lambda x, y: (x, y, h), (0, 0, 1))
    platziere(gruppe(t, "Kirchturm") + gruppe(t, "Kirchturm Helm"), -wu, (B - wu) / 2, 0)

def tankstelle():
    t = gebaeude("Kassenhaus", mm(8000), mm(5000), mm(3200), 0, "putz", "pappe",
                 [oeffnung(mm(2500), mm(800), mm(3000), mm(1700), cols=4, rows=1), oeffnung(mm(6200), 0, mm(1200), mm(2400), "tuer")],
                 reihe(mm(8000), 2, mm(1000), mm(1200), mm(1000), cols=2, rows=1),
                 [oeffnung(mm(2500), mm(800), mm(3000), mm(1700), cols=4, rows=1)], [], ueberstand=5, sockel=mm(500))
    t += gebaeude("Werkstatt", mm(6000), mm(5000), mm(3800), 0, "putz", "pappe", [oeffnung(mm(3000), 0, mm(3500), mm(3000), "tor")],
                  reihe(mm(6000), 2, mm(1500), mm(1200), mm(1000), cols=2, rows=1), [], [], ueberstand=3, sockel=mm(500))
    dl, dt, dh = mm(12000), mm(7000), mm(4500)
    p = box(0, 0, dl, dt)
    t.append(Teil("Vordach - Dach", p, [], [[(2, 2), (dl - 2, 2)], [(2, dt - 2), (dl - 2, dt - 2)]]))
    t.append(Teil("Vordach - Blende 1", box(0, 0, dl, 7)))
    t.append(Teil("Vordach - Blende 2", box(0, 0, dl, 7)))
    for i in (1, 2):
        a, b = bahnsteig_stuetze(dh, dt - 20, 12)
        t += [Teil(f"Vordach - Stuetze {i}A", a), Teil(f"Vordach - Stuetze {i}B", b)]
    t.append(Teil("Zapfinsel", box(0, 0, mm(9000), mm(1400)), [], [[(1.5, 1.5), (mm(9000) - 1.5, 1.5)]]))
    prof = unary_union([box(0, 0, 9, mm(1600)), Point(4.5, mm(1600)).buffer(4.5, 32).intersection(box(0, mm(1600), 9, 99)), box(-1, 0, 10, 1.5)])
    for z in range(1, 4):
        for s in range(4):
            eng = [list(box(2, 7, 7, 12).exterior.coords), [(4.5, 14), (4.5, 16)], list(Point(4.5, mm(1600)).buffer(2.5, 24).exterior.coords)] if s in (0, 3) else []
            t.append(Teil(f"Zapfsaeule {z} - Lage {s+1}", prof, [], eng))
    a = unary_union([box(-1.5, 0, 1.5, 55), Point(0, 62).buffer(10, 48)]).difference(box(-T / 2, -1, T / 2, 27))
    b = unary_union([box(-1.5, 0, 1.5, 55), Point(0, 62).buffer(10, 48)]).difference(box(-T / 2, 27, T / 2, 80))
    t.append(Teil("Schild - A", a, [], [list(Point(0, 62).buffer(8, 48).exterior.coords), [(-6, 62), (6, 62)]]))
    t.append(Teil("Schild - B", b, [], [list(Point(0, 62).buffer(8, 48).exterior.coords), [(-6, 62), (6, 62)]]))
    return t

def lay_tankstelle(t):
    dl, dt, dh = mm(12000), mm(7000), mm(4500)
    platziere(gruppe(t, "Werkstatt"), mm(8000), 0, 0)
    x0, y0 = -10, -dt - 20
    for k in finde(t, "Vordach - Dach"): setze(k, lambda x, y: (x0 + x, y0 + y, dh + 7), (0, 0, 1))
    for k in finde(t, "Vordach - Blende 1"): setze(k, lambda x, y: (x0 + x, y0, dh + y), (0, -1, 0))
    for k in finde(t, "Vordach - Blende 2"): setze(k, lambda x, y: (x0 + dl - x, y0 + dt, dh + y), (0, 1, 0))
    for i, xs in ((1, x0 + 25), (2, x0 + dl - 25)):
        for k in finde(t, f"Vordach - Stuetze {i}A"): setze(k, lambda x, y, xs=xs: (xs, y0 + dt / 2 + x, y))
        for k in finde(t, f"Vordach - Stuetze {i}B"): setze(k, lambda x, y, xs=xs: (xs + x, y0 + dt / 2, y))
    for k in finde(t, "Zapfinsel"): setze(k, lambda x, y: (x0 + 15 + x, y0 + dt / 2 - 8 + y, 0.0), (0, 0, 1))
    for z in range(1, 4):
        for s in range(4):
            for k in finde(t, f"Zapfsaeule {z} - Lage {s+1}"):
                setze(k, lambda x, y, z=z, s=s: (x0 + 15 + z * 22 + x, y0 + dt / 2 - 4 + s * T, 1.5 + y), (0, -1, 0))
    for k in finde(t, "Schild - A"): setze(k, lambda x, y: (x0 - 25 + x, y0 + 10, y))
    for k in finde(t, "Schild - B"): setze(k, lambda x, y: (x0 - 25, y0 + 10 + x, y))

def baum_form(art, h, rnd):
    if art == "tanne":
        w = h * 0.42; pts_l, pts_r = [], []
        y0 = h * 0.12; n = int(h / 9)
        for i in range(n + 1):
            y = y0 + (h - y0) * i / n
            ww = w * (1 - i / n) / 2 + 1
            j = rnd.uniform(0.6, 1.0)
            pts_r += [(ww * j, y), (ww * 0.55, y + (h - y0) / n * 0.55)]
            pts_l += [(-ww * j, y), (-ww * 0.55, y + (h - y0) / n * 0.55)]
        krone = Polygon(pts_r + [(0, h)] + pts_l[::-1]).buffer(0)
        stamm = box(-2.5, 0, 2.5, y0 + 2)
        return unary_union([krone, stamm])
    if art == "pappel":
        krone = affinity.scale(Point(0, 0).buffer(1, 48), h * 0.13, h * 0.42)
        krone = affinity.translate(krone, 0, h * 0.56)
        kr = [krone] + [Point(rnd.uniform(-h * .1, h * .1), rnd.uniform(h * .25, h * .9)).buffer(rnd.uniform(4, 7), 16) for _ in range(10)]
        return unary_union(kr + [box(-2.5, 0, 2.5, h * 0.2)])
    cx, cy, rx, ry = 0, h * 0.62, h * 0.33, h * 0.3
    kr = []
    for _ in range(26):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, 0.75)
        kr.append(Point(cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)).buffer(rnd.uniform(h * 0.09, h * 0.16), 24))
    krone = unary_union(kr)
    stamm = unary_union([box(-3, 0, 3, h * 0.45), LineString([(0, h * 0.35), (-h * 0.12, h * 0.55)]).buffer(1.6),
                         LineString([(0, h * 0.4), (h * 0.12, h * 0.6)]).buffer(1.6), Polygon([(-6, 0), (6, 0), (3, 4), (-3, 4)])])
    form = unary_union([krone, stamm])
    loecher = [Point(cx + rnd.uniform(-rx, rx) * 0.8, cy + rnd.uniform(-ry, ry) * 0.8).buffer(rnd.uniform(2, 3.5), 16) for _ in range(8)]
    for lo in loecher:
        if krone.buffer(-4).contains(lo) and abs(lo.centroid.x) > T + 4: form = form.difference(lo)
    return form

def blattwerk(form, h, rnd):
    eng, a = [], form.buffer(-1.2)
    pa = prep(a)
    x0, y0, x1, y1 = a.bounds
    for _ in range(int(a.area / 4)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(max(y0, h * 0.12), y1)
        w = rnd.uniform(0, math.pi)
        seg = LineString([(x, y), (x + 1.2 * math.cos(w), y + 1.2 * math.sin(w))])
        if pa.contains(seg): eng.append(list(seg.coords))
    return eng

BAEUME = [("tanne", 160), ("tanne", 125), ("tanne", 95), ("tanne", 75), ("laub", 115), ("laub", 90), ("laub", 70), ("pappel", 140), ("pappel", 110)]

def baeume():
    import random
    from shapely.prepared import prep as _p
    globals()["prep"] = _p
    t = []
    for i, (art, h) in enumerate(BAEUME, 1):
        for s in ("A", "B"):
            rnd = random.Random(i * 10 + (s == "B"))
            f = baum_form(art, h, rnd)
            if s == "A": f = f.difference(box(-T / 2, -1, T / 2, h / 2))
            else: f = f.difference(box(-T / 2, h / 2, T / 2, h + 50))
            f = max(geoms(f), key=lambda g: g.area)
            t.append(Teil(f"Baum {i} {art} {h} - {s}", f, [], blattwerk(f, h, rnd)))
    return t

def lay_baeume(t):
    for i, (art, h) in enumerate(BAEUME, 1):
        x0, y0 = (i - 1) % 5 * 75, (i - 1) // 5 * 90
        for k in finde(t, f"Baum {i} {art} {h} - A"): setze(k, lambda x, y, x0=x0, y0=y0: (x0 + x, y0, y))
        for k in finde(t, f"Baum {i} {art} {h} - B"): setze(k, lambda x, y, x0=x0, y0=y0: (x0, y0 + x, y))

def windrad():
    hn = mm(15000); wu, wo = 40.0, 14.0
    t = turm("Gittermast", wu, wo, hn, "glatt", fachwerk_konisch(rand=2.0, feld=16))
    t.append(Teil("Gittermast - Kopfplatte", box(0, 0, wo + 4, wo + 4)))
    t.append(Teil("Gittermast - Fundament", box(0, 0, wu + 10, wu + 10)))
    t += gebaeude("Maschinenhaus", mm(2600), mm(1200), mm(1200), 0, "glatt", "glatt", [], [], [], [], ueberstand=0.5)
    R = mm(5000)
    blaetter = [Polygon([(4, -4), (R, -2.2), (R, 1.0), (4, 3)]) for _ in range(3)]
    rot = unary_union([affinity.rotate(b, k * 120, origin=(0, 0)) for k, b in enumerate(blaetter)] + [Point(0, 0).buffer(6, 32)])
    t.append(Teil("Rotor", rot, [Point(0, 0).buffer(1.5, 24)], [list(Point(0, 0).buffer(4.5, 32).exterior.coords)]))
    for k, r in enumerate((5.0, 3.5), 1):
        t.append(Teil(f"Nabe {k}", Point(0, 0).buffer(r, 32), [Point(0, 0).buffer(1.5, 24)]))
    fahne = unary_union([box(0, -1, 40, 1), Polygon([(28, 0), (48, -6), (48, 14), (34, 10)])])
    t.append(Teil("Windfahne", fahne))
    return t

def lay_windrad(t):
    hn = mm(15000); wu, wo = 40.0, 14.0
    for k in finde(t, "Gittermast - Kopfplatte"): setze(k, lambda x, y: (wu / 2 - wo / 2 - 2 + x, wu / 2 - wo / 2 - 2 + y, hn), (0, 0, 1))
    for k in finde(t, "Gittermast - Fundament"): setze(k, lambda x, y: (-5 + x, -5 + y, -dicke(k) - 0.15), (0, 0, 1))
    mx, my, mz = wu / 2 - mm(1300), wu / 2 - mm(600), hn + T
    platziere(gruppe(t, "Maschinenhaus"), mx, my, mz)
    hx, hz = mx - 2, mz + mm(600)
    for k in finde(t, "Rotor"): setze(k, lambda x, y: (hx, wu / 2 + x, hz + y))
    for k in finde(t, "Nabe 1"): setze(k, lambda x, y: (hx - T, wu / 2 + x, hz + y))
    for k in finde(t, "Nabe 2"): setze(k, lambda x, y: (hx - 2 * T, wu / 2 + x, hz + y))
    for k in finde(t, "Windfahne"): setze(k, lambda x, y: (mx + mm(2600) - 6 + x, wu / 2, hz + y))

PK = dict(R=115.0, bahn=320.0, zb=115.0, Rk=18.0, pos=150.0, katze=30.0)
# Portalkran ueber zwei Gleisen: Fahrwerk (28BYJ-48, GT2) auf Bodenschienen im Abstand 2R, zwei A-Stuetzen,
# Bruecke aus zwei Blechtraegern (Oberkante zb + 16), Katze mit eigenem Fahrwerk, Winde (FS90R), Lasthebemagnet.

def pk_mass():
    p = PK; ta = TA(); h = fw_hoehen()
    Sb = 2 * (p["R"] + 2.5 + ta)                 # Bruecke von Aussenkante zu Aussenkante der Stuetzen
    zk = p["zb"] + 16.0                          # Oberkante Brueckentraeger = Unterkante Katzschiene
    zkt = zk + h["top"]                          # Oberkante Katzfahrwerk = Unterkante Katzdeck
    nw = max(2, int(round(4.0 / T)))             # Lagen des Windensockels
    return dict(Sb=Sb, zk=zk, zkt=zkt, zd=zkt + ta, nw=nw, wt=2 * (p["Rk"] + T) + 8, Hl=p["zb"] - h["top"])

def portalkran():
    p = PK; m = pk_mass(); ta = TA(); t = []; Hl, wt, lf = m["Hl"], m["wt"], FW["lf"]
    for s_ in (1, 2): t.append(Teil(f"Kranschiene {s_}", box(0, 0, p["bahn"], 4.0), [], [[(x, 0.6), (x, 3.4)] for x in frange(5, p["bahn"] - 2, 6)]))
    t += fahrwerk("Fahrwerk", p["R"])
    aussen = Polygon([(-lf / 2, 0), (lf / 2, 0), (wt / 2, Hl), (-wt / 2, Hl)])
    innen = aussen.buffer(-5, join_style=2)
    streben = [LineString([(-lf / 2 + 6, 5), (wt / 2 - 6, Hl - 5)]).buffer(1.6), LineString([(lf / 2 - 6, 5), (-wt / 2 + 6, Hl - 5)]).buffer(1.6),
               box(-lf / 2, Hl * 0.45, lf / 2, Hl * 0.45 + 3.5)]
    stuetze = aussen.difference(innen).union(unary_union(streben).intersection(aussen))
    for k in (1, 2):
        t.append(trag(Teil(f"Portalstuetze {k}", stuetze, [], [list(Point(x, 3).buffer(2.2, 24).exterior.coords) for x in (-lf / 2 + 6, lf / 2 - 6)])))
    for k in (1, 2):
        g = blechtraeger(f"Bruecke - Traeger {k}", m["Sb"], 16.0); g.outer = g.outer.intersection(box(0, 0, m["Sb"], 16.0)); t.append(g)
        t.append(Teil(f"Bruecke - Katzschiene {k}", box(0, 0, m["Sb"] - 4, 4.0)))
        t.append(Teil(f"Bruecke - Endplatte {k}", box(0, 0, 2 * p["Rk"] - T, 32.0)))
        t.append(Teil(f"Bruecke - Querverband {k}", box(0, 0, 2 * p["Rk"] - T, 16.0 - 0.2)))
    t += fahrwerk("Katzfahrwerk", p["Rk"])
    W = p["Rk"] + 2.5 + ta
    t.append(trag(Teil("Katze - Deck", box(-28, -FW["lf"] / 2, W, FW["lf"] / 2), [Point(2, 20).buffer(2.0, 16)],
                       [[(x, -FW["lf"] / 2 + 2), (x, FW["lf"] / 2 - 2)] for x in frange(-26, W, 3)])))
    for j in range(1, m["nw"] + 1): t.append(Teil(f"Winde - Sockel {j}", box(0, 0, 16, 14)))
    for nm, r in (("Bordscheibe 1", 9.0), ("Trommel", 5.0), ("Bordscheibe 2", 9.0)):
        t.append(Teil(f"Winde - Seiltrommel {nm}", Point(0, 0).buffer(r, 48), [Point(0, 0).buffer(1.1, 12)]))
    t += gebaeude("Windenhaus", 36, 37, 22, 0, "blech", "blech", [], [oeffnung(8, 0, 6, 12, "tuer")], [], [], ueberstand=1.0, boden=False)
    t += last_teile("Katze", "magnet")
    t += gebaeude("Kranfuehrerhaus", 16, 14, 16, 0, "blech", "glatt", [oeffnung(8, 5, 12, 9, "offen")], [],
                  [oeffnung(7, 5, 10, 9, "offen")], [oeffnung(7, 0, 7, 13, "offen")], ueberstand=1)
    return t

def lay_portalkran(t):
    p = PK; m = pk_mass(); ta = TA(); h = fw_hoehen(); R, Rk, pos, yk = p["R"], p["Rk"], p["pos"], p["katze"]
    for s_, y in ((1, -R - 2.5), (2, R - 1.5)):
        for q in finde(t, f"Kranschiene {s_}"): setze(q, lambda a, b, y=y: (a, y + b, 0.0), (0, 0, 1))
    lay_fahrwerk(t, "Fahrwerk", R, 0.0, 0.0, 0.0, 0, pos, p["bahn"])
    yo = R + 2.5 + ta                                    # Aussenflaeche der Laengstraeger = Aussenflaeche der Stuetzen
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Portalstuetze {k}"): setze(q, lambda a, b, sg=sg: (pos + a, sg * yo, h["top"] + b), (0, sg, 0))
    Sb = m["Sb"]
    for k, sx in ((1, 1), (2, -1)):
        xg = pos + sx * (Rk + T / 2)
        for q in finde(t, f"Bruecke - Traeger {k}"): setze(q, lambda a, b, xg=xg: (xg, -Sb / 2 + a, p["zb"] + b), (sx, 0, 0))
        xr0 = pos + Rk - 1.5 if sx > 0 else pos - Rk - 2.5
        for q in finde(t, f"Bruecke - Katzschiene {k}"): setze(q, lambda a, b, xr0=xr0: (xr0 + b, -Sb / 2 + 2 + a, m["zk"]), (0, 0, 1))
    xi = pos - Rk + T / 2
    for k, y0e in ((1, -Sb / 2 + 2), (2, Sb / 2 - 34)):
        for q in finde(t, f"Bruecke - Endplatte {k}"): setze(q, lambda a, b, y0e=y0e: (xi + a, y0e + b, m["zk"] - T), (0, 0, 1))
    for k, yq in ((1, -R + 40), (2, R - 40)):
        for q in finde(t, f"Bruecke - Querverband {k}"): setze(q, lambda a, b, yq=yq: (xi + a, yq, p["zb"] + b), (0, 1, 0))
    ya = -Sb / 2 + 10; bahn_k = Sb - 20
    lay_fahrwerk(t, "Katzfahrwerk", Rk, pos, ya, m["zk"], 90, yk - ya, bahn_k, xs=12.0)
    for q in finde(t, "Katze - Deck"): setze(q, lambda a, b: (pos + a, yk + b, m["zkt"]), (0, 0, 1))
    zd, nw = m["zd"], m["nw"]
    xs = pos + 2.0                                       # Seil: zwischen Antriebsplatte der Katze und Riemen frei
    xd = xs - 1.5 * T                                    # erste Bordscheibe
    for j in range(1, nw + 1):
        for q in finde(t, f"Winde - Sockel {j}"): setze(q, lambda a, b, j=j: (xd - 18 + a, yk + 8 + b, zd + (j - 1) * T), (0, 0, 1))
    zw = zd + nw * T + 6.2                               # Trommelachse (Abtrieb FS90R)
    t += quader3d("Winde - Servo FS90R", xd - 23.0, yk + 8.8, zd + nw * T, 22.7, 12.4, 12.4, "fenster")
    for i, nm in enumerate(("Bordscheibe 1", "Trommel", "Bordscheibe 2")):
        for q in finde(t, f"Winde - Seiltrommel {nm}"): setze(q, lambda u, v, i=i: (xd + i * T, yk + 15 + u, zw + v), (1, 0, 0))
    platziere(gruppe(t, "Windenhaus"), pos - 28, yk - 11, zd)
    zl = p["zb"] - 40.0                                   # Oberkante Lasthebemagnet (gezeichnete Stellung)
    t.append(seil("Katze Hubseil", (xs, yk + 20, zl), (xs, yk + 20, zw)))
    lay_last(t, "Katze", lambda x, y, z: (x, y, z), lambda x, y, z: (x, y, z), xs, yk + 20, zl)
    platziere(gruppe(t, "Kranfuehrerhaus"), pos + Rk - 8, -Sb / 2 + T + 6, p["zb"] - 17.0 - 2 * T)
    for y in (-38.75, 38.75): gleis3d(t, f"Gleis {y:+.0f}", [(-30, y, 0, 1), (p["bahn"] + 30, y, 0, 1)])

def ach_portalkran(t):
    p = PK; m = pk_mass(); ya = -m["Sb"] / 2 + 10
    ach_fahrwerk(t, "Fahrwerk", p["R"], 0.0, 0.0, 0.0, 0, p["pos"])
    ach_fahrwerk(t, "Katzfahrwerk", p["Rk"], p["pos"], ya, m["zk"], 90, p["katze"] - ya)

CONTAINER = [(1, 20), (2, 20), (3, 20), (4, 20), (5, 40), (6, 40)]

def container_haftmarke(teile):
    """Markierung in der Dachmitte: Stahl-Unterlegscheibe M4 fuer den Haftmagneten des Spreaders (Containerbruecke)."""
    for p in teile:
        if p.name.endswith("Dach"):
            x0, y0, x1, y1 = p.outer.bounds; c = Point((x0 + x1) / 2, (y0 + y1) / 2)
            p.engrave = p.engrave + [list(c.buffer(4.5, 24).exterior.coords), list(c.buffer(2.2, 16).exterior.coords)]

def container():
    t = []
    for nr, ft in CONTAINER:
        L = mm(6058 if ft == 20 else 12192); B, H = mm(2438), mm(2591) - 2 * T
        c = gebaeude(f"Container {nr}", L, B, H, 0, "blech", "glatt", [], [], [], [], ueberstand=0)
        for p in c:
            if p.name.endswith("Giebel A"):
                p.engrave = [l for l in p.engrave if True][:0]
                m = B / 2
                p.engrave += [list(box(T + 0.6, 0.6, m - 0.2, H - 0.6).exterior.coords), list(box(m + 0.2, 0.6, B - T - 0.6, H - 0.6).exterior.coords)]
                for x in (B * 0.18, B * 0.36, B * 0.64, B * 0.82):
                    p.engrave.append([(x, 1.2), (x, H - 1.2)])
        container_haftmarke(c)
        t += c
    return t

def lay_container(t):
    pos = {1: (0, 0, 0), 2: (0, 32, 0), 3: (75, 0, 0), 4: (0, 0, 31), 5: (0, 70, 0), 6: (0, 70, 31)}
    for nr, (x, y, z) in pos.items():
        platziere(gruppe(t, f"Container {nr}"), x, y, z)

def schloss():
    L, B, H = mm(28000), mm(14000), mm(12000)
    ys = [mm(1200), mm(5000), mm(8800)]
    fa = [oeffnung(L * (i + 1) / 10, y, mm(1300), mm(2400), bogen=True, cols=2, rows=3) for y in ys for i in range(9) if not (y == ys[0] and i == 4)]
    fa.append(oeffnung(L / 2, 0, mm(3000), mm(4200), "holztor", bogen=True))
    fb = [oeffnung(L * (i + 1) / 10, y, mm(1300), mm(2400), bogen=True, cols=2, rows=3) for y in ys for i in range(9)]
    fg = [oeffnung(B * p, y, mm(1300), mm(2400), bogen=True, cols=2, rows=3) for y in ys for p in (0.3, 0.7)] + \
         [oeffnung(B / 2, H + 12, mm(1000), mm(1600), bogen=True, cols=2, rows=2)]
    t = gebaeude("Hauptbau", L, B, H, 45, "putz", "ziegel", fa, fb, fg, fg, ueberstand=4, sockel=mm(900),
                 linien=(mm(4300), mm(8100)))
    wu, h = mm(7000), mm(18000)
    def fen(wu_, wo_, hh):
        return [oeff_shape(oeffnung(wu_ / 2, y, mm(1000), mm(2000), bogen=True)) for y in (mm(2500), mm(7000), mm(11500), mm(15000))]
    for k in range(1, 5):
        t += turm(f"Eckturm {k}", wu, wu, h, "naturstein", fen)
        t.append(Teil(f"Eckturm {k} - Kopfplatte", box(0, 0, wu, wu)))
        t += pyramide(f"Eckturm {k} Helm", wu, wu, h, mm(9000), 3.0)
    return t

def lay_schloss(t):
    L, B, wu, h = mm(28000), mm(14000), mm(7000), mm(18000)
    # Ecktuerme stehen vor den Giebeln (nicht in den Ecken des Hauptbaus, sonst durchdringen sich die Waende)
    for k, (x, y) in enumerate(((-wu, -wu / 2), (L, -wu / 2), (L, B - wu / 2), (-wu, B - wu / 2)), 1):
        for p in finde(t, f"Eckturm {k} - Kopfplatte"): setze(p, lambda a, b: (a, b, h), (0, 0, 1))
        platziere(gruppe(t, f"Eckturm {k}") + gruppe(t, f"Eckturm {k} Helm"), x, y, 0)

ST = dict(r_gestell=40.0, h_gestell=mm(6000), r_gicht=26.0, h_schacht=mm(14000), h_gicht=mm(3000),
          r_cowper=24.0, h_cowper=240.0, geruest=110.0)

def stahlwerk():
    p = ST
    t = gebaeude("Giesshalle", mm(25000), mm(12000), mm(8000), 15, "blech", "trapez",
                 reihe(mm(25000), 6, mm(4500), mm(3000), mm(1800), cols=3, rows=2), reihe(mm(25000), 6, mm(4500), mm(3000), mm(1800), cols=3, rows=2),
                 [oeffnung(mm(6000), 0, mm(5000), mm(5500), "tor")], [], sockel=mm(1000))
    rg, rk = p["r_gestell"], p["r_gicht"]
    t.append(biege_rechteck("Hochofen - Gestell Mantel", 2 * math.pi * rg, p["h_gestell"]))
    t.append(biege_kegel("Hochofen - Schacht Mantel", rg, rk, p["h_schacht"]))
    t.append(biege_rechteck("Hochofen - Gicht Mantel", 2 * math.pi * rk, p["h_gicht"]))
    for nm, r in (("Boden", rg - T), ("Gestell oben", rg - T), ("Schacht mitte", (rg + rk) / 2 - T), ("Gicht unten", rk - T), ("Gicht oben", rk - T)):
        t.append(scheibe(f"Hochofen - Spant {nm}", r + T - 1.5, 2.0))
    t.append(Teil("Hochofen - Ringleitung", Point(0, 0).buffer(rg + 14, 96).difference(Point(0, 0).buffer(rg + 8, 96))))
    gw = p["geruest"]; hg = p["h_gestell"] + p["h_schacht"] + p["h_gicht"]
    t += turm("Hochofengeruest", gw, gw * 0.7, hg, "glatt", fachwerk_konisch(rand=3, feld=22, stab=2.0))
    gb = Polygon([(0, 0), (gw * 0.7 + 20, 0), (gw * 0.7 + 20, gw * 0.7 + 20), (0, gw * 0.7 + 20)]).difference(Point((gw * 0.7 + 20) / 2, (gw * 0.7 + 20) / 2).buffer(rk + 0.3, 64))
    t.append(Teil("Gichtbuehne", gb, [], [[(2, x), (gw * 0.7 + 18, x)] for x in (2, gw * 0.7 + 18)]))
    t += gebaeude("Gichthaus", 36, 30, 22, 0, "blech", "glatt", [oeffnung(18, 6, 24, 9, cols=4, rows=1)], [],
                  [oeffnung(15, 0, 10, 16, "offen")], [], ueberstand=1, boden=False)
    lz = 250.0; sl = math.hypot(lz, hg + 10)
    t += [fw_traeger(f"Schraegaufzug - Traeger {k}", sl, 20) for k in (1, 2)]
    t.append(Teil("Schraegaufzug - Fahrbahn", box(0, 0, sl, 16), [box(x, 1, x + 8, 1 + T) for x in tab_pos(sl)] + [box(x, 15 - T, x + 8, 15) for x in tab_pos(sl)]))
    rc, hc = p["r_cowper"], p["h_cowper"]
    for k in (1, 2, 3):
        t.append(biege_rechteck(f"Winderhitzer {k} - Mantel", 2 * math.pi * rc, hc))
        t.append(biege_kegel(f"Winderhitzer {k} - Kuppel", rc, 8, 14))
        for nm in ("unten", "mitte", "oben"):
            t.append(scheibe(f"Winderhitzer {k} - Spant {nm}", rc - 1.5, 2.0))
        t.append(scheibe(f"Winderhitzer {k} - Kuppeldeckel", 8.5))
    t += turm("Kamin", mm(3000), mm(2000), mm(30000), "klinker")
    t.append(Teil("Kamin - Fussplatte", box(0, 0, mm(3000) + 6, mm(3000) + 6)))
    return t

def lay_stahlwerk(t):
    p = ST; Lh, Bh = mm(25000), mm(12000)
    rg, rk, gw = p["r_gestell"], p["r_gicht"], p["geruest"]
    hg = p["h_gestell"] + p["h_schacht"] + p["h_gicht"]
    cx, cy = Lh + gw / 2 + 5, Bh / 2
    t += zylinder3d("Gestell", cx, cy, 0, rg, rg, p["h_gestell"], deckel=False)
    t += zylinder3d("Schacht", cx, cy, p["h_gestell"], rg, rk, p["h_schacht"], deckel=False)
    t += zylinder3d("Gicht", cx, cy, p["h_gestell"] + p["h_schacht"], rk, rk, p["h_gicht"])
    for k in finde(t, "Hochofen - Ringleitung"): setze(k, lambda x, y: (cx + x, cy + y, p["h_gestell"] + 6), (0, 0, 1))
    platziere(gruppe(t, "Hochofengeruest"), cx - gw / 2, cy - gw / 2, 0)
    a = gw * 0.7 + 20
    for k in finde(t, "Gichtbuehne"): setze(k, lambda x, y: (cx - a / 2 + x, cy - a / 2 + y, hg), (0, 0, 1))
    platziere(gruppe(t, "Gichthaus"), cx - 18, cy - 15, hg + T)
    lz = 250.0; sl = math.hypot(lz, hg + 10); ca, sa = lz / sl, (hg + 10) / sl
    xf = cx + rk + 4 + lz
    for k in finde(t, "Schraegaufzug - Fahrbahn"): setze(k, lambda x, y: (xf - x * ca, cy - 8 + y, x * sa), (sa, 0, ca))
    for kk, y in ((1, cy - 8 + 1 + T / 2), (2, cy - 8 + 15 - T / 2)):    # ueber den Schlitzen der Fahrbahn
        for k in finde(t, f"Schraegaufzug - Traeger {kk}"): setze(k, lambda x, y_, y=y: (xf - x * ca, y, x * sa + y_ + T / ca + 0.02))
    rc, hc = p["r_cowper"], p["h_cowper"]
    for k in (1, 2, 3):
        x = Lh + 30 + (k - 1) * 58; y = -40.0
        t += zylinder3d(f"Cowper {k}", x, y, 0, rc, rc, hc, deckel=False)
        t += zylinder3d(f"Cowper {k} Kuppel", x, y, hc, rc, 8, 14)
    platziere(gruppe(t, "Kamin"), Lh + 210, -60, 0)

# ---------- echte Treppe, Burgruine, Fernsehturm ----------
def treppe(name, hoehe, breite, steig=None, auftritt=None):
    """Treppe mit Saegezahn-Wangen, Trittstufen und Gelaendern. Lokale Koordinaten: x = Lauf, y = Hoehe."""
    steig = steig or mm(180); auftritt = auftritt or mm(280)
    n = max(2, round(hoehe / steig)); r = hoehe / n; a = auftritt
    top = [(0.0, 0.0)]
    for i in range(1, n):
        top += [((i - 1) * a, i * r - T), (i * a, i * r - T)]
    top += [((n - 1) * a, hoehe - T)]
    wange = Polygon(top + [((n - 1) * a, hoehe - T - 7), (9.0, 0.0)]).buffer(0)
    t = [Teil(f"{name} - Wange {k}", wange) for k in (1, 2)]
    for i in range(1, n):
        t.append(Teil(f"{name} - Stufe {i}", box(0, 0, breite, a + 0.6), [], [[(0.5, a - 0.2), (breite - 0.5, a - 0.2)]]))
    gh = mm(1000)
    posts = list(range(1, n, 3)) + [n - 1]
    gl = [LineString([((i - 0.5) * a, i * r - T), ((i - 0.5) * a, i * r - T + gh)]).buffer(0.7, cap_style=2) for i in posts]
    gl.append(LineString([((posts[0] - 0.5) * a, posts[0] * r - T + gh), ((posts[-1] - 0.5) * a, posts[-1] * r - T + gh)]).buffer(0.8))
    gel = unary_union(gl)
    t += [Teil(f"{name} - Gelaender {k}", gel) for k in (1, 2)]
    return t

def lay_treppe(t, name, fuss, richtung, seite, breite, hoehe, steig=None, auftritt=None):
    """fuss = Startpunkt (unten, linke Wange aussen), richtung/seite = Einheitsvektoren in XY."""
    steig = steig or mm(180); auftritt = auftritt or mm(280)
    n = max(2, round(hoehe / steig)); r = hoehe / n; a = auftritt
    F, d, s = fuss, richtung, seite
    P = lambda lauf, quer, z: (F[0] + lauf * d[0] + quer * s[0], F[1] + lauf * d[1] + quer * s[1], F[2] + z)
    for k, q in ((1, 0.0), (2, T + breite)):
        for w in finde(t, f"{name} - Wange {k}"): setze(w, lambda x, y, q=q: P(x, q, y))
        for g in finde(t, f"{name} - Gelaender {k}"): setze(g, lambda x, y, q=q: P(x, q + (-T if k == 1 else T), y))
    for i in range(1, n):
        for st in finde(t, f"{name} - Stufe {i}"):
            setze(st, lambda x, y, i=i: P((i - 1) * a + y - 0.3, T + x, i * r - T), (0, 0, 1))

def ruine_kante(tl, hmin, hmax, seed, schritt=(2.0, 6.0)):
    import random
    rnd = random.Random(seed)
    x0, _, x1, _ = tl.outer.bounds
    pts, x, y = [], x0 - 1, rnd.uniform(hmin, hmax)
    while x < x1 + 1:
        pts.append((x, y)); x += rnd.uniform(*schritt); y = min(hmax, max(hmin, y + rnd.uniform(-6, 6)))
    pts.append((x1 + 1, y))
    maske = Polygon([(x0 - 1, -5)] + pts + [(x1 + 1, -5)])
    neu = tl.outer.intersection(maske)
    neu = max(geoms(neu), key=lambda g: g.area)
    hl = []
    for h in tl.holes:
        if maske.buffer(-0.8).contains(h): hl.append(h)
        else: neu = neu.difference(h)
    neu = max(geoms(neu), key=lambda g: g.area)
    tl.outer, tl.holes = neu, hl
    tl.engrave = clip_lines([LineString(l) for l in tl.engrave if len(l) > 1], neu)
    return tl

def burgruine():
    import random
    t = []
    wu, h = mm(8000), mm(20000)
    def bf(wu_, wo_, hh):
        o = [box(wu_ / 2 - 1.2, y, wu_ / 2 + 1.2, y + 9) for y in (mm(4000), mm(10000), mm(15000))]
        o.append(oeff_shape(oeffnung(wu_ / 2, mm(7000), mm(1200), mm(2400), bogen=True)))
        return o
    tu = turm("Bergfried", wu, wu, h, "naturstein", bf)
    for i, s in enumerate(tu):
        lo = [0.72, 0.85, 0.6, 0.9][i]
        ruine_kante(s, h * lo, h, 100 + i)
    t += tu
    L, B, H = mm(18000), mm(10000), mm(9000)
    fa = reihe(L, 4, mm(1500), mm(1200), mm(2200), bogen=True, art="offen") + reihe(L, 4, mm(5200), mm(1400), mm(2600), bogen=True, art="offen")
    fb = reihe(L, 3, mm(5200), mm(1400), mm(2600), bogen=True, art="offen")
    ga = [oeffnung(B / 2, 0, mm(2200), mm(3200), "offen", bogen=True), oeffnung(B / 2, mm(5200), mm(1400), mm(2600), "offen", bogen=True)]
    pa = gebaeude("Palas", L, B, H, 0, "naturstein", "glatt", fa, fb, ga, [], dach=False, boden=False)
    grenzen = {"Traufwand A": (0.55, 1.0), "Traufwand B": (0.25, 0.6), "Giebel A": (0.7, 1.0), "Giebel B": (0.15, 0.45)}
    for i, s in enumerate(pa):
        for k, (lo, hi) in grenzen.items():
            if s.name.endswith(k): ruine_kante(s, H * lo, H * hi, 200 + i)
    t += pa
    mh = mm(7000)
    # Ecken: Mauer 1 laeuft durch (aussen), Mauern 2 und 3 stossen stumpf an; innen ist es umgekehrt
    kappe = {1: dict(a=(0, 0), i=(14, 14), w=(14, 14)), 2: dict(a=(0, T), i=(0, T), w=(0, T)),
             3: dict(a=(T, 0), i=(T, 0), w=(T, 0)), 4: dict(a=(0, 0), i=(0, 0), w=(0, 0))}
    def kappen(tt, lm, se):
        k = box(se[0], -50, lm - se[1], 500)
        tt.outer = tt.outer.intersection(k)
        tt.engrave = [l for l in tt.engrave if all(k.contains(Point(p_)) for p_ in l)]
    for nr, lm, tor in ((1, 252.0, True), (2, 170.0, False), (3, 70.0, False), (4, 60.0, False)):
        zinnen = unary_union([box(0, 0, lm, mh)] + [box(x, mh, x + 4, mh + 5) for x in frange(2, lm - 5, 8)])
        aussen = Teil(f"Ringmauer {nr} - Aussen", zinnen)
        if tor:
            op = bogen_form(mm(3500), mm(4800), None, lm / 2 - mm(1750))
            aussen.outer = aussen.outer.difference(op)
        aussen.engrave = textur(aussen.outer, "naturstein")
        innen = Teil(f"Ringmauer {nr} - Innen", box(0, 0, lm, mh - 6))
        if tor: innen.outer = innen.outer.difference(bogen_form(mm(3500), mm(4800), None, lm / 2 - mm(1750)))
        innen.engrave = textur(innen.outer, "naturstein")
        ruine_kante(aussen, mh * 0.55, mh + 5, 300 + nr, (3, 8))
        ruine_kante(innen, mh * 0.5, mh - 6, 400 + nr, (3, 8))
        wb = 14 - 2 * T                                    # zwischen Aussen- und Innenmauer
        wg = Teil(f"Ringmauer {nr} - Wehrgang", box(0, 0, lm, wb), [], [[(x, 0.5), (x, wb - 0.5)] for x in frange(4, lm - 2, 4)])
        kappen(aussen, lm, kappe[nr]["a"]); kappen(innen, lm, kappe[nr]["i"]); kappen(wg, lm, kappe[nr]["w"])
        t += [aussen, innen, wg]
        for k in range(max(2, int(lm // 50) + 1)):
            t.append(Teil(f"Ringmauer {nr} - Abstandhalter {k+1}", box(0, 0, 14 - 2 * T + 3, mh * 0.45)))
    return t

def lay_burgruine(t):
    wu, L, B = mm(8000), mm(18000), mm(10000)
    platziere(gruppe(t, "Bergfried"), L + 20, B - wu + 15, 0)
    mh = mm(7000)
    xo = L + 14 + 1                                       # Ostmauer hinter dem Palas
    seg = {1: ((-30, -45), (1, 0)), 2: ((-30, -45 + 170), (0, -1)), 3: ((xo, -45), (0, 1)), 4: ((xo, 70), (0, 1))}
    for nr, ((x0, y0), d) in seg.items():
        s = (-d[1], d[0])
        for k in finde(t, f"Ringmauer {nr} - Aussen"): setze(k, lambda x, y, x0=x0, y0=y0, d=d: (x0 + x * d[0], y0 + x * d[1], y), (-s[0], -s[1], 0))
        for k in finde(t, f"Ringmauer {nr} - Innen"):
            setze(k, lambda x, y, x0=x0, y0=y0, d=d, s=s: (x0 + x * d[0] + 14 * s[0], y0 + x * d[1] + 14 * s[1], y), s)
        for k in finde(t, f"Ringmauer {nr} - Wehrgang"):
            setze(k, lambda x, y, x0=x0, y0=y0, d=d, s=s: (x0 + x * d[0] + (y + T) * s[0], y0 + x * d[1] + (y + T) * s[1], mh * 0.45), (0, 0, 1))

FT = dict(segmente=3, seg_h=250.0, r_fuss=27.0, r_kopf=15.0, korb_r=46.0, antenne=220.0)

def fernsehturm():
    p = FT; t = []
    n = p["segmente"]
    rr = [p["r_fuss"] + (p["r_kopf"] - p["r_fuss"]) * i / n for i in range(n + 1)]
    for i in range(n):
        t.append(biege_kegel(f"Schaft Mantel {i+1}", rr[i], rr[i + 1], p["seg_h"]))
    for i in range(n + 1):
        t.append(scheibe(f"Schaft - Spant {i+1}", rr[i] - 1.5, 3.1))
        t.append(scheibe(f"Schaft - Spant {i+1}b", rr[i] - 1.5, 3.1))
    kr = p["korb_r"]
    t.append(scheibe("Korb - Boden", kr + 3, 3.1))
    t.append(biege_rechteck("Korb Mantel unten", 2 * math.pi * kr, 22))
    t[-1].engrave = [[(0, 6), (2 * math.pi * kr, 6)], [(0, 18), (2 * math.pi * kr, 18)]] + [[(x, 6), (x, 18)] for x in frange(4, 2 * math.pi * kr, 6)]
    t.append(scheibe("Korb - Zwischenboden", kr + 5, 3.1))
    t.append(biege_rechteck("Korb Mantel oben", 2 * math.pi * (kr - 6), 16))
    t[-1].engrave = [[(0, 4), (2 * math.pi * (kr - 6), 4)], [(0, 13), (2 * math.pi * (kr - 6), 13)]]
    t.append(scheibe("Korb - Dach", kr - 3, 3.1))
    t.append(biege_kegel("Korb Kuppel ", kr - 5, 10, 12))
    for nm, r in (("Korb - Spant unten", kr - 1.5), ("Korb - Spant oben", kr - 6 - 1.5)):
        t.append(scheibe(nm, r, 3.1))
    an = turm("Antenne", max(12, 4 * T + 4), max(6, 2 * T + 4), p["antenne"], "glatt")
    for s in an:
        x0, y0, x1, y1 = s.outer.bounds
        for y in frange(20, y1 - 5, 20):
            s.engrave.append([(T + 0.5, y), (x1 - T - 0.5, y)])
    t += an
    t += gebaeude("Betriebsgebaeude", mm(12000), mm(8000), mm(4000), 0, "putz", "pappe",
                  reihe(mm(12000), 4, mm(1200), mm(1500), mm(1200), cols=2, rows=1), reihe(mm(12000), 4, mm(1200), mm(1500), mm(1200), cols=2, rows=1),
                  [oeffnung(mm(4000), 0, mm(1800), mm(2400), "tuer")], [], ueberstand=2, sockel=mm(400))
    t.append(Teil("Fundamentplatte", Point(0, 0).buffer(p["r_fuss"] + 12, 64), [Point(0, 0).buffer(3.1, 24)], []))
    return t

def lay_fernsehturm(t):
    p = FT; n = p["segmente"]; kr = p["korb_r"]
    rr = [p["r_fuss"] + (p["r_kopf"] - p["r_fuss"]) * i / n for i in range(n + 1)]
    cx, cy = 0.0, 0.0
    for i in range(n):
        t += zylinder3d(f"Schaft {i}", cx, cy, i * p["seg_h"], rr[i], rr[i + 1], p["seg_h"], deckel=False)
    zs = n * p["seg_h"]
    for k in finde(t, "Fundamentplatte"): setze(k, lambda x, y: (cx + x, cy + y, 0.0), (0, 0, 1))
    for k in finde(t, "Korb - Boden"): setze(k, lambda x, y: (cx + x, cy + y, zs - 30), (0, 0, 1))
    t += zylinder3d("Korb unten", cx, cy, zs - 30 + T, kr, kr, 22, deckel=False)
    for k in finde(t, "Korb - Zwischenboden"): setze(k, lambda x, y: (cx + x, cy + y, zs - 30 + T + 22), (0, 0, 1))
    t += zylinder3d("Korb oben", cx, cy, zs - 30 + 2 * T + 22, kr - 6, kr - 6, 16, deckel=False)
    for k in finde(t, "Korb - Dach"): setze(k, lambda x, y: (cx + x, cy + y, zs - 30 + 2 * T + 38), (0, 0, 1))
    t += zylinder3d("Korb Kuppel", cx, cy, zs - 30 + 3 * T + 38, kr - 5, 10, 12)
    aw = max(12, 4 * T + 4)
    platziere(gruppe(t, "Antenne"), cx - aw / 2, cy - aw / 2, zs - 30 + 3 * T + 50)
    platziere(gruppe(t, "Betriebsgebaeude"), 45, -50, 0)

# ---------- Bogenviadukt ----------
VD = dict(bogen=2, spannweite=mm(8000), pfeiler=mm(3000), scheitel=8.0, hoehe=110.0)

def viadukt_masse():
    z, W = VD["hoehe"], GL["deck_b"]
    sp, pf, n = VD["spannweite"], VD["pfeiler"], VD["bogen"]
    r = sp / 2; ys = z - VD["scheitel"] - r
    L = n * (sp + pf)
    xs = [pf / 2 + i * (sp + pf) + r for i in range(n)]
    return z, W, sp, pf, n, r, ys, L, xs

def natursteinviadukt():
    z, W, sp, pf, n, r, ys, L, xs = viadukt_masse()
    t = []
    for k in (1, 2):
        g = box(0, 0, L, z)
        for cx in xs: g = g.difference(bogen_form(sp, ys + r, None, cx - r))
        eng = []
        for cx in xs:
            op = bogen_form(sp, ys + r, None, cx - r)
            eng += textur(box(0, 0, L, z).difference(op.buffer(7.5)), "naturstein") if cx == xs[0] else []
            for j in range(1, 20):
                a = math.pi * j / 20
                eng.append([(cx + r * math.cos(a), ys + r * math.sin(a)), (cx + (r + 7) * math.cos(a), ys + (r + 7) * math.sin(a))])
            eng.append([(cx + (r + 7) * math.cos(math.pi * j / 48), ys + (r + 7) * math.sin(math.pi * j / 48)) for j in range(49)])
            eng += [[(cx - r - 2.5, ys), (cx - r, ys)], [(cx + r, ys), (cx + r + 2.5, ys)]]
        area = g
        for cx in xs: area = area.difference(Point(cx, ys).buffer(r + 7.6, 96).union(box(cx - r - 0.6, 0, cx + r + 0.6, ys)))
        eng = [l for l in eng if len(l) > 1]
        eng = textur(area, "naturstein") + [l for l in eng if not (cx == xs[0] and False)][-(len(xs) * 22):]
        eng += [[(0, z - 4), (L, z - 4)]]
        for cx in xs:                                   # Kaempfersteine
            eng += [[(cx - r - 4, ys), (cx - r, ys)], [(cx + r, ys), (cx + r + 4, ys)]]
        t.append(Teil(f"Natursteinviadukt - Stirnwand {k}", g, [], eng))
    for i, cx in enumerate(xs, 1):
        bl = biege_rechteck(f"Natursteinviadukt - Leibung Mantel {i}", math.pi * r, W - 2 * T)
        bl.engrave = [[(x, 0.5), (x, W - 2 * T - 0.5)] for x in frange(6, math.pi * r - 2, 6)]
        t.append(bl)
    schotten = [0.0] + [cx + r + pf / 2 for cx in xs[:-1]] + [L]
    for i, x in enumerate(schotten, 1):
        hh = ys if 0 < i < len(schotten) else z - T
        t.append(Teil(f"Natursteinviadukt - Schott {i}", box(0, 0, W - 2 * T, z - T - 0.2)))
    p = box(0, 0, L, W + 6)
    t.append(Teil("Natursteinviadukt - Fahrbahn", p, [], [[(0, 3), (L, 3)], [(0, W + 3), (L, W + 3)]]))
    for k in (1, 2):
        br = box(0, 0, L, 11)
        t.append(Teil(f"Natursteinviadukt - Bruestung {k}", br, [], textur(box(0, 0, L, 8), "naturstein") + [[(0, 8.5), (L, 8.5)]]))
    return t

def lay_natursteinviadukt(t):
    z, W, sp, pf, n, r, ys, L, xs = viadukt_masse()
    for k in finde(t, "Natursteinviadukt - Stirnwand 1"): setze(k, lambda x, y: (x, 0.0, y), (0, -1, 0))
    for k in finde(t, "Natursteinviadukt - Stirnwand 2"): setze(k, lambda x, y: (L - x, W, y), (0, 1, 0))
    for k in finde(t, "Natursteinviadukt - Fahrbahn"): setze(k, lambda x, y: (x, y - 3, z), (0, 0, 1))
    for k in finde(t, "Natursteinviadukt - Bruestung 1"): setze(k, lambda x, y: (x, -3.0, z + T + y), (0, -1, 0))
    for k in finde(t, "Natursteinviadukt - Bruestung 2"): setze(k, lambda x, y: (L - x, W + 3.0, z + T + y), (0, 1, 0))
    for i, cx in enumerate(xs):
        m = 16
        for j in range(m):
            a0, a1 = math.pi * j / m, math.pi * (j + 1) / m
            B0 = (cx + r * math.cos(a0), T, ys + r * math.sin(a0)); B1 = (cx + r * math.cos(a1), T, ys + r * math.sin(a1))
            f = lambda u, v, B0=B0, B1=B1: (B0[0] + (B1[0] - B0[0]) * u, T + v * (W - 2 * T), B0[2] + (B1[2] - B0[2]) * u)
            q = Teil(f"Leibung 3D {i}.{j}", box(0, 0, 1, 1)); q.pose = f; q.nur3d = True
            am = (a0 + a1) / 2; q.aussen = (-math.cos(am), 0, -math.sin(am)); t.append(q)


# ---------- Bogenviadukt nach Art des Glenfinnan-Viadukts ----------
# Vorbild: Glenfinnan (West Highland Line, 1898, Stampfbeton): 21 Boegen je 50 ft (15,24 m),
# bis 30 m hoch, eingleisig, im Bogen von 12 chains (241 m) verlegt.
# Modell: Bogenzahl, Gleisradius und Hoehe einstellbar; die Spannfelder sind gerade
# Sehnenstuecke, die Pfeiler keilfoermig und leicht angezogen (Anlauf).
VG = dict(boegen=7,               # Anzahl Boegen (Vorbild 21)
          radius=1114.6,          # Gleisradius Mitte in mm (Maerklin C-Gleis R9 = 1114,6; 0 = gerade)
          hoehe=mm(30000),        # Fahrbahn-Oberkante ueber tiefstem Talgrund
          ende=mm(13000),         # Hoehe an den Widerlagern (Talflanken)
          spannweite=mm(15240),   # lichte Weite je Bogen
          pfeiler=mm(2700),       # Pfeilerbreite am Kaempfer (laengs)
          anlauf=50.0,            # Pfeiler-Anzug 1:anlauf je Seite
          breite=56.0,            # Aussenbreite der Stirnwaende
          scheitel=mm(1300),      # Beton ueber dem Bogenscheitel bis Fahrbahn-Unterkante
          bruestung=mm(1100), gesims=5.0, widerlager=40.0)

def glenfinnan_masse():
    v = VG
    R = v["radius"] if v["radius"] > 0 else 1e6
    sp, pw, W = v["spannweite"], v["pfeiler"], v["breite"]
    n = int(v["boegen"]); r = sp / 2
    th = (sp + pw) / R                                     # Winkel je Feld (Bogenlaenge in Gleismitte)
    phis = [th * (k - n / 2) for k in range(n + 1)]        # Pfeiler- bzw. Widerlagerachsen
    H = v["hoehe"]; ys = H - TA() - v["scheitel"] - r       # Kaempferhoehe
    ende = max(v["ende"], H - ys + 15.0)                   # Widerlager muss unter den Kaempfer reichen
    def grund(s):                                          # Talprofil, s = 0..1
        return (H - ende) * (2 * s - 1) ** 2
    G = [grund(k / n) for k in range(n + 1)]
    return R, sp, pw, W, n, r, th, phis, H, ys, G

def _pol(R, rho, phi, z=0.0):
    """Punkt auf Radius rho beim Winkel phi (Kruemmungsmittelpunkt bei (0, R))."""
    return (rho * math.sin(phi), R - rho * math.cos(phi), z)

def bogenviadukt():
    R, sp, pw, W, n, r, th, phis, H, ys, G = glenfinnan_masse()
    v = VG; ta = TA(); tf = T
    t = []
    ro, ri = R + W / 2, R - W / 2
    hd = lambda rho: (2 * rho * math.sin(th / 2) - sp) / 2  # halbe Pfeilerbreite oben auf Radius rho
    zd = H - ta                                             # Unterkante Fahrbahnplatte
    hs = zd - ys                                            # Hoehe Bogenzwickel
    def lift(g, y0=0.0):                                    # Betonierfugen (Schalungsabsaetze)
        return textur(g, "beton")
    # --- Bogenfelder: Stirnwaende aussen/innen, Leibung, Fahrbahn, Gesims, Bruestung
    for k in range(n):
        p0, p1 = phis[k], phis[k + 1]; pm = (p0 + p1) / 2
        for seite, rho in (("aussen", ro), ("innen", ri)):
            A = _pol(R, rho, p0); B = _pol(R, rho, p1)
            Lc = math.dist(A[:2], B[:2]); cx = Lc / 2
            g = box(0, 0, Lc, hs).difference(Point(cx, 0).buffer(r, 128))
            ring = Point(cx, 0).buffer(r + mm(900), 128).difference(Point(cx, 0).buffer(r, 128))
            eng = lift(g.difference(ring.buffer(0.6)))
            eng += [[(cx + (r + mm(900)) * math.cos(math.pi * j / 60), (r + mm(900)) * math.sin(math.pi * j / 60)) for j in range(61)]]
            if seite == "aussen":                          # Knick ueber dem Pfeiler: Enden innen nicht ueberlappen lassen
                e_ = tf * math.tan(th / 2) + 0.02
                g = g.intersection(box(e_, -1, Lc - e_, hs + 1))
                eng = [l for l in eng if all(g.buffer(0.05).contains(Point(p_)) for p_ in l)]
            q = Teil(f"Bogenviadukt - Feld {k + 1} Stirnwand {seite}", g, [], eng)
            ex, ey = (B[0] - A[0]) / Lc, (B[1] - A[1]) / Lc
            nrm = (math.sin(pm), -math.cos(pm), 0) if seite == "aussen" else (-math.sin(pm), math.cos(pm), 0)
            if seite == "aussen":
                setze(q, lambda x, y, A=A, ex=ex, ey=ey: (A[0] + x * ex, A[1] + x * ey, ys + y), nrm)
            else:
                setze(q, lambda x, y, B=B, ex=ex, ey=ey: (B[0] - x * ex, B[1] - x * ey, ys + y), nrm)
            t.append(q)
            # Gesimsband unter der Fahrbahn
            gs = Teil(f"Bogenviadukt - Feld {k + 1} Gesims {seite}", box(0, 0, Lc + 2 * tf * math.tan(th / 2), v["gesims"]), [], [])
            gs.keine_zinken = True                         # nur aufgeklebt
            o = tf * math.tan(th / 2)
            if seite == "aussen":
                A2 = (A[0] + nrm[0] * tf, A[1] + nrm[1] * tf)
                setze(gs, lambda x, y, A=A2, ex=ex, ey=ey, o=o: (A[0] + (x - o) * ex, A[1] + (x - o) * ey, zd - v["gesims"] + y), nrm)
            else:
                B2 = (B[0] + nrm[0] * tf, B[1] + nrm[1] * tf)
                setze(gs, lambda x, y, B=B2, ex=ex, ey=ey, o=o: (B[0] - (x - o) * ex, B[1] - (x - o) * ey, zd - v["gesims"] + y), nrm)
            t.append(gs)
        # Fahrbahnplatte (Trapez zwischen den Sehnen, Ueberstand = Gesims)
        ov = tf
        pts = [_pol(R, ri - ov, p0), _pol(R, ro + ov, p0), _pol(R, ro + ov, p1), _pol(R, ri - ov, p1)]
        P0 = pts[0]; e1 = ((pts[3][0] - P0[0]), (pts[3][1] - P0[1])); l1 = math.hypot(*e1); e1 = (e1[0] / l1, e1[1] / l1)
        e2 = (-e1[1], e1[0])
        loc = [((p[0] - P0[0]) * e1[0] + (p[1] - P0[1]) * e1[1], (p[0] - P0[0]) * e2[0] + (p[1] - P0[1]) * e2[1]) for p in pts]
        fb = Teil(f"Bogenviadukt - Feld {k + 1} Fahrbahn", Polygon(loc).buffer(0), [], [])
        if loc[1][1] < 0:                                  # e2 soll nach aussen zeigen
            loc = [(x, -y) for x, y in loc]; fb.outer = Polygon(loc).buffer(0); e2 = (-e2[0], -e2[1])
        setze(fb, lambda x, y, P0=P0, e1=e1, e2=e2: (P0[0] + x * e1[0] + y * e2[0], P0[1] + x * e1[1] + y * e2[1], zd), (0, 0, 1))
        trag(fb); t.append(fb)
        # Bruestungen
        for seite, rho in (("aussen", ro + ov), ("innen", ri - ov)):
            A = _pol(R, rho, p0); B = _pol(R, rho, p1); Lc = math.dist(A[:2], B[:2])
            ex, ey = (B[0] - A[0]) / Lc, (B[1] - A[1]) / Lc
            nrm = (math.sin(pm), -math.cos(pm), 0) if seite == "aussen" else (-math.sin(pm), math.cos(pm), 0)
            hb = v["bruestung"]
            br = Teil(f"Bogenviadukt - Feld {k + 1} Bruestung {seite}", box(0, 0, Lc, hb), [],
                      [[(0, hb - 1.2), (Lc, hb - 1.2)]] + [[(x, 0.5), (x, hb - 1.6)] for x in frange(Lc / 4, Lc - 1, Lc / 4)])
            if seite == "aussen":
                setze(br, lambda x, y, A=A, ex=ex, ey=ey: (A[0] + x * ex, A[1] + x * ey, H + y), nrm)
            else:
                setze(br, lambda x, y, B=B, ex=ex, ey=ey: (B[0] - x * ex, B[1] - x * ey, H + y), nrm)
            t.append(br)
        # Leibung (Bogenunterseite) als Biegeteil + 3D-Facetten
        bl = biege_rechteck(f"Bogenviadukt - Feld {k + 1} Leibung", math.pi * r, W - 2 * tf)
        t.append(bl)
        Ao, Bo = _pol(R, ro - tf, p0), _pol(R, ro - tf, p1); Ai, Bi = _pol(R, ri + tf, p0), _pol(R, ri + tf, p1)
        Mo = ((Ao[0] + Bo[0]) / 2, (Ao[1] + Bo[1]) / 2); Mi = ((Ai[0] + Bi[0]) / 2, (Ai[1] + Bi[1]) / 2)
        ex, ey = math.cos(pm), math.sin(pm)
        m_ = 16
        for j in range(m_):
            a0, a1 = math.pi * j / m_, math.pi * (j + 1) / m_
            P = lambda M, a: (M[0] - r * math.cos(a) * ex, M[1] - r * math.cos(a) * ey, ys + r * math.sin(a))
            q0, q1, q2 = P(Mi, a0), P(Mi, a1), P(Mo, a0)
            f = lambda u, w, q0=q0, q1=q1, q2=q2: tuple(q0[i] + (q1[i] - q0[i]) * u + (q2[i] - q0[i]) * w for i in range(3))
            q = Teil(f"Leibung 3D {k}.{j}", box(0, 0, 1, 1)); q.pose = f; q.nur3d = True
            am = (a0 + a1) / 2; q.aussen = (math.cos(am) * ex, math.cos(am) * ey, -math.sin(am)); t.append(q)
    # --- Pfeiler (k = 1..n-1) und Widerlager (k = 0, n)
    for k in range(n + 1):
        phi = phis[k]; tg = (math.cos(phi), math.sin(phi)); rd = (math.sin(phi), -math.cos(phi))
        g0 = G[k]; hp_ = ys - g0
        wl = k in (0, n)
        sg = -1 if k == 0 else 1                           # Widerlager liegt aussen
        tap = hp_ / v["anlauf"]
        nm = f"Bogenviadukt - Pfeiler {k}" if not wl else f"Bogenviadukt - Widerlager {1 if k == 0 else 2}"
        for seite, rho in (("aussen", ro), ("innen", ri)):
            h = hd(rho); C = _pol(R, rho, phi)
            nrm = (rd[0], rd[1], 0) if seite == "aussen" else (-rd[0], -rd[1], 0)
            if not wl:
                poly = Polygon([(-h - tap, 0), (h + tap, 0), (h, hp_), (-h, hp_)])
            else:
                La = v["widerlager"]
                # Richtung zur Bruecke: +x fuer Widerlager 1, -x fuer 2; lokal immer x>0 = Bruecke
                poly = Polygon([(-La, 0), (h + tap, 0), (h, hp_), (0, hp_), (0, H - ta - g0), (-La, H - ta - g0)])
            eng = textur(poly, "beton")
            ox = -poly.bounds[0]
            q = Teil(f"{nm} Stirn {seite}", affinity.translate(poly, ox, 0), [], [[(x + ox, y) for x, y in l] for l in eng])
            d = 1 if (not wl or k == 0) else -1              # lokal +x = Richtung Bruecke
            setze(q, lambda x, y, C=C, ox=ox, d=d, g0=g0, tg=tg, rd=rd: (C[0] + d * (x - ox) * tg[0], C[1] + d * (x - ox) * tg[1], g0 + y), nrm)
            t.append(q)
        # Laibungsseiten (zum Bogen hin), schraeg im Grundriss und mit Anlauf
        Lw = W - 2 * tf
        for sd in ((-1, 1) if not wl else ((1,) if k == 0 else (-1,))):
            hi, ho = hd(ri + tf), hd(ro - tf)
            Lb = math.hypot(hp_, tap)
            Ci = _pol(R, ri + tf, phi); Co = _pol(R, ro - tf, phi)
            def f(a, b, Ci=Ci, Co=Co, hi=hi, ho=ho, sd=sd, tap=tap, Lb=Lb, hp_=hp_, g0=g0, tg=tg):
                u = a / Lw; xo = (hi + (ho - hi) * u) + tap * (1 - b / Lb)
                bx, by = Ci[0] + (Co[0] - Ci[0]) * u, Ci[1] + (Co[1] - Ci[1]) * u
                return (bx + sd * xo * tg[0], by + sd * xo * tg[1], g0 + b * hp_ / Lb)
            q = Teil(f"{nm} Seite {'links' if sd < 0 else 'rechts'}", box(0, 0, Lw, Lb), [], textur(box(0, 0, Lw, Lb), "beton"))
            q.keine_zinken = True                          # schraeg (Anlauf): stumpf zwischen die Stirnen kleben
            setze(q, f, (sd * tg[0], sd * tg[1], 0)); t.append(q)
        # Schott in der Achse (verbindet Pfeiler und Bogenzwickel, traegt die Fahrbahn)
        sh = zd - g0 - tf
        q = Teil(f"{nm} Schott", box(0, 0, Lw - 0.8, sh))   # aussen etwas kuerzer: die Stirnwaende knicken hier
        Ci = _pol(R, ri + tf, phi)
        setze(q, lambda a, b, Ci=Ci, g0=g0, tg=tg, rd=rd: (Ci[0] + a * rd[0] - tf / 2 * tg[0], Ci[1] + a * rd[1] - tf / 2 * tg[1], g0 + tf + b), tg)
        trag(q); t.append(q)
        # Fuss
        h = hd(ro); fb = 2 * (h + tap) + 4 if not wl else v["widerlager"] + hd(ro) + tap + 4
        q = Teil(f"{nm} Fuss", box(0, 0, fb, W + 4))
        x0 = -(h + tap) - 2 if not wl else (-(v["widerlager"]) - 2 if k == 0 else -(hd(ro) + tap) - 2)
        Cm = _pol(R, ri - 2, phi)
        setze(q, lambda a, b, Cm=Cm, x0=x0, g0=g0, tg=tg, rd=rd: (Cm[0] + (a + x0) * tg[0] + b * rd[0], Cm[1] + (a + x0) * tg[1] + b * rd[1], g0 - tf), (0, 0, 1))
        t.append(q)
        if wl:
            La = v["widerlager"]; dx = -La if k == 0 else La
            # Abschlusswand
            Ci = _pol(R, ri + tf, phi)
            q = Teil(f"{nm} Rueckwand", box(0, 0, Lw, H - ta - g0), [], textur(box(0, 0, Lw, H - ta - g0), "beton"))
            setze(q, lambda a, b, Ci=Ci, dx=dx, g0=g0, tg=tg, rd=rd: (Ci[0] + dx * tg[0] + a * rd[0], Ci[1] + dx * tg[1] + a * rd[1], g0 + b),
                  (-tg[0], -tg[1], 0) if k == 0 else tg)
            t.append(q)
            # Fahrbahn und Bruestung auf dem Widerlager
            Pi = _pol(R, ri - tf, phi)
            q = Teil(f"{nm} Fahrbahn", box(0, 0, La, W + 2 * tf))
            x0 = -La if k == 0 else 0.0
            setze(q, lambda a, b, Pi=Pi, x0=x0, tg=tg, rd=rd: (Pi[0] + (a + x0) * tg[0] + b * rd[0], Pi[1] + (a + x0) * tg[1] + b * rd[1], zd), (0, 0, 1))
            trag(q); t.append(q)
            for seite, rho in (("aussen", ro + tf), ("innen", ri - tf)):
                Pq = _pol(R, rho, phi); nrm = (rd[0], rd[1], 0) if seite == "aussen" else (-rd[0], -rd[1], 0)
                hb = v["bruestung"]
                q = Teil(f"{nm} Bruestung {seite}", box(0, 0, La, hb), [], [[(0, hb - 1.2), (La, hb - 1.2)]])
                setze(q, lambda a, b, Pq=Pq, x0=x0, tg=tg, rd=rd: (Pq[0] + (a + x0) * tg[0], Pq[1] + (a + x0) * tg[1], H + b), nrm)
                t.append(q)
    return t

def lay_bogenviadukt(t):
    pass

# ---------- Gasthaus, Schwarzwaldhof, Bushaltestelle ----------
def flaeche3d(name, pts, art=None, oben=True):
    """Ebenes 3D-Polygon -> flaches Laserteil mit passender Lage fuer die 3D-Ansicht.
       Erste Kante = x-Richtung (z. B. Traufe), Textur-Reihen laufen parallel dazu."""
    sub = lambda a, b: tuple(a[i] - b[i] for i in range(3))
    dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
    crs = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    nrm = lambda a: tuple(v / math.sqrt(dot(a, a)) for v in a)
    p0 = pts[0]; e1 = nrm(sub(pts[1], p0))
    n = nrm(crs(sub(pts[1], p0), sub(pts[-1], p0)))
    if oben and n[2] < 0: n = tuple(-v for v in n)
    e2 = crs(n, e1)
    p2 = [(dot(sub(p, p0), e1), dot(sub(p, p0), e2)) for p in pts]
    poly = Polygon(p2).buffer(0)
    t = Teil(name, poly, [], textur(poly, art) if art else [])
    t.pose = lambda x, y: tuple(p0[i] + x * e1[i] + y * e2[i] for i in range(3)); t.aussen = n
    return t

def krueppelwalm(name, L, B, z0, neigung, anteil, u, ux, art="ziegel"):
    """Dachflaechen fuer Krueppelwalm (anteil = Hoehenanteil des Giebels, 0 = Vollwalm)."""
    ta = math.tan(math.radians(neigung))
    zR = z0 + B / 2 * ta; yk = anteil * B / 2; zK = z0 + yk * ta
    zE = z0 - u * ta; xr = -ux + (zR - zK) / ta
    v = [flaeche3d(f"{name} - Dachflaeche vorn", [(-ux, -u, zE), (L + ux, -u, zE), (L + ux, yk, zK), (L - xr, B / 2, zR), (xr, B / 2, zR), (-ux, yk, zK)], art),
         flaeche3d(f"{name} - Dachflaeche hinten", [(L + ux, B + u, zE), (-ux, B + u, zE), (-ux, B - yk, zK), (xr, B / 2, zR), (L - xr, B / 2, zR), (L + ux, B - yk, zK)], art),
         flaeche3d(f"{name} - Walm links", [(-ux, B - yk, zK), (-ux, yk, zK), (xr, B / 2, zR)], art),
         flaeche3d(f"{name} - Walm rechts", [(L + ux, yk, zK), (L + ux, B - yk, zK), (L - xr, B / 2, zR)], art)]
    return v, yk, zK - z0

def gasthaus():
    L, B, H = mm(14000), mm(11000), mm(6500)
    eg, og = mm(1000), mm(4000)
    fe = lambda x, y, w=mm(1100), h=mm(1400): oeffnung(x, y, w, h, cols=2, rows=3)
    a = [fe(L * p, eg) for p in (.15, .32, .68, .85)] + [oeffnung(L / 2, 0, mm(1400), mm(2600), "tuer")] + \
        [fe(L * p, og, mm(900), mm(1200)) for p in (.15, .32, .5, .68, .85)]
    b = [fe(L * p, eg) for p in (.2, .5, .8)] + [fe(L * p, og, mm(900), mm(1200)) for p in (.2, .5, .8)]
    g = [fe(B * p, eg) for p in (.3, .7)] + [fe(B * p, og, mm(900), mm(1200)) for p in (.3, .7)] + \
        [oeffnung(B / 2, H + 10, mm(800), mm(1000), cols=1, rows=2)]
    t = gebaeude("Gasthaus", L, B, H, 45, "fachwerk", "ziegel", a, b, g, g, ueberstand=4,
                 fw=[mm(3200), H], sockel_t="putz", sockel=mm(500))
    t.append(Teil("Gasthaus - Vordach", box(0, 0, mm(2600), mm(1100)), [], textur(box(0, 0, mm(2600), mm(1100)), "ziegel")))
    for k in (1, 2):
        t.append(Teil(f"Gasthaus - Vordach Konsole {k}", Polygon([(0, 0), (mm(1100), 0), (0, -8)])))
    aus = unary_union([box(0, 0, 22, 1.6), LineString([(0, -9), (14, 0.5)]).buffer(0.7), box(0, -10, 2, 1.6),
                       box(15.5, -2.5, 16.5, 0), box(19.5, -2.5, 20.5, 0), box(13, -14.5, 23, -2.5)])
    t.append(Teil("Gasthaus - Wirtshausschild", aus, [], [list(box(14.2, -13.3, 21.8, -3.7).exterior.coords),
                                                          list(Point(18, -8.5).buffer(2.6, 24).exterior.coords), [(16.2, -8.5), (19.8, -8.5)]]))
    th, bh = mm(750), mm(450)
    for g_ in (1, 2):
        t.append(Teil(f"Biergarten {g_} - Tischplatte", box(0, 0, mm(2200), mm(700))))
        for k in (1, 2):
            t.append(Teil(f"Biergarten {g_} - Tischbein {k}", Polygon([(0, 0), (mm(700), 0), (mm(500), th - T), (mm(200), th - T)])))
        for bk in (1, 2):
            t.append(Teil(f"Biergarten {g_} - Bank {bk}", box(0, 0, mm(2200), mm(250))))
            for k in (1, 2):
                t.append(Teil(f"Biergarten {g_} - Bank {bk} Bein {k}", Polygon([(0, 0), (mm(350), 0), (mm(250), bh - T), (mm(100), bh - T)])))
    return t

def lay_gasthaus(t):
    L, B, H = mm(14000), mm(11000), mm(6500)
    vz = T + mm(2900)
    for k in finde(t, "Gasthaus - Vordach"): setze(k, lambda x, y: (L / 2 - mm(1300) + x, -mm(1100) + y, vz), (0, 0, 1))
    for k, x in ((1, L / 2 - mm(1100)), (2, L / 2 + mm(1100))):
        for p in finde(t, f"Gasthaus - Vordach Konsole {k}"): setze(p, lambda a, b, x=x: (x, -a, vz + b))
    for k in finde(t, "Gasthaus - Wirtshausschild"): setze(k, lambda x, y: (L * 0.25, -x, T + mm(3600) + y))
    th, bh = mm(750), mm(450)
    for g_, x0 in ((1, L + 15), (2, L + 15)):
        y0 = 10 if g_ == 1 else 50
        for k in finde(t, f"Biergarten {g_} - Tischplatte"): setze(k, lambda a, b, y0=y0: (x0 + b, y0 + a, th - T), (0, 0, 1))
        for k, yy in ((1, 2), (2, mm(2200) - 2 - T)):
            for p in finde(t, f"Biergarten {g_} - Tischbein {k}"): setze(p, lambda a, b, yy=yy, y0=y0: (x0 + a, y0 + yy, b))
        for bk, xo in ((1, -mm(500)), (2, mm(950))):
            for k in finde(t, f"Biergarten {g_} - Bank {bk}"): setze(k, lambda a, b, xo=xo, y0=y0: (x0 + xo + b, y0 + a, bh - T), (0, 0, 1))
            for kk, yy in ((1, 2), (2, mm(2200) - 2 - T)):
                for p in finde(t, f"Biergarten {g_} - Bank {bk} Bein {kk}"): setze(p, lambda a, b, xo=xo, yy=yy, y0=y0: (x0 + xo - mm(50) + a, y0 + yy, b))

SW = dict(L=mm(22000), B=mm(14000), H=mm(5500), neigung=50, anteil=0.55, u=mm(1500), ux=mm(1200))

def schwarzwaldhof():
    p = SW; L, B, H = p["L"], p["B"], p["H"]
    ta = math.tan(math.radians(p["neigung"]))
    yk = p["anteil"] * B / 2; hk = yk * ta
    oben = [(B, H), (B - yk, H + hk), (yk, H + hk), (0, H)]
    eg, og = mm(1000), mm(3200)
    kl = lambda x, y: oeffnung(x, y, mm(800), mm(1000), cols=2, rows=2)
    ga = [kl(B * q, eg) for q in (.18, .3, .42, .58, .7, .82)] + [kl(B * q, og) for q in (.2, .35, .5, .65, .8)] + \
         [kl(B * q, H + 12) for q in (.4, .6)]
    gb = [oeffnung(B * .3, 0, mm(1100), mm(2100), "tuer"), kl(B * .7, eg), kl(B * .5, og)]
    sa = [kl(L * q, eg) for q in (.1, .2, .3)] + [oeffnung(L * .55, 0, mm(3000), mm(3000), "holztor"), kl(L * .85, eg)]
    sb = [oeffnung(L * .5, mm(1800), mm(4000), mm(3500), "holztor")] + [kl(L * q, mm(1200)) for q in (.15, .85)]
    t = []
    zb = T
    for nm, oe, wl, tab, ob in (("Traufwand A", sa, L, True, None), ("Traufwand B", sb, L, True, None),
                                ("Giebel A", ga, B, False, oben), ("Giebel B", gb, B, False, oben)):
        w, z = wand(nm, wl, H, tab, oe, "bretter", 0, mm(800), (), oben=ob)
        w.name = f"Schwarzwaldhof - {nm}"
        t.append(w)
        for i, (o, s) in enumerate(z):
            zz = rahmen_zuschnitt(zubehoer(o, s, f"{nm[0]}{i}"), wl)
            if zz:
                minx, miny = zz.outer.bounds[:2]; verschiebe(zz, -minx, -miny)
                zz.name = f"Schwarzwaldhof - {zz.name}"; zz._wand = nm; zz._off = (minx, miny); t.append(zz)
    dach, _, _ = krueppelwalm("Schwarzwaldhof", L, B, zb + H, p["neigung"], p["anteil"], p["u"], p["ux"])
    t += dach
    t.append(Teil("Schwarzwaldhof - Bodenplatte", box(0, 0, L, B)))
    t.append(Teil("Schwarzwaldhof - Laube Boden", box(0, 0, B + 8, 10), [], [[(x, 0.5), (x, 9.5)] for x in frange(2, B + 6, 2)]))
    gel = box(0, 0, B + 8, 10).difference(unary_union([box(x, 1.2, x + 1.2, 8.8) for x in frange(2.5, B + 5, 2.6)]))
    t.append(Teil("Schwarzwaldhof - Laube Gelaender", gel))
    for k in (1, 2):
        t.append(Teil(f"Schwarzwaldhof - Laube Konsole {k}", Polygon([(0, 0), (10, 0), (0, -10)])))
    t += rampe("Hocheinfahrt", 50, 52, mm(1800), "naturstein", "bohlen", schraege=55, treppe=False)
    return t

def lay_schwarzwaldhof(t):
    p = SW; L, B, H = p["L"], p["B"], p["H"]; zb = T
    posen = {"Traufwand A": (lambda x, y: (x, 0.0, y + zb), (0, -1, 0)), "Traufwand B": (lambda x, y: (L - x, B, y + zb), (0, 1, 0)),
             "Giebel A": (lambda x, y: (0.0, B - x, y + zb), (-1, 0, 0)), "Giebel B": (lambda x, y: (L, x, y + zb), (1, 0, 0))}
    for k in t:
        for nm, (f, n) in posen.items():
            if k.name == f"Schwarzwaldhof - {nm}": setze(k, f, n)
        if hasattr(k, "_wand"):
            f, n = posen[k._wand]; mx, my = k._off
            setze(k, lambda x, y, f=f, n=n, mx=mx, my=my: tuple(fi - ni * T * 1.05 for fi, ni in zip(f(x + mx, y + my), n)), n,
                  "fenster" if "Fensterrahmen" in k.name else "holz")
    for k in finde(t, "Schwarzwaldhof - Bodenplatte"): setze(k, lambda x, y: (x, y, 0.0), (0, 0, 1))
    zl = zb + mm(3000)
    for k in finde(t, "Schwarzwaldhof - Laube Boden"): setze(k, lambda x, y: (-10 + y, B + 4 - x, zl), (0, 0, 1))
    for k in finde(t, "Schwarzwaldhof - Laube Gelaender"): setze(k, lambda x, y: (-10.0, B + 4 - x, zl + T + y), (-1, 0, 0))
    for k, yy in ((1, 6.0), (2, B - 6.0)):
        for q in finde(t, f"Schwarzwaldhof - Laube Konsole {k}"): setze(q, lambda a, b, yy=yy: (-a, yy, zl + b))
    platziere(gruppe(t, "Hocheinfahrt"), L / 2 - 25, B + 2, 0, 0)
    for q in gruppe(t, "Hocheinfahrt"):
        if q.pose:
            f = q.pose
            q.pose = lambda x, y, f=f: (lambda P: (P[0], P[1], P[2]))(f(x, y))

def bushaltestelle():
    L, B, H = mm(4000), mm(1600), mm(2400)
    t = gebaeude("Wartehalle", L, B, H, 0, "glatt", "glatt",
                 [oeffnung(L / 2, 0, L - 2 * T - 4, H - 5, "offen")],
                 reihe(L, 3, mm(500), mm(1100), mm(1700), cols=1, rows=2),
                 [oeffnung(B / 2, mm(500), mm(1000), mm(1700), cols=1, rows=2)], [oeffnung(B / 2, mm(500), mm(1000), mm(1700), cols=1, rows=2)],
                 ueberstand=3)
    t.append(Teil("Wartehalle - Sitzbank", box(0, 0, L - 2 * T - 6, mm(400))))
    for k in (1, 2):
        t.append(Teil(f"Wartehalle - Bankbein {k}", box(0, 0, mm(400), mm(450) - T)))
    g = unary_union([box(-0.9, 0, 0.9, 30), Point(0, 33).buffer(5, 40), box(-1.5, -T, 1.5, 0.01)])
    eng = [list(Point(0, 33).buffer(4, 40).exterior.coords), [(-1.6, 31), (-1.6, 35)], [(1.6, 31), (1.6, 35)], [(-1.6, 33), (1.6, 33)],
           list(box(-3, 18, 3, 25).exterior.coords)]
    t.append(Teil("Haltestellenschild", unary_union([g, box(-3, 18, 3, 25)]), [], eng))
    t.append(steckfuss("Haltestellenschild Fuss"))
    t.append(Teil("Fahrplankasten", box(0, 0, 8, 10), [], [list(box(1, 1, 7, 9).exterior.coords)] + [[(2, y), (6, y)] for y in frange(2.5, 8, 1.2)]))
    p = box(0, 0, mm(12000), mm(2500))
    t.append(Teil("Bussteig", p, [], textur(p, "platten") + [[(0, mm(2500) - 2), (mm(12000), mm(2500) - 2)]]))
    t.append(Teil("Bordstein", box(0, 0, mm(12000), mm(150) + 2), [], [[(x, 0.3), (x, mm(150) + 1.7)] for x in frange(mm(1000), mm(12000), mm(1000))]))
    return t

def lay_bushaltestelle(t):
    L, B = mm(4000), mm(1600)
    S, D = mm(12000), mm(2500)
    for k in finde(t, "Bussteig"): setze(k, lambda x, y: (x - 40, y - D + 5, 0.0), (0, 0, 1))
    for k in finde(t, "Bordstein"): setze(k, lambda x, y, d=dicke(k): (x - 40, -D + 5 - d, y - 2), (0, -1, 0))
    platziere(gruppe(t, "Wartehalle"), 20, 5, T)
    for k in finde(t, "Wartehalle - Sitzbank"): setze(k, lambda x, y: (23 + T + x, 5 + B - T - y - 0.5, T + T + mm(450)), (0, 0, 1))
    for i, x in ((1, 24 + T), (2, 20 + L - 4 - T)):
        for k in finde(t, f"Wartehalle - Bankbein {i}"): setze(k, lambda a, b, x=x: (x, 5 + B - T - a, 2 * T + b))
    for k in finde(t, "Haltestellenschild"): setze(k, lambda x, y: (5 + x, -10, 2 * T + y))
    for k in finde(t, "Haltestellenschild Fuss"): setze(k, lambda x, y: (2 + x, -13 + y, T), (0, 0, 1))
    for k in finde(t, "Fahrplankasten"): setze(k, lambda x, y: (20 + L + 1, 8 + x, T + 8 + y), (1, 0, 0))

# ---------- Bahnsteige ----------
BS = dict(hoehe=760, so=0.0, kante=21.0, breite_haus=mm(4000), modul=188.3, rampe=70.0, gleisabstand=77.5,
          r1=360.0, r2=437.5, winkel=30.0)
# hoehe = Bahnsteighoehe ueber Schienenoberkante (Vorbild in mm: 380, 550 oder 760)
# so    = Hoehe der Schienenoberkante ueber der Grundplatte in mm (beim eigenen Gleis messen!)
# kante = Abstand Bahnsteigkante - Gleismitte in mm

def bs_hoehe():
    return mm(BS["hoehe"]) + BS["so"]

def bs_belag(poly, kanten, B):
    """Plattenbelag + Kantenstein, Sicherheitslinie und Leitstreifen an den Gleisseiten (y=0 und/oder y=B)."""
    eng = textur(poly, "platten")
    x0, _, x1, _ = poly.bounds
    for k in kanten:
        for d in (mm(400), mm(1500)):
            y = d if k == "vorn" else B - d
            eng.append([(x0 + 0.3, y), (x1 - 0.3, y)])
        for d in (mm(900), mm(1200)):
            y = d if k == "vorn" else B - d
            eng += [[(x, y), (x + 0.6, y)] for x in frange(x0 + 1, x1 - 1, 1.2)]
    return eng

def bahnsteig_modul(name, L, B, kanten, rampe_l=False, rampe_r=False):
    H = bs_hoehe(); h = H - T
    t = []
    for nm in ("Front", "Rueckwand"):
        t.append(wand(nm, L, h, True, (), "naturstein" if nm == "Front" else "glatt")[0])
    for nm in ("Stirn A", "Stirn B"):
        t.append(wand(nm, B, h, False, (), "glatt")[0])
    p = box(0, 0, L, B)
    t.append(Teil("Belag", p, [], bs_belag(p, kanten, B)))
    for i in range(max(1, int(L // 60))):
        t.append(Teil(f"Rippe {i+1}", box(0, 0, B - 2 * T - 0.2, h - 0.2)))
    for seite, an in (("links", rampe_l), ("rechts", rampe_r)):
        if not an: continue
        rl = BS["rampe"]; sl = math.hypot(rl, H)
        p = box(0, 0, sl, B)
        t.append(Teil(f"Rampe {seite}", p, [], textur(p, "platten")))
        for i in (1, 2):
            tri = Polygon([(0, 0), (rl, 0), (0, h)])
            t.append(Teil(f"Rampe {seite} Seite {i}", tri, [], textur(tri, "naturstein") if i == 1 else []))
    return [umbenennen(q, name) for q in t]

def lay_bahnsteig_modul(t, name, x0, y0, L, B, rampe_l=False, rampe_r=False):
    H = bs_hoehe(); h = H - T
    P = {"Front": (lambda x, y: (x0 + x, y0, y), (0, -1, 0)), "Rueckwand": (lambda x, y: (x0 + L - x, y0 + B, y), (0, 1, 0)),
         "Stirn A": (lambda x, y: (x0, y0 + B - x, y), (-1, 0, 0)), "Stirn B": (lambda x, y: (x0 + L, y0 + x, y), (1, 0, 0)),
         "Belag": (lambda x, y: (x0 + x, y0 + y, h), (0, 0, 1))}   # Oberkante = H
    for k, (f, n) in P.items():
        for q in finde(t, f"{name} - {k}"): setze(q, f, n)
    rl = BS["rampe"]; sl = math.hypot(rl, H)
    for q in finde(t, f"{name} - Rampe links"): setze(q, lambda x, y: (x0 - rl + x * rl / sl, y0 + y, x * H / sl), (-H, 0, rl))
    for q in finde(t, f"{name} - Rampe rechts"): setze(q, lambda x, y: (x0 + L + rl - x * rl / sl, y0 + y, x * H / sl), (H, 0, rl))
    for i, yy in ((1, 0.0), (2, B)):
        for q in finde(t, f"{name} - Rampe links Seite {i}"): setze(q, lambda x, y, yy=yy: (x0 - x, y0 + yy, y), (0, -1 if i == 1 else 1, 0))
        for q in finde(t, f"{name} - Rampe rechts Seite {i}"): setze(q, lambda x, y, yy=yy: (x0 + L + x, y0 + yy, y), (0, -1 if i == 1 else 1, 0))

def steckfuss(name, b=6.0):
    return Teil(name, box(0, 0, b, b), [box(b / 2 - 1.5, b / 2 - T / 2, b / 2 + 1.5, b / 2 + T / 2)])

def lampe(nr):
    hl = mm(4500)
    g = unary_union([box(-0.9, 0, 0.9, hl), box(-1.5, -T, 1.5, 0.01), box(-0.6, hl - 1.2, 9, hl),
                     Polygon([(5, hl - 1.2), (11, hl - 1.2), (10, hl - 4), (6, hl - 4)])])
    return [Teil(f"Lampe {nr}", g), steckfuss(f"Lampe {nr} Fuss")]

def bank(nr):
    prof = unary_union([box(0, 0, 1.2, mm(450)), box(mm(450) - 1.2, 0, mm(450), mm(900)), box(0, mm(450) - 1.2, mm(450), mm(450))])
    return [Teil(f"Bank {nr} Seite {k}", prof) for k in (1, 2)] + \
           [Teil(f"Bank {nr} Sitz", box(0, 0, mm(1800), mm(450))), Teil(f"Bank {nr} Lehne", box(0, 0, mm(1800), mm(400)))]

def stationsschild(nr):
    w, hb = mm(3000), mm(600); hp = mm(2500)
    g = unary_union([box(0, 0, 1.6, hp), box(w - 1.6, 0, w, hp), box(0, hp - hb, w, hp)])
    return [Teil(f"Stationsschild {nr}", g, [], [list(box(1.2, hp - hb + 1, w - 1.2, hp - 1).exterior.coords)])]

def bahnsteiguhr():
    hu = mm(3200)
    g = unary_union([box(-0.9, 0, 0.9, hu), Point(0, hu + 4).buffer(4.5, 40), box(-1.5, -T, 1.5, 0.01)])
    tt = Teil("Bahnsteiguhr", g); uhr(tt, 0, hu + 4, 4)
    return [tt, steckfuss("Bahnsteiguhr Fuss")]

def bahnsteige():
    p = BS; L = p["modul"]
    Bh = p["breite_haus"]; Bm = p["gleisabstand"] - 2 * p["kante"]
    t = []
    t += bahnsteig_modul("Hausbahnsteig 1", L, Bh, ("vorn",), rampe_l=True)
    t += bahnsteig_modul("Hausbahnsteig 2", L, Bh, ("vorn",), rampe_r=True)
    t += bahnsteig_modul("Mittelbahnsteig 1", L, Bm, ("vorn", "hinten"), rampe_l=True)
    t += bahnsteig_modul("Mittelbahnsteig 2", L, Bm, ("vorn", "hinten"), rampe_r=True)
    for i in range(1, 7): t += lampe(i)
    for i in range(1, 5): t += bank(i)
    for i in (1, 2): t += stationsschild(i)
    t += bahnsteiguhr()
    return t

def gleis3d(t, name, punkte, z=None):
    z = BS["so"] if z is None else z
    for s in (-8.25, 8.25):
        for i in range(len(punkte) - 1):
            (x0, y0, nx0, ny0), (x1, y1, nx1, ny1) = punkte[i], punkte[i + 1]
            t.append(seil(f"{name} {s} {i}", (x0 + nx0 * s, y0 + ny0 * s, z + 0.4), (x1 + nx1 * s, y1 + ny1 * s, z + 0.4)))

def lay_bahnsteige(t):
    p = BS; L = p["modul"]; H = bs_hoehe()
    Bh = p["breite_haus"]; Bm = p["gleisabstand"] - 2 * p["kante"]
    lay_bahnsteig_modul(t, "Hausbahnsteig 1", 0, -p["kante"] - Bh, L, Bh, rampe_l=True)
    lay_bahnsteig_modul(t, "Hausbahnsteig 2", L, -p["kante"] - Bh, L, Bh, rampe_r=True)
    # Hausbahnsteig: Gleisseite ist "vorn" -> Modul so drehen, dass vorn zum Gleis (+y) zeigt
    for q in gruppe(t, "Hausbahnsteig 1") + gruppe(t, "Hausbahnsteig 2"):
        if q.pose:
            f = q.pose; yc = -p["kante"] - Bh / 2
            q.pose = lambda x, y, f=f, yc=yc: (lambda P: (P[0], 2 * yc - P[1], P[2]))(f(x, y))
            if q.aussen: q.aussen = (q.aussen[0], -q.aussen[1], q.aussen[2])
    lay_bahnsteig_modul(t, "Mittelbahnsteig 1", 0, p["kante"], L, Bm, rampe_l=True)
    lay_bahnsteig_modul(t, "Mittelbahnsteig 2", L, p["kante"], L, Bm, rampe_r=True)
    ym = p["kante"] + Bm / 2
    for i in range(1, 7):
        x = 25 + (i - 1) * (2 * L - 50) / 5
        yl = ym if i <= 3 else -p["kante"] - Bh + 8
        for q in finde(t, f"Lampe {i}"): setze(q, lambda a, b, x=x, yl=yl: (x + a, yl, H + T + b))
        for q in finde(t, f"Lampe {i} Fuss"): setze(q, lambda a, b, x=x, yl=yl: (x - 3 + a, yl - 3 + b, H), (0, 0, 1))
    for i in range(1, 5):
        x = 60 + (i - 1) * 70; y = ym - 2.5 if i % 2 else -p["kante"] - Bh + 12
        for k, dx in ((1, 0.0), (2, mm(1800) - T)):
            for q in finde(t, f"Bank {i} Seite {k}"): setze(q, lambda a, b, x=x, dx=dx, y=y: (x + dx, y + a, H + b))
        for q in finde(t, f"Bank {i} Sitz"): setze(q, lambda a, b, x=x, y=y: (x + a, y + b, H + mm(450)), (0, 0, 1))
        for q in finde(t, f"Bank {i} Lehne"): setze(q, lambda a, b, x=x, y=y, d=dicke(q): (x + a, y + mm(450) + d / 2, H + mm(500) + b))
    for i, x in ((1, L * 0.5), (2, L * 1.5)):
        for q in finde(t, f"Stationsschild {i}"): setze(q, lambda a, b, x=x: (x - mm(1500) + a, ym, H + b))
    for q in finde(t, "Bahnsteiguhr"): setze(q, lambda a, b: (L + a, ym, H + T + b))
    for q in finde(t, "Bahnsteiguhr Fuss"): setze(q, lambda a, b: (L - 3 + a, ym - 3 + b, H), (0, 0, 1))
    for g_, yg in (("Gleis 1", 0.0), ("Gleis 2", p["gleisabstand"])):
        gleis3d(t, g_, [(-90, yg, 0, 1), (2 * L + 90, yg, 0, 1)])

def bogen_sektor(ri, ra, w0, w1, n=64):
    pts = [(ra * math.cos(math.radians(w0 + (w1 - w0) * i / n)), ra * math.sin(math.radians(w0 + (w1 - w0) * i / n))) for i in range(n + 1)]
    pts += [(ri * math.cos(math.radians(w0 + (w1 - w0) * i / n)), ri * math.sin(math.radians(w0 + (w1 - w0) * i / n))) for i in range(n, -1, -1)]
    return Polygon(pts)

def bogenbahnsteig(name, ri, ra, w0, w1, kanten):
    H = bs_hoehe(); h = H - T
    p = bogen_sektor(ri, ra, w0, w1)
    eng = []
    for r in frange(ri + mm(750), ra - 0.5, mm(750)):
        eng.append([(r * math.cos(math.radians(w0 + (w1 - w0) * i / 48)), r * math.sin(math.radians(w0 + (w1 - w0) * i / 48))) for i in range(49)])
    rm = (ri + ra) / 2
    m = int(math.radians(w1 - w0) * rm / mm(750))
    for i in range(1, m):
        a = math.radians(w0 + (w1 - w0) * i / m)
        eng.append([(ri * math.cos(a), ri * math.sin(a)), (ra * math.cos(a), ra * math.sin(a))])
    for k in kanten:
        for d in (mm(400), mm(1500)):
            r = ri + d if k == "innen" else ra - d
            eng.append([(r * math.cos(math.radians(w0 + (w1 - w0) * i / 48)), r * math.sin(math.radians(w0 + (w1 - w0) * i / 48))) for i in range(49)])
    bel = Teil(f"{name} - Belag", p, [], eng)
    bel.pose = lambda x, y: (x, y, H); bel.aussen = (0, 0, 1)
    t = [bel]
    for seite, r in (("innen", ri + T / 2), ("aussen", ra - T / 2)):
        lw = math.radians(w1 - w0) * r
        st = Teil(f"{name} - Wand {seite}", box(0, 0, lw, h).segmentize(4.0), [], textur(box(0, 0, lw, h), "naturstein") if seite in kanten else [])
        st.pose = lambda x, y, r=r: (r * math.cos(math.radians(w0) + x / r), r * math.sin(math.radians(w0) + x / r), y)
        t.append(st)
    for k, w in ((1, w0), (2, w1)):
        s = Teil(f"{name} - Stirn {k}", box(0, 0, ra - ri - 2 * T, h))
        s.pose = lambda x, y, w=w: ((ri + T + x) * math.cos(math.radians(w)), (ri + T + x) * math.sin(math.radians(w)), y)
        t.append(s)
    for i in range(3):
        t.append(Teil(f"{name} - Rippe {i+1}", box(0, 0, ra - ri - 2 * T - 0.2, h - 0.2)))
    return t

def bahnsteige_kurve():
    p = BS; w0, w1 = 90 - p["winkel"] / 2, 90 + p["winkel"] / 2
    t = bogenbahnsteig("Bogen-Hausbahnsteig R2", p["r2"] + p["kante"], p["r2"] + p["kante"] + p["breite_haus"], w0, w1, ("innen",))
    t += bogenbahnsteig("Bogen-Mittelbahnsteig R1-R2", p["r1"] + p["kante"], p["r2"] - p["kante"], w0, w1, ("innen", "aussen"))
    return t

def lay_bahnsteige_kurve(t):
    p = BS; w0, w1 = 90 - p["winkel"] / 2, 90 + p["winkel"] / 2
    for nm, r in (("R1", p["r1"]), ("R2", p["r2"])):
        pts = []
        for i in range(25):
            a = math.radians(w0 - 8 + (w1 - w0 + 16) * i / 24)
            pts.append((r * math.cos(a), r * math.sin(a), math.cos(a), math.sin(a)))
        gleis3d(t, f"Gleis {nm}", pts)

# ---------- Kiosk 8-eckig ----------
KI = dict(R=mm(1750), H=mm(2700), dach=mm(1400), vordach=6.0)

def achteck(R, w0=0.0):
    return Polygon([(R * math.cos(math.radians(w0 + 45 * k)), R * math.sin(math.radians(w0 + 45 * k))) for k in range(8)])

def kiosk_schlitze(R, tab=6.0):
    """Schlitze fuer die Laschen der 8 Wandfelder (Wand-Aussenseite liegt auf dem Achteck R)."""
    out = []
    for k in range(8):
        P0 = (R * math.cos(math.radians(45 * k)), R * math.sin(math.radians(45 * k)))
        P1 = (R * math.cos(math.radians(45 * (k + 1))), R * math.sin(math.radians(45 * (k + 1))))
        th = math.radians(45 * k + 22.5)
        mx, my = (P0[0] + P1[0]) / 2 - math.cos(th) * T / 2, (P0[1] + P1[1]) / 2 - math.sin(th) * T / 2
        s = box(-tab / 2, -T / 2, tab / 2, T / 2)
        out.append(affinity.translate(affinity.rotate(s, 45 * k + 22.5 + 90, origin=(0, 0)), mx, my))
    return out

def kiosk():
    p = KI; R, H = p["R"], p["H"]
    a = 2 * R * math.sin(math.radians(22.5))
    t = []
    for k in range(8):
        tuer = (k == 0)
        g = unary_union([box(0, 0, a, H), box(a / 2 - 3, H - 0.01, a / 2 + 3, H + T)] + ([] if tuer else [box(a / 2 - 3, -T, a / 2 + 3, 0.01)]))
        if tuer:
            o = oeffnung(a / 2, 0, a - 4, mm(2100), "tuer")
            g = g.difference(oeff_shape(o)); holes = []
            eng = [[(1.2, mm(2300)), (a - 1.2, mm(2300))]]
        else:
            o = oeffnung(a / 2, mm(1100), a - 4, mm(1300), cols=2, rows=2, bogen=True)
            holes = [oeff_shape(o)]
            eng = [list(box(2.2, 2, a - 2.2, mm(1100) - 2).exterior.coords), list(box(3.2, 3, a - 3.2, mm(1100) - 3).exterior.coords),
                   [(1.2, mm(1100) - 0.8), (a - 1.2, mm(1100) - 0.8)], [(1.2, H - 2.5), (a - 1.2, H - 2.5)]]
        w = Teil(f"Wandfeld {k+1}", g, holes, eng); w._o = o
        t.append(w)
        z = zubehoer(o, oeff_shape(o), k + 1)
        if z:                                               # innen hinter der Oeffnung: nicht in die Nachbarrahmen
            kk = box(2 * T, -1e3, a - 2 * T, 1e4)
            z.outer = z.outer.intersection(kk)
            z.holes = [h for h in (h_.intersection(kk) for h_ in z.holes) if not h.is_empty]
            z.engrave = [l for l in z.engrave if all(kk.contains(Point(p_)) for p_ in l)]
        if z and not z.outer.is_empty:
            minx, miny = z.outer.bounds[:2]; verschiebe(z, -minx, -miny); z._feld = k; z._off = (minx, miny); t.append(z)
        if not tuer:
            t.append(Teil(f"Ablage {k+1}", box(0, 0, a - 3, 3)))
    sl = kiosk_schlitze(R)
    t.append(Teil("Bodenplatte", achteck(R + 0.5), sl, []))
    t.append(Teil("Sockelstufe", achteck(R + 3.5), [], [list(achteck(R + 1.2).exterior.coords)]))
    t.append(Teil("Kranz", achteck(R + 2).difference(achteck(R - T - 3.5)), sl, []))
    Rv = R + p["vordach"]
    t.append(Teil("Vordach", achteck(Rv), [], [list(achteck(Rv - 1.5).exterior.coords)]))
    zt = 0.0; hp = p["dach"]
    for k in range(8):
        P0 = (Rv * math.cos(math.radians(45 * k)), Rv * math.sin(math.radians(45 * k)), zt)
        P1 = (Rv * math.cos(math.radians(45 * (k + 1))), Rv * math.sin(math.radians(45 * (k + 1))), zt)
        f = flaeche3d(f"Dachflaeche {k+1}", [P0, P1, (0.0, 0.0, zt + hp)], "trapez")
        f._k = k; t.append(f)
    sp = unary_union([box(-0.7, 0, 0.7, 10), Point(0, 4).buffer(1.6, 20), Point(0, 8).buffer(1.1, 20), box(-1.5, -3, 1.5, 0.01)])
    t.append(Teil("Spitze", sp))
    return t

def lay_kiosk(t):
    p = KI; R, H = p["R"], p["H"]; Rv = R + p["vordach"]
    zb = 2 * T
    for q in finde(t, "Sockelstufe"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for q in finde(t, "Bodenplatte"): setze(q, lambda x, y: (x, y, T), (0, 0, 1))
    for q in t:
        if q.name.startswith("Wandfeld"):
            k = int(q.name.split()[-1]) - 1
            P0 = (R * math.cos(math.radians(45 * k)), R * math.sin(math.radians(45 * k)))
            P1 = (R * math.cos(math.radians(45 * (k + 1))), R * math.sin(math.radians(45 * (k + 1))))
            a = math.dist(P0, P1); d = ((P1[0] - P0[0]) / a, (P1[1] - P0[1]) / a); th = math.radians(45 * k + 22.5)
            n = (math.cos(th), math.sin(th), 0)
            setze(q, lambda x, y, P0=P0, d=d: (P0[0] + x * d[0], P0[1] + x * d[1], zb + y), n)
            for z in t:
                if getattr(z, "_feld", None) == k:
                    mx, my = z._off
                    setze(z, lambda x, y, P0=P0, d=d, n=n, mx=mx, my=my: (P0[0] + (x + mx) * d[0] - n[0] * T * 1.05, P0[1] + (x + mx) * d[1] - n[1] * T * 1.05, zb + y + my), n,
                          "fenster" if z.name.startswith("Fenster") else "holz")
            for ab in finde(t, f"Ablage {k+1}"):
                ap = R * math.cos(math.radians(22.5))
                setze(ab, lambda x, y, th=th, k=k: (lambda u, v: (u * math.cos(th) - v * math.sin(th), u * math.sin(th) + v * math.cos(th), zb + mm(1100) - 0.5))(ap + y, x - (2 * R * math.sin(math.radians(22.5)) - 3) / 2), (0, 0, 1))
    zk = zb + H
    for q in finde(t, "Kranz"): setze(q, lambda x, y: (x, y, zk), (0, 0, 1))
    zv = zk + T
    for q in finde(t, "Vordach"): setze(q, lambda x, y: (x, y, zv), (0, 0, 1))
    for q in t:
        if hasattr(q, "_k") and q.name.startswith("Dachflaeche"):
            f = q.pose
            q.pose = lambda x, y, f=f: (lambda P: (P[0], P[1], P[2] + zv + T))(f(x, y))
    for q in finde(t, "Spitze"): setze(q, lambda x, y: (x, 0.0, zv + T + p["dach"] + y))

# ======================= BAHNBETRIEB =======================
def stecker(profil, name, fuss=True, b=6.0):
    """Flaches Profilteil mit Lasche unten (3 mm breit) + Steckfuss."""
    g = unary_union([profil, box(-1.5, -T, 1.5, 0.01)])
    return [Teil(name, g)] + ([steckfuss(f"{name} Fuss", b)] if fuss else [])

def radial(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))

# ---------- Drehscheibe + Ringlokschuppen ----------
DS = dict(durchmesser=mm(23000), tiefe=12.0, staende=3, winkel=7.5, ri=420.0, laenge=mm(22000), hoehe=mm(7000),
          antrieb=True,                       # Schrittmotor-Antrieb unter der Grube
          motor=dict(bez="28BYJ-48 (5 V)", koerper=28.0, hoehe=19.0, versatz=8.0, lochabstand=35.0, loch=4.2,
                     bund=9.0, welle=5.0, abflachung=3.0, ritzel_ab_flansch=6.5),
          ritzel=12, rad=40, modul=1.0,       # Uebersetzung 40:12 -> 6827 Schritte je Buehnenumdrehung
          kugellager=dict(d=3, D=10, B=4, bez="623ZZ"),
          magnet_r=14.0, kabel_r=16.0,
          # Maerklin C-Gleis: Buehne und Abgaenge aus Serien-Gleisstuecken
          cgleis=True,
          gleis_buehne=(188.3, 70.8),         # 24088 Anschlussgleis + 24071 (Boeschung abnehmbar) = 259,1 mm
          gleis_abgang=(70.8, 188.3),         # 24071 ohne Boeschung am Grubenrand + 24188 bis zum Schuppentor
          bettung=40.0, winkel_c=15.0,        # Bettungsbreite; 15 Grad Teilung, damit sich die Bettungen nicht ueberschneiden
          spalt=1.0)                           # Schienenluecke Buehne <-> Abgang

def ds_p():
    """DS mit den abgeleiteten Massen (bei C-Gleis aus den Gleislaengen)."""
    p = dict(DS)
    if p["cgleis"]:
        lb = sum(p["gleis_buehne"])
        p["r_rand"] = lb / 2 + p["spalt"]              # Innenkante Grubenrand = Anfang der Abgangsgleise
        p["durchmesser"] = 2 * (p["r_rand"] + T / 2)   # Mitte der Grubenwand; Wand-Innenseite = r_rand
        p["winkel"] = p["winkel_c"]
        p["ri"] = p["r_rand"] + sum(p["gleis_abgang"])
        p["Lb"], p["Wb"] = lb, p["bettung"] + 4.0
        p["zb"] = p["tiefe"]                    # Belag buendig mit dem Grubenrand -> Schienen gleich hoch
    else:
        p["Lb"], p["Wb"], p["zb"] = p["durchmesser"] - 3.0, 34.0, p["tiefe"] - 2 + T
        p["r_rand"] = p["durchmesser"] / 2 - 0.2
    p["ebene"] = p["tiefe"] + T                 # Anlagenniveau = Oberkante Grubenrand
    # Buehne muss frei drehen: Belag-Enden als Kreisbogen, Haupttraeger so kurz, dass ihre Ecken innerhalb bleiben
    p["r_frei"] = p["r_rand"] - 0.6
    yt = p["Wb"] / 2 - 2 + T
    p["Lt"] = min(p["Lb"], 2 * math.sqrt(p["r_frei"] ** 2 - yt ** 2))
    return p

def ds_mass():
    """Hoehen des Antriebs unter dem Grubenboden (Boden = z 0..T)."""
    p = DS; kl = p["kugellager"]
    ta = TA()
    n_ls = math.ceil(kl["B"] / ta - 0.01)              # Lagen Lagersitz (3 mm)
    z_deckel = -(n_ls + 1) * ta                        # Unterkante Lagerdeckel
    z_rad_o = z_deckel - 0.5; z_rad_u = z_rad_o - G3
    z_mp = z_rad_u - p["motor"]["ritzel_ab_flansch"]   # Oberkante Motorplatte = Motorflansch
    a = (p["ritzel"] + p["rad"]) * p["modul"] / 2     # Achsabstand Rad - Ritzel
    n_k = max(1, round(4.5 / T))                       # Lagen Koenigsstuhl
    return dict(n_ls=n_ls, z_deckel=z_deckel, z_rad_u=z_rad_u, z_mp=z_mp, a=a, n_k=n_k,
                xm=a + p["motor"]["versatz"], wy=22.5, x0=-22.0, x1=a + p["motor"]["versatz"] + 18)

def ds_antrieb_teile():
    p = DS; mo = p["motor"]; g = ds_mass(); t = []
    kl = p["kugellager"]
    for k in range(1, g["n_ls"] + 1):
        t.append(trag(Teil(f"Antrieb - Lagersitz {k}", Point(0, 0).buffer(10, 64), [Point(0, 0).buffer(kl["D"] / 2 - 0.05, 64)])))
    t.append(trag(Teil("Antrieb - Lagerdeckel", Point(0, 0).buffer(10, 64), [Point(0, 0).buffer(3.0, 48)])))
    rad = zahnrad("Antrieb - Zahnrad", p["rad"], p["modul"], 3.0)
    rad.holes.append(Point(-p["magnet_r"], 0).buffer(1.55, 24))           # Magnet 3x2 mm fuer den Nullpunkt
    t.append(rad)
    rz = zahnrad("Antrieb - Ritzel", p["ritzel"], p["modul"], 3.0)
    rz.holes = [Point(0, 0).buffer(mo["welle"] / 2 + 0.05, 32).intersection(box(-mo["abflachung"] / 2 - 0.05, -5, mo["abflachung"] / 2 + 0.05, 5))]
    t.append(rz)
    t.append(Teil("Antrieb - Anlaufscheibe", Point(0, 0).buffer(4.5, 48), [Point(0, 0).buffer(1.5, 24)]))
    # Motorplatte
    a, xm, wy = g["a"], g["xm"], g["wy"]
    mp = box(g["x0"], -wy, g["x1"], wy)
    hl = [Point(a, 0).buffer(mo["bund"] / 2 + 0.3, 48)]
    hl += [Point(xm, s * mo["lochabstand"] / 2).buffer(mo["loch"] / 2, 32) for s in (-1, 1)]
    hl += [box(-p["magnet_r"] - 0.6, -2.0, -p["magnet_r"] + 0.6, 2.0)]   # Schlitz fuer die Beinchen des Hall-Sensors
    t.append(trag(Teil("Antrieb - Motorplatte", mp, hl, [[(xm - 14, 0), (xm + 14, 0)], [(xm, -14), (xm, 14)]])))
    n_s = max(1, int((mo["ritzel_ab_flansch"] - 1.5 - 1.5) // T))
    for k in range(1, n_s + 1):
        t.append(Teil(f"Antrieb - Sensorhalter {k}", box(-4, -4, 4, 4), [box(-0.6, -2.0, 0.6, 2.0)]))
    h = -(g["z_mp"] - TA())
    for k in (1, 2):
        t.append(trag(Teil(f"Antrieb - Wange {k}", box(0, 0, g["x1"] - g["x0"], h), [], [])))
    return t

def lay_ds_antrieb(t):
    p = DS; mo = p["motor"]; g = ds_mass(); kl = p["kugellager"]
    for k in range(1, g["n_ls"] + 1):
        for q in finde(t, f"Antrieb - Lagersitz {k}"): setze(q, lambda x, y, k=k: (x, y, -k * TA()), (0, 0, 1))
    for q in finde(t, "Antrieb - Lagerdeckel"): setze(q, lambda x, y: (x, y, g["z_deckel"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Zahnrad"): setze(q, lambda x, y: (x, y, g["z_rad_u"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Ritzel"): setze(q, lambda x, y: (g["a"] + x, y, g["z_rad_u"]), (0, 0, 1))
    zk = T + g["n_k"] * T
    for q in finde(t, "Antrieb - Anlaufscheibe"): setze(q, lambda x, y: (x, y, zk), (0, 0, 1))
    for q in finde(t, "Antrieb - Motorplatte"): setze(q, lambda x, y: (x, y, g["z_mp"] - TA()), (0, 0, 1))
    for k in range(1, 9):
        for q in finde(t, f"Antrieb - Sensorhalter {k}"): setze(q, lambda x, y, k=k: (-p["magnet_r"] + x, y, g["z_mp"] + (k - 1) * T), (0, 0, 1))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Antrieb - Wange {k}"):
            setze(q, lambda x, y, s=s: (g["x0"] + x, s * (g["wy"] + TA()), g["z_mp"] - TA() + y), (0, s, 0))
    # Kaufteile nur in 3D
    t += drehteile.stab3d("Antrieb - Kugellager 623ZZ", (0, 0, -kl["B"]), (0, 0, 0), kl["D"] / 2)
    zf = g["z_mp"] - TA()
    t += drehteile.stab3d("Antrieb - Schrittmotor 28BYJ-48", (g["xm"], 0, zf - mo["hoehe"]), (g["xm"], 0, zf), mo["koerper"] / 2)
    t += drehteile.stab3d("Antrieb - Motorwelle", (g["a"], 0, g["z_mp"]), (g["a"], 0, g["z_rad_u"] + G3), mo["welle"] / 2)
    n_s = len(finde(t, "Antrieb - Sensorhalter"))
    zs = g["z_mp"] + n_s * T
    t += quader3d("Antrieb - Hallsensor A3144", -p["magnet_r"] - 1.5, -2.0, zs, 3.0, 4.0, 1.5, "metall")


def drehscheibe_rls():
    p = ds_p(); R = p["durchmesser"] / 2; tg = p["tiefe"]
    t = []
    bod = Point(0, 0).buffer(R + 0.5, 128)
    eng = [list(Point(0, 0).buffer(R - 8, 128).exterior.coords), list(Point(0, 0).buffer(R - 9.2, 128).exterior.coords)]
    eng += [[radial(12, a), radial(R - 12, a)] for a in range(0, 360, 30)]
    bl = [Point(0, 0).buffer(3.0 if p["antrieb"] else 1.6, 32)]
    if p["antrieb"]: bl.append(Point(-p["kabel_r"], 0).buffer(2.0, 24))     # Litze zum Buehnengleis
    t.append(Teil("Grube - Boden", bod, bl, eng))
    u = 2 * math.pi * R / 3
    for k in range(3):
        t.append(Teil(f"Grube - Wand {k+1}", box(0, 0, u, tg).segmentize(4.0), [], textur(box(0, 0, u, tg), "naturstein")))
    t.append(Teil("Grube - Rand", Point(0, 0).buffer(R + 8, 128).difference(Point(0, 0).buffer(p["r_rand"], 128)), [],
                  [list(Point(0, 0).buffer(R + 4, 128).exterior.coords)]))
    for k, r in enumerate((10, 7, 4)[:ds_mass()["n_k"]] if p["antrieb"] else (10, 7, 4), 1):
        t.append(Teil(f"Koenigsstuhl {k}", Point(0, 0).buffer(r, 48), [Point(0, 0).buffer(1.6, 24)]))
    Lb, Wb = p["Lb"], p["Wb"]
    Lt = p["Lt"]; ot = (Lb - Lt) / 2
    sl = [box(ot + x, 2, ot + x + 8, 2 + T) for x in tab_pos(Lt)] + [box(ot + x, Wb - 2 - T, ot + x + 8, Wb - 2) for x in tab_pos(Lt)]
    kb = [Point(Lb / 2 - 12, Wb / 2).buffer(1.5, 24)] if p["antrieb"] else []
    belag = box(0, 0, Lb, Wb).intersection(Point(Lb / 2, Wb / 2).buffer(p["r_frei"], 256))
    if p["cgleis"]: belag = unary_union([belag, box(Lb / 2 + 28, Wb - 1, Lb / 2 + 48, Wb + 15)])   # Podest fuers Buehnenhaus neben dem Gleis
    t.append(Teil("Buehne - Belag", belag, sl + kb + [Point(Lb / 2, Wb / 2).buffer(1.6, 24)], [[(x, 6), (x, Wb - 6)] for x in frange(3, Lb - 3, 3)]))
    t += [blechtraeger(f"Buehne - Haupttraeger {k}", Lt, tg - 2) for k in (1, 2)]
    t += gebaeude("Buehnenhaus", 16, 14, 15, 0, "blech", "glatt", [oeffnung(8, 6, 10, 6, "offen")], [oeffnung(8, 6, 10, 6, "offen")],
                  [oeffnung(7, 0, 6, 12, "offen")], [oeffnung(7, 6, 8, 6, "offen")], ueberstand=1)
    # Ringlokschuppen
    n, w, ri, lg, H = p["staende"], p["winkel"], p["ri"], p["laenge"], p["hoehe"]
    ra = ri + lg
    c1, c2 = 2 * ri * math.sin(math.radians(w / 2)), 2 * ra * math.sin(math.radians(w / 2))
    for k in range(n):
        g = box(0, 0, c1, H)
        o = oeffnung(c1 / 2, 0, min(mm(4200), c1 - 7), mm(5200), "holztor", bogen=True)
        s = oeff_shape(o); g = g.difference(s)
        eng = textur(g.difference(s.buffer(1.6)), "klinker") + clip_lines([s.buffer(1.2).exterior], box(0, s.bounds[3] - 10, c1, H))
        tt = Teil(f"Schuppen - Torwand {k+1}", g, [], eng); t.append(tt)
        z = zubehoer(o, s, f"T{k+1}"); minx, miny = z.outer.bounds[:2]; verschiebe(z, -minx, -miny); z.name = f"Schuppen - Tor {k+1}"; z._off = (minx, miny); t.append(z)
        fs = [oeff_shape(oeffnung(c2 * q, mm(2200), mm(1800), mm(3200), bogen=True)) for q in (0.3, 0.7)]
        g2 = box(0, 0, c2, H)
        eng2 = textur(g2.difference(unary_union([f.buffer(1.4) for f in fs])), "klinker")
        t.append(Teil(f"Schuppen - Rueckwand {k+1}", g2, fs, eng2))
        for j, f in enumerate(fs):
            fo = oeffnung(f.centroid.x, f.bounds[1], mm(1800), mm(3200), bogen=True, cols=3, rows=4)
            zz = zubehoer(fo, f, f"R{k+1}{j}"); mx, my = zz.outer.bounds[:2]; verschiebe(zz, -mx, -my)
            zz.name = f"Schuppen - Fensterrahmen R{k+1}.{j}"; zz._off = (mx, my); zz._rw = k; t.append(zz)
    for s_ in (1, 2):
        fs = [oeff_shape(oeffnung(lg * q, mm(2200), mm(1800), mm(3200), bogen=True)) for q in (0.2, 0.4, 0.6, 0.8)]
        g = box(0, 0, lg, H)
        t.append(Teil(f"Schuppen - Seitenwand {s_}", g, fs, textur(g.difference(unary_union([f.buffer(1.4) for f in fs])), "klinker")))
    for j in range(1, n):
        g = box(0, 0, lg, H).difference(unary_union([box(6 + i * (lg - 12) / 4 + 2, 0, 6 + (i + 1) * (lg - 12) / 4 - 2, H - 7) for i in range(4)]))
        t.append(Teil(f"Schuppen - Stuetzenreihe {j}", g))
    angs = [90 - n * w / 2 + j * w for j in range(n + 1)]
    dach = Polygon([radial(ri - 3, a) for a in angs] + [radial(ra + 3, a) for a in angs[::-1]]).buffer(3, join_style=2)
    # Dach je Stand ein Teil (passt so auf die Platte), Stoesse liegen ueber den Stuetzenreihen
    for k in range(n):
        a0 = angs[k] - (5 if k == 0 else 0); a1 = angs[k + 1] + (5 if k == n - 1 else 0)
        keil = Polygon([(0, 0)] + [radial(ra * 2, a0 + (a1 - a0) * i / 16) for i in range(17)])
        t.append(Teil(f"Schuppen - Dach {k+1}", dach.intersection(keil), [], []))
    for k in range(n):
        t += gebaeude(f"Rauchabzug {k+1}", 26, 14, 9, 30, "bretter", "pappe", [], [], [], [], ueberstand=1.5, boden=False)
    if p["antrieb"]: t += ds_antrieb_teile()
    if p["cgleis"]:
        # Feillehre: an die Enden der Buehnengleise legen und die Bettungsecken bis zum Bogen abfeilen
        rf = p["r_frei"]; hb = p["bettung"] / 2 + 2
        lehre = box(rf - 14, -hb, rf, hb).intersection(Point(0, 0).buffer(rf, 512))
        t.append(Teil("Werkzeug - Feillehre Bettung", lehre, [], [[(rf - 14, 0), (rf - 3, 0)], [(rf - 6, 8.25), (rf - 2, 8.25)], [(rf - 6, -8.25), (rf - 2, -8.25)]]))
    return t

def _zwischen(q, x0, x1):
    """Teil in lokaler x-Richtung auf [x0, x1] kuerzen (z. B. Wand zwischen zwei Querwaenden)."""
    k = box(x0, -1e3, x1, 1e4)
    q.outer = q.outer.intersection(k)
    q.holes = [h for h in (h_.intersection(k) for h_ in q.holes) if not h.is_empty]
    q.engrave = [l for l in q.engrave if all(k.contains(Point(p_)) for p_ in l)]

def lay_drehscheibe_rls(t):
    p = ds_p(); R = p["durchmesser"] / 2; tg = p["tiefe"]
    for q in finde(t, "Grube - Boden"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for k in range(3):
        for q in finde(t, f"Grube - Wand {k+1}"):
            setze(q, lambda x, y, k=k: (R * math.cos(2 * math.pi * k / 3 + x / R), R * math.sin(2 * math.pi * k / 3 + x / R), y))
    for q in finde(t, "Grube - Rand"): setze(q, lambda x, y: (x, y, tg), (0, 0, 1))
    for k in (1, 2, 3):
        for q in finde(t, f"Koenigsstuhl {k}"): setze(q, lambda x, y, k=k: (x, y, k * T), (0, 0, 1))
    if p["antrieb"]: lay_ds_antrieb(t)
    Lb, Wb, zb = p["Lb"], p["Wb"], p["zb"]
    for q in finde(t, "Buehne - Belag"): setze(q, lambda x, y: (x - Lb / 2, y - Wb / 2, zb), (0, 0, 1))
    Lt = p["Lt"]
    for q in finde(t, "Buehne - Haupttraeger 1") + finde(t, "Buehne - Haupttraeger 2"):
        if not getattr(q, "_unter_belag", False):            # Traeger enden unter dem Belag
            q.outer = q.outer.intersection(box(-1e3, -1e3, 1e4, q.outer.bounds[3] - T)); q._unter_belag = True
    for q in finde(t, "Buehne - Haupttraeger 1"): setze(q, lambda x, y: (x - Lt / 2, -Wb / 2 + 2, zb + T + y - (tg - 2)), (0, -1, 0))
    for q in finde(t, "Buehne - Haupttraeger 2"): setze(q, lambda x, y: (Lt / 2 - x, Wb / 2 - 2, zb + T + y - (tg - 2)), (0, 1, 0))
    if p["cgleis"]: platziere(gruppe(t, "Buehnenhaus"), 29, Wb / 2, zb + T)
    else: platziere(gruppe(t, "Buehnenhaus"), Lb / 2 - 20, -7, zb + T)
    n, w, ri, lg, H = p["staende"], p["winkel"], p["ri"], p["laenge"], p["hoehe"]; ra = ri + lg
    angs = [90 - n * w / 2 + j * w for j in range(n + 1)]
    for k in range(n):
        a0, a1 = angs[k], angs[k + 1]; am = (a0 + a1) / 2
        nrm = (math.cos(math.radians(am)), math.sin(math.radians(am)), 0)
        for nm, r, sg in (("Torwand", ri, -1), ("Rueckwand", ra, 1)):
            P0, P1 = (radial(r, a1), radial(r, a0)) if sg < 0 else (radial(r, a0), radial(r, a1))
            c = math.dist(P0, P1); d = ((P1[0] - P0[0]) / c, (P1[1] - P0[1]) / c)
            nn = tuple(sg * v for v in nrm)
            for q in finde(t, f"Schuppen - {nm} {k+1}"): setze(q, lambda x, y, P0=P0, d=d: (P0[0] + x * d[0], P0[1] + x * d[1], y), nn)
            if nm == "Torwand":
                for q in finde(t, f"Schuppen - Tor {k+1}"):
                    mx, my = q._off
                    setze(q, lambda x, y, P0=P0, d=d, nn=nn, mx=mx, my=my: (P0[0] + (x + mx) * d[0] - nn[0] * T * 1.05, P0[1] + (x + mx) * d[1] - nn[1] * T * 1.05, y + my), nn)
            else:
                for q in t:
                    if getattr(q, "_rw", None) == k:
                        mx, my = q._off
                        setze(q, lambda x, y, P0=P0, d=d, nn=nn, mx=mx, my=my: (P0[0] + (x + mx) * d[0] - nn[0] * T * 1.05, P0[1] + (x + mx) * d[1] - nn[1] * T * 1.05, y + my), nn, "fenster")
        rm = ri + lg / 2
        cx, cy = radial(rm, am)
        g = gruppe(t, f"Rauchabzug {k+1}")
        platziere(g, -13, -7, 0); platziere(g, cx, cy, H + T, am)
    for s_, a, sg in ((1, angs[0], -1), (2, angs[-1], 1)):
        nn = (-math.sin(math.radians(a)) * -sg, math.cos(math.radians(a)) * -sg, 0)
        nn = (math.sin(math.radians(a)) * (1 if s_ == 1 else -1), -math.cos(math.radians(a)) * (1 if s_ == 1 else -1), 0)
        for q in finde(t, f"Schuppen - Seitenwand {s_}"):
            _zwischen(q, T + 0.05, lg - T - 0.05)               # zwischen Torwand und Rueckwand
            setze(q, lambda x, y, a=a: (*radial(ri + x, a), y), nn)
    for j in range(1, n):
        for q in finde(t, f"Schuppen - Stuetzenreihe {j}"):
            _zwischen(q, T + 0.05, lg - T - 0.05)
            setze(q, lambda x, y, a=angs[j]: (*radial(ri + x, a), y))
    for q in t:
        if q.name.startswith("Schuppen - Dach "): setze(q, lambda x, y: (x, y, H), (0, 0, 1))
    # Ringlokschuppen steht auf Anlagenniveau (Oberkante Grubenrand), die Grube ist eingelassen
    ze = p["ebene"]
    for q in t:
        if q.pose and q.name.startswith(("Schuppen", "Rauchabzug")):
            q.pose = (lambda f: lambda x, y: (lambda P: (P[0], P[1], P[2] + ze))(f(x, y)))(q.pose)

# ---------- Bekohlung ----------
BEK = dict(cx=230.0, cy=21.0, z0=72.0, Sp=100.0, lw=18.0, drehung=180.0)   # Bekohlungskran (Drehachse, Deck, Sockel)

def bekohlung():
    t = []
    L, D, h = 200.0, 42.0, 26.0
    nb = 4
    xs = [L * i / nb for i in range(nb + 1)]
    sl = [box(x, D - 4 - T, x + 8, D - 4) for x in tab_pos(L)]
    for i, x in enumerate(xs):
        xx = min(max(x - T / 2, 2), L - 2 - T)
        sl += [box(xx, 6, xx + T, 14), box(xx, D - 22, xx + T, D - 14)]
    t.append(Teil("Bansen - Bodenplatte", box(0, 0, L, D), sl, [[(x, 1), (x, D - 1)] for x in frange(5, L - 1, 5)]))
    g = unary_union([box(0, 0, L, h)] + [box(x, -T, x + 8, 0.01) for x in tab_pos(L)])
    t.append(Teil("Bansen - Rueckwand", g, [], textur(box(0, 0, L, h), "beton")))
    for i in range(nb + 1):
        g = unary_union([Polygon([(0, 0), (D - 4 - T, 0), (D - 4 - T, h), (10, h * 0.55), (0, h * 0.55)]), box(6, -T, 14, 0.01), box(D - 22, -T, D - 14, 0.01)])
        t.append(Teil(f"Bansen - Trennwand {i+1}", g, [], textur(g, "beton")))
    # Bekohlungskran: Drehwerk (SG90) mit Winde (FS90R) auf einem festen Kransockel, Greifer mit Haftmagnet
    p = BEK; ta = TA(); hk = dw_hoehen(p["z0"])["kasten"]
    t += portal_kasten("Kransockel ", p["Sp"], p["z0"] - ta, hk, p["lw"], pdk_W())
    t += drehwerk("Kran", "greifer")
    t += gebaeude("Kohlenkuebel", 18, 14, 9, 0, "blech", "glatt", [], [], [], [], ueberstand=0.5)
    for q in t:                                           # Stahlscheibe M4 fuer den Haftmagneten in die Mitte der Kohle
        if q.name == "Kohlenkuebel - Dach":
            x0, y0, x1, y1 = q.outer.bounds; c = Point((x0 + x1) / 2, (y0 + y1) / 2)
            q.engrave = textur(q.outer, "naturstein") + [list(c.buffer(4.5, 24).exterior.coords)]
    return t

def lay_bekohlung(t):
    L, D, h = 200.0, 42.0, 26.0
    for q in finde(t, "Bansen - Bodenplatte"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for q in finde(t, "Bansen - Rueckwand"): setze(q, lambda x, y: (L - x, D - 4, T + y), (0, 1, 0))
    xs = [L * i / 4 for i in range(5)]
    for i, x in enumerate(xs):
        xx = min(max(x - T / 2, 2), L - 2 - T)
        for q in finde(t, f"Bansen - Trennwand {i+1}"): setze(q, lambda a, b, xx=xx: (xx, a, T + b))
    p = BEK; ta = TA(); hk = dw_hoehen(p["z0"])["kasten"]
    lay_portal_kasten(t, "Kransockel ", p["Sp"], pdk_W(), p["cx"], p["cy"], 0.0, p["z0"], hk)
    lay_drehwerk(t, "Kran", p["cx"], p["cy"], p["z0"], p["drehung"])
    platziere(gruppe(t, "Kohlenkuebel"), L * 7 / 8 - 9, 8, T)      # im vierten Bansen
    gleis3d(t, "Gleis am Bekohlungskran", [(120.0, 110.0, 0, 1), (340.0, 110.0, 0, 1)])

# ---------- Wasserkran + Schlackegrube ----------
def wasserkran(nr):
    hk = mm(4200)
    prof = unary_union([box(-1.8, 0, 1.8, hk), box(-3, 0, 3, 4), Polygon([(-2.6, hk), (2.6, hk), (1.6, hk + 3), (-1.6, hk + 3)]),
                        box(1.5, hk - 3, 26, hk - 1.2), LineString([(26, hk - 2), (26, hk - 12)]).buffer(1.0),
                        LineString([(1.8, hk - 12), (14, hk - 3)]).buffer(0.6), box(-5, hk - 8, -1.5, hk - 4)])
    eng = [[(-1.2, y), (1.2, y)] for y in (6, 8, hk - 14)]
    return [Teil(f"Wasserkran {nr}", unary_union([prof, box(-1.5, -T, 1.5, 0.01)]), [], eng), steckfuss(f"Wasserkran {nr} Fuss", 8)]

def wasserkran_schlacke():
    t = wasserkran(1) + wasserkran(2)
    Lg, Wi, tg = mm(15000), mm(1435) - 2.0, 10.0
    for nm, l in (("Laengswand 1", Lg), ("Laengswand 2", Lg)):
        t.append(Teil(f"Schlackegrube - {nm}", box(0, 0, l, tg), [], textur(box(0, 0, l, tg), "naturstein")))
    for k in (1, 2):
        t.append(Teil(f"Schlackegrube - Stirnwand {k}", box(0, 0, Wi, tg), [], textur(box(0, 0, Wi, tg), "naturstein")))
    t.append(Teil("Schlackegrube - Boden", box(0, 0, Lg, Wi + 2 * T), [], [[(x, 1), (x, Wi + 2 * T - 1)] for x in frange(10, Lg, 10)]))
    for k in range(1, 6):
        t.append(Teil(f"Schlackegrube - Schienenstuhl {k}", box(0, 0, Wi + 2 * T + 12, 3), [], []))
    t.append(Teil("Schlackewagen", box(0, 0, 18, 9), [], [list(box(1, 1, 17, 8).exterior.coords)]))
    return t

def lay_wasserkran_schlacke(t):
    Lg, Wi, tg = mm(15000), mm(1435) - 2.0, 10.0
    for q in finde(t, "Schlackegrube - Boden"): setze(q, lambda x, y: (x, y, -tg - T), (0, 0, 1))   # unter den Waenden
    for q in finde(t, "Schlackegrube - Laengswand 1"): setze(q, lambda x, y: (x, 0.0, -tg + y), (0, -1, 0))
    for q in finde(t, "Schlackegrube - Laengswand 2"): setze(q, lambda x, y: (Lg - x, Wi + 2 * T, -tg + y), (0, 1, 0))
    for q in finde(t, "Schlackegrube - Stirnwand 1"): setze(q, lambda x, y: (0.0, T + x, -tg + y), (-1, 0, 0))
    for q in finde(t, "Schlackegrube - Stirnwand 2"): setze(q, lambda x, y: (Lg, T + Wi - x, -tg + y), (1, 0, 0))
    for k in range(1, 6):
        xk = Lg * k / 6
        for q in finde(t, f"Schlackegrube - Schienenstuhl {k}"): setze(q, lambda x, y, xk=xk: (xk + y, -6 + x, 0.0), (0, 0, 1))
    for k, x in ((1, 30.0), (2, Lg - 30.0)):
        for q in finde(t, f"Wasserkran {k}"): setze(q, lambda a, b, x=x: (x + a, -30.0, T + b))
        for q in finde(t, f"Wasserkran {k} Fuss"): setze(q, lambda a, b, x=x: (x - 4 + a, -34 + b, 0.0), (0, 0, 1))
    gleis3d(t, "Gleis", [(-30, Wi / 2 + T, 0, 1), (Lg + 30, Wi / 2 + T, 0, 1)])

# ---------- Gueterschuppen ----------
def gueterschuppen():
    L, B, H = mm(20000), mm(9000), mm(4500)
    tore = [oeffnung(L * q, mm(1100), mm(3000), mm(3000), "holztor") for q in (0.2, 0.5, 0.8)]
    t = gebaeude("Gueterschuppen", L, B, H, 20, "bretter", "pappe", tore, tore, [oeffnung(B / 2, mm(1100), mm(1200), mm(1000), cols=2, rows=1)], [],
                 ueberstand=3, boden=False, sockel=mm(1100))
    t += gebaeude("Dienstraum", mm(5000), B, mm(4000), 20, "putz", "pappe", [oeffnung(mm(1500), mm(300), mm(1000), mm(2100), "tuer"),
                  oeffnung(mm(3500), mm(1000), mm(1200), mm(1400), cols=2, rows=3)], [oeffnung(mm(2500), mm(1000), mm(1200), mm(1400), cols=2, rows=3)],
                  [], [oeffnung(B / 2, mm(1000), mm(1200), mm(1400), cols=2, rows=3)], ueberstand=3, sockel=mm(500))
    for s in ("Gleis", "Strasse"):
        t += rampe(f"Rampe {s}", L, mm(9000) / 2 + mm(2500), mm(1100), "naturstein", "bohlen", schraege=0, treppe=(s == "Strasse"))
    vd = mm(2500)
    for s in ("Gleis", "Strasse"):
        p = box(0, 0, L + 2 * 3, vd)
        t.append(Teil(f"Vordach {s}", p, [], textur(p, "pappe")))
        for k in range(1, 6):
            t.append(Teil(f"Vordach {s} Kopfband {k}", Polygon([(0, 0), (vd - 2, 0), (0, -12)]).buffer(0)))
    return t

def lay_gueterschuppen(t):
    L, B, H = mm(20000), mm(9000), mm(4500)
    zr = mm(1100); hb = mm(9000) / 2 + mm(2500)
    platziere(gruppe(t, "Gueterschuppen"), 0, 0, zr)
    platziere(gruppe(t, "Dienstraum"), -mm(5000), 0, 0)
    platziere(gruppe(t, "Rampe Gleis"), 0, -mm(2500), 0)
    platziere(gruppe(t, "Rampe Strasse"), L, B / 2 + hb, 0, 180)    # Front/Treppe zur Strasse
    vd = mm(2500); zv = zr + H - T - 1.2                      # Vordach unter der Dachtraufe
    for s, y0, sg in (("Gleis", -vd, -1), ("Strasse", B, 1)):
        for q in finde(t, f"Vordach {s}"): setze(q, lambda x, y, y0=y0: (x - 3, y0 + y, zv), (0, 0, 1))
        for k in range(1, 6):
            xk = L * k / 6
            for q in finde(t, f"Vordach {s} Kopfband {k}"):
                setze(q, lambda x, y, xk=xk, sg=sg: (xk, (0 if sg < 0 else B) + sg * x, zv + y))

# ---------- Schrankenwaerterhaus + Schranken ----------
def schrankenposten():
    L, B, H = mm(6000), mm(5000), mm(3000)
    t = gebaeude("Schrankenwaerterhaus", L, B, H, 40, "fachwerk", "ziegel",
                 [oeffnung(L * .3, mm(800), mm(1000), mm(1200), cols=2, rows=2), oeffnung(L * .7, 0, mm(1000), mm(2100), "tuer")],
                 [oeffnung(L * .5, mm(800), mm(1000), mm(1200), cols=2, rows=2)],
                 [oeffnung(B / 2, mm(800), mm(1000), mm(1200), cols=2, rows=2)], [oeffnung(B / 2, mm(800), mm(1000), mm(1200), cols=2, rows=2)],
                 ueberstand=3, fw=[mm(500), H], sockel_t="naturstein")
    lb = mm(7500)
    for k in (1, 2):
        g = unary_union([box(0, 0, lb, 1.8), box(-6, -1.2, 0, 3)])
        eng = [[(x, 0.3), (x, 1.5)] for x in frange(4, lb, 4)]
        t.append(Teil(f"Schrankenbaum {k}", g, [], eng))
        beh = box(0, 0, lb - 6, 6).difference(unary_union([box(x, 0.8, x + 1.6, 5.2) for x in frange(1, lb - 8, 2.4)]))
        t.append(Teil(f"Schrankenbehang {k}", beh))
        t += stecker(unary_union([box(-2.5, 0, 2.5, 12), Point(0, 12).buffer(3.5, 24)]), f"Schrankenbock {k}")
        t += stecker(unary_union([box(-0.9, 0, 0.9, mm(2200)), LineString([(-6, mm(2200) - 4), (6, mm(2200) + 4)]).buffer(1.1),
                                  LineString([(-6, mm(2200) + 4), (6, mm(2200) - 4)]).buffer(1.1)]), f"Andreaskreuz {k}")
        t.append(Teil(f"Schrankenbaum {k} Gegengewicht", box(0, 0, 6, 4)))
    return t

def lay_schrankenposten(t):
    L, B = mm(6000), mm(5000); lb = mm(7500)
    platziere(gruppe(t, "Schrankenwaerterhaus"), 0, 0, 0)
    for k, x0, y0, sg in ((1, L + 15, -12.0, 1), (2, L + 15 + lb + 25, 40.0, -1)):
        for q in finde(t, f"Schrankenbock {k}"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + a, y0, T + b))
        for q in finde(t, f"Schrankenbock {k} Fuss"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 - 3 + a, y0 - 3 + b, 0.0), (0, 0, 1))
        for q in finde(t, f"Schrankenbaum {k}"): setze(q, lambda a, b, x0=x0, y0=y0, sg=sg: (x0 + sg * a, y0 + T + 0.3, 12 + T + b))
        for q in finde(t, f"Schrankenbehang {k}"): setze(q, lambda a, b, x0=x0, y0=y0, sg=sg: (x0 + sg * (a + 4), y0 + T + 0.8, 12 + T - 6 + b))
        for q in finde(t, f"Andreaskreuz {k}"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + a, y0 - 8 if y0 < 0 else y0 + 8, T + b))
        for q in finde(t, f"Andreaskreuz {k} Fuss"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 - 3 + a, (y0 - 8 if y0 < 0 else y0 + 8) - 3 + b, 0.0), (0, 0, 1))
    xg = L + 15 + lb / 2 + 12
    gleis3d(t, "Gleis", [(xg, -50, 1, 0), (xg, 80, 1, 0)])

# ---------- Signalbruecke ----------
def signalbruecke():
    L, H, hb, sw = 3 * 77.5 + 40, mm(6500), 14.0, 16.0
    t = [fw_traeger(f"Signalbruecke - Traeger {k}", L, hb) for k in (1, 2)]
    sl = [box(x, 1, x + 8, 1 + T) for x in tab_pos(L)] + [box(x, 15 - T, x + 8, 15) for x in tab_pos(L)]
    t.append(Teil("Signalbruecke - Laufsteg", box(0, 0, L, 16), sl, [[(x, 3), (x, 13)] for x in frange(2, L - 2, 2)]))
    for k in (1, 2):
        t += turm(f"Stuetze {k}", sw, sw, H, "glatt", fachwerk_konisch(rand=1.8, feld=11, stab=1.3))
        t.append(Teil(f"Stuetze {k} - Fussplatte", box(0, 0, sw + 6, sw + 6)))
    for k in range(1, 4):
        sch = unary_union([box(-5, 0, 5, 16), Point(0, 16).buffer(5, 32), box(-1, 16, 1, 24)])
        eng = [list(Point(0, y).buffer(2, 24).exterior.coords) for y in (4, 10, 16)] + [list(box(-4, 0.8, 4, 20).exterior.coords)]
        t.append(Teil(f"Lichtsignal {k}", sch, [], eng))
    return t

def lay_signalbruecke(t):
    L, H, hb, sw = 3 * 77.5 + 40, mm(6500), 14.0, 16.0
    for q in finde(t, "Signalbruecke - Laufsteg"): setze(q, lambda x, y: (x, y, H), (0, 0, 1))
    for q in finde(t, "Signalbruecke - Traeger 1"): setze(q, lambda x, y: (x, 1.0, H + T + y), (0, -1, 0))
    for q in finde(t, "Signalbruecke - Traeger 2"): setze(q, lambda x, y: (L - x, 15.0, H + T + y), (0, 1, 0))
    for k, x0 in ((1, -sw + 2), (2, L - 2)):
        platziere(gruppe(t, f"Stuetze {k}"), x0, 0, 0)
    for k in range(1, 4):
        xk = 20 + (k - 0.5) * 77.5
        for q in finde(t, f"Lichtsignal {k}"): setze(q, lambda x, y, xk=xk: (xk + x, -0.5, H - 24 + y), (0, -1, 0))
        gleis3d(t, f"Gleis {k}", [(xk, -60, 1, 0), (xk, 80, 1, 0)])

# ---------- Prellboecke + Gleissperren ----------
def prellboecke():
    t = []
    for k in (1, 2):
        for s in (1, 2):
            g = Polygon([(0, 0), (22, 0), (22, 3), (8, 13), (3, 13), (0, 10)])
            t.append(Teil(f"Holzprellbock {k} Wange {s}", g, [], [[(x, 0.5), (x, 2.5)] for x in (5, 10, 15, 20)]))
        t.append(Teil(f"Holzprellbock {k} Prellbalken", box(0, 0, 30, 4), [], [[(1, 2), (29, 2)]]))
        for i in range(3): t.append(Teil(f"Holzprellbock {k} Schwelle {i+1}", box(0, 0, 30, 3)))
    for k in (1, 2):
        for s in (1, 2):
            g = unary_union([LineString([(0, 0), (14, 0), (4, 12), (0, 12)]).buffer(0.9, cap_style=2), LineString([(14, 0), (20, 0)]).buffer(0.9)])
            t.append(Teil(f"Stahlprellbock {k} Schiene {s}", g))
        t.append(Teil(f"Stahlprellbock {k} Querhaupt", box(0, 0, 26, 5), [], [[(1, 1), (25, 1)], [(1, 4), (25, 4)]]))
        for s in (1, 2):
            t.append(Teil(f"Stahlprellbock {k} Puffer {s}", Point(0, 0).buffer(2.5, 24), [], [list(Point(0, 0).buffer(1.5, 24).exterior.coords)]))
    for k in (1, 2):
        t.append(Teil(f"Gleissperre {k} Sperrschuh", Polygon([(0, 0), (12, 0), (10, 3), (2, 3)]), [], [[(6, 0.5), (6, 2.5)]]))
        sig = unary_union([box(-0.8, 0, 0.8, 18), Point(0, 21).buffer(3.5, 32)])
        t += stecker(sig, f"Gleissperre {k} Signal")
        t[-2].engrave = [list(Point(0, 21).buffer(2.5, 32).exterior.coords), [(-2.5, 21), (2.5, 21)]]
    return t

def lay_prellboecke(t):
    for k in (1, 2):
        x0 = (k - 1) * 60
        for s, y in ((1, -8.25 - T), (2, 8.25)):
            for q in finde(t, f"Holzprellbock {k} Wange {s}"): setze(q, lambda a, b, y=y, x0=x0: (x0 + a, y, b))
        for q in finde(t, f"Holzprellbock {k} Prellbalken"): setze(q, lambda a, b, x0=x0: (x0, a - 15, 9 + b), (-1, 0, 0))
        for i in range(3):
            for q in finde(t, f"Holzprellbock {k} Schwelle {i+1}"): setze(q, lambda a, b, i=i, x0=x0: (x0 + 6 + i * 5 + b, a - 15, 0.0), (0, 0, 1))
        gleis3d(t, f"Gleis H{k}", [(x0 - 40, 0, 0, 1), (x0 + 20, 0, 0, 1)])
        x1 = 160 + (k - 1) * 60
        for s, y in ((1, -8.25 - 0.5), (2, 8.25 - 0.5)):
            for q in finde(t, f"Stahlprellbock {k} Schiene {s}"): setze(q, lambda a, b, y=y, x1=x1: (x1 + a, y, b))
        for q in finde(t, f"Stahlprellbock {k} Querhaupt"): setze(q, lambda a, b, x1=x1: (x1, a - 13, 8 + b), (-1, 0, 0))
        for s, y in ((1, -8.25), (2, 8.25)):
            for q in finde(t, f"Stahlprellbock {k} Puffer {s}"): setze(q, lambda a, b, y=y, x1=x1: (x1 - 1.5, y + a, 10.5 + b), (-1, 0, 0))
        gleis3d(t, f"Gleis S{k}", [(x1 - 40, 0, 0, 1), (x1 + 20, 0, 0, 1)])
    for k in (1, 2):
        x2 = 300 + (k - 1) * 40
        for q in finde(t, f"Gleissperre {k} Sperrschuh"): setze(q, lambda a, b, x2=x2: (x2 + a, -8.25, b), (0, -1, 0))
        for q in finde(t, f"Gleissperre {k} Signal"): setze(q, lambda a, b, x2=x2: (x2 + a, -20.0, T + b), (0, -1, 0))
        for q in finde(t, f"Gleissperre {k} Signal Fuss"): setze(q, lambda a, b, x2=x2: (x2 - 3 + a, -23 + b, 0.0), (0, 0, 1))
        gleis3d(t, f"Gleis G{k}", [(x2 - 15, 0, 0, 1), (x2 + 25, 0, 0, 1)])

# ---------- Oberleitungsmasten + Quertragwerk ----------
def gittermast_profil(hm, wu, wo):
    p = Polygon([(-wu / 2, 0), (wu / 2, 0), (wo / 2, hm), (-wo / 2, hm)])
    d = (wu - wo) / 2
    lo = fachwerk_konisch(rand=1.3, feld=7, stab=0.9)(wu + 2 * T, wo + 2 * T, hm)
    lo = [affinity.translate(h_, -(wu + 2 * T) / 2, 0) for h_ in lo]
    return p.difference(unary_union(lo)) if lo else p

def oberleitung():
    t = []
    hm = mm(8500)
    for k in range(1, 7):
        prof = unary_union([gittermast_profil(hm, 7, 4), LineString([(0, hm - 8), (24, hm - 8)]).buffer(0.7),
                            LineString([(0, hm - 2), (24, hm - 8)]).buffer(0.6), LineString([(22, hm - 8), (22, hm - 13)]).buffer(0.6)])
        t += stecker(prof, f"Mast {k}")
    hq = mm(10500)
    for k in (1, 2):
        t += stecker(gittermast_profil(hq, 10, 5), f"Quertragwerk Mast {k}", b=10)
    t.append(fw_traeger("Quertragwerk Joch", 3 * 77.5 + 30, 10, gurt=1.5, stab=1.1, end=2))
    t[-1].outer = box(0, 0, 3 * 77.5 + 30, 10)
    for k in range(1, 4):
        t.append(Teil(f"Quertragwerk Haenger {k}", unary_union([box(-0.6, 0, 0.6, 14), box(-4, 0, 4, 1.2)])))
    return t

def lay_oberleitung(t):
    hm = mm(8500); hq = mm(10500)
    for k in range(1, 7):
        x = -120 + (k - 1) * 60
        for q in finde(t, f"Mast {k}"): setze(q, lambda a, b, x=x: (x, -30 - a, T + b))
        for q in finde(t, f"Mast {k} Fuss"): setze(q, lambda a, b, x=x: (x - 3 + a, -33 + b, 0.0), (0, 0, 1))
    gleis3d(t, "Gleis A", [(-150, 0, 0, 1), (200, 0, 0, 1)])
    Lj = 3 * 77.5 + 30
    for k, y in ((1, 120.0), (2, 120 + Lj - 10)):
        for q in finde(t, f"Quertragwerk Mast {k}"): setze(q, lambda a, b, y=y: (300.0, y + a, T + b))
        for q in finde(t, f"Quertragwerk Mast {k} Fuss"): setze(q, lambda a, b, y=y: (295 + a, y - 5 + b, 0.0), (0, 0, 1))
    for q in finde(t, "Quertragwerk Joch"): setze(q, lambda a, b: (300.0, 115 + a, T + hq - 10 + b), (-1, 0, 0))
    for k in range(1, 4):
        yk = 120 + 15 + (k - 0.5) * 77.5
        for q in finde(t, f"Quertragwerk Haenger {k}"): setze(q, lambda a, b, yk=yk: (300.0, yk + a, T + hq - 24 + b), (-1, 0, 0))
        gleis3d(t, f"Gleis Q{k}", [(250, yk, 0, 1), (350, yk, 0, 1)])

# ---------- Lokleitung / Bw-Betriebsgebaeude ----------
def lokleitung():
    L, B, H = mm(16000), mm(8000), mm(7000)
    eg, og = mm(900), mm(4200)
    fen = lambda l: reihe(l, 6, eg, mm(1200), mm(1800), bogen=True, cols=2, rows=3) + reihe(l, 6, og, mm(1200), mm(1600), bogen=True, cols=2, rows=3)
    fa = fen(L); fa[2] = oeffnung(fa[2]["x"], 0, mm(1400), mm(2700), "tuer", bogen=True)
    t = gebaeude("Lokleitung", L, B, H, 30, "klinker", "ziegel", fa, fen(L),
                 reihe(B, 2, eg, mm(1200), mm(1800), bogen=True, cols=2, rows=3) + reihe(B, 2, og, mm(1200), mm(1600), bogen=True, cols=2, rows=3),
                 reihe(B, 2, eg, mm(1200), mm(1800), bogen=True, cols=2, rows=3) + reihe(B, 2, og, mm(1200), mm(1600), bogen=True, cols=2, rows=3),
                 ueberstand=3, sockel=mm(700), linien=(mm(3700),))
    t += gebaeude("Werkstatt Bw", mm(10000), mm(8000), mm(5000), 15, "klinker", "pappe",
                  [oeffnung(mm(5000), 0, mm(3500), mm(4000), "holztor", bogen=True)], reihe(mm(10000), 3, mm(1500), mm(1800), mm(2500), bogen=True, cols=3, rows=3),
                  [], [oeffnung(mm(4000), mm(1500), mm(1800), mm(2500), bogen=True, cols=3, rows=3)], ueberstand=3, sockel=mm(700))
    return t

def lay_lokleitung(t):
    platziere(gruppe(t, "Werkstatt Bw"), mm(16000), 0, 0)

# ======================= INDUSTRIE =======================
def mantel(name, r, h, teile=1, **kw):
    """Zylindermantel aus Biegeholz, bei Bedarf in Teile gesplittet (Umfang je Teil)."""
    u = 2 * math.pi * r / teile
    return [biege_rechteck(f"{name} Mantel {k+1}" if teile > 1 else f"{name} Mantel", u, h, **kw) for k in range(teile)]

def ringspant(name, r, breite=8.0):
    return Teil(name, Point(0, 0).buffer(r, 96).difference(Point(0, 0).buffer(r - breite, 96)))

def lattice_strip(name, L, b, tab=True):
    """Flacher Gitterstab (Saeule) mit Diagonalen, unten Lasche."""
    g = box(-b / 2, 0, b / 2, L)
    inner = box(-b / 2 + 1.3, 1.5, b / 2 - 1.3, L - 1.5)
    n = max(2, round(L / (b * 1.6)))
    ys = [1.5 + (L - 3) * i / n for i in range(n + 1)]
    diags = [LineString([(-b / 2 + 1.3, ys[i]), (b / 2 - 1.3, ys[i + 1])] if i % 2 == 0 else [(b / 2 - 1.3, ys[i]), (-b / 2 + 1.3, ys[i + 1])]).buffer(0.55) for i in range(n)]
    holes = [h_ for h_ in geoms(inner.difference(unary_union(diags))) if h_.area > 0.8]
    if b < 4 * 1.3 + 1: holes = []
    if tab: g = unary_union([g, box(-1.5, -T, 1.5, 0.01)])
    return Teil(name, g, holes)

def ring_schlitze(r, n, tab=3.0, w0=0.0):
    """Schlitze (radial ausgerichtet) im Kreis r fuer n Laschen."""
    out = []
    for k in range(n):
        a = w0 + 360 * k / n
        s = box(-tab / 2, -T / 2, tab / 2, T / 2)
        out.append(affinity.translate(affinity.rotate(s, a, origin=(0, 0)), *radial(r, a)))
    return out

# ---------- Gasometer ----------
GA = dict(r=mm(10000), h=mm(18000), gr=mm(20000), saeulen=8)
def gasometer():
    p = GA; r, h, hg = p["r"], p["h"], p["gr"]; n = p["saeulen"]
    t = mantel("Gasbehaelter", r, h, teile=2)
    for m_ in t:
        for y in frange(18, h - 5, 18): m_.engrave.append([(0, y), (m_.outer.bounds[2], y)])
    t.append(biege_kegel("Gasbehaelter Kuppel ", r, 18, 16, teile=1))
    for nm in ("unten", "mitte", "oben"):
        t.append(ringspant(f"Gasbehaelter - Spant {nm}", r - 1.5, 10))
    t.append(scheibe("Gasbehaelter - Deckel", 18.5))
    rs = r + 10
    t.append(Teil("Geruest - Grundring", Point(0, 0).buffer(rs + 8, 128).difference(Point(0, 0).buffer(r + 1, 128)), ring_schlitze(rs, n, 3.0, 22.5)))
    for k in range(1, 3):
        t.append(Teil(f"Geruest - Laufring {k}", Point(0, 0).buffer(rs + 8, 128).difference(Point(0, 0).buffer(r + 1, 128)),
                      ring_schlitze(rs, n, 3.0, 22.5), [list(Point(0, 0).buffer(rs + 7, 128).exterior.coords)]))
    for k in range(n):
        st = lattice_strip(f"Geruest - Saeule {k+1}", hg, 9)
        for y in (hg * 0.5, hg - 0.5):
            st.outer = st.outer.difference(box(-1.5, y - T, 1.5, y))
        t.append(st)
    return t

def lay_gasometer(t):
    p = GA; r, h, hg, n = p["r"], p["h"], p["gr"], p["saeulen"]; rs = r + 10
    t += zylinder3d("Behaelter", 0, 0, T, r, r, h, n=36, deckel=False)
    t += zylinder3d("Kuppel", 0, 0, T + h, r, 18, 16, n=36)
    for q in finde(t, "Geruest - Grundring"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for k, z in ((1, hg * 0.5), (2, hg)):
        for q in finde(t, f"Geruest - Laufring {k}"): setze(q, lambda x, y, z=z: (x, y, z), (0, 0, 1))
    for k in range(n):
        a = 22.5 + 360 * k / n
        for q in finde(t, f"Geruest - Saeule {k+1}"):
            setze(q, lambda x, y, a=a: (*radial(rs + x, a), T + y), (math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90)), 0))

# ---------- Kuehlturm ----------
KT = dict(r_fuss=100.0, r_taille=65.0, r_kopf=72.0, h_unten=210.0, h_oben=85.0, stuetzen=24)
def kuehlturm():
    p = KT; t = []
    t.append(biege_kegel("Kuehlturm unten Mantel 1", p["r_fuss"], p["r_taille"], p["h_unten"], teile=2))
    t.append(biege_kegel("Kuehlturm unten Mantel 2", p["r_fuss"], p["r_taille"], p["h_unten"], teile=2))
    t.append(biege_kegel("Kuehlturm oben Mantel 1", p["r_kopf"], p["r_taille"], p["h_oben"], teile=2))
    t.append(biege_kegel("Kuehlturm oben Mantel 2", p["r_kopf"], p["r_taille"], p["h_oben"], teile=2))
    for nm, r in (("Fuss", p["r_fuss"]), ("Mitte", (p["r_fuss"] + p["r_taille"]) / 2), ("Taille", p["r_taille"]), ("Kopf", p["r_kopf"])):
        t.append(ringspant(f"Kuehlturm - Spant {nm}", r - 1.5, 9))
    rf = p["r_fuss"]
    t.append(Teil("Kuehlturm - Fundamentring", Point(0, 0).buffer(rf + 12, 128).difference(Point(0, 0).buffer(rf - 14, 128)),
                  ring_schlitze(rf - 4, p["stuetzen"], 3.0), [list(Point(0, 0).buffer(rf + 10, 128).exterior.coords)]))
    for k in range(p["stuetzen"]):
        g = unary_union([Polygon([(-1, 0), (1, 0), (7, 14), (5, 14)]), Polygon([(-1, 0), (1, 0), (-5, 14), (-7, 14)]), box(-1.5, -T, 1.5, 0.01)])
        t.append(Teil(f"Kuehlturm - V-Stuetze {k+1}", g))
    return t

def lay_kuehlturm(t):
    p = KT; z0 = T + 14
    t += zylinder3d("KT unten", 0, 0, z0, p["r_fuss"], p["r_taille"], p["h_unten"], n=40, deckel=False)
    t += zylinder3d("KT oben", 0, 0, z0 + p["h_unten"], p["r_taille"], p["r_kopf"], p["h_oben"], n=40, deckel=False)
    for q in finde(t, "Kuehlturm - Fundamentring"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for k in range(p["stuetzen"]):
        a = 360 * k / p["stuetzen"]
        for q in finde(t, f"Kuehlturm - V-Stuetze {k+1}"):
            setze(q, lambda x, y, a=a: (lambda P: (P[0] + x * math.cos(math.radians(a + 90)), P[1] + x * math.sin(math.radians(a + 90)), T + y))(radial(p["r_fuss"] - 4, a)))

# ---------- Zeche ----------
def seilscheibe_sp(name, r):
    s = unary_union([Point(0, 0).buffer(r, 64).difference(Point(0, 0).buffer(r - 2.2, 64)), Point(0, 0).buffer(3, 24)] +
                    [LineString([(0, 0), radial(r - 1, a)]).buffer(0.6) for a in range(0, 360, 30)])
    return Teil(name, s, [Point(0, 0).buffer(1.1, 16)], [])

def zeche():
    tw, th = 40.0, mm(22000)
    t = turm("Foerdergeruest", tw, tw * 0.8, th, "glatt", fachwerk_konisch(rand=2.2, feld=16, stab=1.6))
    t.append(Teil("Foerdergeruest - Seilscheibenbuehne", box(0, 0, tw + 14, tw + 14), [], [list(box(1, 1, tw + 13, tw + 13).exterior.coords)]))
    sl = math.hypot(110, th - 10)
    for k in (1, 2):
        t.append(fw_traeger(f"Strebe {k}", sl, 12, gurt=2, stab=1.4, end=2)); t[-1].outer = box(0, 0, sl, 12)
    for k in (1, 2):
        t.append(seilscheibe_sp(f"Seilscheibe {k}", 14))
    for k in (1, 2):
        t.append(Teil(f"Seilscheibe {k} Lagerbock", Polygon([(0, 0), (10, 0), (8, 18), (2, 18)]), [Point(5, 14).buffer(1.1, 16)]))
    t += gebaeude("Schachthalle", mm(16000), mm(11000), mm(9000), 25, "klinker", "pappe",
                  reihe(mm(16000), 4, mm(1500), mm(2000), mm(4500), bogen=True, cols=2, rows=5),
                  reihe(mm(16000), 4, mm(1500), mm(2000), mm(4500), bogen=True, cols=2, rows=5),
                  [oeffnung(mm(5500), 0, mm(3500), mm(4000), "holztor", bogen=True)], [], ueberstand=3, sockel=mm(800))
    t += gebaeude("Foerdermaschinenhaus", mm(14000), mm(10000), mm(10000), 25, "klinker", "pappe",
                  reihe(mm(14000), 3, mm(2000), mm(2600), mm(6000), bogen=True, cols=3, rows=6), reihe(mm(14000), 3, mm(2000), mm(2600), mm(6000), bogen=True, cols=3, rows=6),
                  [oeffnung(mm(5000), mm(2000), mm(3000), mm(6000), bogen=True, cols=3, rows=6)], [oeffnung(mm(5000), 0, mm(2500), mm(3500), "tuer", bogen=True)],
                  ueberstand=3, sockel=mm(800))
    return t

def lay_zeche(t):
    tw, th = 40.0, mm(22000); Ls, Bs = mm(16000), mm(11000)
    tx, ty = Ls + 5, (Bs - tw) / 2
    platziere(gruppe(t, "Foerdergeruest"), tx, ty, 0)
    for q in finde(t, "Foerdergeruest - Seilscheibenbuehne"): setze(q, lambda x, y: (tx - 7 + x, ty - 7 + y, th), (0, 0, 1))
    sl = math.hypot(110, th - 10); ca, sa = 110 / sl, (th - 10) / sl
    for k, y in ((1, ty + 4), (2, ty + tw - 4 - T)):
        for q in finde(t, f"Strebe {k}"): setze(q, lambda x, yy, y=y: (tx + tw + 110 - x * ca, y, x * sa + yy))
    for k, y in ((1, ty + 10), (2, ty + tw - 10)):
        for q in finde(t, f"Seilscheibe {k}"): setze(q, lambda x, yy, y=y: (tx + tw / 2 + x, y, th + T + 16 + yy - 2))
        dw = max([dicke(q_) for q_ in finde(t, f"Seilscheibe {k}")] + [T])
        for q in finde(t, f"Seilscheibe {k} Lagerbock"):
            off = (dw + dicke(q)) / 2 + 0.3                      # neben der Scheibe, nicht in ihr
            setze(q, lambda x, yy, y=y, off=off: (tx + tw / 2 - 5 + x, y + off, th + T + yy))
    platziere(gruppe(t, "Foerdermaschinenhaus"), tx + tw + 150, ty - 40, 0)
    for k, y in ((1, ty + 10), (2, ty + tw - 10)):
        t.append(seil(f"Foerderseil {k}", (tx + tw / 2 + 14, y, th + T + 14), (tx + tw + 150, y, 70)))

# ---------- Ziegelei ----------
def ziegelei():
    L, B, H = mm(26000), mm(10000), mm(3500)
    tueren = reihe(L, 9, 0, mm(1300), mm(2000), art="offen", bogen=True)
    t = gebaeude("Ringofen", L, B, H, 20, "klinker", "pappe", tueren, tueren,
                 [oeffnung(B / 2, 0, mm(1300), mm(2000), "offen", bogen=True)], [oeffnung(B / 2, 0, mm(1300), mm(2000), "offen", bogen=True)],
                 ueberstand=mm(1500), sockel=None)
    # Schornstein geht durch den First: Aussparung in beiden Dachflaechen
    u, a = mm(1500), math.radians(20); ca = math.cos(a)
    x0, x1 = L / 2 - mm(1300) - 0.3, L / 2 + mm(1300) + 0.3; y0, y1 = B / 2 - mm(1300) - 0.3, B / 2 + mm(1300) + 0.3
    for q in t:
        if q.name == "Ringofen - Dach A":
            q.outer = q.outer.difference(box(x0 + u, y0 / ca + u, x1 + u, y1 / ca + u))
        elif q.name == "Ringofen - Dach B":
            q.outer = q.outer.difference(box(L + u - x1, (B - y1) / ca + u, L + u - x0, (B - y0) / ca + u))
        if q.name in ("Ringofen - Dach A", "Ringofen - Dach B"):
            q.engrave = [l for l in q.engrave if all(q.outer.buffer(0.05).contains(Point(p_)) for p_ in l)]
    t += turm("Ziegelei Schornstein", mm(2600), mm(1700), mm(28000), "klinker")
    t.append(Teil("Ziegelei Schornstein - Fussplatte", box(0, 0, mm(2600) + 6, mm(2600) + 6)))
    Ls, Bs, Hs = mm(26000), mm(7000), mm(4500)
    lam = lambda l: [oeffnung(x, mm(600), 1.4, Hs - mm(600) - 4, "offen") for x in frange(5, l - 5, 3.2)]
    t += gebaeude("Trockenschuppen", Ls, Bs, Hs, 30, "bretter", "pappe", lam(Ls), lam(Ls), [], [], ueberstand=4, boden=True, sockel=mm(600))
    return t

def lay_ziegelei(t):
    L, B = mm(26000), mm(10000)
    platziere(gruppe(t, "Ziegelei Schornstein"), L / 2 - mm(1300), B / 2 - mm(1300), mm(3500) + 2)
    platziere(gruppe(t, "Trockenschuppen"), 0, B + 40, 0)

# ---------- Brauerei ----------
def brauerei():
    L, B, H = mm(16000), mm(12000), mm(13000)
    ys = [mm(1000), mm(5200), mm(9200)]
    fa = [oeffnung(L * q, y, mm(1600), mm(3000), bogen=True, cols=2, rows=4) for y in ys for q in (.15, .38, .62, .85)]
    t = gebaeude("Sudhaus", L, B, H, 30, "klinker", "ziegel", fa, fa,
                 [oeffnung(B / 2, 0, mm(3000), mm(3800), "holztor", bogen=True)] + [oeffnung(B * q, y, mm(1600), mm(3000), bogen=True, cols=2, rows=4) for y in ys[1:] for q in (.3, .7)],
                 [oeffnung(B * q, y, mm(1600), mm(3000), bogen=True, cols=2, rows=4) for y in ys for q in (.3, .7)],
                 ueberstand=3, sockel=mm(900), linien=(mm(4600), mm(8600)))
    wu, ht = mm(6000), mm(20000)
    def tf(wu_, wo_, hh):
        return [oeff_shape(oeffnung(wu_ / 2, y, mm(1200), mm(2200), bogen=True)) for y in (mm(5000), mm(10000), mm(14500))] + \
               [box(wu_ / 2 - d - 1.2, hh - mm(2500), wu_ / 2 - d + 1.2, hh - 4) for d in (-mm(1800), 0, mm(1800))]
    t += turm("Darrturm", wu, wu, ht, "klinker", tf)
    t.append(Teil("Darrturm - Kopfplatte", box(0, 0, wu, wu)))
    t += pyramide("Darrhaube", wu, wu, ht, mm(5000), 4.0)
    t += gebaeude("Gaerkeller", mm(24000), mm(10000), mm(5000), 20, "klinker", "pappe",
                  reihe(mm(24000), 8, mm(1500), mm(1000), mm(1800), bogen=True, cols=1, rows=2), reihe(mm(24000), 8, mm(1500), mm(1000), mm(1800), bogen=True, cols=1, rows=2),
                  [oeffnung(mm(5000), 0, mm(3000), mm(3500), "holztor", bogen=True)], [], ueberstand=3, sockel=mm(700))
    t += turm("Brauerei Schornstein", mm(2200), mm(1500), mm(25000), "klinker")
    for k in range(1, 7):
        t.append(Teil(f"Bierfass {k} Boden", Point(0, 0).buffer(4, 24)))
    return t

def lay_brauerei(t):
    L, B = mm(16000), mm(12000); wu = mm(6000)
    platziere(gruppe(t, "Darrturm") + gruppe(t, "Darrhaube"), L, -wu / 2 + 10, 0)       # vor dem Giebel B
    for q in finde(t, "Darrturm - Kopfplatte"): setze(q, lambda x, y: (L + x, -wu / 2 + 10 + y, mm(20000)), (0, 0, 1))
    platziere(gruppe(t, "Gaerkeller"), 0, B + 30, 0)
    platziere(gruppe(t, "Brauerei Schornstein"), -40, B / 2, 0)

# ---------- Hafen: Kaimauer, Speicher, Hafenkran ----------
def hk_p():                                             # Hafenkran: Portaldrehkran auf der Kaimauer
    return dict(PDK, bahn=280.0, pos=190.0, drehung=-70.0)
HK_Y = 68.0                                             # Mitte zwischen den Kranschienen (Kaikante y = 0)
HK_TIEFE = 140.0                                        # Tiefe der Kaiabdeckung

def hafen():
    t = []
    Lk, hk = 300.0, 30.0
    g = box(0, 0, Lk, hk)
    eng = textur(g, "naturstein") + [[(0, hk - 3), (Lk, hk - 3)]]
    for x in frange(40, Lk - 20, 80):
        eng += [[(x, 2), (x, hk - 4)], [(x + 4, 2), (x + 4, hk - 4)]] + [[(x, y), (x + 4, y)] for y in frange(4, hk - 4, 3)]
    t.append(Teil("Kaimauer - Front", g, [], eng))
    t.append(Teil("Kaimauer - Abdeckung", box(0, 0, Lk, HK_TIEFE), [], [[(0, 4), (Lk, 4)]] + [[(x, 4), (x, HK_TIEFE)] for x in frange(20, Lk, 20)]))
    for k in range(1, 4):
        t.append(Teil(f"Kaimauer - Rippe {k}", box(0, 0, 56, hk - T)))
    for k in range(1, 6):
        for i, r in enumerate((2.6, 2.0, 2.8), 1):
            t.append(Teil(f"Poller {k} Scheibe {i}", Point(0, 0).buffer(r, 24)))
    L, B, H = mm(22000), mm(14000), mm(16000)
    ys = [mm(1000), mm(4800), mm(8600), mm(12400)]
    sa = [oeffnung(L * q, y, mm(1200), mm(1800), bogen=True, cols=2, rows=3) for y in ys for q in (.12, .3, .7, .88)] + \
         [oeffnung(L * .5, y, mm(2400), mm(2800), "holztor") for y in ys]
    t += gebaeude("Speicher", L, B, H, 45, "klinker", "ziegel", sa, sa,
                  [oeffnung(B * q, y, mm(1200), mm(1800), bogen=True, cols=2, rows=3) for y in ys for q in (.3, .7)],
                  [oeffnung(B * q, y, mm(1200), mm(1800), bogen=True, cols=2, rows=3) for y in ys for q in (.3, .7)],
                  ueberstand=3, sockel=mm(900), linien=(mm(4300), mm(8100), mm(11900)))
    t.append(Teil("Speicher - Windenausleger", unary_union([box(0, 0, 24, 2.2), LineString([(0, -10), (20, 1)]).buffer(0.8), box(0, -11, 2, 2.2)])))
    t += portaldrehkran(hk_p(), "Hafenkran ", last="magnet")   # fahrbarer Portaldrehkran mit Lasthebemagnet
    return t

def lay_hafen(t):
    Lk, hk = 300.0, 30.0
    for q in finde(t, "Kaimauer - Front"): setze(q, lambda x, y: (x, 0.0, -hk + y), (0, -1, 0))
    for q in finde(t, "Kaimauer - Abdeckung"): setze(q, lambda x, y: (x, y - 4, 0.0), (0, 0, 1))
    for k in range(1, 6):
        xk = 30 + (k - 1) * 60
        for i, z in ((1, 0), (2, T), (3, 2 * T)):
            for q in finde(t, f"Poller {k} Scheibe {i}"): setze(q, lambda x, y, xk=xk, z=z: (xk + x, 5 + y, T + z), (0, 0, 1))
    ys = HK_Y + PDK["R"] + 2.5 + TA() + 12                 # Speicher hinter dem Kranportal
    platziere(gruppe(t, "Speicher"), 40, ys, T)
    for q in finde(t, "Speicher - Windenausleger"): setze(q, lambda x, y: (40 + mm(11000), ys - x, T + mm(15500) + y))
    lay_portaldrehkran(t, hk_p(), "Hafenkran ", 10.0, HK_Y, T)

# ---------- Tanklager ----------
TL = dict(r=mm(4500), h=mm(8000), anzahl=3)
def tanklager():
    p = TL; r, h = p["r"], p["h"]; t = []
    for k in range(1, p["anzahl"] + 1):
        t += mantel(f"Tank {k}", r, h)
        t[-1].engrave = [[(0, y), (2 * math.pi * r, y)] for y in frange(h / 5, h - 1, h / 5)]
        t.append(biege_kegel(f"Tank {k} Kuppel ", r, 6, 7))
        for nm in ("unten", "oben"): t.append(scheibe(f"Tank {k} - Spant {nm}", r - 1.5, 0))
        t.append(scheibe(f"Tank {k} - Deckel", 6.5))
        t.append(Teil(f"Tank {k} - Leiter", box(0, 0, 4, h + 2).difference(unary_union([box(0.8, y, 3.2, y + 1.2) for y in frange(1.5, h, 2.6)]))))
    W = 2 * p["anzahl"] * (r + 8)
    for nm, l in (("Auffangwanne vorn", W), ("Auffangwanne hinten", W), ("Auffangwanne links", 2 * r + 20), ("Auffangwanne rechts", 2 * r + 20)):
        t.append(Teil(nm, box(0, 0, l, 8), [], textur(box(0, 0, l, 8), "beton")))
    Lb, Hb = 120.0, mm(5000)
    t += [fw_traeger(f"Fuellbruecke Traeger {k}", Lb, 9, gurt=1.5, stab=1.1, end=2) for k in (1, 2)]
    t.append(Teil("Fuellbruecke Laufsteg", box(0, 0, Lb, 14), [box(x, 1, x + 8, 1 + T) for x in tab_pos(Lb)] + [box(x, 13 - T, x + 8, 13) for x in tab_pos(Lb)]))
    t += turm("Fuellbruecke Turm", 14, 14, Hb, "glatt", fachwerk_konisch(rand=1.6, feld=10, stab=1.2))
    for k in range(1, 4):
        t.append(Teil(f"Fuellarm {k}", unary_union([box(0, 0, 18, 1.6), box(16.4, -10, 18, 1.6), LineString([(0, 0), (10, -6)]).buffer(0.6)])))
    t += gebaeude("Pumpenhaus", mm(5000), mm(4000), mm(3200), 0, "klinker", "pappe", [oeffnung(mm(2500), 0, mm(1100), mm(2100), "tuer")],
                  [oeffnung(mm(2500), mm(1000), mm(1200), mm(1000), cols=2, rows=1)], [], [], ueberstand=2)
    return t

def lay_tanklager(t):
    p = TL; r, h, n = p["r"], p["h"], p["anzahl"]
    W = 2 * n * (r + 8)
    for k in range(1, n + 1):
        cx, cy = (2 * k - 1) * (r + 8), r + 10
        t += zylinder3d(f"Tank {k}", cx, cy, 0, r, r, h, n=28, deckel=False)
        t += zylinder3d(f"Tank {k} Kuppel", cx, cy, h, r, 6, 7, n=28)
        for q in finde(t, f"Tank {k} - Leiter"): setze(q, lambda x, y, cx=cx, cy=cy: (cx - 2 + x, cy - r - 0.5, y), (0, -1, 0))
    for nm, f, nn in (("Auffangwanne vorn", lambda x, y: (x, -2.0, y), (0, -1, 0)), ("Auffangwanne hinten", lambda x, y: (W - x, 2 * r + 22, y), (0, 1, 0)),
                      ("Auffangwanne links", lambda x, y: (0.0, 2 * r + 22 - x, y), (-1, 0, 0)), ("Auffangwanne rechts", lambda x, y: (W, -2 + x, y), (1, 0, 0))):
        for q in finde(t, nm): setze(q, f, nn)
    Lb, Hb = 120.0, mm(5000); x0, y0 = W + 40, 0.0
    platziere(gruppe(t, "Fuellbruecke Turm"), x0, y0 + 60, 0)
    for q in finde(t, "Fuellbruecke Laufsteg"): setze(q, lambda x, y: (x0 + y, y0 + 60 - x + 14, Hb), (0, 0, 1))
    for k, xx in ((1, x0 + 1), (2, x0 + 13 - T)):
        for q in finde(t, f"Fuellbruecke Traeger {k}"): setze(q, lambda x, y, xx=xx: (xx, y0 + 74 - x, Hb + T + y))
    for k in range(1, 4):
        yk = y0 + 74 - 30 * k
        for q in finde(t, f"Fuellarm {k}"): setze(q, lambda x, y, yk=yk: (x0 + 14 + x, yk, Hb + y))
    gleis3d(t, "Gleis", [(x0 + 40, -60, 1, 0), (x0 + 40, 90, 1, 0)])
    platziere(gruppe(t, "Pumpenhaus"), W + 2, 2 * r + 40, 0)

# ---------- Feuerwehr ----------
def feuerwehr():
    L, B, H = mm(14000), mm(10000), mm(6000)
    tore = [oeffnung(L * q, 0, mm(3200), mm(3800), "holztor", bogen=True) for q in (.2, .5, .8)]
    og = reihe(L, 6, mm(4000), mm(1000), mm(1300), cols=2, rows=2)
    t = gebaeude("Geraetehaus", L, B, H, 40, "klinker", "ziegel", tore + og, reihe(L, 4, mm(1200), mm(1200), mm(1400), cols=2, rows=2) + og,
                 [oeffnung(B / 2, 0, mm(1100), mm(2200), "tuer"), oeffnung(B / 2, mm(4000), mm(1000), mm(1300), cols=2, rows=2)],
                 reihe(B, 2, mm(4000), mm(1000), mm(1300), cols=2, rows=2), ueberstand=3, sockel=mm(600), linien=(mm(3700),))
    wu, ht = mm(4000), mm(17000)
    def tf(wu_, wo_, hh):
        return [oeff_shape(oeffnung(wu_ / 2, y, mm(700), mm(1400), bogen=True)) for y in (mm(5000), mm(9000), mm(13000))] + \
               [box(wu_ / 2 - 3, hh - mm(2200), wu_ / 2 + 3, hh - 3)]
    t += turm("Schlauchturm", wu, wu, ht, "klinker", tf)
    t.append(Teil("Schlauchturm - Kopfplatte", box(0, 0, wu, wu)))
    t += pyramide("Schlauchturm Helm", wu, wu, ht, mm(4000), 3.0)
    sir = unary_union([box(-0.8, 0, 0.8, 12), box(-4, 10, 4, 14), box(-1.5, -T, 1.5, 0.01)])
    t.append(Teil("Sirene A", sir.difference(box(-T / 2, 10, T / 2, 15)), [], []))
    t.append(Teil("Sirene B", box(-4, 10, 4, 14).difference(box(-T / 2, 9, T / 2, 12))))
    return t

def lay_feuerwehr(t):
    L, B = mm(14000), mm(10000); wu, ht = mm(4000), mm(17000)
    platziere(gruppe(t, "Schlauchturm") + gruppe(t, "Schlauchturm Helm"), L, B - wu - 5, 0)
    for q in finde(t, "Schlauchturm - Kopfplatte"): setze(q, lambda x, y: (L + x, B - wu - 5 + y, ht), (0, 0, 1))
    zr = T + mm(6000) + (B / 2) * math.tan(math.radians(40))
    for q in finde(t, "Sirene A"): setze(q, lambda x, y: (L / 2 + x, B / 2, zr - 2 + y))
    for q in finde(t, "Sirene B"): setze(q, lambda x, y: (L / 2, B / 2 + x, zr - 2 + y))

# ======================= STADT UND DORF =======================
def dachreiter(name, w, h, neigung, helm=None):
    """Dachreiter fuer einen First: 2 Waende quer zum First mit V-Ausschnitt, 2 Waende laengs, Helm."""
    ta = math.tan(math.radians(neigung)); dz = w / 2 * ta
    q = Polygon([(-w / 2, -dz), (0, 0), (w / 2, -dz), (w / 2, h), (-w / 2, h)])
    t = []
    for k in (1, 2):
        tt = Teil(f"{name} - Querwand {k}", affinity.translate(q, w / 2, dz), [oeff_shape(oeffnung(w / 2, dz + h - 14, w * 0.4, 10, bogen=True))], [])
        uhr(tt, w / 2, dz + h * 0.35 if h > 30 else dz + 3, min(5, w * 0.22))
        t.append(tt)
    for k in (1, 2):
        t.append(Teil(f"{name} - Laengswand {k}", box(0, 0, w - 2 * T, h + dz), [oeff_shape(oeffnung((w - 2 * T) / 2, dz + h - 14, w * 0.35, 10, bogen=True))], []))
    t.append(Teil(f"{name} - Deckel", box(0, 0, w + 2, w + 2)))
    t += pyramide(f"{name} Helm", w, w, 0.0, helm or w * 1.4, 1.5)
    sp = unary_union([box(-0.6, 0, 0.6, 12), Point(0, 5).buffer(1.5, 16), box(-3, 9, 3, 10.2), box(-1.5, -T, 1.5, 0.01)])
    t.append(Teil(f"{name} - Spitze", sp))
    return t

def lay_dachreiter(t, name, xm, ym, zr, w, h, neigung):
    ta = math.tan(math.radians(neigung)); dz = w / 2 * ta
    zr += T / math.cos(math.radians(neigung))            # zr = First-Unterkante -> auf die Dachoberflaeche
    for k, x in ((1, xm - w / 2), (2, xm + w / 2)):
        for q in finde(t, f"{name} - Querwand {k}"): setze(q, lambda a, b, x=x: (x, ym - w / 2 + a, zr - dz + b), (-1 if k == 1 else 1, 0, 0))
    for k, y in ((1, ym - w / 2), (2, ym + w / 2)):
        for q in finde(t, f"{name} - Laengswand {k}"): setze(q, lambda a, b, y=y: (xm - w / 2 + T + a, y, zr - dz + b), (0, -1 if k == 1 else 1, 0))
    for q in finde(t, f"{name} - Deckel"): setze(q, lambda a, b: (xm - w / 2 - 1 + a, ym - w / 2 - 1 + b, zr + h), (0, 0, 1))
    hg = gruppe(t, f"{name} Helm"); platziere(hg, xm - w / 2, ym - w / 2, zr + h + T)
    hh = max(p_.pose(p_.outer.bounds[2] / 2, p_.outer.bounds[3])[2] for p_ in hg)
    for q in finde(t, f"{name} - Spitze"): setze(q, lambda a, b: (xm + a, ym, hh + b))

# ---------- Haeuserzeile ----------
ZEILE = [("putz", 3, 45, mm(7000), False), ("klinker", 4, 45, mm(6500), True), ("fachwerk", 3, 50, mm(6000), False),
         ("putz", 4, 40, mm(8000), True), ("klinker", 3, 45, mm(6500), False)]
def haeuserzeile():
    t = []; B = mm(11000)
    for i, (art, gesch, nei, L, bog) in enumerate(ZEILE, 1):
        gh = mm(3100); H = gesch * gh
        fa = [oeffnung(L * q, g * gh + mm(900), mm(1100), mm(1600), bogen=bog, cols=2, rows=3) for g in range(1, gesch) for q in (.2, .5, .8)]
        fa += [oeffnung(L * .3, mm(300), mm(2200), mm(2000), cols=3, rows=2), oeffnung(L * .75, 0, mm(1100), mm(2400), "tuer", bogen=bog)]
        fb = [oeffnung(L * q, g * gh + mm(900), mm(1100), mm(1600), bogen=bog, cols=2, rows=3) for g in range(gesch) for q in (.25, .75)]
        kw = dict(fw=[mm(600)] + [g * gh for g in range(1, gesch)] + [H], sockel_t="glatt") if art == "fachwerk" else dict(sockel=mm(600), linien=tuple(g * gh for g in range(1, gesch)))
        t += gebaeude(f"Haus {i}", L, B, H, nei, art, "ziegel", fa, fb, [], [], ueberstand=2, **kw)
    return t

def lay_haeuserzeile(t):
    x = 0.0
    for i, (art, gesch, nei, L, bog) in enumerate(ZEILE, 1):
        platziere(gruppe(t, f"Haus {i}"), x, 0, 0); x += L

# ---------- Bauernhof Nebengebaeude ----------
def bauernhof():
    t = gebaeude("Scheune", mm(18000), mm(11000), mm(5500), 45, "bretter", "ziegel",
                 [oeffnung(mm(9000), 0, mm(4000), mm(4500), "holztor")], [oeffnung(mm(9000), 0, mm(4000), mm(4500), "holztor")],
                 [oeffnung(mm(5500), mm(6500), mm(1500), mm(1500), "holztor")], [], ueberstand=4, sockel=mm(800))
    t += gebaeude("Stall", mm(14000), mm(8000), mm(3500), 40, "naturstein", "ziegel",
                  reihe(mm(14000), 5, mm(1500), mm(800), mm(700), cols=2, rows=1) + [oeffnung(mm(2000), 0, mm(1200), mm(2200), "holztor")],
                  reihe(mm(14000), 5, mm(1500), mm(800), mm(700), cols=2, rows=1), [oeffnung(mm(4000), 0, mm(1400), mm(2400), "holztor")], [],
                  ueberstand=3)
    t += gebaeude("Holzschuppen", mm(7000), mm(4000), mm(3000), 0, "bretter", "pappe", [oeffnung(mm(3500), 0, mm(7000) - 2 * T - 4, mm(2500), "offen")], [], [], [],
                  ueberstand=4)
    for k in range(1, 4):
        p = box(0, 0, mm(1000), mm(2500)); t.append(Teil(f"Holzstapel {k}", p, [], [list(Point(x, y).buffer(1.3, 12).exterior.coords) for x in frange(2, mm(1000) - 1, 3) for y in frange(2, mm(2500) - 1, 3)]))
    t += gebaeude("Huehnerstall", mm(3000), mm(2000), mm(1800), 35, "bretter", "pappe", [oeffnung(mm(1500), mm(400), mm(400), mm(500), "offen")], [], [oeffnung(mm(1000), 0, mm(700), mm(1500), "tuer")], [],
                  ueberstand=2)
    t.append(Teil("Huehnerleiter", box(0, 0, 4, 24), [], [[(0.5, y), (3.5, y)] for y in frange(2, 23, 2.5)]))
    t += gebaeude("Misthaufen", mm(4000), mm(3000), mm(1000), 0, "naturstein", "glatt", [], [], [oeffnung(mm(1500), 0, mm(3000) - 2 * T - 4, mm(1000) - 1, "offen")], [], dach=False)
    return t

def lay_bauernhof(t):
    platziere(gruppe(t, "Stall"), mm(18000) + 30, 0, 0)
    platziere(gruppe(t, "Holzschuppen"), 0, mm(11000) + 40, 0)
    for k in range(1, 4):
        for q in finde(t, f"Holzstapel {k}"): setze(q, lambda x, y, k=k: (5 + (k - 1) * 20 + x, mm(11000) + 40 + 4 + T, T + y), (0, -1, 0))
    platziere(gruppe(t, "Huehnerstall"), mm(7000) + 30, mm(11000) + 50, 0)
    for q in finde(t, "Huehnerleiter"): setze(q, lambda x, y: (mm(7000) + 30 + mm(1500) - 2 + x, mm(11000) + 50 - 20 + y * 0.8, y * 0.25))
    platziere(gruppe(t, "Misthaufen"), mm(18000) + 60, mm(8000) + 30, 0)

# ---------- Rathaus ----------
def rathaus():
    L, B, H = mm(18000), mm(12000), mm(9000)
    ys = [mm(1000), mm(5000)]
    fa = [oeffnung(L * q, y, mm(1300), mm(2400), bogen=True, cols=2, rows=4) for y in ys for q in (.1, .25, .4, .6, .75, .9) if not (y == ys[0] and q in (.4, .6))]
    fa += [oeffnung(L / 2, 0, mm(2400), mm(3400), "holztor", bogen=True)]
    fb = [oeffnung(L * q, y, mm(1300), mm(2400), bogen=True, cols=2, rows=4) for y in ys for q in (.1, .25, .4, .6, .75, .9)]
    fg = [oeffnung(B * q, y, mm(1300), mm(2400), bogen=True, cols=2, rows=4) for y in ys for q in (.3, .7)] + [oeffnung(B / 2, H + 12, mm(1000), mm(1500), bogen=True, cols=2, rows=2)]
    t = gebaeude("Rathaus", L, B, H, 50, "putz", "ziegel", fa, fb, fg, fg, ueberstand=3, sockel=mm(1000), linien=(mm(4300), mm(8600)))
    t.append(Teil("Rathaus - Balkon", box(0, 0, mm(5000), mm(1200)), [], [[(0.6, 0.6), (mm(5000) - 0.6, 0.6)]]))
    t.append(Teil("Rathaus - Balkongelaender", box(0, 0, mm(5000), 10).difference(unary_union([box(x, 1.2, x + 1.2, 8.8) for x in frange(2, mm(5000) - 3, 2.6)]))))
    for k in (1, 2): t.append(Teil(f"Rathaus - Balkonkonsole {k}", Polygon([(0, 0), (mm(1200), 0), (0, -10)])))
    t += dachreiter("Dachreiter", 24, 30, 50)
    return t

def lay_rathaus(t):
    L, B, H = mm(18000), mm(12000), mm(9000)
    zb = T + mm(4300)
    for q in finde(t, "Rathaus - Balkon"): setze(q, lambda x, y: (L / 2 - mm(2500) + x, -y, zb), (0, 0, 1))
    for q in finde(t, "Rathaus - Balkongelaender"): setze(q, lambda x, y: (L / 2 - mm(2500) + x, -mm(1200), zb + T + y), (0, -1, 0))
    for k, x in ((1, L / 2 - mm(2000)), (2, L / 2 + mm(2000))):
        for q in finde(t, f"Rathaus - Balkonkonsole {k}"): setze(q, lambda a, b, x=x: (x, -a, zb + b))
    zr = T + H + B / 2 * math.tan(math.radians(50))
    lay_dachreiter(t, "Dachreiter", L / 2, B / 2, zr, 24, 30, 50)

# ---------- Schule, Post, Polizei ----------
def schule_post_polizei():
    L, B, H = mm(24000), mm(12000), mm(8000)
    ys = [mm(1000), mm(4800)]
    fa = [oeffnung(L * (i + 1) / 9, y, mm(1800), mm(2400), cols=3, rows=3) for y in ys for i in range(8) if not (y == ys[0] and i in (3, 4))]
    fa.append(oeffnung(L / 2, 0, mm(3000), mm(3200), "holztor", bogen=True))
    t = gebaeude("Schule", L, B, H, 40, "klinker", "ziegel", fa, [oeffnung(L * (i + 1) / 9, y, mm(1800), mm(2400), cols=3, rows=3) for y in ys for i in range(8)],
                 [oeffnung(B * q, y, mm(1800), mm(2400), cols=3, rows=3) for y in ys for q in (.3, .7)], [oeffnung(B * q, y, mm(1800), mm(2400), cols=3, rows=3) for y in ys for q in (.3, .7)],
                 ueberstand=3, sockel=mm(800), linien=(mm(4200),))
    t += dachreiter("Schulglocke", 18, 16, 40, 18)
    Lp, Bp, Hp = mm(12000), mm(10000), mm(7000)
    fp = [oeffnung(Lp * q, mm(4300), mm(1200), mm(1700), cols=2, rows=3) for q in (.2, .4, .6, .8)] + [oeffnung(Lp * q, mm(800), mm(2400), mm(2400), cols=3, rows=2) for q in (.22, .78)] + \
         [oeffnung(Lp / 2, 0, mm(1800), mm(2800), "tuer")]
    t += gebaeude("Post", Lp, Bp, Hp, 35, "putz", "ziegel", fp, reihe(Lp, 4, mm(1000), mm(1200), mm(1700), cols=2, rows=3), [], [], ueberstand=3, sockel=mm(700), linien=(mm(3800),))
    t.append(Teil("Post - Schild", box(0, 0, mm(4000), mm(700)), [], [list(box(0.8, 0.8, mm(4000) - 0.8, mm(700) - 0.8).exterior.coords)]))
    t.append(Teil("Post - Briefkasten", box(0, 0, 4, 6), [], [[(0.8, 4), (3.2, 4)]]))
    Lz, Bz, Hz = mm(10000), mm(9000), mm(6500)
    t += gebaeude("Polizei", Lz, Bz, Hz, 40, "putz", "ziegel", reihe(Lz, 3, mm(4000), mm(1100), mm(1500), cols=2, rows=3) +
                  [oeffnung(Lz * .25, mm(900), mm(1100), mm(1500), cols=2, rows=3), oeffnung(Lz * .75, mm(900), mm(1100), mm(1500), cols=2, rows=3), oeffnung(Lz / 2, 0, mm(1200), mm(2400), "tuer")],
                  reihe(Lz, 3, mm(1000), mm(1100), mm(1500), cols=2, rows=3), [], [], ueberstand=3, sockel=mm(700))
    t.append(Teil("Polizei - Lampe", unary_union([box(-0.6, 0, 0.6, 5), box(-2.5, -4, 2.5, 0.01)]), [], []))
    return t

def lay_schule_post_polizei(t):
    L, B, H = mm(24000), mm(12000), mm(8000)
    lay_dachreiter(t, "Schulglocke", L * 0.75, B / 2, T + H + B / 2 * math.tan(math.radians(40)), 18, 16, 40)
    platziere(gruppe(t, "Post"), 0, B + 40, 0)
    for q in finde(t, "Post - Schild"): setze(q, lambda x, y, d=dicke(q): (mm(4000) + x, B + 40 - d, T + mm(3200) + y), (0, -1, 0))
    for q in finde(t, "Post - Briefkasten"): setze(q, lambda x, y: (mm(9000) + x, B + 40 - 0.6, T + mm(800) + y), (0, -1, 0))
    platziere(gruppe(t, "Polizei"), mm(12000) + 30, B + 40, 0)
    for q in finde(t, "Polizei - Lampe"): setze(q, lambda x, y: (mm(12000) + 30 + mm(5000) + x, B + 40 - 3, T + mm(2900) + y))

# ---------- Laeden ----------
LAEDEN = ["Dorfladen", "Baeckerei", "Metzgerei"]
def laeden():
    t = []
    for nm, art in zip(LAEDEN, ("putz", "fachwerk", "klinker")):
        L, B, H = mm(9000), mm(9000), mm(6000)
        fa = [oeffnung(L * .3, mm(600), mm(3400), mm(2200), cols=4, rows=2), oeffnung(L * .75, 0, mm(1300), mm(2500), "tuer")] + \
             [oeffnung(L * q, mm(3800), mm(1000), mm(1300), cols=2, rows=2) for q in (.25, .5, .75)]
        kw = dict(fw=[mm(3200), H], sockel_t="glatt") if art == "fachwerk" else dict(sockel=mm(400), linien=(mm(3300),))
        t += gebaeude(nm, L, B, H, 45, art, "ziegel", fa, reihe(L, 2, mm(1000), mm(1000), mm(1300), cols=2, rows=2), [], [], ueberstand=3, **kw)
        m = box(0, 0, mm(4200), mm(1500)); t.append(Teil(f"{nm} - Markise", m, [], [[(x, 0.5), (x, mm(1500) - 0.5)] for x in frange(3, mm(4200), 3)]))
        for k in (1, 2): t.append(Teil(f"{nm} - Markise Seite {k}", Polygon([(0, 0), (mm(1500), 0), (0, mm(700))])))
        t.append(Teil(f"{nm} - Schild", box(0, 0, mm(5000), mm(600)), [], [list(box(0.8, 0.8, mm(5000) - 0.8, mm(600) - 0.8).exterior.coords)]))
    return t

def lay_laeden(t):
    L = mm(9000); a = math.atan2(mm(700), mm(1500))
    for i, nm in enumerate(LAEDEN):
        x0 = i * (L + 5)
        platziere(gruppe(t, nm), x0, 0, 0)
        zm = T + mm(3000); xm = x0 + L * .3 - mm(2100)
        for q in finde(t, f"{nm} - Markise"): setze(q, lambda x, y, xm=xm, zm=zm: (xm + x, -y * math.cos(a), zm - y * math.sin(a)), (0, -math.sin(a), math.cos(a)))
        for k, xs in ((1, xm), (2, xm + mm(4200))):
            for q in finde(t, f"{nm} - Markise Seite {k}"): setze(q, lambda x, y, xs=xs, zm=zm: (xs, -x, zm - mm(700) + y))
        for q in finde(t, f"{nm} - Schild"): setze(q, lambda x, y, x0=x0, d=dicke(q): (x0 + L / 2 - mm(2500) + x, -d, T + mm(3250) + y), (0, -1, 0))

# ---------- Autowerkstatt + Garagen ----------
def werkstatt():
    L, B, H = mm(16000), mm(10000), mm(5000)
    t = gebaeude("Autowerkstatt", L, B, H, 15, "putz", "trapez", [oeffnung(L * q, 0, mm(3200), mm(3600), "tor") for q in (.2, .5, .8)],
                 reihe(L, 4, mm(2000), mm(2000), mm(1500), cols=3, rows=2), [oeffnung(B / 2, mm(2000), mm(2000), mm(1500), cols=3, rows=2)], [],
                 ueberstand=3, sockel=mm(500))
    t += gebaeude("Werkstattbuero", mm(5000), mm(6000), mm(3200), 0, "putz", "pappe", [oeffnung(mm(1500), mm(800), mm(2200), mm(1600), cols=3, rows=1), oeffnung(mm(3800), 0, mm(1000), mm(2200), "tuer")],
                  [], [oeffnung(mm(3000), mm(800), mm(1400), mm(1200), cols=2, rows=1)], [], ueberstand=3, sockel=mm(400))
    t.append(Teil("Werkstatt - Schild", box(0, 0, mm(8000), mm(900)), [], [list(box(0.8, 0.8, mm(8000) - 0.8, mm(900) - 0.8).exterior.coords)]))
    n = 5; Lg = n * mm(3000)
    t += gebaeude("Garagenzeile", Lg, mm(6000), mm(2600), 0, "putz", "pappe", [oeffnung(mm(3000) * (i + 0.5), 0, mm(2500), mm(2100), "tor") for i in range(n)], [], [], [],
                  ueberstand=3, sockel=None)
    return t

def lay_werkstatt(t):
    L, B = mm(16000), mm(10000)
    platziere(gruppe(t, "Werkstattbuero"), L, 0, 0)
    for q in finde(t, "Werkstatt - Schild"): setze(q, lambda x, y, d=dicke(q): (L / 2 - mm(4000) + x, -d, T + mm(4000) + y), (0, -1, 0))
    platziere(gruppe(t, "Garagenzeile"), 0, B + 60, 0)

# ---------- Parkhaus ----------
PH = dict(L=mm(30000), B=mm(18000), ebenen=4, eh=mm(2800))
def parkhaus():
    p = PH; L, B, n, eh = p["L"], p["B"], p["ebenen"], p["eh"]
    sx = [L * i / 5 for i in range(1, 5)]; sy = [B * 0.25, B * 0.75]
    rl, rb = mm(16000), mm(3500)
    sl = [box(x - 4, y - T / 2, x + 4, y + T / 2) for x in sx for y in sy]
    t = []
    for e in range(n + 1):
        holes = list(sl)
        if 0 < e: holes.append(box(L * 0.25, B / 2 - rb / 2, L * 0.25 + rl, B / 2 + rb / 2))
        eng = [] if e == n else [[(x, 2), (x, mm(5000))] for x in frange(mm(2500), L - 2, mm(2500))] + [[(x, B - mm(5000)), (x, B - 2)] for x in frange(mm(2500), L - 2, mm(2500))]
        t.append(Teil(f"Ebene {e}", box(0, 0, L, B), holes, eng))
    for e in range(n):
        for i in range(len(sx) * len(sy)):
            g = unary_union([box(0, 0, 8, eh - T), box(2.5, -T, 5.5, 0.01), box(2.5, eh - T - 0.01, 5.5, eh)])
            t.append(Teil(f"Stuetze {e}.{i+1}", g))
        for s in ("vorn", "hinten"):
            t.append(Teil(f"Bruestung {e+1} {s}", box(0, 0, L, 10), [], [[(0, 5), (L, 5)]]))
        for s in ("links", "rechts"):
            t.append(Teil(f"Bruestung {e+1} {s}", box(0, 0, B, 10), [], [[(0, 5), (B, 5)]]))
        sl_ = math.hypot(rl, eh)
        t.append(Teil(f"Rampe {e+1}", box(0, 0, sl_, rb), [], [[(x, 0.5), (x, rb - 0.5)] for x in frange(4, sl_ - 2, 4)]))
    t += turm("Treppenhaus", 30, 30, (n + 0.6) * eh, "putz", seiten=[lambda wu, wo, h: [box(10, y, 20, y + eh * 0.7) for y in frange(eh * 0.15, h - eh, eh)]] * 4)
    return t

def lay_parkhaus(t):
    p = PH; L, B, n, eh = p["L"], p["B"], p["ebenen"], p["eh"]
    sx = [L * i / 5 for i in range(1, 5)]; sy = [B * 0.25, B * 0.75]
    rl, rb = mm(16000), mm(3500)
    for e in range(n + 1):
        for q in finde(t, f"Ebene {e}"): setze(q, lambda x, y, e=e: (x, y, e * eh), (0, 0, 1))
    for e in range(n):
        i = 0
        for x in sx:
            for y in sy:
                i += 1
                for q in finde(t, f"Stuetze {e}.{i}"): setze(q, lambda a, b, x=x, y=y, e=e: (x - 4 + a, y, e * eh + T + b))
        z = (e + 1) * eh + T
        for q in finde(t, f"Bruestung {e+1} vorn"): setze(q, lambda a, b, z=z: (a, 0.0, z + b), (0, -1, 0))
        for q in finde(t, f"Bruestung {e+1} hinten"): setze(q, lambda a, b, z=z: (L - a, B, z + b), (0, 1, 0))
        for q in finde(t, f"Bruestung {e+1} links"): setze(q, lambda a, b, z=z: (0.0, B - a, z + b), (-1, 0, 0))
        for q in finde(t, f"Bruestung {e+1} rechts"): setze(q, lambda a, b, z=z: (L, a, z + b), (1, 0, 0))
        sl_ = math.hypot(rl, eh)
        for q in finde(t, f"Rampe {e+1}"):
            setze(q, lambda a, b, e=e: (L * 0.25 + a * rl / sl_, B / 2 - rb / 2 + b, e * eh + T + a * eh / sl_), (0, 0, 1))
    platziere(gruppe(t, "Treppenhaus"), L, -10, 0)

# ---------- Kapelle, Wegkreuz, Bildstock ----------
def kapelle():
    L, B, H = mm(8000), mm(6000), mm(4500)
    t = gebaeude("Kapelle", L, B, H, 50, "naturstein", "ziegel", reihe(L, 2, mm(1500), mm(900), mm(2200), bogen=True, cols=1, rows=3),
                 reihe(L, 2, mm(1500), mm(900), mm(2200), bogen=True, cols=1, rows=3), [oeffnung(B / 2, 0, mm(1400), mm(2600), "holztor", bogen=True)],
                 [oeffnung(B / 2, mm(1500), mm(900), mm(2200), bogen=True, cols=1, rows=3)], ueberstand=3, sockel=mm(500))
    t += dachreiter("Glockentuerm", 14, 14, 50, 16)
    kr = unary_union([box(-1, 0, 1, mm(3500)), box(-mm(800), mm(2500), mm(800), mm(2500) + 2), box(-1.5, -T, 1.5, 0.01)])
    t.append(Teil("Wegkreuz", kr, [], [[(-0.2, mm(2700)), (0.2, mm(2400))]]))
    for k, r in enumerate((7, 5), 1):
        t.append(Teil(f"Wegkreuz - Sockel {k}", box(0, 0, r * 2, r * 2), [box(r - 1.5, r - T / 2, r + 1.5, r + T / 2)] if k == 2 else [], textur(box(0, 0, r * 2, r * 2), "naturstein")))
    bs = unary_union([box(-3, 0, 3, mm(2000)), box(-4.5, mm(2000), 4.5, mm(2000) + 12), Polygon([(-6, mm(2000) + 12), (6, mm(2000) + 12), (0, mm(2000) + 18)])])
    nische = oeff_shape(oeffnung(0, mm(2000) + 2, 6, 8, bogen=True))
    for k in range(1, 4):
        t.append(Teil(f"Bildstock Lage {k}", bs.difference(nische) if k == 2 else bs, [], textur(box(-3, 0, 3, mm(2000)), "naturstein") if k != 2 else []))
    return t

def lay_kapelle(t):
    L, B, H = mm(8000), mm(6000), mm(4500)
    lay_dachreiter(t, "Glockentuerm", L * 0.25, B / 2, T + H + B / 2 * math.tan(math.radians(50)), 14, 14, 50)
    for q in finde(t, "Wegkreuz - Sockel 1"): setze(q, lambda x, y: (-40 + x, -20 + y, 0.0), (0, 0, 1))
    for q in finde(t, "Wegkreuz - Sockel 2"): setze(q, lambda x, y: (-38 + x, -18 + y, T), (0, 0, 1))
    for q in finde(t, "Wegkreuz"): setze(q, lambda x, y: (-33 + x, -13, 2 * T + y), (0, -1, 0))
    for k in range(1, 4):
        for q in finde(t, f"Bildstock Lage {k}"): setze(q, lambda x, y, k=k: (L + 30 + x, -10 + (k - 1) * T, y), (0, -1, 0))

# ---------- Windmuehle (Hollaender) ----------
WM = dict(rb=mm(4500), rt=mm(2800), h=mm(14000), fluegel=mm(11000), galerie=mm(5000))
def windmuehle():
    p = WM; rb, rt, h = p["rb"], p["rt"], p["h"]
    ab, at = rb * math.cos(math.radians(22.5)), rt * math.cos(math.radians(22.5))
    wb, wt = 2 * rb * math.sin(math.radians(22.5)), 2 * rt * math.sin(math.radians(22.5))
    sh = math.hypot(h, ab - at)
    t = []
    for k in range(8):
        d = (wb - wt) / 2
        g = unary_union([Polygon([(0, 0), (wb, 0), (wb - d, sh), (d, sh)]), box(wb / 2 - 3, -T, wb / 2 + 3, 0.01), box(wb / 2 - 3, sh - 0.01, wb / 2 + 3, sh + T)])
        holes, eng = [], [[(x, 0.5), (x + (wb / 2 - x) * (1 - wt / wb), sh - 0.5)] for x in frange(2, wb - 2, 2.2)]
        if k == 0: g = g.difference(oeff_shape(oeffnung(wb / 2, 0, mm(1400), mm(2400), "offen", bogen=True)))
        if k == 0: g = unary_union([g.difference(box(wb / 2 - 3, -T - 1, wb / 2 + 3, 0.01)), box(1, -T, 5, 0.01), box(wb - 5, -T, wb - 1, 0.01)])
        if k in (2, 5): holes = [box(wb / 2 - 2.5, sh * y, wb / 2 + 2.5, sh * y + 6) for y in (0.35, 0.7)]
        eng = clip_lines([LineString(l) for l in eng], g.difference(unary_union(holes + [box(-1, -5, wb + 1, 0)])) if holes else g.difference(box(-1, -5, wb + 1, 0)))
        t.append(Teil(f"Mantel-Feld {k+1}", g, holes, eng))
    def slots(r, s=6.0):
        out = []
        for k in range(8):
            P0, P1 = radial(r, 45 * k), radial(r, 45 * (k + 1)); th = 45 * k + 22.5
            mx, my = (P0[0] + P1[0]) / 2 - math.cos(math.radians(th)) * T / 2, (P0[1] + P1[1]) / 2 - math.sin(math.radians(th)) * T / 2
            out.append(affinity.translate(affinity.rotate(box(-s / 2, -T / 2 - 0.25, s / 2, T / 2 + 0.25), th + 90, origin=(0, 0)), mx, my))
        return out
    t.append(Teil("Bodenplatte", achteck(rb + 3), slots(rb), [list(achteck(rb + 1.5).exterior.coords)]))
    t.append(Teil("Kopfring", achteck(rt + 2).difference(achteck(rt - 6)), slots(rt)))
    zg = p["galerie"]; rg = rb - (rb - rt) * zg / h
    t.append(Teil("Galerie", Point(0, 0).buffer(rg + 14, 64).difference(achteck(rg + 0.3)), [], [[radial(rg + 2, a), radial(rg + 13, a)] for a in range(0, 360, 10)]))
    t.append(biege_rechteck("Galerie Gelaender Mantel", 2 * math.pi * (rg + 13), 7, laenge=4, luecke=1.5, abstand=2.4))
    for k in range(8): t.append(Teil(f"Galerie Kopfband {k+1}", Polygon([(0, 0), (12, 0), (0, -9)])))
    t += gebaeude("Kappe", 2 * rt + 14, 2 * rt + 2, 4, 50, "bretter", "pappe", [], [], [], [], ueberstand=2)
    F = p["fluegel"]
    for k, (s0, s1) in enumerate(((0, 4), (4, 8)), 1):
        g = unary_union([box(-F, -2, F, 2)] + [box(sg * (F * 0.25), 2, sg * F, 2 + 16) if sg > 0 else box(sg * F, -2 - 16, sg * F * 0.25, -2) for sg in (1, -1)])
        lat = unary_union([box(x, y, x + 3.2, y + 3.2) for sg in (1, -1) for x in frange(F * 0.25 + 1.2, F - 3, 4.2) for y in ((frange(3.2, 16, 4.2)) if sg > 0 else [])] +
                          [box(-x - 3.2, -y - 3.2, -x, -y) for x in frange(F * 0.25 + 1.2, F - 3, 4.2) for y in frange(3.2, 16, 4.2)])
        g = unary_union([g.difference(lat), Point(0, 0).buffer(4.5, 32)])
        t.append(Teil(f"Fluegel {k}", g, [Point(0, 0).buffer(1.1, 16)] if False else [], []))
    for k, r in enumerate((6, 4.5), 1): t.append(Teil(f"Wellenkopf {k}", Point(0, 0).buffer(r, 32), [Point(0, 0).buffer(1.6, 16)]))
    return t

def lay_windmuehle(t):
    p = WM; rb, rt, h = p["rb"], p["rt"], p["h"]
    ab, at = rb * math.cos(math.radians(22.5)), rt * math.cos(math.radians(22.5))
    wb, wt = 2 * rb * math.sin(math.radians(22.5)), 2 * rt * math.sin(math.radians(22.5))
    sh = math.hypot(h, ab - at); z0 = T
    for k in range(8):
        th = math.radians(45 * k + 22.5)
        ex = (-math.sin(th), math.cos(th))
        def f(x, y, th=th, ex=ex):
            u = x - wb / 2
            r = ab - (ab - at) * y / sh
            return (r * math.cos(th) + u * ex[0], r * math.sin(th) + u * ex[1], z0 + y * h / sh)
        for q in finde(t, f"Mantel-Feld {k+1}"):
            setze(q, f, (math.cos(th), math.sin(th), (ab - at) / h))
            P0 = f(0, 0); q._ebene = (P0, tuple(f(1, 0)[i] - P0[i] for i in range(3)), tuple(f(0, 1)[i] - P0[i] for i in range(3)), q.aussen)
    felder = [q for k in range(8) for q in finde(t, f"Mantel-Feld {k+1}")]
    if len(felder) == 8 and not getattr(felder[1], "_gekappt", False):
        grat_kappen(felder)                                 # jedes zweite Feld zwischen die Nachbarn setzen
        for q in felder: q._gekappt = True
    for q in finde(t, "Bodenplatte"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for q in finde(t, "Kopfring"): setze(q, lambda x, y: (x, y, z0 + h), (0, 0, 1))
    zg = p["galerie"]
    for q in finde(t, "Galerie"): setze(q, lambda x, y: (x, y, z0 + zg), (0, 0, 1))
    platziere(gruppe(t, "Kappe"), -rt - 7, -rt - 1, z0 + h + T)
    F = p["fluegel"]; zh = z0 + h + T + 12
    for k, d, w in ((1, 0.0, 0.3), (2, T, 0.3 + math.pi / 2)):
        for q in finde(t, f"Fluegel {k}"): setze(q, lambda x, y, d=d, w=w: (-rt - 12 - d, x * math.cos(w) - y * math.sin(w), zh + x * math.sin(w) + y * math.cos(w)), (-1, 0, 0))
    for k, d in ((1, 2 * T), (2, 3 * T)):
        for q in finde(t, f"Wellenkopf {k}"): setze(q, lambda x, y, d=d: (-rt - 12 - d, x, zh + y), (-1, 0, 0))

# ======================= LANDSCHAFT UND ZUBEHOER =======================
def zufall_kante(x0, x1, y_min, y_max, rnd, schritt=(3, 9), dy=6):
    pts, x, y = [], x0, rnd.uniform(y_min, y_max)
    while x < x1:
        pts.append((x, y)); x += rnd.uniform(*schritt); y = min(y_max, max(y_min, y + rnd.uniform(-dy, dy)))
    pts.append((x1, y)); return pts

def fels_textur(g, rnd, n=None):
    eng = []
    x0, y0, x1, y1 = g.bounds
    for _ in range(n or int(g.area / 60)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        pts = [(x, y)]
        for _ in range(rnd.randint(2, 4)):
            x += rnd.uniform(-5, 5); y += rnd.uniform(-1, 4); pts.append((x, y))
        eng += clip_lines([LineString(pts)], g.buffer(-0.5))
    for y in frange(y0 + 6, y1, 7):
        eng += clip_lines([LineString(zufall_kante(x0, x1, y - 1.5, y + 1.5, rnd, (4, 10), 1.2))], g.buffer(-0.5))
    return eng

# ---------- Felswaende + Stuetzmauern ----------
def felsen_mauern():
    import random
    t = []
    L = 188.3
    for k, h in ((1, 90.0), (2, 140.0)):
        rnd = random.Random(500 + k)
        g = Polygon([(0, 0), (L, 0)] + zufall_kante(0, L, h * 0.75, h, rnd)[::-1]).buffer(0)
        t.append(Teil(f"Felswand {k} - Grundplatte", g, [], fels_textur(g, rnd)))
        for j in range(3):
            xa = rnd.uniform(5, L * 0.5); xb = xa + rnd.uniform(40, 90)
            hb = rnd.uniform(h * 0.35, h * 0.8)
            xb = min(xb, L - 2)
            r = Polygon([(xa, 0), (xb, 0)] + zufall_kante(xa, xb, hb * 0.6, hb, rnd, (2, 6), 5)[::-1]).buffer(0)
            r = max(geoms(r), key=lambda q: q.area)
            t.append(Teil(f"Felswand {k} - Relief {j+1}", r, [], fels_textur(r, rnd)))
    for k, h in ((1, 40.0), (2, 70.0)):
        g = box(0, 0, L, h)
        eng = textur(g, "naturstein") + [[(0, h - 4), (L, h - 4)]]
        for x in frange(L / 4, L - 10, L / 4):
            eng += [[(x - 5, 0), (x - 5, h - 4)], [(x + 5, 0), (x + 5, h - 4)]]
        t.append(Teil(f"Stuetzmauer {k} - Wand", g, [], eng))
        t.append(Teil(f"Stuetzmauer {k} - Abdeckung", box(0, 0, L, 8), [], [[(x, 0.5), (x, 7.5)] for x in frange(10, L, 10)]))
        for x in (L / 4, L / 2, 3 * L / 4):
            t.append(Teil(f"Stuetzmauer {k} - Pfeilervorlage {int(x)}", Polygon([(0, 0), (10, 0), (10, h - 4), (0, h - 4)]), [], textur(box(0, 0, 10, h - 4), "naturstein")))
        for j in (1, 2):
            t.append(Teil(f"Stuetzmauer {k} - Stuetze {j}", box(0, 0, 20, h - 0.5)))
    return t

def lay_felsen_mauern(t):
    L = 188.3
    for k, y in ((1, 0.0), (2, 60.0)):
        for q in finde(t, f"Felswand {k} - Grundplatte"): setze(q, lambda a, b, y=y: (a, y, b), (0, -1, 0))
        for j in range(3):
            for q in finde(t, f"Felswand {k} - Relief {j+1}"): setze(q, lambda a, b, y=y, j=j: (a, y - (j + 1) * T, b), (0, -1, 0))
    for k, (x0, h) in ((1, (L + 40, 40.0)), (2, (L + 40, 70.0))):
        y = 0.0 if k == 1 else 60.0
        for q in finde(t, f"Stuetzmauer {k} - Wand"): setze(q, lambda a, b, x0=x0, y=y: (x0 + a, y, b), (0, -1, 0))
        for q in finde(t, f"Stuetzmauer {k} - Abdeckung"): setze(q, lambda a, b, x0=x0, y=y, h=h: (x0 + a, y - 4 + b, h), (0, 0, 1))
        for x in (L / 4, L / 2, 3 * L / 4):
            for q in finde(t, f"Stuetzmauer {k} - Pfeilervorlage {int(x)}"): setze(q, lambda a, b, x0=x0, y=y, x=x: (x0 + x - 5 + a, y - T, b), (0, -1, 0))

# ---------- Zaeune + Gelaender ----------
def zaun_jaeger(L, h):
    g = unary_union([box(0, 0, L, 1.0).buffer(0), box(0, h - 1, L, h)] +
                    [LineString([(x, 0), (x + h, h)]).buffer(0.45) for x in frange(-h, L, 4)] +
                    [LineString([(x, 0), (x - h, h)]).buffer(0.45) for x in frange(0, L + h, 4)] +
                    [box(x - 0.8, -T, x + 0.8, h + 2) for x in frange(0, L, 30)])
    return g.intersection(box(0, -T, L, h + 2))
def zaun_latten(L, h):
    return unary_union([box(0, h * 0.25, L, h * 0.25 + 1), box(0, h * 0.75, L, h * 0.75 + 1)] +
                       [Polygon([(x, 0), (x + 1.4, 0), (x + 1.4, h), (x + 0.7, h + 1), (x, h)]) for x in frange(0, L - 1.4, 2.6)] +
                       [box(x, -T, x + 1.4, 0.01) for x in frange(0, L, 30)])
def zaun_bahn(L, h):
    g = unary_union([box(x - 0.9, -T, x + 0.9, h) for x in frange(0, L, 25)] + [box(0, h - 1.2, L, h - 0.4), box(0, 1, L, 1.8)])
    return g.intersection(box(-0.9, -T, L, h + 1))
def zaun_gelaender(L, h):
    return unary_union([box(x - 0.6, -T, x + 0.6, h) for x in frange(0.6, L, 16)] + [box(0, h - 1.2, L, h), box(0, h * 0.5, L, h * 0.5 + 0.9)])

def zaeune():
    L = 188.3; t = []
    for nm, f, h in (("Jaegerzaun", zaun_jaeger, mm(1000)), ("Lattenzaun", zaun_latten, mm(1100)), ("Bahnzaun", zaun_bahn, mm(1600)), ("Stahlgelaender", zaun_gelaender, mm(1000))):
        for k in (1, 2, 3):
            g = f(L, h)
            eng = []
            if nm == "Bahnzaun":
                eng = [[(x, 1.8), (x + (h - 3), h - 1.2)] for x in frange(-h, L, 1.6)] + [[(x, 1.8), (x - (h - 3), h - 1.2)] for x in frange(0, L + h, 1.6)]
                eng = clip_lines([LineString(l) for l in eng], box(0, 1.8, L, h - 1.2))
            t.append(Teil(f"{nm} {k}", g, [], eng))
    gt = unary_union([box(0, 0, 20, 1), box(0, mm(1000) - 1, 20, mm(1000)), box(0, 0, 1, mm(1000)), box(19, 0, 20, mm(1000)), LineString([(0, 0), (20, mm(1000))]).buffer(0.5)])
    t.append(Teil("Gartentor", gt))
    return t

def lay_zaeune(t):
    L = 188.3
    for i, nm in enumerate(("Jaegerzaun", "Lattenzaun", "Bahnzaun", "Stahlgelaender")):
        for k in (1, 2, 3):
            for q in finde(t, f"{nm} {k}"): setze(q, lambda a, b, i=i, k=k: ((k - 1) * L + a, i * 30.0, T + b), (0, -1, 0))
    for q in finde(t, "Gartentor"): setze(q, lambda a, b: (3 * L + 5 + a, 0.0, T + b), (0, -1, 0))

# ---------- Strom- und Telegrafenmasten + Trafoturm ----------
def masten():
    t = []
    ht = mm(8000)
    for k in range(1, 7):
        g = unary_union([box(-1.1, 0, 1.1, ht), box(-8, ht - 4, 8, ht - 2.8), box(-6, ht - 9, 6, ht - 7.8)] +
                        [box(x - 0.4, ht - 2.8, x + 0.4, ht - 1) for x in (-7, -3, 3, 7)] + [box(x - 0.4, ht - 7.8, x + 0.4, ht - 6.2) for x in (-5, 5)])
        t += stecker(g, f"Telegrafenmast {k}")
    hs = mm(18000)
    for k in range(1, 4):
        g = unary_union([gittermast_profil(hs, 12, 4), box(-16, hs - 12, 16, hs - 10.5), box(-12, hs - 26, 12, hs - 24.5), box(-1.5, hs - 2, 1.5, hs + 6)] +
                        [box(x - 0.5, hs - 10.5 - 4, x + 0.5, hs - 10.5) for x in (-15, 15)] + [box(x - 0.5, hs - 24.5 - 4, x + 0.5, hs - 24.5) for x in (-11, 11)])
        t += stecker(g, f"Strommast {k}", b=12)
    wu, h = mm(3500), mm(10000)
    t += turm("Trafoturm", wu, wu, h, "putz", seiten=[lambda w_, o_, hh: [oeff_shape(oeffnung(w_ / 2, 0.5, mm(1000), mm(2100), bogen=True))],
                                                      lambda w_, o_, hh: [box(w_ / 2 - 3, hh - 14, w_ / 2 + 3, hh - 10)],
                                                      lambda w_, o_, hh: [box(w_ / 2 - 3, hh - 14, w_ / 2 + 3, hh - 10)],
                                                      lambda w_, o_, hh: [box(w_ / 2 - 3, hh - 14, w_ / 2 + 3, hh - 10)]])
    t.append(Teil("Trafoturm - Kopfplatte", box(0, 0, wu, wu)))
    t += pyramide("Trafoturm Dach", wu, wu, h, mm(2500), 2.5)
    t.append(Teil("Trafoturm - Ausleger", unary_union([box(0, 0, 16, 1.5), LineString([(0, -8), (12, 0.5)]).buffer(0.6), box(0, -9, 1.5, 1.5)] +
                                                      [box(x - 0.5, 1.5, x + 0.5, 4) for x in (6, 10, 14)])))
    return t

def lay_masten(t):
    ht = mm(8000); hs = mm(18000)
    for k in range(1, 7):
        x = (k - 1) * 60.0
        for q in finde(t, f"Telegrafenmast {k}"): setze(q, lambda a, b, x=x: (x, a, T + b))
        for q in finde(t, f"Telegrafenmast {k} Fuss"): setze(q, lambda a, b, x=x: (x - 3 + a, -3 + b, 0.0), (0, 0, 1))
    for i in range(5):
        for yy in (-7, -3, 3, 7):
            t.append(seil(f"Draht {i} {yy}", (i * 60.0, yy, T + ht - 1), ((i + 1) * 60.0, yy, T + ht - 1)))
    for k in range(1, 4):
        x = (k - 1) * 120.0
        for q in finde(t, f"Strommast {k}"): setze(q, lambda a, b, x=x: (x, 100 + a, T + b))
        for q in finde(t, f"Strommast {k} Fuss"): setze(q, lambda a, b, x=x: (x - 6 + a, 94 + b, 0.0), (0, 0, 1))
    for i in range(2):
        for yy, z in ((-15, hs - 14.5), (15, hs - 14.5), (-11, hs - 28.5), (11, hs - 28.5)):
            t.append(seil(f"Leitung {i} {yy} {z}", (i * 120.0, 100 + yy, T + z), ((i + 1) * 120.0, 100 + yy, T + z)))
    wu, h = mm(3500), mm(10000)
    platziere(gruppe(t, "Trafoturm") + gruppe(t, "Trafoturm Dach"), 280, 100 - wu / 2, 0)
    for q in finde(t, "Trafoturm - Kopfplatte"): setze(q, lambda a, b: (280 + a, 100 - wu / 2 + b, h), (0, 0, 1))
    for q in finde(t, "Trafoturm - Ausleger"): setze(q, lambda a, b: (280 - a, 100, h - 6 + b))

# ---------- Bootshaus + Steg ----------
def bootshaus():
    L, B, H = mm(10000), mm(6000), mm(3500)
    t = gebaeude("Bootshaus", L, B, H, 40, "bretter", "pappe", [oeffnung(mm(3000), mm(1200), mm(1000), mm(800), cols=2, rows=1)], [],
                 [oeffnung(B / 2, 0, B - 2 * T - 6, mm(2800), "offen")], [oeffnung(B / 2, 0, mm(1000), mm(2100), "tuer")], ueberstand=3, boden=False)
    Ls, Bs = mm(14000), mm(2000)
    t.append(Teil("Steg - Belag", box(0, 0, Ls, Bs), [], [[(x, 0.4), (x, Bs - 0.4)] for x in frange(1.5, Ls, 1.6)]))
    for k in range(1, 9):
        t.append(Teil(f"Steg - Pfahl {k}", box(0, 0, 2, 14)))
    for k in (1, 2):
        t.append(Teil(f"Steg - Gelaender {k}", zaun_gelaender(Ls, mm(1000))))
    t += boot("Boot 1", "ruderboot") + boot("Boot 2", "ruderboot") + boot("Boot 3", "kanadier")
    return t

def boot(name, art="ruderboot"):
    """Boot aus gestapelten Lagen (Brot-und-Butter-Bauweise): Boden voll, darueber Ringe mit 1,2 mm Wand -
    die Lagenkanten ergeben das Klinker-Bild. Ruderboot mit Spiegelheck, Duchten und Riemen; Kanadier spitz an beiden Enden.
    Immer aus 1,5 mm (am besten Sperrholz); Teile liegen fertig im Wasser auf Hoehe 0."""
    if art == "kanadier":
        L, Bm, nl, heck = mm(4800), mm(900), 3, 0.0
    else:
        L, Bm, nl, heck = mm(4500), mm(1550), 4, 0.55
    def halbbreite(x, f):
        u = min(1.0, max(0.0, x / L))               # 0 = Heck, 1 = Bug
        if art == "kanadier":
            return Bm / 2 * f * max(0.0, math.sin(math.pi * u)) ** 0.8
        bug = max(0.0, math.sin(min(1.0, (1 - u) / 0.62) * math.pi / 2)) ** 0.9
        hk = heck + (1 - heck) * math.sin(min(1.0, u / 0.38) * math.pi / 2)
        return Bm / 2 * f * bug * hk
    def umriss(f, kuerzer):
        xa = kuerzer * (1.0 if art == "kanadier" else 0.2); xb = L - kuerzer
        pts = [(xa + (xb - xa) * i / 40, 0.0) for i in range(41)]
        pts = [(x, max(halbbreite(x, f), 0.05)) for x, _ in pts]
        return Polygon(pts + [(x, -y) for x, y in reversed(pts)]).buffer(0)
    t = []
    for k in range(1, nl + 1):
        u = k / nl
        f = 0.55 + 0.45 * math.sin(u * math.pi / 2)          # Rumpf wird nach oben breiter
        kz = (1 - u) * mm(500)                                # unten kuerzer (Steven fallen schraeg ab)
        g = umriss(f, kz)
        loe = [g.buffer(-1.2)] if k > 1 and g.buffer(-1.2).area > 1 else []
        q = Teil(f"{name} - Lage {k}", g, loe, [])
        setze(q, lambda a, b, k=k: (a, b, (k - 1) * L15), (0, 0, 1)); t.append(q)
    zt = nl * L15
    if art == "kanadier":
        for i, x in enumerate((L * 0.33, L * 0.67), 1):
            w = 2 * halbbreite(x, 1.0) - 2.4
            q = Teil(f"{name} - Sitz {i}", box(-1.0, -w / 2, 1.0, w / 2), [], [])
            setze(q, lambda a, b, x=x: (x + a, b, zt - L15), (0, 0, 1)); t.append(q)
        pad = unary_union([box(0, -0.5, mm(1100), 0.5), affinity.scale(Point(0, 0).buffer(1, 24), 3.5, 1.6).buffer(0)])
        pad = affinity.translate(pad, 0, 0)
        q = Teil(f"{name} - Paddel", unary_union([box(0, -0.45, mm(1150), 0.45), affinity.translate(affinity.scale(Point(0, 0).buffer(1, 24), 4.0, 1.7), mm(1150) + 3.0, 0)]), [], [])
        setze(q, lambda a, b: (L * 0.2 + a, b + 1.0, zt), (0, 0, 1)); t.append(q)
    else:
        for i, x in enumerate((L * 0.28, L * 0.55), 1):        # Duchten (Sitzbaenke)
            w = 2 * halbbreite(x, 1.0) - 2.4
            q = Teil(f"{name} - Ducht {i}", box(-1.6, -w / 2, 1.6, w / 2), [], [[(-1.6, 0), (1.6, 0)]])
            setze(q, lambda a, b, x=x: (x + a, b, zt - L15), (0, 0, 1)); t.append(q)
        hs = 2 * halbbreite(0.3, 1.0)
        q = Teil(f"{name} - Heckbank", box(0, -hs / 2 + 1.2, 4.0, hs / 2 - 1.2), [], [])
        setze(q, lambda a, b: (1.2 + a, b, zt - 2 * L15), (0, 0, 1)); t.append(q)
        for i, sg in enumerate((-1, 1), 1):                    # Riemen liegen im Boot
            r = unary_union([box(0, -0.45, mm(2200), 0.45), Polygon([(mm(2200), -0.45), (mm(2200) + 8, -1.4), (mm(2200) + 9.5, 0), (mm(2200) + 8, 1.4), (mm(2200), 0.45)])])
            q = Teil(f"{name} - Riemen {i}", r, [], [])
            setze(q, lambda a, b, sg=sg: (L * 0.12 + a, sg * 2.2 + b, zt + 0.2), (0, 0, 1)); t.append(q)
        for i, x in enumerate((L * 0.42,), 1):                 # Dollen als kleine Kloetze auf dem Dollbord
            for sg in (-1, 1):
                q = Teil(f"{name} - Dolle {'L' if sg < 0 else 'R'}", box(-1.0, -0.6, 1.0, 0.6), [], [])
                setze(q, lambda a, b, x=x, sg=sg: (x + a, sg * (halbbreite(x, 1.0) - 0.6) + b, zt), (0, 0, 1)); t.append(q)
    return t

def lay_bootshaus(t):
    L, B = mm(10000), mm(6000)
    platziere(gruppe(t, "Bootshaus"), 0, 0, 0)
    Ls, Bs = mm(14000), mm(2000); y0 = -Bs - 4
    for q in finde(t, "Steg - Belag"): setze(q, lambda a, b: (-30 + a, y0 + b, 10.0), (0, 0, 1))
    for k in range(1, 9):
        x = -30 + (k - 1 if k <= 4 else k - 5) * Ls / 3; y = y0 if k <= 4 else y0 + Bs - 2
        for q in finde(t, f"Steg - Pfahl {k}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, -4 + b), (0, -1, 0))
    for k, y in ((1, y0), (2, y0 + Bs)):
        for q in finde(t, f"Steg - Gelaender {k}"): setze(q, lambda a, b, y=y: (-30 + a, y, 10 + T + b), (0, -1, 0))
    for b, (x, y, dr) in enumerate(((-22.0, -35.5, 1.5), (40.0, -35.0, -1.0), (100.0, -34.5, 2.0)), 1):
        platziere(gruppe(t, f"Boot {b}"), x, y, 0.6, dr)

# ---------- Hochsitz, Jagdhuette, Holzpolter ----------
def jagd():
    t = []
    hh = mm(4000); w = mm(1800)
    for k in (1, 2):
        g = unary_union([LineString([(0, 0), (4, hh)]).buffer(0.8), LineString([(w + 8, 0), (w + 4, hh)]).buffer(0.8),
                         LineString([(1, hh * .3), (w + 7, hh * .3)]).buffer(0.6), LineString([(2, hh * .3), (w + 5, hh * .7)]).buffer(0.5)])
        t.append(Teil(f"Hochsitz Bock {k}", g))
    t.append(Teil("Hochsitz Boden", box(0, 0, w + 6, w + 6)))
    t += gebaeude("Kanzel", w + 6, w + 6, mm(1600), 15, "bretter", "pappe", [oeffnung((w + 6) / 2, mm(900), w, mm(500), "offen")], [], [oeffnung((w + 6) / 2, 0, 8, mm(1400), "offen")], [],
                  ueberstand=1.5, boden=False)
    lt = unary_union([LineString([(0, 0), (0, hh * 1.15)]).buffer(0.6), LineString([(7, 0), (7, hh * 1.15)]).buffer(0.6)] + [box(0, y, 7, y + 0.8) for y in frange(2, hh * 1.15, 3)])
    t.append(Teil("Hochsitz Leiter", lt))
    t += gebaeude("Jagdhuette", mm(6000), mm(4500), mm(2800), 35, "bretter", "pappe",
                  [oeffnung(mm(2000), mm(900), mm(900), mm(900), cols=2, rows=2), oeffnung(mm(4300), 0, mm(1000), mm(2000), "tuer")], [], [], [oeffnung(mm(2250), mm(900), mm(800), mm(800), cols=1, rows=2)],
                  ueberstand=4, sockel=mm(400))
    rnd = __import__("random").Random(9)
    for k in (1, 2):
        stirn = unary_union([Point(x, y).buffer(rnd.uniform(1.6, 2.4), 16) for y, xs in ((2, range(0, 9)), (5.6, range(0, 8)), (9.2, range(0, 7))) for x in [2 + i * 3.6 + (y > 3) * 1.8 * ((y - 2) / 3.6) for i in xs]])
        t.append(Teil(f"Holzpolter {k} Stirn A", stirn, [], [list(Point(c.centroid.x, c.centroid.y).buffer(0.8, 8).exterior.coords) for c in geoms(stirn)]))
        t.append(Teil(f"Holzpolter {k} Stirn B", stirn))
        t.append(Teil(f"Holzpolter {k} Kern", box(0, 0, 40, 8)))
    return t

def lay_jagd(t):
    hh = mm(4000); w = mm(1800)
    for k, y in ((1, 0.0), (2, w + 6 - T)):
        for q in finde(t, f"Hochsitz Bock {k}"): setze(q, lambda a, b, y=y: (a - 4, y, b))
    for q in finde(t, "Hochsitz Boden"): setze(q, lambda a, b: (a, b, hh), (0, 0, 1))
    platziere(gruppe(t, "Kanzel"), 0, 0, hh + T)   # auf dem Boden
    for q in finde(t, "Hochsitz Leiter"): setze(q, lambda a, b: (-12 + b * 0.25, w / 2 - 3.5 + a, b * 0.95))
    platziere(gruppe(t, "Jagdhuette"), 60, -10, 0)
    for k in (1, 2):
        x0 = 60 + (k - 1) * 50.0
        for s, dy in (("A", 0.0), ("B", 40.0)):
            for q in finde(t, f"Holzpolter {k} Stirn {s}"): setze(q, lambda a, b, x0=x0, dy=dy: (x0 + a, -56 + dy, b), (0, -1, 0))

# ---------- Spielplatz + Schrebergarten ----------
def spiel_garten():
    t = []
    hs = mm(2500); bs = mm(3000)
    for k in (1, 2):
        g = unary_union([LineString([(-10, 0), (0, hs)]).buffer(0.8), LineString([(10, 0), (0, hs)]).buffer(0.8), LineString([(-6, hs * .4), (6, hs * .4)]).buffer(0.6)])
        t.append(Teil(f"Schaukel Bock {k}", g))
    t.append(Teil("Schaukel Balken", box(0, 0, bs, 1.6)))
    for k in (1, 2):
        t.append(Teil(f"Schaukel Sitz {k}", unary_union([box(-0.3, 4, 0.3, hs - 1), box(-2.5, 3, 2.5, 4)]).union(box(2.2, 4, 2.8, hs - 1))))
    rl = mm(3500)
    t.append(Teil("Rutsche Leiter", unary_union([box(0, 0, 1, mm(2000)), box(6, 0, 7, mm(2000))] + [box(0, y, 7, y + 0.7) for y in frange(2, mm(2000), 3)])))
    t.append(Teil("Rutsche Bahn", box(0, 0, rl, 6), [], [[(0, 1), (rl, 1)], [(0, 5), (rl, 5)]]))
    t.append(Teil("Rutsche Podest", box(0, 0, 8, 8)))
    t.append(Teil("Wippe", unary_union([box(0, 0, mm(3500), 1.5), box(3, 1.5, 4, 5), box(mm(3500) - 4, 1.5, mm(3500) - 3, 5)])))
    t.append(Teil("Wippe Bock", Polygon([(0, 0), (8, 0), (4, 6)])))
    for k in range(1, 5): t.append(Teil(f"Sandkasten {k}", box(0, 0, mm(3000), 3), [], [[(x, 0.4), (x, 2.6)] for x in frange(4, mm(3000), 4)]))
    t += gebaeude("Gartenhaus", mm(3000), mm(2500), mm(2200), 30, "bretter", "pappe",
                  [oeffnung(mm(1000), mm(800), mm(700), mm(700), cols=2, rows=2), oeffnung(mm(2200), 0, mm(800), mm(1800), "tuer")], [], [], [], ueberstand=3)
    for k in range(1, 4):
        for s in range(4):
            t.append(Teil(f"Hochbeet {k} Brett {s+1}", box(0, 0, mm(2000) if s < 2 else mm(1000), 5), [], [[(0, 2.5), (mm(2000) if s < 2 else mm(1000), 2.5)]]))
    gw = unary_union([box(0, 0, mm(3000), mm(2200))]).difference(unary_union([box(1 + i * (mm(3000) - 2) / 3, 1, (i + 1) * (mm(3000) - 2) / 3 - 0.5, mm(2200) - 1) for i in range(3)]))
    for k in (1, 2): t.append(Teil(f"Gewaechshaus Laengswand {k}", gw))
    gg = Polygon([(0, 0), (mm(2000), 0), (mm(2000), mm(2200)), (mm(1000), mm(2900)), (0, mm(2200))]).difference(Polygon([(1, 1), (mm(2000) - 1, 1), (mm(2000) - 1, mm(2200) - 0.5), (mm(1000), mm(2900) - 1.5), (1, mm(2200) - 0.5)]).buffer(-0.3))
    gg = unary_union([gg, box(mm(1000) - 0.5, 0, mm(1000) + 0.5, mm(2900))])
    for k in (1, 2): t.append(Teil(f"Gewaechshaus Giebel {k}", gg))
    for k in range(1, 3): t.append(Teil(f"Gartenzaun {k}", zaun_latten(mm(12000), mm(1000))))
    return t

def lay_spiel_garten(t):
    hs = mm(2500); bs = mm(3000)
    for k, x in ((1, 0.0), (2, bs)):
        for q in finde(t, f"Schaukel Bock {k}"): setze(q, lambda a, b, x=x: (x, a, b))
    for q in finde(t, "Schaukel Balken"): setze(q, lambda a, b: (a, -0.8, hs - 1 + b), (0, -1, 0))
    for k, x in ((1, bs * 0.3), (2, bs * 0.7)):
        for q in finde(t, f"Schaukel Sitz {k}"): setze(q, lambda a, b, x=x: (x + a, 0.0, b))
    for q in finde(t, "Rutsche Leiter"): setze(q, lambda a, b: (60 + b * 0.2, 0.0 + a, b))
    for q in finde(t, "Rutsche Podest"): setze(q, lambda a, b: (60 + mm(2000) * 0.2 + a, -0.5 + b, mm(2000)), (0, 0, 1))
    rl = mm(3500); ang = math.asin(mm(2000) / rl)
    for q in finde(t, "Rutsche Bahn"): setze(q, lambda a, b: (68 + mm(2000) * 0.2 + a * math.cos(ang), 0.5 + b, mm(2000) - a * math.sin(ang)), (math.sin(ang), 0, math.cos(ang)))
    for q in finde(t, "Wippe"): setze(q, lambda a, b: (a, 40.0, 6 + b))
    for q in finde(t, "Wippe Bock"): setze(q, lambda a, b: (mm(1750) - 4 + a, 41.0, b))
    S = mm(3000)
    for k, f in ((1, lambda a, b: (60 + a, 40.0, b)), (2, lambda a, b: (60 + S - a, 40 + S, b)), (3, lambda a, b: (60.0, 40 + S - a, b)), (4, lambda a, b: (60 + S, 40 + a, b))):
        for q in finde(t, f"Sandkasten {k}"): setze(q, f)
    gx, gy = 140.0, 0.0
    platziere(gruppe(t, "Gartenhaus"), gx, gy + 60, 0)
    for k in range(1, 4):
        bx = gx + (k - 1) * 30
        for s, f in ((1, lambda a, b, bx=bx: (bx + a, gy, b)), (2, lambda a, b, bx=bx: (bx + a, gy + mm(1000), b)), (3, lambda a, b, bx=bx: (bx, gy + a, b)), (4, lambda a, b, bx=bx: (bx + mm(2000), gy + a, b))):
            for q in finde(t, f"Hochbeet {k} Brett {s}"): setze(q, f)
    for k, y in ((1, gy + 20), (2, gy + 20 + mm(2000))):
        for q in finde(t, f"Gewaechshaus Laengswand {k}"): setze(q, lambda a, b, y=y: (gx + 60 + a, y, b))
    for k, x in ((1, gx + 60), (2, gx + 60 + mm(3000))):
        for q in finde(t, f"Gewaechshaus Giebel {k}"): setze(q, lambda a, b, x=x: (x, gy + 20 + a, b))
    for k, y in ((1, gy - 10), (2, gy + 110)):
        for q in finde(t, f"Gartenzaun {k}"): setze(q, lambda a, b, y=y: (gx - 10 + a, y, T + b), (0, -1, 0))

# ---------- Weitere Baeume, Hecken, Straeucher ----------
def baum_form2(art, h, rnd):
    if art == "obst":
        kr = unary_union([Point(rnd.uniform(-h * .25, h * .25), rnd.uniform(h * .55, h * .85)).buffer(rnd.uniform(h * .12, h * .2), 20) for _ in range(14)])
        st = unary_union([box(-2.2, 0, 2.2, h * .55), LineString([(0, h * .45), (-h * .2, h * .65)]).buffer(1.2), LineString([(0, h * .45), (h * .2, h * .65)]).buffer(1.2)])
        return unary_union([kr, st])
    if art == "birke":
        kr = unary_union([Point(rnd.uniform(-h * .12, h * .12), rnd.uniform(h * .4, h * .95)).buffer(rnd.uniform(h * .06, h * .11), 16) for _ in range(22)])
        return unary_union([kr, box(-1.6, 0, 1.6, h * .6)])
    if art == "weide":
        kr = unary_union([Point(rnd.uniform(-h * .3, h * .3), rnd.uniform(h * .6, h * .85)).buffer(rnd.uniform(h * .1, h * .16), 16) for _ in range(12)] +
                         [box(x, h * rnd.uniform(.15, .3), x + 1.6, h * .7) for x in frange(-h * .38, h * .38, 3)])
        return unary_union([kr, box(-3, 0, 3, h * .5)])
    if art == "kiefer":
        kr = unary_union([affinity.scale(Point(rnd.uniform(-h * .15, h * .15), rnd.uniform(h * .78, h * .92)).buffer(h * .12, 20), 1.6, 0.6) for _ in range(5)])
        st = unary_union([box(-1.8, 0, 1.8, h * .85), LineString([(0, h * .7), (h * .18, h * .82)]).buffer(1.0)])
        return unary_union([kr, st])
    if art == "strauch":
        return unary_union([Point(rnd.uniform(-h * .3, h * .3), rnd.uniform(h * .25, h * .7)).buffer(rnd.uniform(h * .2, h * .32), 16) for _ in range(8)] + [box(-h * .35, 0, h * .35, h * .3)])
    return baum_form(art, h, rnd)

BAEUME2 = [("obst", 70), ("obst", 60), ("birke", 120), ("birke", 95), ("weide", 90), ("kiefer", 140), ("laub", 150), ("strauch", 22), ("strauch", 18), ("strauch", 26)]
def baeume2():
    import random
    from shapely.prepared import prep as _p
    globals()["prep"] = _p
    t = []
    for i, (art, h) in enumerate(BAEUME2, 1):
        for s in ("A", "B"):
            rnd = random.Random(1000 + i * 10 + (s == "B"))
            f = baum_form2(art, h, rnd)
            f = f.difference(box(-T / 2, -1, T / 2, h / 2)) if s == "A" else f.difference(box(-T / 2, h / 2, T / 2, h + 50))
            f = max(geoms(f), key=lambda g: g.area)
            eng = blattwerk(f, h, rnd)
            if art == "birke": eng += [[(-1.6, y), (rnd.uniform(-1, 0.5), y)] for y in frange(3, h * .55, 3.5)]
            t.append(Teil(f"Baum {i} {art} {h} - {s}", f, [], eng))
    for k in (1, 2):
        rnd = random.Random(2000 + k)
        L = 188.3; hh = mm(1500)
        g = Polygon([(0, 0), (L, 0)] + zufall_kante(0, L, hh - 4, hh + 3, rnd, (2, 4), 2)[::-1]).buffer(0)
        for s in ("A", "B"):
            t.append(Teil(f"Hecke {k} {s}", g, [], blattwerk(g, 0.1, rnd)))
        for j in range(1, 5): t.append(Teil(f"Hecke {k} Abstandhalter {j}", box(0, 0, 4, hh - 4)))
    return t

def lay_baeume2(t):
    breite = {}
    for i, (art, h) in enumerate(BAEUME2, 1):            # Abstand nach Kronenbreite, damit sich nichts beruehrt
        b = [q.outer.bounds for q in finde(t, f"Baum {i} {art} {h} - A") + finde(t, f"Baum {i} {art} {h} - B")]
        breite[i] = max([max(abs(x0_), abs(x1_)) for x0_, _, x1_, _ in b] + [10.0])
    xs, x = {}, 0.0
    for i in range(1, len(BAEUME2) + 1):
        if (i - 1) % 5 == 0: x = 0.0
        else: x += breite[i - 1] + breite[i] + 6
        xs[i] = x
    for i, (art, h) in enumerate(BAEUME2, 1):
        x0, y0 = xs[i], (i - 1) // 5 * 80
        for q in finde(t, f"Baum {i} {art} {h} - A"): setze(q, lambda x, y, x0=x0, y0=y0: (x0 + x, y0, y))
        for q in finde(t, f"Baum {i} {art} {h} - B"): setze(q, lambda x, y, x0=x0, y0=y0: (x0, y0 + x, y))
    for k in (1, 2):
        y = 170.0 + (k - 1) * 25
        for s, dy in (("A", 0.0), ("B", 4 + T)):
            for q in finde(t, f"Hecke {k} {s}"): setze(q, lambda a, b, y=y, dy=dy: (a, y + dy, b), (0, -1, 0) if s == "A" else (0, 1, 0))

# ======================= TECHNIK FUER TiRail =======================
# ---------- Gehaeuse Raspberry Pi 4 + CAN-HAT als Relaisgebaeude ----------
PI = dict(board=(85.0, 56.0), loecher=((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)), luft=2.0,
          abstand=5.0, hoehe=40.0, loch=2.7)
# Pi-4-Masse laut offizieller Zeichnung; abstand = Hoehe der Abstandsbolzen (M2.5)

def pi_gehaeuse():
    p = PI; bw, bh = p["board"]; l = p["luft"]
    Li, Bi, H = bw + 2 * l, bh + 2 * l, p["hoehe"]
    L, B = Li + 2 * T, Bi + 2 * T
    zb_top = p["abstand"] + 1.4                       # Platinenoberkante ueber Bodenplatte-Oberseite
    lu = lambda x0, w, y0, h: [box(x, y0, x + 1.2, y0 + h) for x in frange(x0, x0 + w - 1.2, 3.0)]
    # Traufwand A (y=0): USB-C, 2x micro-HDMI, Audio
    a_oeff = [oeffnung(T + l + 32, p["abstand"] - 1.5, 58, 10.5, "offen")]
    a, _ = wand("Traufwand A", L, H, True, a_oeff, "klinker", 0, 4.0, (H - 6,))
    a.holes += lu(T + 10, 60, H - 15, 7)
    # Traufwand B: Kabelschlitz (CAN, GPIO-Kabel) + Lueftung + Scheinfenster
    b, _ = wand("Traufwand B", L, H, True, [oeffnung(L / 2, zb_top + 12, 34, 7, "offen")], "klinker", 0, 4.0, (H - 6,))
    b.holes += lu(T + 10, 60, H - 15, 7)
    # Giebel B (x=L): USB + Ethernet
    gb, _ = wand("Giebel B", B, H, False, [oeffnung(T + l + 28, zb_top - 0.8, 55, 17.5, "offen")], "klinker", 0, 4.0, (H - 6,))
    # Giebel A (x=0): SD-Karte + Scheintuer
    sd_y = T + l + 28
    ga, _ = wand("Giebel A", B, H, False, [oeffnung(B - sd_y, 0.6, 16, p["abstand"] - 0.4, "offen")], "klinker", 0, 4.0, (H - 6,))
    ga.engrave += [list(box(B * .55, 8, B * .55 + 12, 30).exterior.coords), [(B * .55 + 10, 18), (B * .55 + 10, 20)]]
    t = [a, b, ga, gb]
    hol = [Point(T + l + x, T + l + y).buffer(p["loch"] / 2, 24) for x, y in p["loecher"]]
    hol += [Point(x, y).buffer(1.6, 24) for x in (6, L - 6) for y in (6, B - 6)]
    t.append(Teil("Bodenplatte", box(-6, -6, L + 6, B + 6).difference(box(-7, B * .3, 0, B * .7)).difference(box(L, B * .3, L + 7, B * .7)), hol,
                  [list(box(T + l, T + l, T + l + bw, T + l + bh).exterior.coords)]))
    d = box(-2, -2, L + 2, B + 2)
    vent = [box(x, y, x + 1.2, y + 12) for x in frange(L * .25, L * .75, 3.0) for y in (B * .25, B * .55)]
    t.append(Teil("Dach", d, vent, [[(-1, -1), (L + 1, -1)], [(-1, B + 1), (L + 1, B + 1)]]))
    t.append(Teil("Dach - Fuehrungsrahmen", box(T + 0.3, T + 0.3, L - T - 0.3, B - T - 0.3).difference(box(T + 4, T + 4, L - T - 4, B - T - 4))))
    for k in (1, 2, 3, 4):
        t.append(Teil(f"Attika {k}", box(0, 0, (L + 4) if k < 3 else (B + 4 - 2 * T), 5), [], [[(0, 2.5), ((L + 4) if k < 3 else (B + 4 - 2 * T), 2.5)]]))
    for k in range(1, 5):
        t.append(Teil(f"Abstandsring {k}", Point(0, 0).buffer(3, 24), [Point(0, 0).buffer(p["loch"] / 2, 24)]))
    return t

def lay_pi_gehaeuse(t):
    p = PI; bw, bh = p["board"]; l = p["luft"]
    L, B, H = bw + 2 * l + 2 * T, bh + 2 * l + 2 * T, p["hoehe"]
    for q in finde(t, "Bodenplatte"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    P = {"Traufwand A": (lambda x, y: (x, 0.0, T + y), (0, -1, 0)), "Traufwand B": (lambda x, y: (L - x, B, T + y), (0, 1, 0)),
         "Giebel A": (lambda x, y: (0.0, B - x, T + y), (-1, 0, 0)), "Giebel B": (lambda x, y: (L, x, T + y), (1, 0, 0))}
    for k, (f, n) in P.items():
        for q in finde(t, k): setze(q, f, n)
    for q in finde(t, "Dach"): setze(q, lambda x, y: (x, y, T + H), (0, 0, 1))
    for k, f in ((1, lambda a, b: (-2 + a, -2.0, T + H + T + b)), (2, lambda a, b: (L + 2 - a, B + 2.0, T + H + T + b)),
                 (3, lambda a, b: (-2.0, B + 2 - T - a, T + H + T + b)), (4, lambda a, b: (L + 2, -2 + T + a, T + H + T + b))):
        for q in finde(t, f"Attika {k}"): setze(q, f, None)
    pi = Teil("Pi 3D", box(0, 0, bw, bh)); pi.nur3d = True; pi.mat = "fenster"
    pi.pose = lambda x, y: (T + l + x, T + l + y, T + p["abstand"] + 1.4); pi.aussen = (0, 0, 1); t.append(pi)

# ---------- Servo-Halter SG90 ----------
SV = dict(koerper=(22.8, 12.4), lochabstand=27.8, loch=2.0, achse=5.9, anzahl=8, schraube=3.5, draht_langloch=(12.0, 6.0), hebel=10.0)
# hebel = Abstand Hebel-Ebene vor der Servoplatte (Servo von der Grundplatten-Seite einsetzen)
# achse = Abstand Abtriebswelle von der Koerperkante (SG90 ca. 5,9 mm)

def servo_halter_teile(nr):
    p = SV; kl, kb = p["koerper"]; la = p["lochabstand"]
    t = []
    bl, bb = 50.0, 28.0
    dl, dw = p["draht_langloch"]
    slots = [box(bl / 2 - 9, 6 - TA() / 2, bl / 2 - 3, 6 + TA() / 2), box(bl / 2 + 3, 6 - TA() / 2, bl / 2 + 9, 6 + TA() / 2),
             box(6 - TA() / 2, 10, 6 + TA() / 2, 18), box(bl - 6 - TA() / 2, 10, bl - 6 + TA() / 2, 18)]
    hol = [Point(x, bb - 6).buffer(p["schraube"] / 2, 24) for x in (6, bl - 6)] + slots + \
          [box(bl / 2 - kl / 2 + p["achse"] - dl / 2, 6 + TA() / 2 + p["hebel"] - dw / 2, bl / 2 - kl / 2 + p["achse"] + dl / 2, 6 + TA() / 2 + p["hebel"] + dw / 2)]
    xa = bl / 2 - kl / 2 + p["achse"]
    t.append(trag(Teil(f"Servohalter {nr} - Grundplatte", box(0, 0, bl, bb), hol, [[(xa, 6 + TA() / 2 + 1), (xa, 6 + TA() / 2 + p["hebel"] - dw / 2 - 0.5)]])))
    hh = 34.0
    g = unary_union([box(0, 0, bl, hh), box(bl / 2 - 9, -TA(), bl / 2 - 3, 0.01), box(bl / 2 + 3, -TA(), bl / 2 + 9, 0.01)])
    ho = [box(bl / 2 - kl / 2, hh - 8 - kb, bl / 2 + kl / 2, hh - 8), Point(bl / 2 - la / 2, hh - 8 - kb / 2).buffer(p["loch"] / 2, 16),
          Point(bl / 2 + la / 2, hh - 8 - kb / 2).buffer(p["loch"] / 2, 16), box(4, 4, 6, 4 + TA()), box(bl - 6, 4, bl - 4, 4 + TA())]
    t.append(trag(Teil(f"Servohalter {nr} - Servoplatte", g, ho, [[(bl / 2 - kl / 2 + p["achse"], hh - 8 - kb - 2), (bl / 2 - kl / 2 + p["achse"], hh - 8 - kb - 5)]])))
    for k in (1, 2):
        # Zapfen genau unter dem Schlitz der Grundplatte (y = 10 ... 18 dort, Blech beginnt bei 6 + TA/2)
        t.append(trag(Teil(f"Servohalter {nr} - Knotenblech {k}", unary_union([Polygon([(0, 0), (12, 0), (0, 22)]), box(4 - TA() / 2, -TA(), 12 - TA() / 2, 0.01)]))))
    return t

def servo_halter():
    t = []
    for i in range(1, SV["anzahl"] + 1): t += servo_halter_teile(i)
    s = box(0, 0, 60, 40)
    t.append(Teil("Bohrschablone", s, [Point(30, 20).buffer(3, 24), Point(30 - 19, 20 + 7).buffer(1, 12), Point(30 + 19, 20 + 7).buffer(1, 12)],
                  [[(0, 20), (60, 20)], [(30, 0), (30, 40)], list(box(30 - 25, 20 - 14 + 7, 30 + 25, 20 + 14 + 7).exterior.coords)]))
    return t

def lay_servo_halter(t):
    p = SV; kl, kb = p["koerper"]; bl, bb, hh = 50.0, 28.0, 34.0
    for i in range(1, p["anzahl"] + 1):
        x0 = (i - 1) % 4 * 70.0; y0 = (i - 1) // 4 * 60.0
        for q in finde(t, f"Servohalter {i} - Grundplatte"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + a, y0 + b, hh + TA()), (0, 0, 1))
        for q in finde(t, f"Servohalter {i} - Servoplatte"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + a, y0 + 6 - TA() / 2, hh + TA() - b), (0, -1, 0))
        for k, x in ((1, 6.0), (2, bl - 6.0)):                # Mitte ueber dem Schlitz (Blech mittig gesetzt)
            for q in finde(t, f"Servohalter {i} - Knotenblech {k}"): setze(q, lambda a, b, x0=x0, y0=y0, x=x: (x0 + x, y0 + 6 + TA() / 2 + a, hh + TA() - b))
        sv = Teil(f"SG90 3D {i}", box(0, 0, kl, 22.7)); sv.nur3d = True; sv.mat = "fenster"
        sv.pose = lambda a, b, x0=x0, y0=y0: (x0 + bl / 2 - kl / 2 + a, y0 + 6 + TA() / 2 + 6, hh + TA() - (hh - 8) + kb - b * 0.5); t.append(sv)

# ---------- Gleisbildstellpult ----------
GBS = dict(breite=300.0, tiefe=180.0, hinten=80.0, vorn=25.0, raster=20.0, taster=7.2, led=5.1,
           gleise=[((1, 2), (13, 2)), ((1, 4), (13, 4)), ((3, 2), (5, 4)), ((9, 4), (11, 2)), ((4, 4), (6, 6)), ((6, 6), (10, 6))],
           taster_pos=[(3, 2), (5, 4), (9, 4), (11, 2), (4, 4)], led_pos=[(2, 2), (12, 2), (2, 4), (12, 4), (10, 6)])
# gleise: Strecken im Raster (Spalte, Zeile) -> werden als 3 mm breite Flaechen graviert

def stellpult():
    p = GBS; W, D, Hh, Hv = p["breite"], p["tiefe"], p["hinten"], p["vorn"]
    sl = math.hypot(D - 10, Hh - Hv)
    r = p["raster"]; ox, oy = (W - 14 * r) / 2, (sl - 7 * r) / 2
    P = lambda c: (ox + c[0] * r, oy + c[1] * r)
    spur = unary_union([LineString([P(a), P(b)]).buffer(1.6, cap_style=2) for a, b in p["gleise"]])
    eng = flaeche(spur, 0.25)
    hol = [Point(*P(c)).buffer(p["taster"] / 2, 32) for c in p["taster_pos"]] + [Point(*P(c)).buffer(p["led"] / 2, 24) for c in p["led_pos"]]
    for c in p["taster_pos"]:
        eng.append(list(Point(*P(c)).buffer(p["taster"] / 2 + 2, 32).exterior.coords))
    eng.append(list(box(4, 4, W - 4, sl - 4).exterior.coords))
    t = [Teil("Pultplatte", box(0, 0, W, sl), hol, eng)]
    wange = Polygon([(0, 0), (D, 0), (D, Hh), (10, Hv), (0, Hv)])
    for k in (1, 2):
        t.append(Teil(f"Seitenwange {k}", unary_union([wange, box(20, -T, 40, 0.01), box(D - 40, -T, D - 20, 0.01)])))
    sl_ = [box(T, 20, 2 * T, 40), box(T, D - 40, 2 * T, D - 20), box(W - 2 * T, 20, W - T, 40), box(W - 2 * T, D - 40, W - T, D - 20)]
    t.append(Teil("Boden", box(0, 0, W, D), sl_ + [Point(x, y).buffer(2, 16) for x in (20, W - 20) for y in (D - 15,)] + [box(W / 2 - 15, D - 25, W / 2 + 15, D - 15)], []))
    t.append(Teil("Rueckwand", box(0, 0, W - 4 * T, Hh - T), [box((W - 4 * T) / 2 - 12, 5, (W - 4 * T) / 2 + 12, 13)], []))
    t.append(Teil("Frontleiste", box(0, 0, W - 4 * T, Hv - T)))
    return t

def lay_stellpult(t):
    p = GBS; W, D, Hh, Hv = p["breite"], p["tiefe"], p["hinten"], p["vorn"]
    sl = math.hypot(D - 10, Hh - Hv); ca, sa = (D - 10) / sl, (Hh - Hv) / sl
    for q in finde(t, "Boden"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for k, x in ((1, 1.5 * T), (2, W - 1.5 * T)):          # Mitte ueber den Bodenschlitzen
        for q in finde(t, f"Seitenwange {k}"): setze(q, lambda a, b, x=x: (x, a, T + b))
    for q in finde(t, "Rueckwand"): setze(q, lambda a, b: (2 * T + a, D - T, T + b), (0, 1, 0))
    for q in finde(t, "Frontleiste"): setze(q, lambda a, b: (2 * T + a, 0.0, T + b), (0, -1, 0))
    for q in finde(t, "Pultplatte"): setze(q, lambda a, b: (a, 10 + b * ca, T + Hv + b * sa), (0, -sa, ca))

# ======================= WEICHENANTRIEB + SIGNALE =======================
def weichenantrieb():
    """Ein SG90-Halter mit Servo, Hebel, Stelldraht und Ausschnitt der Anlagenplatte (zum Verstehen und fuer FreeCAD)."""
    return servo_halter_teile(1)

def lay_weichenantrieb(t):
    p = SV; kl, kb = p["koerper"]; bl, bb, hh = 50.0, 28.0, 34.0
    zb = hh + TA()
    for q in finde(t, "Servohalter 1 - Grundplatte"): setze(q, lambda a, b: (a, b, zb), (0, 0, -1))
    for q in finde(t, "Servohalter 1 - Servoplatte"): setze(q, lambda a, b: (a, 6.0, zb - b))
    for k, x in ((1, 6.0), (2, bl - 6.0)):
        for q in finde(t, f"Servohalter 1 - Knotenblech {k}"): setze(q, lambda a, b, x=x: (x, 6 + TA() / 2 + a, zb - b))
    z_lo = zb - (hh - 8); x0 = bl / 2 - kl / 2; ys = 6 + TA() / 2
    t += quader3d("SG90 Unterteil", x0, ys - TA() - 15.9, z_lo, kl, 15.9 + TA(), kb, "servo")
    t += quader3d("SG90 Laschen", x0 - 4.7, ys, z_lo, kl + 9.4, 2.5, kb, "servo")
    t += quader3d("SG90 Oberteil", x0, ys + 2.5, z_lo, kl, 4.3, kb, "servo")
    xa = x0 + p["achse"]; zm = z_lo + kb / 2; yh = 6 + TA() / 2 + p["hebel"]
    t += quader3d("SG90 Welle", xa - 2, ys + 6.8, zm - 2, 4, yh - ys - 6.8, 4, "weiss")
    t += quader3d("Servohebel", xa - 2, yh, zm - 2, 4, 1.2, 16, "weiss")
    t.append(seil("Stelldraht", (xa, yh + 0.6, zm + 13), (xa, yh + 0.6, zb + TA() + 20)))

SIG = dict(led=(1.6, 0.8), licht=1.0, kanal=0.8, mast_b=3.5, fuss=8.0, anzahl=2)
# led = SMD-Bauform (0603: 1,6 x 0,8 mm; 0402: 1,0 x 0,5 mm), licht = Lichtpunkt-Durchmesser,
# kanal = Breite der gravierten Drahtrille, fuss = Steckfuss unter der Grundplatte

SIGNALTYPEN = {
    "Ks-Hauptsignal": dict(hoehe=mm(5000), schirm=(9.0, 16.0), form="rund", leds=[(0, -3.5), (0, -8.0), (0, -12.5)], schild=True),
    "Ks-Vorsignal":   dict(hoehe=mm(4000), schirm=(9.0, 11.0), form="rund", leds=[(0, -3.5), (0, -7.5)], schild=False),
    "Blocksignal":    dict(hoehe=mm(4500), schirm=(8.0, 13.0), form="bogen", leds=[(0, -4.0), (0, -9.0)], schild=True),
    "Zwergsignal":    dict(hoehe=0.0, schirm=(8.0, 8.5), form="kasten", leds=[(-2.0, -2.5), (2.0, -2.5), (0, -6.0)], schild=False),
}

def signal_profil(typ):
    s = SIGNALTYPEN[typ]; p = SIG
    b = p["mast_b"]; hm = s["hoehe"]; w, h = s["schirm"]; f = p["fuss"]
    if s["form"] == "kasten":
        top = h
        prof = unary_union([box(-w / 2, 0, w / 2, h).buffer(0.8, join_style=1).intersection(box(-w, 0, w, h + 1)), box(-b / 2, -f, b / 2, 0.01)])
    else:
        top = hm + h * 0.6
        sch = box(-w / 2, top - h, w / 2, top)
        sch = sch.buffer(-1.5).buffer(1.5) if s["form"] == "rund" else unary_union([box(-w / 2, top - h, w / 2, top - w / 2), Point(0, top - w / 2).buffer(w / 2, 48)])
        prof = unary_union([box(-b / 2, -f, b / 2, top - h + 1), sch])
    leds = [(x, top + y) for x, y in s["leds"]]
    return prof, leds, top

def signale():
    p = SIG; t = []
    lw, lh = p["led"]
    for typ in SIGNALTYPEN:
        prof, leds, top = signal_profil(typ)
        s = SIGNALTYPEN[typ]
        for n in range(1, p["anzahl"] + 1):
            nm = f"{typ} {n}"
            bot = prof.bounds[1]
            rille = unary_union([LineString([(x, y), (0, y - 1.5), (0, bot - 1)]).buffer(p["kanal"] / 2) for x, y in leds]).intersection(prof.buffer(-0.3))
            eng = flaeche(rille, 0.2)
            t.append(Teil(f"{nm} - Rueckwand", prof, [], eng))
            t.append(Teil(f"{nm} - LED-Lage", prof, [box(x - lw / 2 - 0.1, y - lh / 2 - 0.1, x + lw / 2 + 0.1, y + lh / 2 + 0.1) for x, y in leds], []))
            feng = []
            if s["schild"] and s["hoehe"] > 0:
                ys = top - s["schirm"][1] - 3
                feng += [[(-p["mast_b"] / 2 + 0.4, y), (p["mast_b"] / 2 - 0.4, y)] for y in frange(ys - 9, ys, 1.5)]
                feng.append(list(box(-p["mast_b"] / 2 + 0.3, ys - 9, p["mast_b"] / 2 - 0.3, ys).exterior.coords))
            feng.append([(-p["mast_b"] / 2, 0), (p["mast_b"] / 2, 0)])
            feng += [list(Point(x, y).buffer(p["licht"] / 2 + 0.6, 24).exterior.coords) for x, y in leds]
            t.append(Teil(f"{nm} - Front", prof, [Point(x, y).buffer(p["licht"] / 2, 24) for x, y in leds], feng))
            for i, (x, y) in enumerate(leds, 1):
                sch = Point(0, 0).buffer(p["licht"] / 2 + 1.2, 32).difference(Point(0, 0).buffer(p["licht"] / 2 + 0.5, 32)).intersection(box(-3, 0, 3, 3))
                t.append(Teil(f"{nm} - Schute {i}", sch))
    return t

def lay_signale(t):
    p = SIG; x = 0.0
    for typ in SIGNALTYPEN:
        prof, leds, top = signal_profil(typ)
        for n in range(1, p["anzahl"] + 1):
            nm = f"{typ} {n}"
            for k, (lage, y) in enumerate((("Rueckwand", 3), ("LED-Lage", 2), ("Front", 0))):
                for q in finde(t, f"{nm} - {lage}"):
                    setze(q, lambda a, b, x=x, y=y * dicke(q): (x + a, y, b), (0, -1, 0) if lage == "Front" else (0, 1, 0))
            for i, (lx, ly) in enumerate(leds, 1):
                for q in finde(t, f"{nm} - Schute {i}"):
                    setze(q, lambda a, b, lx=lx, ly=ly, x=x: (x + lx + a, -b * 0.4, ly + b * 0.2 + 0.2))
            x += 20.0

# ======================= STRASSENLAMPEN mit vorverdrahteten SMD-LEDs =======================
LAMPEN = dict(anzahl=dict(Peitsche=4, Pilz=4, Kandelaber=4, Wand=4, Doppel=2), led=(1.6, 0.8), kanal=0.6, fuss=8.0)
# anzahl je Bauform; led = SMD-Bauform (0603: 1,6 x 0,8 mm, 0402: 1,0 x 0,5 mm); kanal = Drahtkanal in der LED-Lage
# Aufbau wie die SMD-Signale: Rueckwand - LED-Lage (Kanal + LED-Tasche) - Front, immer 1,5 mm (am besten Sperrholz/MDF)
# Die LED liegt in der Leuchte mit der Lichtseite nach unten; das Licht tritt durch den Lichtschlitz an der Unterseite aus.

def _mast(h0, h1, b0, b1):
    """Mast als Trapez von Hoehe h0 (Breite b0) bis h1 (Breite b1)."""
    return Polygon([(-b0 / 2, h0), (b0 / 2, h0), (b1 / 2, h1), (-b1 / 2, h1)])

def lampen_profil(art):
    """Seitenansicht (Silhouette), LED-Positionen (Mitte der LED, Lichtaustritt nach unten) und Drahtweg."""
    f = LAMPEN["fuss"]
    if art == "Peitsche":                        # Peitschenleuchte, Mast 8 m, Ausleger 1,8 m
        H = mm(8000); R = 10.0; A = mm(1800)
        mast = _mast(-f, H - R, 3.0, 2.2)
        bogen = LineString([(0, H - R)] + [(R - R * math.cos(math.radians(a)), H - R + R * math.sin(math.radians(a))) for a in range(0, 91, 10)] + [(A, H)]).buffer(1.1)
        kopf = box(A - 6, H - 2.6, A + 9, H + 0.8).buffer(0.6, join_style=1)
        led = [(A + 1.5, H - 2.6 + 0.9)]
        weg = [[led[0], (A, H), (R, H), (0, H - R), (0, -f)]]
        prof = unary_union([mast, bogen, kopf])
    elif art == "Doppel":                        # Doppelausleger (Bahnhofstrasse, Platz)
        H = mm(8000); R = 8.0; A = mm(1600)
        mast = _mast(-f, H - R, 3.2, 2.4)
        teile = [mast]; led = []; weg = []
        for sg in (-1, 1):
            bg = LineString([(0, H - R)] + [(sg * (R - R * math.cos(math.radians(a))), H - R + R * math.sin(math.radians(a))) for a in range(0, 91, 10)] + [(sg * A, H)]).buffer(1.1)
            kp = box(sg * A - 6, H - 2.6, sg * A + 6, H + 0.8).buffer(0.6, join_style=1)
            teile += [bg, kp]; led.append((sg * A, H - 2.6 + 0.9))
            weg.append([led[-1], (sg * A, H), (sg * R, H), (0, H - R), (0, -f)])
        prof = unary_union(teile)
    elif art == "Pilz":                          # Pilz-/Aufsatzleuchte, 4 m, Wohnstrasse/Park
        H = mm(4000)
        mast = _mast(-f, H, 2.6, 2.0)
        hut = affinity.scale(Point(0, 0).buffer(1.0, 48), 6.0, 3.5).intersection(box(-7, 0, 7, 4)).buffer(0)
        hut = affinity.translate(hut, 0, H + 1.2)
        unter = box(-3.5, H, 3.5, H + 1.4)
        prof = unary_union([mast, hut, unter, box(-0.6, H + 4.4, 0.6, H + 5.4)])
        led = [(0, H + 1.2 + 0.0)]
        weg = [[led[0], (0, -f)]]
    elif art == "Kandelaber":                    # historische Gaslaterne (Kandelaber), 3,5 m
        H = mm(3500)
        fuss_ = Polygon([(-3.5, 0), (3.5, 0), (2.4, 6), (1.6, 7), (-1.6, 7), (-2.4, 6)])
        mast = _mast(-f, H, 2.2, 1.6)
        ringe = [box(-2.0, y, 2.0, y + 0.8) for y in (9.0, H - 3.0)]
        lat = Polygon([(-2.6, H), (2.6, H), (3.8, H + 8.5), (-3.8, H + 8.5)])
        dach = Polygon([(-4.6, H + 8.5), (4.6, H + 8.5), (0, H + 12.0)])
        knauf = Point(0, H + 12.6).buffer(0.9, 24)
        prof = unary_union([fuss_, mast] + ringe + [lat, dach, knauf])
        led = [(0, H + 8.5 - 0.9)]
        weg = [[led[0], (0, H), (0, -f)]]
    else:                                        # Wandleuchte mit Schwanenhals (Hauswand, Bahnhofsgebaeude)
        H = 0.0
        platte = box(-2.0, -4.0, 0.0, 10.0).buffer(0.4, join_style=1)
        hals = LineString([(0, 6)] + [(6 - 6 * math.cos(math.radians(a)), 6 + 4 * math.sin(math.radians(a))) for a in range(0, 181, 15)]).buffer(0.9)
        glocke = Polygon([(10.0, 5.2), (14.0, 5.2), (15.2, 1.2), (8.8, 1.2)])
        prof = unary_union([platte, hals, glocke, box(11.4, 5.0, 12.6, 6.4)])
        led = [(12.0, 1.2 + 0.9)]
        weg = [[led[0], (12, 5.5), (12, 6), (6, 10), (0, 6), (-1.0, 6), (-1.0, -4.0)]]
    return prof, led, weg

def strassenlampen():
    p = LAMPEN; lw, lh = p["led"]; t = []
    for art, n in p["anzahl"].items():
        prof, leds, wege = lampen_profil(art)
        for k in range(1, n + 1):
            nm = f"Leuchte {art} {k}"
            kanal = unary_union([LineString(w).buffer(p["kanal"] / 2) for w in wege]).intersection(prof.buffer(-0.45))
            tasche = [box(x - lw / 2 - 0.1, y - lh / 2 - 0.1, x + lw / 2 + 0.1, y + lh / 2 + 0.1) for x, y in leds]
            licht = [box(x - lw / 2 + 0.1, y - 0.9 - 0.6, x + lw / 2 - 0.1, y) for x, y in leds]          # Lichtschlitz nach unten
            led_lage = prof.difference(unary_union([kanal] + tasche + licht))
            t.append(Teil(f"{nm} - Rueckwand", prof, [], [l for g_ in geoms(kanal) for l in [list(g_.exterior.coords)]]))
            for i, g_ in enumerate(geoms(led_lage), 1):
                if g_.area > 0.5: t.append(Teil(f"{nm} - LED-Lage" + (f" {i}" if i > 1 else ""), g_, [], []))
            eng = []
            if art == "Kandelaber":
                lat_f = [box(-2.2, prof.bounds[3] - 12.6 - 7.6, -0.4, prof.bounds[3] - 12.6 - 1.0 + 0.0), box(0.4, prof.bounds[3] - 12.6 - 7.6, 2.2, prof.bounds[3] - 12.6 - 1.0)]
                t.append(Teil(f"{nm} - Front", prof, lat_f, eng))      # Fenster: Klarsichtfolie dahinter kleben
            else:
                t.append(Teil(f"{nm} - Front", prof, [], eng))
    return t

def lay_strassenlampen(t):
    p = LAMPEN; x = 0.0
    for art, n in p["anzahl"].items():
        prof, leds, wege = lampen_profil(art)
        w = prof.bounds[2] - prof.bounds[0]
        for k in range(1, n + 1):
            nm = f"Leuchte {art} {k}"
            x0 = x - prof.bounds[0]
            for lage, y in (("Rueckwand", 3 * L15), ("Front", 0.0)):
                for q in finde(t, f"{nm} - {lage}"):
                    setze(q, lambda a, b, x0=x0, y=y: (x0 + a, y, b + LAMPEN["fuss"]), (0, -1, 0) if lage == "Front" else (0, 1, 0))
            for q in t:
                if q.name.startswith(f"{nm} - LED-Lage"):
                    setze(q, lambda a, b, x0=x0: (x0 + a, 2 * L15, b + LAMPEN["fuss"]), (0, 1, 0))
            x += w + 8.0

# ======================= WEICHENANTRIEB C-GLEIS (nach Thingiverse 2155183) =======================
CG = dict(seiten=["L", "R"], saetze=1, arm_varianten=True)
# seiten: Grundplatte fuer linke und/oder rechte C-Gleis-Weiche; saetze: Anzahl kompletter Antriebe je Seite
# arm_varianten: zusaetzlich die 4 Stellarme mit Versatz +1 / 0 / -1 / -2 mm zum Justieren

from shapely.geometry import shape
from shapely.affinity import translate, scale
_CG_DATEN = None
def _cg_daten():
    global _CG_DATEN
    if _CG_DATEN is None:
        import json, os
        _CG_DATEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "weiche_cgleis.json")))
    return _CG_DATEN

def _cg_lagen(name, t=None):
    d = _cg_daten()[name]
    t = T if t is None else t
    k = min(d, key=lambda s: abs(float(s) - t))
    return [shape(l) for l in d[k][0]["lagen"]]

def _cg_deckel_lage(g):
    # Oberteil liegt im Original gedreht gedruckt: spiegeln, damit die Schraubloecher ueber denen der Grundplatte liegen
    return translate(scale(g, 1, -1, origin=(0, 0)), 40.14, -13.17)

def weichenantrieb_cgleis():
    p = CG; t = []
    for s in p["seiten"]:
        for n in range(1, p["saetze"] + 1):
            nm = f"C-Antrieb {s}{n}"
            for i, g in enumerate(_cg_lagen(f"grundplatte_{s}"), 1):
                t.append(Teil(f"{nm} - Grundplatte Lage {i}", translate(g, 40, 13)))
            for i, g in enumerate(_cg_lagen("deckel"), 1):
                t.append(Teil(f"{nm} - Servorahmen Lage {i}", translate(_cg_deckel_lage(g), 40, 13)))
            for g in _cg_lagen("arm", 1.5):
                t.append(Teil(f"{nm} - Stellarm", translate(g, 40, 6)))
    if p["arm_varianten"]:
        g = _cg_lagen("arm_varianten", 1.5)[0]
        for i, a in enumerate(sorted(getattr(g, "geoms", [g]), key=lambda q: q.bounds[1]), 1):
            t.append(Teil(f"Stellarm Variante {i}", translate(a, 42, -a.bounds[1])))
    return t

def lay_weichenantrieb_cgleis(t):
    p = CG; x = 0.0
    hg = len(_cg_lagen("grundplatte_L")) * T
    hd = len(_cg_lagen("deckel")) * T
    for s in p["seiten"]:
        for n in range(1, p["saetze"] + 1):
            nm = f"C-Antrieb {s}{n}"
            for i in range(1, 9):
                for q in finde(t, f"{nm} - Grundplatte Lage {i}"):
                    setze(q, lambda a, b, i=i, x=x: (x + a - 40, b - 13, (i - 1) * T), (0, 0, 1))
            z = hg + 2.5   # Servolaschen zwischen Grundplatte und Rahmen
            for i in range(1, 9):
                for q in finde(t, f"{nm} - Servorahmen Lage {i}"):
                    setze(q, lambda a, b, i=i, x=x: (x + a - 40, b - 13, z + (i - 1) * T), (0, 0, 1))
            for q in finde(t, f"{nm} - Stellarm"):
                setze(q, lambda a, b, x=x: (x + a - 40, b - 6 + 20, z + hd + 8), (0, 0, 1))
            # SG90 als Dummy, Koerper durch Fenster der Grundplatte
            t += quader3d(f"{nm} SG90", x + 12.73 - 11.4, -1.93 - 6.2, hg + 2.5 - 15.9, 22.8, 12.4, 22.7, "servo")
            x += 110.0
    k = 0
    for q in t:
        if q.name.startswith("Stellarm Variante"):
            setze(q, lambda a, b, k=k: (a - 42, -40 - 14 * k + b, 0), (0, 0, 1)); k += 1

# ======================= KIRMES: RIESENRAD, KARUSSELL, ACHTERBAHN =======================
RR = dict(d=mm(22000), n=12, breite=mm(4000), platte=(200.0, 172.0), achse=3.0, stange=2.0,
          antrieb=True, ritzel=12, rad=90, modul=1.0)
# d = Raddurchmesser, n = Anzahl Gondeln, breite = Abstand der beiden Radkraenze,
# achse = Radachse (Messing/Stahl), stange = Gondelachsen (Messingrohr/-draht) zwischen den Kraenzen
# antrieb: MG996R 360 Grad (Masse wie Seilbahn, SB) an A-Bock 1, Ritzel ritzel Z. -> Zahnkranz rad Z. am Radkranz 1
#   (Modul modul); das Rad laeuft mit 2 Kugellagern 623ZZ auf der festen Achse

def rr_mass():
    p = RR; R = p["d"] / 2
    hb = 18.0                                   # Buegel: Drehpunkt bis Gondeldach
    hg = 1.5 + mm(1900) + 1.5 + 0.8            # Gondel: Boden bis Dachoberkante
    zp = 2 * T                                  # Oberkante Grundplatte (2 Lagen)
    zn = zp + 8.0 + hg + hb + (R - 1.0)         # Nabenhoehe: unterste Gondel 8 mm ueber der Platte
    # A-Boecke ausserhalb der Kraenze; auf der Antriebsseite Platz fuer 2 Distanzscheiben, Zahnkranz und Fuehrungsscheibe
    ya = p["breite"] / 2 + T / 2 + (3.0 * L15 + G3 + 0.5 + TA() / 2 if p["antrieb"] else 5.0 - TA() / 2)
    ax = (p["ritzel"] + p["rad"]) * p["modul"] / 2 + 0.15
    return dict(R=R, hb=hb, hg=hg, zp=zp, zn=zn, ya=ya, fuss=0.42 * zn, ax=ax, zs=zn - ax)

def rr_strebe_z(k):
    """Ansatz der Seitenstrebe unter der Nabe: auf der Antriebsseite (Streben 1, 2) tiefer, damit der Servo Platz hat."""
    return 75.0 if (RR["antrieb"] and k in (1, 2)) else 30.0

def rr_y():
    """y-Lagen (relativ zur Mitte, Antriebsseite negativ). Stapel ab Radkranz 1 aussen:
    Distanzscheibe 1, Distanzscheibe 2 (Ebene der inneren Fuehrungsscheibe), Zahnkranz/Ritzel, aeussere Fuehrungsscheibe, Horn."""
    p = RR; m = rr_mass(); by = p["breite"] / 2
    yr = -(by + T / 2)                               # Aussenseite Radkranz 1
    yd1, yd2 = yr - 0.5 * L15, yr - 1.5 * L15        # Distanzscheiben
    yz = yr - 2 * L15 - G3 / 2                       # Zahnkranz und Ritzel (3 mm)
    yfa = yr - 2 * L15 - G3 - L15 / 2                # aeussere Fuehrungsscheibe
    yh = yr - 3 * L15 - G3                           # Hornoberseite
    yfl = yh - SB["servo_horn"]                      # Unterseite Servolaschen = Innenseite Servoplatte
    return dict(yd1=yd1, yd2=yd2, yz=yz, yfi=yd2, yfa=yfa, yh=yh, yfl=yfl, ysp=yfl - TA() / 2, yb=-(m["ya"] + TA() / 2))

def rr_fuehrung_r():
    """Radius der Fuehrungsscheiben: reicht 3,5 mm ueber den Zahnkranz-Kopfkreis, bleibt aber auf dessen vollem Rand."""
    p = RR; m = rr_mass()
    rk = p["rad"] * p["modul"] / 2 + p["modul"]          # Kopfkreis Zahnkranz
    rf = p["rad"] * p["modul"] / 2 - 1.25 * p["modul"]    # Fusskreis (darunter beginnen die Speichenfenster bei rf - 2,5)
    return min(m["ax"] - (rk - 3.5), m["ax"] - (rf - 2.5) - 0.8)

def rr_distanz():
    y = rr_y(); return y["yb"] - y["yfl"]

def riesenrad():
    p = RR; m = rr_mass(); R, zn = m["R"], m["zn"]; n = p["n"]
    t = []
    # Radkraenze: Aussenring, Innenring, Speichen, Nabe; Loecher fuer Gondelachsen und Radachse
    ra = Point(0, 0).buffer(R + 2.5, 160).difference(Point(0, 0).buffer(R - 3.5, 160))
    ri = Point(0, 0).buffer(R * 0.55 + 1.5, 128).difference(Point(0, 0).buffer(R * 0.55 - 1.5, 128))
    sp = [LineString([(0, 0), radial(R, 360 * k / (2 * n) + 7.5)]).buffer(1.0) for k in range(2 * n)]
    dia = [LineString([radial(R * 0.55, 360 * k / n), radial(R - 1, 360 * (k + 0.5) / n)]).buffer(0.8) for k in range(n)] + \
          [LineString([radial(R * 0.55, 360 * (k + 1) / n), radial(R - 1, 360 * (k + 0.5) / n)]).buffer(0.8) for k in range(n)]
    kranz = unary_union([ra, ri, Point(0, 0).buffer(12, 64)] + sp + dia)
    KLD = SB["kugellager"]["D"]
    loe = [Point(*radial(R - 1.0, 360 * k / n - 90)).buffer(p["stange"] / 2 + 0.05, 16) for k in range(n)] + \
          [Point(0, 0).buffer(KLD / 2, 48)]                  # Sitz fuer Kugellager 623ZZ
    gl = [list(Point(*radial(R - 1.0, 360 * k / n - 90)).buffer(2.0, 16).exterior.coords) for k in range(n)]
    for k in (1, 2):
        t.append(Teil(f"Riesenrad - Radkranz {k}", kranz, list(loe), gl))
        if not (k == 1 and p["antrieb"]):
            t.append(Teil(f"Riesenrad - Nabe {k}", Point(0, 0).buffer(9, 48), [Point(0, 0).buffer(KLD / 2, 48)]))
    # A-Boecke (je Seite einer) mit Fachwerk
    fu, st = m["fuss"], 3.5
    bock = [LineString([(-fu, 0), (0, zn)]).buffer(st, cap_style=2), LineString([(fu, 0), (0, zn)]).buffer(st, cap_style=2),
            box(-fu - 4, 0, fu + 4, 5)]
    for k in range(1, 4):
        z = zn * k / 4; w = fu * (1 - k / 4)
        bock.append(box(-w, z - 1.2, w, z + 1.2))
        z0 = zn * (k - 1) / 4; w0 = fu * (1 - (k - 1) / 4)
        bock += [LineString([(-w0 + 2, z0 + 2), (w - 1, z - 1)]).buffer(0.8), LineString([(w0 - 2, z0 + 2), (-w + 1, z - 1)]).buffer(0.8)]
    bock.append(Point(0, zn).buffer(7, 48))
    bock = unary_union(bock).intersection(box(-fu - 10, 0, fu + 10, zn + 10))
    bock = unary_union([bock, box(-fu - 3, -T, -fu + 3, 0.01), box(fu - 3, -T, fu + 3, 0.01)])
    for k in (1, 2):
        bk, lo = bock, [Point(0, zn).buffer(p["achse"] / 2 + 0.05, 24)]
        if k == 1 and p["antrieb"]:
            bk = unary_union([bock, Point(0, m["zs"]).buffer(17, 64)])
            lo = lo + [Point(0, m["zs"]).buffer(12, 64)]
        t.append(trag(Teil(f"Riesenrad - A-Bock {k}", bk, lo)))
    # Seitenstreben (aussen, quer zum Rad)
    def strebe(zo):
        s_ = unary_union([LineString([(0, zn - zo), (45, 0)]).buffer(2.5, cap_style=2), box(0, zn - zo - 10, 3, zn - zo + 8), box(40, -T, 46, 0.01)])
        return s_.intersection(box(0, -T, 60, zn))
    for k in range(1, 5):
        t.append(Teil(f"Riesenrad - Seitenstrebe {k}", strebe(rr_strebe_z(k))))
    # Antrieb: Zahnkranz am Radkranz 1 (zugleich Lagersitz), Ritzel auf dem Servohorn, Servoplatte auf 2 Distanzstuecken
    if p["antrieb"]:
        t.append(zahnrad("Riesenrad - Antrieb Zahnkranz", p["rad"], p["modul"], SB["kugellager"]["D"], speichen=True))
        for k in (1, 2):                                 # Distanzscheiben (zugleich Lagersitz)
            t.append(Teil(f"Riesenrad - Antrieb Distanzscheibe {k}", Point(0, 0).buffer(36, 96), [Point(0, 0).buffer(SB["kugellager"]["D"] / 2, 48)]))
        t.append(zahnrad("Riesenrad - Antrieb Ritzel", p["ritzel"], p["modul"], 3.2))
        # Fuehrungsscheiben beidseits des Ritzels: ragen ueber den Zahnkranz und fuehren ihn seitlich
        for k in (1, 2):
            t.append(Teil(f"Riesenrad - Antrieb Fuehrungsscheibe {k}", Point(0, 0).buffer(rr_fuehrung_r(), 48), [Point(0, 0).buffer(1.6, 24)]))
        kl, kb = SB["servo"]; la, lq = SB["servo_lochabstand"], SB["servo_lochquer"]
        zc = -(kl / 2 - SB["servo_achse"])               # Koerpermitte relativ zur Welle (Welle oben)
        sp_ = box(-16.5, zc - 30, 16.5, zc + 30)
        lo = [box(-kb / 2 - 0.2, zc - kl / 2 - 0.2, kb / 2 + 0.2, zc + kl / 2 + 0.2)] + \
             [Point(sx * lq / 2, zc + sz * la / 2).buffer(SB["servo_loch"] / 2, 16) for sx in (-1, 1) for sz in (-1, 1)]
        t.append(trag(Teil("Riesenrad - Servoplatte", sp_, lo)))
        for k in (1, 2):
            t.append(Teil(f"Riesenrad - Distanzstueck {k}", box(0, -8, rr_distanz(), 8)))
    # Grundplatte (2 Lagen) mit Schlitzen fuer die Boecke und Streben, Einstiegspodest mit Treppe
    L, B = p["platte"]
    sl = [box(L / 2 + s * fu - 3, B / 2 + sy * m["ya"] - TA() / 2, L / 2 + s * fu + 3, B / 2 + sy * m["ya"] + TA() / 2) for s in (-1, 1) for sy in (-1, 1)]
    sl += [box(L / 2 + sx * fu * rr_strebe_z(1 if sy < 0 else 3) / zn - T / 2 - 0.05, B / 2 + sy * (m["ya"] + T / 2 + 40) - (3 if sy < 0 else -0) - (6 if sy < 0 else 0) + (0 if sy < 0 else 0),
               L / 2 + sx * fu * rr_strebe_z(1 if sy < 0 else 3) / zn + T / 2 + 0.05, B / 2 + sy * (m["ya"] + T / 2 + 40) + (6 if sy > 0 else 0) - (0 if sy > 0 else 0))
           for sx in (-1, 1) for sy in (-1, 1)]
    t.append(Teil("Riesenrad - Grundplatte oben", box(0, 0, L, B), sl, textur(box(0, 0, L, B), "platten")))
    t.append(Teil("Riesenrad - Grundplatte unten", box(0, 0, L, B)))
    t.append(Teil("Riesenrad - Podest", box(0, 0, 44, 34), [], textur(box(0, 0, 44, 34), "bretter")))
    for k in range(1, (2 if T < 2 else 0) + 1):          # Podest-Oberkante unter dem Boden der untersten Gondel
        t.append(Teil(f"Riesenrad - Podest Lage {k}", box(0, 0, 44, 34)))
    t.append(Teil("Riesenrad - Kassenhaus Schild", box(0, 0, 30, 8), [], [[(3, 4), (27, 4)]]))
    # Gondeln
    Lg_, Bg_ = mm(2200), mm(1600); hw = mm(1900)
    yd = 1.5 + hw                                     # Wand-Unterkante (auf dem Boden) bis Drehpunkt: s. lay
    hp = m["hg"] + m["hb"] + 3.0 - 1.5                # Drehpunkt ueber Wand-Unterkante
    for g in range(1, n + 1):
        gt = [q for q in gondel(g) if not q.name.endswith("Gehaenge")]
        for q in gt:
            if q.name.endswith(("Traufwand A", "Traufwand B")):
                # Seitenwand und Aufhaengung aus einem Teil: Arm in Wandmitte bis zum Drehpunkt
                arm = unary_union([box(Lg_ / 2 - 2.0, hw - 1.0, Lg_ / 2 + 2.0, hp), Point(Lg_ / 2, hp).buffer(2.6, 32),
                                   Polygon([(Lg_ / 2 - 6, hw), (Lg_ / 2 + 6, hw), (Lg_ / 2 + 2, hw + 4), (Lg_ / 2 - 2, hw + 4)])])
                q.outer = unary_union([q.outer, arm])
                q.holes.append(Point(Lg_ / 2, hp).buffer(p["stange"] / 2 + 0.15, 16))
            if q.name.endswith(" - Dach"):
                # Aussparungen fuer die Arme im Dachueberstand
                for y0, y1 in ((-0.1, 0.8 + 0.15), (0.8 + Bg_ - 0.15, Bg_ + 1.7)):
                    q.holes.append(box(0.8 + Lg_ / 2 - 2.2, y0, 0.8 + Lg_ / 2 + 2.2, y1))
        t += gt
    return t

def lay_riesenrad(t):
    p = RR; m = rr_mass(); R, zn, n = m["R"], m["zn"], p["n"]
    L, B = p["platte"]; cx, cy = L / 2, B / 2; by = p["breite"] / 2
    for q in finde(t, "Riesenrad - Grundplatte unten"): setze(q, lambda a, b: (a, b, 0.0), (0, 0, 1))
    for q in finde(t, "Riesenrad - Grundplatte oben"): setze(q, lambda a, b: (a, b, T), (0, 0, 1))
    for k, y in ((1, cy - by), (2, cy + by)):
        for q in finde(t, f"Riesenrad - Radkranz {k}"): setze(q, lambda a, b, y=y: (cx + a, y, zn + b))
        yn = y - T if k == 1 else y + T
        for q in finde(t, f"Riesenrad - Nabe {k}"): setze(q, lambda a, b, y=yn: (cx + a, y, zn + b))
    for k, y in ((1, cy - m["ya"]), (2, cy + m["ya"])):
        for q in finde(t, f"Riesenrad - A-Bock {k}"): setze(q, lambda a, b, y=y: (cx + a, y, m["zp"] + b))
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)), 1):
        y0 = cy + sy * (m["ya"] + T / 2)
        for q in finde(t, f"Riesenrad - Seitenstrebe {k}"):
            setze(q, lambda a, b, y0=y0, sy=sy, sx=sx, k=k: (cx + sx * m["fuss"] * rr_strebe_z(k) / zn, y0 + sy * a, m["zp"] + b))
    npl = 2 if T < 2 else 0
    for i in range(1, npl + 1):
        for q in finde(t, f"Riesenrad - Podest Lage {i}"): setze(q, lambda a, b, i=i: (cx - 22 + a, cy - 17 + b, m["zp"] + (i - 1) * T), (0, 0, 1))
    for q in finde(t, "Riesenrad - Podest"): setze(q, lambda a, b: (cx - 22 + a, cy - 17 + b, m["zp"] + npl * T), (0, 0, 1))
    if p["antrieb"]:
        y_ = rr_y(); zs = m["zs"]
        for q in finde(t, "Riesenrad - Antrieb Zahnkranz"): setze(q, lambda a, b: (cx + a, cy + y_["yz"], zn + b))
        for k, yk in ((1, "yd1"), (2, "yd2")):
            for q in finde(t, f"Riesenrad - Antrieb Distanzscheibe {k}"): setze(q, lambda a, b, yk=yk: (cx + a, cy + y_[yk], zn + b))
        for q in finde(t, "Riesenrad - Antrieb Ritzel"): setze(q, lambda a, b: (cx + a, cy + y_["yz"], zs + b))
        for k, yk in ((1, "yfi"), (2, "yfa")):
            for q in finde(t, f"Riesenrad - Antrieb Fuehrungsscheibe {k}"): setze(q, lambda a, b, yk=yk: (cx + a, cy + y_[yk], zs + b))
        for q in finde(t, "Riesenrad - Servoplatte"): setze(q, lambda a, b: (cx + a, cy + y_["ysp"], zs + b))
        for k, sx in ((1, -1), (2, 1)):
            for q in finde(t, f"Riesenrad - Distanzstueck {k}"):
                setze(q, lambda a, b, sx=sx: (cx + sx * 14.5, cy + y_["yfl"] + a, zs + b))
        kl, kb = SB["servo"]
        yb0 = cy + y_["yfl"] - (SB["servo_flansch"])
        t += quader3d("Riesenrad MG996R 360", cx - kb / 2, yb0, zs - (kl - SB["servo_achse"]), kb, SB["servo_flansch"] + 10.5, kl, "servo")
        t += quader3d("Riesenrad MG996R Laschen", cx - kb / 2, cy + y_["yfl"], zs - (kl - SB["servo_achse"]) + kl / 2 - 27.25, kb, 2.5, 54.5, "servo")
        for k, y in ((1, cy - by), (2, cy + by)):
            r = Teil(f"Kugellager Riesenrad {k}", Point(0, 0).buffer(5, 32)); r.nur3d = True; r.mat = "metall"
            setze(r, lambda a, b, y=y: (cx + a, y, zn + b)); t.append(r)
    for q in finde(t, "Riesenrad - Kassenhaus Schild"): setze(q, lambda a, b: (cx - 15 + a, cy - m["ya"] - 30, m["zp"] + 6 + b))
    t += quader3d("Riesenrad Achse", cx - 1.5, cy - m["ya"] - 3, zn - 1.5, 3, 2 * m["ya"] + 6, 3, "metall")
    Lg, Bg = mm(2200), mm(1600)
    for g in range(1, n + 1):
        a = math.radians(360 * (g - 1) / n - 90)
        px, pz = cx + (R - 1) * math.cos(a), zn + (R - 1) * math.sin(a)
        t += quader3d(f"Gondelachse {g}", px - 1, cy - by, pz - 1, 2, 2 * by, 2, "metall")
        zr = pz - m["hb"] - 12                      # Unterkante Buegel = Hoehe am Gondeldach - 9
        z0 = pz - 12 - m["hb"] - m["hg"] + 9.0      # Gondelboden
        for q in t:
            if q.name.startswith(f"Gondel {g} - ") and "Buegel" not in q.name and q.pose:
                f0 = q.pose
                q.pose = lambda a, b, f0=f0, px=px, z0=z0: (lambda P: (P[0] + px - Lg / 2, P[1] + cy - Bg / 2, P[2] + z0))(f0(a, b))


KA = dict(d=mm(12000), stange_h=mm(3300), dach_h=mm(2600), pferde=12, saeule_r=10.0, stange=1.5)
# d = Durchmesser Drehscheibe, stange_h = lichte Hoehe (Boden bis Decke), dach_h = Hoehe des Zeltdachs,
# pferde = Anzahl Pferde an Messingstangen (stange = Durchmesser)

def _bein(pts, r0, r1):
    n = len(pts) - 1
    return unary_union([LineString([pts[i], pts[i + 1]]).buffer(r0 + (r1 - r0) * (i + 0.5) / n, 12) for i in range(n)] +
                       [Point(pts[-1]).buffer(r1 * 1.15, 12)])

def pferd_form():
    """Karussellpferd im Galopp, Kopf rechts, ca. 21 x 18 mm; liefert (Umriss, Gravuren, Stangen-x)."""
    crest = [(13.9, 12.9), (14.6, 14.2), (15.4, 15.4), (16.2, 16.4), (16.9, 17.1)]
    maehne = [Point(x - 0.35, y + 0.35).buffer(0.95 - 0.1 * i, 16) for i, (x, y) in enumerate(crest)]
    schweif = [Point(x, y).buffer(r, 16) for (x, y, r) in
               ((4.0, 10.9, 1.2), (2.9, 10.8, 1.15), (2.0, 10.2, 1.1), (1.4, 9.2, 1.0), (1.1, 8.0, 0.95),
                (1.1, 6.8, 0.85), (1.4, 5.7, 0.7), (1.9, 4.9, 0.55))]
    teile = [
        affinity.rotate(affinity.scale(Point(11.0, 9.7).buffer(1, 48), 6.0, 2.75), -3, origin=(11.0, 9.7)),  # Rumpf
        Point(6.3, 9.9).buffer(2.75, 32),                      # Kruppe
        Point(15.3, 9.8).buffer(2.6, 32),                      # Brust
        Polygon([(13.2, 11.8), (16.9, 8.4), (18.3, 12.6), (18.2, 14.8), (17.2, 17.0), (15.8, 16.3), (14.5, 14.3)]),   # Hals
        Polygon([(17.0, 17.2), (18.6, 16.9), (21.5, 13.7), (21.8, 12.7), (21.1, 12.0), (20.0, 12.2),
                 (18.7, 12.9), (17.8, 13.6)]).buffer(0.3, 8),  # Kopf
        Polygon([(16.9, 16.9), (17.0, 18.8), (17.8, 17.3)]),   # Ohr
        _bein([(16.4, 8.4), (19.2, 6.9), (19.4, 3.7), (18.8, 2.8)], 1.0, 0.55),     # Vorderbein gehoben
        _bein([(15.0, 8.2), (15.7, 4.7), (15.0, 1.5), (15.3, 0.35)], 1.0, 0.55),    # Vorderbein stehend
        _bein([(6.8, 8.2), (5.1, 5.0), (5.9, 1.7), (5.5, 0.35)], 1.15, 0.55),       # Hinterbein
        _bein([(8.6, 8.0), (8.1, 5.2), (9.1, 2.0), (8.8, 0.35)], 1.05, 0.55),       # Hinterbein 2
    ] + maehne + schweif
    g = unary_union(teile).buffer(0.25, 8).buffer(-0.25, 8)
    eng = []
    eng.append(list(Point(19.2, 15.0).buffer(0.33, 10).exterior.coords))                        # Auge
    eng.append([(21.0, 13.3), (21.3, 12.9)])                                                    # Nuester
    eng.append([(20.3, 12.4), (21.2, 12.5)])                                                    # Maul
    eng += [[(18.4, 14.2), (20.8, 13.4)], [(18.9, 16.2), (18.4, 14.2), (18.2, 13.4)],            # Zaumzeug
            [(19.6, 13.6), (17.0, 11.4), (12.6, 11.6)]]                                         # Zuegel
    sattel = [(8.6, 11.7), (9.2, 12.5), (10.4, 12.2), (11.8, 12.3), (12.6, 11.8), (12.3, 9.6), (8.9, 9.6), (8.6, 11.7)]
    eng.append(sattel)                                                                          # Sattel
    eng.append([(9.0, 9.6)] + [(9.0 + 0.6 * i, 9.6 - (0.45 if i % 2 else 0.0)) for i in range(1, 6)] + [(12.3, 9.6)])  # Schabracke
    eng += [[(10.6, 9.4), (10.6, 7.6)], [(10.1, 7.6), (11.1, 7.6)]]                              # Steigbuegel
    eng += [[(13.4 + 0.75 * i, 13.6 + 1.05 * i), (14.4 + 0.75 * i, 13.0 + 1.05 * i)] for i in range(4)]   # Maehnen-Straehnen
    eng += [[(3.8, 10.6), (2.1, 9.8), (1.5, 7.8), (1.8, 5.8)], [(3.6, 9.9), (2.6, 8.8), (2.3, 7.0)]]   # Schweif-Straehnen
    eng += [[(15.0, 12.0), (16.4, 10.9), (17.0, 9.2)]]                                          # Brustgeschirr
    eng += [[(18.6, 4.3), (19.6, 4.3)], [(14.8, 2.0), (15.8, 2.0)]]                              # Fesseln
    eng += [[(6.8, 8.6), (8.6, 8.4)]]                                                           # Flanke
    return g, eng, 10.6

def ka_mass():
    p = KA; R = p["d"] / 2
    zb = 3 * T                                  # Oberkante Drehscheibe (Sockel 2 Lagen + Scheibe)
    zd = zb + p["stange_h"]                     # Unterkante Decke
    return dict(R=R, zb=zb, zd=zd, rr=R + 5.0, rp=R - 9.0)

def karussell():
    p = KA; m = ka_mass(); R, n = m["R"], p["pferde"]
    t = []
    st = [Point(*radial(m["rp"], 360 * k / n)).buffer(p["stange"] / 2 + 0.05, 16) for k in range(n)]
    sa = Point(0, 0).buffer(p["saeule_r"] - T, 8)
    t.append(Teil("Karussell - Drehscheibe", Point(0, 0).buffer(R, 160), list(st),
                  [list(Point(0, 0).buffer(r, 128).exterior.coords) for r in (R - 3, R * 0.45)] +
                  [[radial(R * 0.45, 360 * k / 16), radial(R - 3, 360 * k / 16)] for k in range(16)]))
    for k in (1, 2):
        t.append(Teil(f"Karussell - Sockel {k}", Point(0, 0).buffer(R + 3 - k, 160)))
    t.append(Teil("Karussell - Decke", Point(0, 0).buffer(m["rr"], 8), list(st)))
    # Mittelsaeule: 8 Spiegelfelder
    w8 = 2 * p["saeule_r"] * math.sin(math.pi / 8); hs = p["stange_h"]
    for k in range(8):
        t.append(Teil(f"Karussell - Saeule {k + 1}", box(0, 0, w8, hs), [],
                      [list(affinity.scale(Point(w8 / 2, hs / 2).buffer(1, 24), w8 / 2 - 1, hs / 2 - 3).exterior.coords),
                       [(0.5, 2), (w8 - 0.5, 2)], [(0.5, hs - 2), (w8 - 0.5, hs - 2)]]))
    # Zeltdach: 8 Dreiecke mit Streifen, Behang mit Bogenkante, Spitze mit Wimpel
    zd, rr, hd = m["zd"] + T, m["rr"], p["dach_h"]
    for k in range(8):
        a0, a1 = math.radians(45 * k + 22.5 - 45), math.radians(45 * k + 22.5)
        P0 = (rr * math.cos(a0), rr * math.sin(a0), zd); P1 = (rr * math.cos(a1), rr * math.sin(a1), zd)
        f = flaeche3d(f"Karussell - Dach {k + 1}", [P0, P1, (0, 0, zd + hd)])
        cs = list(f.outer.exterior.coords)[:-1]
        tip = max(cs, key=lambda q: abs(q[1])); bx = [q[0] for q in cs if abs(q[1]) < 1e-6]
        f.engrave = [[((min(bx) * (4 - i) + max(bx) * i) / 4, 0.0), tip] for i in (1, 2, 3)]
        t.append(f)
    wb = 2 * rr * math.sin(math.pi / 8)
    bog = unary_union([box(0, 3, wb, 9)] + [Point(wb * (i + 0.5) / 5, 3).buffer(wb / 10, 24) for i in range(5)]).intersection(box(0, 0, wb, 9))
    for k in range(8):
        t.append(Teil(f"Karussell - Behang {k + 1}", bog, [], [[(1, 7.5), (wb - 1, 7.5)]] +
                      [list(Point(wb * (i + 0.5) / 5, 5.5).buffer(0.9, 12).exterior.coords) for i in range(5)]))
    t.append(Teil("Karussell - Spitze", unary_union([box(-0.8, 0, 0.8, 14), Point(0, 8).buffer(2, 16),
                                                      Polygon([(0.8, 14), (8, 12), (0.8, 10)])])))
    # Pferde aus 3 Lagen: aussen links/rechts mit Gravur, Mitte mit Schlitz fuer die Messingstange
    pf, eng, xs = pferd_form()
    spiegel = lambda g: affinity.scale(g, -1, 1, origin=(xs, 0))
    eng_r = [[(2 * xs - x, y) for x, y in l] for l in eng]
    mitte = pf.difference(box(xs - p["stange"] / 2 - 0.05, -1, xs + p["stange"] / 2 + 0.05, 30))
    for k in range(n):
        t.append(Teil(f"Karussell - Pferd {k + 1} aussen 1", pf, [], eng))
        t.append(Teil(f"Karussell - Pferd {k + 1} Mitte", mitte))
        t.append(Teil(f"Karussell - Pferd {k + 1} aussen 2", spiegel(pf), [], eng_r))
    # Kassenhaeuschen und Stufe
    t.append(Teil("Karussell - Stufe", box(0, 0, 30, 8)))
    return t

def lay_karussell(t):
    p = KA; m = ka_mass(); R, n = m["R"], p["pferde"]
    for k in (1, 2):
        for q in finde(t, f"Karussell - Sockel {k}"): setze(q, lambda a, b, k=k: (a, b, (k - 1) * T), (0, 0, 1))
    for q in finde(t, "Karussell - Drehscheibe"): setze(q, lambda a, b: (a, b, 2 * T), (0, 0, 1))
    for q in finde(t, "Karussell - Decke"): setze(q, lambda a, b: (a, b, m["zd"]), (0, 0, 1))
    w8 = 2 * p["saeule_r"] * math.sin(math.pi / 8); ri = p["saeule_r"] * math.cos(math.pi / 8)
    for k in range(8):
        a = math.radians(45 * k); c, s = math.cos(a), math.sin(a)
        for q in finde(t, f"Karussell - Saeule {k + 1}"):
            setze(q, lambda u, v, c=c, s=s: (ri * c - (u - w8 / 2) * s, ri * s + (u - w8 / 2) * c, m["zb"] + v), (c, s, 0))
    rr = m["rr"]; wb = 2 * rr * math.sin(math.pi / 8); rb = rr * math.cos(math.pi / 8)
    for k in range(8):
        a = math.radians(45 * k); c, s = math.cos(a), math.sin(a)
        for q in finde(t, f"Karussell - Behang {k + 1}"):
            setze(q, lambda u, v, c=c, s=s: (rb * c - (u - wb / 2) * s, rb * s + (u - wb / 2) * c, m["zd"] - 9 + v), (c, s, 0))
    for q in finde(t, "Karussell - Spitze"): setze(q, lambda a, b: (a, 0, m["zd"] + T + p["dach_h"] - 3 + b))
    for k in range(n):
        a = math.radians(360 * k / n); c, s = math.cos(a), math.sin(a)
        x, y = m["rp"] * c, m["rp"] * s
        dz = 3.0 if k % 2 else 0.0
        xs = pferd_form()[2]
        for nm, off, sp_ in (("aussen 1", L15, 1), ("Mitte", 0.0, 1), ("aussen 2", -L15, -1)):
            for q in finde(t, f"Karussell - Pferd {k + 1} {nm}"):
                setze(q, lambda u, v, x=x, y=y, c=c, s=s, dz=dz, off=off, sp_=sp_:
                      (x + sp_ * (u - xs) * -s + c * off, y + sp_ * (u - xs) * c + s * off, m["zb"] + 6 + dz + v), (c, s, 0))
        t += quader3d(f"Stange {k + 1}", x - 0.75, y - 0.75, m["zb"], 1.5, 1.5, m["zd"] - m["zb"], "metall")
    for q in finde(t, "Karussell - Stufe"): setze(q, lambda a, b: (R + 1.05 + b, -15 + a, T), (0, 0, 1))   # vor dem Sockel

AB = dict(gerade=212.0, r=68.0, spur=12.0, deck=20.0, z_station=12.0, z_lift=120.0, abstand=17.0, wagen=3)
# Holzachterbahn: Grundriss = zwei Geraden (gerade) + zwei Halbkreise (r), Spurweite spur, Fahrbahnbreite deck,
# z_station = Fahrbahnhoehe im Bahnhof, z_lift = Hoehe des Lifthuegels, abstand = Abstand der Stuetzboecke

def ab_bahn():
    """Knoten (x, y, z, s) der Fahrbahnmitte."""
    p = AB; Ls, r = p["gerade"], p["r"]
    P = 2 * Ls + 2 * math.pi * r
    n = max(24, round(P / p["abstand"]))
    def xy(s):
        if s < Ls: return s, 0.0
        s -= Ls
        if s < math.pi * r: a = -math.pi / 2 + s / r; return Ls + r * math.cos(a), r + r * math.sin(a)
        s -= math.pi * r
        if s < Ls: return Ls - s, 2 * r
        s -= Ls; a = math.pi / 2 + s / r; return r * math.cos(a), r + r * math.sin(a)
    zs, zl = p["z_station"], p["z_lift"]
    key = [(0, zs), (70, zs), (Ls - 15, zl), (Ls + math.pi * r * 0.5, zl - 4), (Ls + math.pi * r + 10, zl - 10),
           (Ls + math.pi * r + 0.55 * Ls, 16), (Ls + math.pi * r + 0.8 * Ls, 55), (2 * Ls + math.pi * r, 18),
           (2 * Ls + math.pi * r * 1.5, 34), (P, zs)]
    def z(s):
        for (s0, z0), (s1, z1) in zip(key, key[1:]):
            if s0 <= s <= s1:
                u = (s - s0) / (s1 - s0)
                if (s0, z0) == key[1]: return z0 + (z1 - z0) * u          # Lift: gerade Rampe
                return z0 + (z1 - z0) * (1 - math.cos(math.pi * u)) / 2
        return zs
    return [(*xy(P * i / n), z(P * i / n), P * i / n) for i in range(n)], key

def achterbahn():
    p = AB; t = []
    kn, key = ab_bahn(); n = len(kn); W = p["deck"]
    for i in range(n):
        x0, y0, z0, s0 = kn[i]; x1, y1, z1, s1 = kn[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l
        pts = [(x0 + nx * W / 2, y0 + ny * W / 2, z0), (x1 + nx * W / 2, y1 + ny * W / 2, z1),
               (x1 - nx * W / 2, y1 - ny * W / 2, z1), (x0 - nx * W / 2, y0 - ny * W / 2, z0)]
        f = flaeche3d(f"Achterbahn - Fahrbahn {i + 1:02d}", pts)
        b = f.outer.bounds; vm = (b[1] + b[3]) / 2; L_ = b[2] - b[0]
        eng = [[(b[0], vm + s * p["spur"] / 2), (b[2], vm + s * p["spur"] / 2)] for s in (-1, 1)]
        eng += [[(b[0] + u, vm - p["spur"] / 2 - 1.5), (b[0] + u, vm + p["spur"] / 2 + 1.5)] for u in frange(1.5, L_ - 0.5, 3.0)]
        if key[1][0] <= s0 < key[2][0]: eng.append([(b[0], vm), (b[2], vm)])      # Kette am Lifthuegel
        f.engrave = eng
        t.append(f)
        # Stuetzbock (Holzfachwerk) unter dem Knoten
        h = z0 - 0.0; sp_ = W / 2 + 0.15 * h
        g = [LineString([(-sp_, 0), (-W / 2 + 1.5, h)]).buffer(1.3, cap_style=2), LineString([(sp_, 0), (W / 2 - 1.5, h)]).buffer(1.3, cap_style=2),
             box(-W / 2 - 1.5, h - 2.5, W / 2 + 1.5, h)]
        zz = 12.0
        while zz < h - 8:
            w = sp_ - (sp_ - W / 2) * zz / h
            g.append(box(-w, zz - 0.9, w, zz + 0.9))
            zz += 14.0
        lev = [0.0] + [z_ for z_ in frange(12.0, h - 8, 14.0)] + [h - 2.5]
        for k in range(len(lev) - 1):
            za, zb = lev[k], lev[k + 1]
            wa, wb = sp_ - (sp_ - W / 2) * za / h, sp_ - (sp_ - W / 2) * zb / h
            if zb - za > 6:
                g.append(LineString([(-wa + 1.5, za + 1), (wb - 1.5, zb - 1)]).buffer(0.7))
                g.append(LineString([(wa - 1.5, za + 1), (-wb + 1.5, zb - 1)]).buffer(0.7))
        t.append(Teil(f"Achterbahn - Bock {i + 1:02d}", unary_union(g).intersection(box(-sp_ - 3, 0, sp_ + 3, h))))
    # Grundplatte mit gravierter Bahnlinie und Bockpositionen
    xs = [k[0] for k in kn]; ys = [k[1] for k in kn]
    x0, x1, y0, y1 = min(xs) - W, max(xs) + W, min(ys) - W - 4, max(ys) + W + 4
    gp = box(0, 0, x1 - x0, y1 - y0)
    eng = [[(k[0] - x0, k[1] - y0) for k in kn] + [(kn[0][0] - x0, kn[0][1] - y0)]]
    for i in range(len(kn)):                                    # Markierung je Stuetzbock
        xa_, ya_ = kn[i - 1][0], kn[i - 1][1]; xb_, yb_ = kn[(i + 1) % len(kn)][0], kn[(i + 1) % len(kn)][1]
        hd = math.atan2(yb_ - ya_, xb_ - xa_); c_, s_ = -math.sin(hd), math.cos(hd)
        w_ = W / 2 + 0.15 * kn[i][2]
        eng.append([(kn[i][0] - x0 - c_ * w_, kn[i][1] - y0 - s_ * w_), (kn[i][0] - x0 + c_ * w_, kn[i][1] - y0 + s_ * w_)])
    t.append(Teil("Achterbahn - Grundplatte", gp, [], eng))
    t += gebaeude("Achterbahn - Bahnhof", 70.0, 36.0, 34.0, 18, "bretter", "trapez",
                  [oeffnung(35, 0, 60, 30, "offen")], [oeffnung(35, 0, 60, 30, "offen")],
                  [oeffnung(18, 0, 30, 30, "offen")], [oeffnung(18, 0, 30, 30, "offen")], ueberstand=3, boden=False)
    for w in range(1, p["wagen"] + 1):
        t.append(Teil(f"Wagen {w} - Boden", box(0, 0, 13, 13)))
        for k in (1, 2):
            t.append(Teil(f"Wagen {w} - Seite {k}", Polygon([(0, 0), (13, 0), (13, 6), (9, 6), (7.5, 4), (3, 4), (1.5, 6), (0, 6)])))
        for k in (1, 2):
            t.append(Teil(f"Wagen {w} - Stirn {k}", box(0, 0, 13 - 2 * 1.5, 6 if k == 1 else 4.5)))
    return t

def lay_achterbahn(t):
    p = AB; kn, key = ab_bahn(); n = len(kn); W = p["deck"]
    xs = [k[0] for k in kn]; ys = [k[1] for k in kn]
    x0, y0 = min(xs) - W, min(ys) - W - 4
    for q in finde(t, "Achterbahn - Grundplatte"): setze(q, lambda a, b: (x0 + a, y0 + b, -T), (0, 0, 1))
    for i in range(n):
        xp, yp, zp, s = kn[i]
        xa, ya = kn[i - 1][0], kn[i - 1][1]; xb, yb = kn[(i + 1) % n][0], kn[(i + 1) % n][1]
        h = math.atan2(yb - ya, xb - xa); c, s_ = -math.sin(h), math.cos(h)      # Bock quer zur Fahrtrichtung
        for q in finde(t, f"Achterbahn - Bock {i + 1:02d}"):
            setze(q, lambda u, v, xp=xp, yp=yp, c=c, s_=s_: (xp + u * c, yp + u * s_, v))
    platziere(gruppe(t, "Achterbahn - Bahnhof"), 8, -18, 0)
    zs = p["z_station"] + T
    for w in range(1, p["wagen"] + 1):
        xw = 12 + (w - 1) * 14.5
        for q in finde(t, f"Wagen {w} - Boden"): setze(q, lambda a, b, xw=xw: (xw + a, -6.5 + b, zs + 1.5), (0, 0, 1))
        for k, y in ((1, -6.5 + 0.75), (2, 6.5 - 0.75)):
            for q in finde(t, f"Wagen {w} - Seite {k}"): setze(q, lambda a, b, xw=xw, y=y: (xw + a, y, zs + 1.5 + T + b))
        for k, x in ((1, 0.75), (2, 13 - 0.75)):
            for q in finde(t, f"Wagen {w} - Stirn {k}"): setze(q, lambda a, b, xw=xw, x=x: (xw + x, -5 + a, zs + 1.5 + T + b))

# ---------- Aufstellung fuer die 3D-Ansicht ----------
def finde(teile, name):
    return [t for t in teile if t.name == name]

def lay_kesselhaus(t):
    platziere(gruppe(t, "Schornstein"), mm(16000) + 15, mm(12000) / 2 - mm(1300), 0)

def lay_silo(t):
    L = mm(8000); zb = mm(6500); bl, bb = mm(6000), mm(2600)
    platziere(gruppe(t, "Siloaufbau"), (L - mm(6000)) / 2, (L - mm(4500)) / 2, T + mm(20000) + T)
    platziere(gruppe(t, "Verladebruecke"), L / 2 - bb / 2, 0, T + zb, -90)
    tu = gruppe(t, "Stuetzturm")
    for k in finde(t, "Stuetzturm - Kopfplatte"): setze(k, lambda x, y: (x, y, zb), (0, 0, 1))
    platziere(tu, L / 2 - 12.5, -bl + 2, 0)

def lay_bahnhof(t):
    L, B = mm(16000), mm(10000)
    platziere(gruppe(t, "Bahnhof Fluegel"), L, 0, 0)
    bh = mm(760); bs = gruppe(t, "Bahnsteig")
    platziere(bs, -23, -48, 0)
    dl, dt, sh = mm(20000), mm(5000), mm(3500)
    ym = -48 + mm(2000)
    for k in finde(t, "Bahnsteigdach - Dach"):
        hinten = -(ym - dt / 2)                              # Dach endet an der Hauswand (y = 0)
        if hinten < k.outer.bounds[3]:
            k.outer = k.outer.intersection(box(-1e3, -1e3, 1e4, hinten))
            k.engrave = [l for l in k.engrave if max(p_[1] for p_ in l) <= hinten]
        setze(k, lambda x, y: (-23 + x, ym - dt / 2 + y, bh + sh), (0, 0, 1))
    for i in range(4):
        xk = -23 + 30 + i * (dl - 60) / 3
        for a in finde(t, f"Bahnsteigdach - Stuetze {i+1}A"): setze(a, lambda x, y, xk=xk: (xk, ym + x, bh + y))
        for b in finde(t, f"Bahnsteigdach - Stuetze {i+1}B"): setze(b, lambda x, y, xk=xk: (xk + x, ym, bh + y))

def lay_saegewerk(t):
    L = mm(15000)
    platziere(gruppe(t, "Saegewerk Buero"), L, 0, 0)
    platziere(gruppe(t, "Saegewerk Schornstein"), L + mm(6000) + 8, 6, 0)
    for s in (1, 2):
        for i in range(6):
            for k in finde(t, f"Brettstapel {s} - Lage {i+1}"):
                setze(k, lambda x, y, s=s, i=i: (10 + (s - 1) * 75 + x, -35 + y, i * 2 * T), (0, 0, 1))

def lay_wassermuehle(t):
    L, B = mm(12000), mm(9000)
    d, br = mm(5000), mm(1200); R = d / 2
    kranz = max(5.0, T + 3.5); hoch = kranz + 4; n = 24
    cx, cz, y1 = L * 0.32, d / 2 + 2, B + 5
    for k in finde(t, "Wasserrad - Radscheibe 1"): setze(k, lambda x, y: (cx + x, y1, cz + y))
    for k in finde(t, "Wasserrad - Radscheibe 2"): setze(k, lambda x, y: (cx + x, y1 + T + br, cz + y))
    for i in range(n):
        th = math.radians(i * 360 / n)
        for k in finde(t, f"Wasserrad - Schaufel {i+1}"):
            setze(k, lambda x, y, th=th: (cx + (R - hoch + y) * math.cos(th), y1 + T + x, cz + (R - hoch + y) * math.sin(th)))
    for k in finde(t, "Wasserrad - Lagerbock 1"): setze(k, lambda x, y: (cx - 11 + x, y1 - T - 0.3, y))   # neben der Radscheibe
    for k in finde(t, "Wasserrad - Lagerbock 2"): setze(k, lambda x, y: (cx - 11 + x, y1 + 2 * T + br + 3, y))
    gx, gy, gw, gh, hg = cx - 10, y1 - 1, mm(1400), mm(800), d + 8
    for k in finde(t, "Gerinne - Boden"): setze(k, lambda x, y: (gx + x, gy + y, hg), (0, 0, 1))
    for k in finde(t, "Gerinne - Seite 1"): setze(k, lambda x, y: (gx + x, gy, hg + T + y), (0, -1, 0))   # auf dem Boden
    for k in finde(t, "Gerinne - Seite 2"): setze(k, lambda x, y: (gx + 90 - x, gy + gw, hg + T + y), (0, 1, 0))
    for j, xb in ((1, gx + 45), (2, gx + 82)):
        for k in finde(t, f"Gerinne - Stuetzbock {j}"): setze(k, lambda x, y, xb=xb: (xb, gy - 6 + x, y))

def lay_kraftwerk(t):
    L, B = mm(20000), mm(12000)
    platziere(gruppe(t, "Kraftwerk Kesselhaus"), L, (B - mm(10000)) / 2, 0)
    platziere(gruppe(t, "Kraftwerk Schalthaus"), 20, -mm(5000) - 25, 0)
    platziere(gruppe(t, "Kraftwerk Schornstein"), L + 45, B + 10, 0)

def lay_hochhaus(t):
    L, B = mm(24000), mm(14000)
    H = max(p.pose(0, 0)[2] for p in gruppe(t, "Hochhaus") if p.name.endswith("Dach"))
    platziere(gruppe(t, "Dachaufbau"), (L - mm(8000)) / 2, (B - mm(5000)) / 2, H + T)

def lay_wasserturm(t):
    wu, wo, hs, L = mm(6000), mm(5400), mm(15000), mm(9000)
    platziere(gruppe(t, "Behaelterhaus"), -(L - wu) / 2, -(L - wu) / 2, hs + T)

def lay_brueckenstellwerk(t):
    L, B, lh, sw = mm(14000), mm(4000), mm(6000), mm(2600)
    platziere(gruppe(t, "Stellwerk"), 0, 0, lh + T)
    for k, x in ((1, 0.0), (2, L - sw)):
        for p in finde(t, f"Stuetze {k} - Kopfplatte"): setze(p, lambda a, b: (a, b, lh), (0, 0, 1))
        platziere(gruppe(t, f"Stuetze {k}"), x, (B - sw) / 2, 0)
    for k in (1, 2):                                       # Laengstraeger aussen an den Stuetzen vorbei
        for p in finde(t, f"Laengstraeger {k}"):
            d = dicke(p); y = (B - sw) / 2 - d - 0.05 if k == 1 else (B + sw) / 2 + 0.05
            setze(p, lambda a, b, y=y: (a, y, lh + T - mm(700) + b), (0, -1, 0))
    hz = lh + 2 * T                                       # Oberkante Stellwerksboden
    for p in finde(t, "Treppe - Podest"): setze(p, lambda a, b: (-18 + a, -2 + b, hz - T), (0, 0, 1))
    for k, x in ((1, -17.0), (2, -3.0)):
        for p in finde(t, f"Treppe - Podeststuetze {k}"): setze(p, lambda a, b, x=x: (x + a, -1.0, b), (0, -1, 0))
    n = max(2, round(hz / mm(180)))
    lauf = (n - 1) * mm(280)
    lay_treppe(t, "Treppe", (-17.5, -2.0 - lauf, 0.0), (0, 1, 0), (1, 0, 0), mm(1100), hz)

def lay_seilbahn(t):
    p = SB; g = sb_geo()
    Lt, Bt, sp, yc, d = g["Lt"], g["Bt"], g["sp"], g["yc"], g["d"]
    xab, xa, xg = g["xab"], g["xa"], g["xg"]
    platziere(gruppe(t, "Talsockel"), 0, 0, 0)
    platziere(gruppe(t, "Talstation"), 0, 0, g["hst"] + T)
    platziere(gruppe(t, "Bergsockel"), xab, 0, 0)
    platziere(gruppe(t, "Bergstation"), xab, 0, p["hs"] + T)
    # Scheiben (Lage 2 = Kern auf Zugseilhoehe)
    for s, x, z0 in (("Talstation - Antriebsscheibe", xa, g["zZt"]), ("Bergstation - Umlenkscheibe", xg, g["zZb"])):
        for i in (1, 2, 3):
            for q in finde(t, f"{s} Lage {i}"): setze(q, lambda a, b, x=x, z=z0 + (i - 2) * T - T / 2: (x + a, yc + b, z), (0, 0, 1))
    # Antriebsbock
    kl, kb = p["servo"]; xs = xa - g["ax"]
    sx0 = xs + p["servo_achse"] - kl; x0 = sx0 - 9.0; bw = 30.0
    zf = g["zfT"]
    ta = TA()
    for q in finde(t, "Antrieb - Servobruecke"): setze(q, lambda a, b, x0=x0: (x0 + a, yc - bw / 2 + b, g["zbr"] - ta), (0, 0, 1))
    zl = g["zrad_u"] - 0.3 - T - ta
    for q in finde(t, "Antrieb - Lagerplatte"): setze(q, lambda a, b, zl=zl: (xa - 8 + a, yc - bw / 2 + b, zl), (0, 0, 1))
    for q in finde(t, "Antrieb - Stellring"): setze(q, lambda a, b, zl=zl: (xa + a, yc + b, zl + ta), (0, 0, 1))
    for q in finde(t, "Antrieb - Zahnrad"): setze(q, lambda a, b: (xa + a, yc + b, g["zrad_u"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Ritzel"): setze(q, lambda a, b: (xs + a, yc + b, g["zrad_u"]), (0, 0, 1))
    for k, zf_ in ((1, g["zrad_u"] - L15), (2, g["zrad_o"])):
        for q in finde(t, f"Antrieb - Fuehrungsscheibe {k}"): setze(q, lambda a, b, zf_=zf_: (xs + a, yc + b, zf_), (0, 0, 1))
    for k, y in ((1, yc - bw / 2 - ta / 2), (2, yc + bw / 2 + ta / 2)):
        for q in finde(t, f"Antrieb - Wange {k}"): setze(q, lambda a, b, y=y, x0=x0, zf=zf: (x0 + a, y, zf + b))
    t += quader3d("Antrieb MG996R 360", sx0, yc - kb / 2, g["zservo"], kl, kb, p["servo_hoehe"] - 4, "servo")
    t += quader3d("Antrieb MG996R Laschen", sx0 + kl / 2 - 27.25, yc - kb / 2, g["zbr"], 54.5, kb, 2.5, "servo")
    nl = lager_lagen(ta); D = p["kugellager"]["D"]; B = p["kugellager"]["B"]
    def lager_setzen(prefix, x, y, z_platte, unten=True):
        """Ringe unter (unten=True) bzw. ueber der Platte (Unterkante z_platte, Dicke ta), Deckel aussen; Lager als Dummy."""
        for i in range(1, nl + 1):
            zr = z_platte - i * T if unten else z_platte + ta + (i - 1) * T
            for q in finde(t, f"{prefix} Lagersitz {i}"): setze(q, lambda a, b, zr=zr: (x + a, y + b, zr), (0, 0, 1))
        zd = z_platte - nl * T - T if unten else z_platte + ta + nl * T
        for q in finde(t, f"{prefix} Lagerdeckel"): setze(q, lambda a, b, zd=zd: (x + a, y + b, zd), (0, 0, 1))
        z0 = z_platte + ta - B if unten else z_platte
        z0 = min(z0, z_platte) if unten else z0
        r = Teil(f"Kugellager {prefix}", Point(0, 0).buffer(D / 2, 32)); r.nur3d = True; r.mat = "metall"
        r.zyl = (x, y, z_platte - nl * T if unten else z_platte, D / 2, D / 2, B)
        setze(r, lambda a, b, zz=(z_platte - nl * T if unten else z_platte) + B: (x + a, y + b, zz), (0, 0, 1))
        t.append(r)
        return zd
    lager_setzen("Antrieb - oben", xa, yc, zl)
    zw_u = lager_setzen("Antrieb - unten", xa, yc, g["zbr"] - ta)
    t += quader3d("Antrieb Welle", xa - p["achse"] / 2, yc - p["achse"] / 2, zw_u, p["achse"], p["achse"], g["zZt"] + 1.5 * T - zw_u, "metall")
    # Seilspanner Bergstation
    spm = sp_mass(g); zfB = g["zfB"]
    x0s = xg - spm["xa"]                                  # Schlitten-Anfang (Mittelstellung)
    ys0 = yc - spm["sw"] / 2
    for q in finde(t, "Seilspanner - Schlitten"): setze(q, lambda a, b: (x0s + a, ys0 + b, zfB), (0, 0, 1))
    zl = g["zZb"] - 1.5 * T - 0.5 - T - ta
    for q in finde(t, "Seilspanner - Lagerplatte"): setze(q, lambda a, b, zl=zl: (xg - 8 + a, yc - spm["bw"] / 2 + b, zl), (0, 0, 1))
    for q in finde(t, "Seilspanner - Stellring"): setze(q, lambda a, b, zl=zl: (xg + a, yc + b, zl + ta), (0, 0, 1))
    for k, y in ((1, yc - spm["bw"] / 2 - ta / 2), (2, yc + spm["bw"] / 2 + ta / 2)):
        for q in finde(t, f"Seilspanner - Wange {k}"): setze(q, lambda a, b, y=y: (xg - 8 + a, y, zfB + ta + b))
    for w_, sg in ((1, -1), (2, 1)):
        yi = yc + sg * spm["bw"] / 2                      # Innenflaeche der Wange
        for k, xk in ((1, xg - 7.0), (2, xg + 7.0)):
            for q in finde(t, f"Seilspanner - Knotenblech oben {w_}.{k}"):
                setze(q, lambda a, b, yi=yi, sg=sg, xk=xk, zl=zl: (xk, yi - sg * a, zl + b))
            for q in finde(t, f"Seilspanner - Knotenblech unten {w_}.{k}"):
                setze(q, lambda a, b, yi=yi, sg=sg, xk=xk: (xk, yi - sg * a, zfB + ta + b))
    xsb = x0s + spm["sl"] - T / 2
    for q in finde(t, "Seilspanner - Spannbock"): setze(q, lambda a, b: (xsb, yc + a, zfB + ta + b))
    for k, sg in ((1, -1), (2, 1)):
        yd = yc + sg * (spm["sw"] / 2 + 0.2 + 2)                 # Mitte Distanzleiste
        for q in finde(t, f"Seilspanner - Distanzleiste {k}"): setze(q, lambda a, b, yd=yd: (spm["xl"] + a, yd - 2 + b, zfB), (0, 0, 1))
        yk = yc + sg * (spm["sw"] / 2 + 0.2 + 4 - 3)              # Deckleiste ueberdeckt den Schlittenrand 2 mm
        for q in finde(t, f"Seilspanner - Deckleiste {k}"): setze(q, lambda a, b, yk=yk: (spm["xl"] + a, yk - 3 + b, zfB + ta), (0, 0, 1))
    lager_setzen("Seilspanner - oben", xg, yc, zl)
    lager_setzen("Seilspanner - unten", xg, yc, zfB, unten=False)
    t += quader3d("Umlenk Welle", xg - p["achse"] / 2, yc - p["achse"] / 2, zfB, p["achse"], p["achse"], g["zZb"] + 1.5 * T - zfB, "metall")
    xw = xab + Lt
    t.append(seil("Spannstange M3", (xsb - 3, yc, zfB + ta + 6), (xw + 14, yc, zfB + ta + 6)))
    t += quader3d("Druckfeder", xw, yc - 2.5, zfB + ta + 3.5, 8, 5, 5, "metall")
    t += quader3d("Raendelmutter", xw + 8, yc - 3.5, zfB + ta + 2.5, 3, 7, 7, "metall")
    for q in finde(t, "Bergstation - Giebel B"):
        f = q.pose; o = f(0, 0); ex = [f(1, 0)[i] - o[i] for i in range(3)]; ey = [f(0, 1)[i] - o[i] for i in range(3)]
        import numpy as _np
        sol = _np.linalg.lstsq(_np.array([ex, ey]).T, _np.array((xw, yc, zfB + TA() + 6)) - _np.array(o), rcond=None)[0]
        q.holes.append(Point(sol[0], sol[1]).buffer(1.8, 16))
    # Stuetzen, Einfahrten, Seilschuhe
    kw = 2 * (sp - 0.75 - 2 * L15)
    namen = ["Talstation - Einfahrt", "Stuetze 1", "Stuetze 2", "Bergstation - Einfahrt"]
    for i, (xs_, zs_, s_in, s_out) in enumerate(g["kufen"]):
        P = namen[i]; zj = zs_ - 12 - T
        if P.startswith("Stuetze"):
            platziere(gruppe(t, P), xs_ - 13, yc - 13, 0)
        else:
            zfl = g["zfT"] if i == 0 else g["zfB"]
            for k, y in ((1, yc - 5), (2, yc + 5)):
                for q in finde(t, f"{P} - Pfosten {k}"): setze(q, lambda a, b, y=y, xs_=xs_, zfl=zfl: (xs_ - 3 + a, y, zfl + b))
        for q in finde(t, f"{P} - Querjoch"): setze(q, lambda a, b, x=xs_, z=zj: (x - 4 + b, yc - kw / 2 + a, z), (0, 0, 1))
        for j, sg in ((1, -1), (2, 1)):
            def Y(u, sg=sg): return yc + sg * (sp + u)
            for nm, u in (("Kufe", 0.0), ("Futter", -L15), ("Traeger", -2 * L15)):
                for q in finde(t, f"{P} - Seilschuh {j} {nm}"): setze(q, lambda a, b, x=xs_, z=zs_, y=Y(u): (x + a, y, z + b))
            for k, s in ((1, -1), (2, 1)):
                zr = zs_ + kufe_f(s * 9.0, s_in, s_out, p["kufe"]) - d - 0.4 - 3.0
                for nm, u in (("Bord", -L15), ("Lauf", 0.0)):
                    for q in finde(t, f"{P} - Seilschuh {j} Rolle {k} {nm}"):
                        setze(q, lambda a, b, x=xs_ + s * 9.0, z=zr, y=Y(u): (x + a, y, z + b))
    # Niederhalter Tal
    xn = xa + p["niederhalter"]; zj = g["zj_nh"]
    for q in finde(t, "Talstation - Niederhalter - Querjoch"): setze(q, lambda a, b, zj=zj: (xn - 4 + b, yc - kw / 2 + a, zj - T), (0, 0, 1))
    for q in finde(t, "Talstation - Niederhalter - Pfosten"): setze(q, lambda a, b: (xn - 3 + a, yc, g["zfT"] + b))
    for j, sg in ((1, -1), (2, 1)):
        for nm, u, dz in (("Traeger", -2 * L15, 0.0), ("Rolle Bord", -L15, 3.4), ("Rolle Lauf", 0.0, 3.4)):
            for q in finde(t, f"Talstation - Niederhalter - Seilschuh {j} {nm}"):
                setze(q, lambda a, b, y=yc + sg * (sp + u), dz=dz: (xn + a, y, g["zZt"] + dz + b))
    # Seile
    for j, sg in ((1, -1), (2, 1)):
        y = yc + sg * sp
        for nm, pl in (("Tragseil", g["tragseil"]), ("Zugseil", g["zugseil"])):
            for i in range(len(pl) - 1):
                t.append(seil(f"{nm} {j}.{i}", (pl[i][0], y, pl[i][1]), (pl[i + 1][0], y, pl[i + 1][1])))
    for i in range(24):
        a0, a1 = math.pi / 2 + math.pi * i / 24, math.pi / 2 + math.pi * (i + 1) / 24
        t.append(seil(f"Zugseil Tal {i}", (xa + sp * math.cos(a0), yc + sp * math.sin(a0), g["zZt"]), (xa + sp * math.cos(a1), yc + sp * math.sin(a1), g["zZt"])))
        t.append(seil(f"Zugseil Berg {i}", (xg - sp * math.cos(a0), yc + sp * math.sin(a0), g["zZb"]), (xg - sp * math.cos(a1), yc + sp * math.sin(a1), g["zZb"])))
    # Bodenfuehrung und Endschalter in Fahrtrichtung
    for S, xh, rich, zf_ in (("Talstation", g["xhT"], 1, g["zfT"]), ("Bergstation", g["xhB"], -1, g["zfB"])):
        fm = fuehrung_mass(g, S)
        z_, s_ = g["TR"](xh); xp_ = xh - 6.5 * s_ / math.sqrt(1 + s_ * s_)
        x0 = xp_ - rich * 12.0                            # Schwertspitze im Halt (Hebel 1 mm eingedrueckt)
        for j, sg in ((1, -1), (2, 1)):
            ys = yc + sg * sp
            for l in range(1, fm["n"] + 1):
                for q in finde(t, f"{S} - Fuehrung {j} Lage {l}"):
                    setze(q, lambda a, b, x0=x0, r=rich, ys=ys, z=zf_ + (l - 1) * L15: (x0 + r * a, ys + b, z), (0, 0, 1))
            for q in finde(t, f"{S} - Fuehrung {j} Schalterhalter"):
                setze(q, lambda a, b, x0=x0, r=rich, ys=ys, sg=sg, zf_=zf_: (x0 + r * a, ys + sg * (3.2 + 0.2 + L15 / 2), zf_ + b))
            xa_ = x0 - rich * 1.0; xb_ = x0 - rich * 11.2       # Schalterkoerper: Hebelseite zur Kabine
            t += quader3d(f"Endschalter {S} {j}", min(xa_, xb_), ys - 3.2, zf_ + 1.0, 10.2, 6.4, 19.8, "servo")
            t.append(seil(f"Schalthebel {S} {j}", (x0 - rich * 0.2, ys, zf_ + 18.5), (x0 + rich * 0.2, ys, zf_ + 3.0)))
    # Tragseil-Abspannung: Loecher in den Rueckwaenden
    for wand, (xw, zw) in (("Talstation - Giebel A", g["tragseil"][0]), ("Bergstation - Giebel B", g["tragseil"][-1])):
        for q in finde(t, wand):
            f = q.pose; o = f(0, 0); ex = [f(1, 0)[i] - o[i] for i in range(3)]; ey = [f(0, 1)[i] - o[i] for i in range(3)]
            for sg in (-1, 1):
                P_ = (xw, yc + sg * sp, zw)
                # loese o + a*ex + b*ey = P (in der Wandebene)
                import numpy as _np
                A_ = _np.array([ex, ey]).T; sol = _np.linalg.lstsq(A_, _np.array(P_) - _np.array(o), rcond=None)[0]
                q.holes.append(Point(sol[0], sol[1]).buffer(0.8, 12))
    # Gondeln mit Laufwerk: Kabine 1 im Tal (Strang 1), Kabine 2 am Berg (Strang 2)
    for nr, (x, sg) in enumerate(((g["xhT"], -1), (g["xhB"], 1)), 1):
        if nr > p["kabinen"]: break
        sb_gondel_setzen(t, g, nr, x, sg)

def sb_gondel_setzen(t, g, nr, x, sg):
    """Setzt Gondel nr mit Laufwerk an Position x auf Strang sg (-1/+1)."""
    p = SB; yc, sp, d = g["yc"], g["sp"], g["d"]
    z, s = g["TR"](x); c = 1 / math.sqrt(1 + s * s); ys = yc + sg * sp
    W = lambda a, b, x=x, z=z, s=s, c=c: (x + a * c - b * s * c, z + a * s * c + b * c)
    def setw(name, u, W=W, ys=ys, sg=sg, nr=nr):
        for q in finde(t, f"Gondel {nr} - {name}"):
            setze(q, lambda a, b, u=u, W=W, ys=ys, sg=sg: (W(a, b)[0], ys + sg * u, W(a, b)[1]))
    w = lw_mass()
    setw("Laufwerk Innenwange", -w["uw"])
    setw("Laufwerk Aussenwange", w["uw"])
    rb = p["laufrolle"]["breite"]
    for k, ak in ((1, -7.0), (2, 7.0)):                 # Kaufteil-Rollen (nur Ansicht / FreeCAD-Dummy)
        for u in (-rb / 2, rb / 2):
            q = Teil(f"Laufrolle {nr}.{k}", Point(0, 0).buffer(w["ra"], 32)); q.nur3d = True; q.mat = "weiss"
            setze(q, lambda a, b, u=u, ak=ak, W=W, ys=ys, sg=sg: (W(ak + a, w["vr"] + b)[0], ys + sg * u, W(ak + a, w["vr"] + b)[1]))
            if u < 0:
                P0 = W(ak, w["vr"]); q.rolle = ((P0[0], ys - sg * rb / 2, P0[1]), (P0[0], ys + sg * rb / 2, P0[1]), w["ra"])
            t.append(q)
    zk = -(d - p["klemme_hub"])
    for nm, a0, a1 in (("a", -16.0, 0.0), ("b", 0.0, 16.0)):   # Zugseil am Laufwerk angehoben
        P0, P1 = W(a0, -d if a0 else zk), W(a1, -d if a1 else zk)
        t.append(seil(f"Zugseilhub {nr} {nm}", (P0[0], ys, P0[1]), (P1[0], ys, P1[1])))
    zb_ = zk - 0.25 - L15                               # Unterkante Klemm-Unterteil
    for q in finde(t, f"Gondel {nr} - Zugseilklemme Unterteil"):
        setze(q, lambda a, b, W=W, ys=ys, sg=sg, zb_=zb_: (W(a, zb_)[0], ys + sg * b, W(a, zb_)[1]), (0, 0, 1))
    for q in finde(t, f"Gondel {nr} - Zugseilklemme Buegel"):
        setze(q, lambda a, b, W=W, ys=ys: (W(a, b)[0], ys, W(a, b)[1]))
    xp, zp = W(0, 6.5)
    ua = w["ua"]
    for q in finde(t, f"Gondel {nr} - Gehaengearm"): setze(q, lambda a, b, xp=xp, ys=ys, sg=sg, zp=zp: (xp + a, ys + sg * ua, zp - 6.5 + b))
    zfs = zp - 6.5 - 26.0
    for q in finde(t, f"Gondel {nr} - Gehaengefuss"): setze(q, lambda a, b, xp=xp, ys=ys, sg=sg, zfs=zfs: (xp + b, ys + sg * a, zfs - L15), (0, 0, 1))
    zg = zfs - L15 - L15 - mm(1900) - L15
    L_, B_ = mm(2200), mm(1600)
    for q in finde(t, f"Gondel {nr} - Fuehrungsschwert"):
        setze(q, lambda a, b, xp=xp, ys=ys, zg=zg: (xp + a, ys, zg + b))
    platziere(gruppe(t, f"Gondel {nr}"), 0, 0, 0)
    for q in t:
        if q.name.startswith(f"Gondel {nr} - ") and not any(k in q.name for k in ("Laufwerk", "Laufrolle", "Zugseilklemme", "Gehaenge", "Fuehrungsschwert")):
            f0 = q.pose
            if f0: q.pose = lambda a, b, f0=f0, xp=xp, ys=ys, zg=zg: (lambda P_: (P_[0] + xp - L_ / 2, P_[1] + ys - B_ / 2, P_[2] + zg))(f0(a, b))


# =====================================================================================
# STADTMODELLE: Gruenderzeit-Eckhaus, Plattenbau, Reihenhauszeile, Kino, Hotel, Supermarkt, Baeckerei
# =====================================================================================
def _schild(name, b, h):
    return Teil(name, box(0, 0, b, h), [], [list(box(0.8, 0.8, b - 0.8, h - 0.8).exterior.coords)])

def _markise(nm, b, tiefe=mm(1500), fall=mm(700)):
    m = box(0, 0, b, tiefe)
    t = [Teil(f"{nm} - Markise", m, [], [[(x, 0.5), (x, tiefe - 0.5)] for x in frange(3, b, 3)])]
    for k in (1, 2): t.append(Teil(f"{nm} - Markise Seite {k}", Polygon([(0, 0), (tiefe, 0), (0, fall)])))
    return t

def _lay_markise(t, nm, xm, zm, b, tiefe=mm(1500), fall=mm(700)):
    """Markise an der Wand y = 0 (Strassenseite), xm = linke Kante, zm = Hoehe am Haus."""
    a = math.atan2(fall, tiefe)
    for q in finde(t, f"{nm} - Markise"):
        setze(q, lambda x, y: (xm + x, -y * math.cos(a), zm - y * math.sin(a)), (0, -math.sin(a), math.cos(a)))
    for k, xs in ((1, xm), (2, xm + b)):
        for q in finde(t, f"{nm} - Markise Seite {k}"): setze(q, lambda x, y, xs=xs: (xs, -x, zm - fall + y))

# ---------- Gruenderzeit-Eckhaus: Laden im Erdgeschoss, drei Obergeschosse, Erker ----------
def eckhaus():
    L, B, H = mm(14000), mm(12000), mm(14500)
    eg, ogs = mm(4200), [mm(5000), mm(8300), mm(11600)]
    fw, fh = mm(1200), mm(2000)
    laden_a = [oeffnung(L * .2, mm(500), mm(3000), mm(2800), cols=3, rows=2), oeffnung(L * .45, 0, mm(1400), mm(3300), "tuer", bogen=True),
               oeffnung(L * .75, mm(500), mm(3000), mm(2800), cols=3, rows=2)]
    og_a = [oeffnung(L * p, y, fw, fh, bogen=(y == ogs[0]), cols=2, rows=3) for y in ogs for p in (.12, .3, .7, .88)]
    laden_g = [oeffnung(B * .35, mm(500), mm(3000), mm(2800), cols=3, rows=2), oeffnung(B * .75, 0, mm(1200), mm(2800), "tuer")]
    og_g = [oeffnung(B * p, y, fw, fh, bogen=(y == ogs[0]), cols=2, rows=3) for y in ogs for p in (.25, .55, .8)]
    hinten = [oeffnung(L * p, y, fw, mm(1600), cols=2, rows=2) for y in [mm(1200)] + ogs for p in (.2, .5, .8)]
    t = gebaeude("Eckhaus", L, B, H, 40, "klinker", "schiefer", laden_a + og_a, hinten, laden_g + og_g,
                 [oeffnung(B * p, y, fw, mm(1600), cols=2, rows=2) for y in ogs for p in (.3, .7)],
                 ueberstand=3, sockel=mm(600), linien=(eg, mm(7700), mm(11000), H - mm(400)))
    # Erker ueber Eck in der Strassenfront (1. bis 3. OG)
    we, te, he = mm(3200), mm(900), mm(9600)
    fr = [oeffnung(we / 2, y - eg - mm(300), mm(1400), fh, cols=2, rows=3) for y in ogs]
    sf = [oeffnung(te / 2, y - eg - mm(300), mm(500), fh, cols=1, rows=3) for y in ogs]
    t += gebaeude("Eckhaus Erker", we, te, he, 0, "putz", "blech", fr, [], sf, sf, ueberstand=1.5, boden=True,
                  linien=(mm(3300), mm(6600)))
    t.append(_schild("Eckhaus - Schild Laden", mm(7000), mm(700)))
    t += _markise("Eckhaus", mm(3400))
    return t

def lay_eckhaus(t):
    L = mm(14000)
    for q in t:                                         # Rueckwand des Erkers liegt an der Fassade: ueberfluessig
        pass
    platziere(gruppe(t, "Eckhaus Erker"), L * .5 - mm(1600), -mm(900), mm(4200) + mm(300))
    for q in finde(t, "Eckhaus - Schild Laden"):
        setze(q, lambda x, y, d=dicke(q): (L * .45 - mm(3500) + x, -d, T + mm(3500) + y), (0, -1, 0))
    _lay_markise(t, "Eckhaus", L * .75 - mm(1700), T + mm(3400), mm(3400))

# ---------- Plattenbau (Typ WBS 70, fuenf Geschosse, Loggien hinten) ----------
PB = dict(achsen=4, geschosse=5)
def plattenbau():
    n, g = PB["achsen"], PB["geschosse"]
    L, B, gh = n * mm(6000), mm(12000), mm(2800)
    H = mm(800) + g * gh
    vorne = []
    for i in range(n):
        x0 = i * mm(6000)
        for k in range(g):
            y = mm(800) + k * gh + mm(900)
            if i % 2 == 1:                              # Treppenhaus: schmales Fensterband
                vorne.append(oeffnung(x0 + mm(3000), y + mm(400), mm(900), mm(1300), cols=1, rows=2))
            else:
                vorne += [oeffnung(x0 + mm(1500), y, mm(1500), mm(1400), cols=2, rows=1), oeffnung(x0 + mm(4500), y, mm(1500), mm(1400), cols=2, rows=1)]
        if i % 2 == 1: vorne.append(oeffnung(x0 + mm(3000), 0, mm(1400), mm(2300), "tuer"))
    hinten = []
    for i in range(n):
        for k in range(g):
            y = mm(800) + k * gh + mm(100)
            hinten += [oeffnung(i * mm(6000) + mm(2000), y, mm(1000), mm(2200), "tuer"), oeffnung(i * mm(6000) + mm(4000), y + mm(800), mm(1800), mm(1400), cols=2, rows=1)]
    t = gebaeude("Plattenbau", L, B, H, 0, "grosstafel", "pappe", vorne, hinten,
                 [], [], ueberstand=0, sockel=mm(800), sockel_t="glatt")
    for i in range(n):
        for k in range(g):
            t.append(Teil(f"Plattenbau - Loggia {i + 1}.{k + 1} Platte", box(0, 0, mm(4400), mm(1400))))
            t.append(Teil(f"Plattenbau - Loggia {i + 1}.{k + 1} Bruestung", box(0, 0, mm(4400), mm(1000)), [],
                          [[(x, 0.5), (x, mm(1000) - 0.5)] for x in frange(mm(1100), mm(4400), mm(1100))]))
    t.append(Teil("Plattenbau - Dachrand", box(0, 0, L, mm(600))))
    return t

def lay_plattenbau(t):
    n, g = PB["achsen"], PB["geschosse"]
    B, gh = mm(12000), mm(2800)
    for i in range(n):
        for k in range(g):
            x0 = i * mm(6000) + mm(800); z = T + mm(800) + k * gh
            for q in finde(t, f"Plattenbau - Loggia {i + 1}.{k + 1} Platte"):
                setze(q, lambda x, y, x0=x0, z=z: (x0 + x, B + y, z), (0, 0, 1))
            for q in finde(t, f"Plattenbau - Loggia {i + 1}.{k + 1} Bruestung"):
                setze(q, lambda x, y, x0=x0, z=z, d=dicke(q): (x0 + mm(4400) - x, B + mm(1400) + 0.0, z + d + y), (0, 1, 0))
    for q in finde(t, "Plattenbau - Dachrand"):
        setze(q, lambda x, y, d=dicke(q): (x, -d, T + mm(800) + g * gh - mm(300) + y), (0, -1, 0))

# ---------- Reihenhauszeile (vier Haeuser, abwechselnd Klinker/Putz) ----------
def reihenhaeuser():
    t = []
    for i in range(4):
        nm = f"Reihenhaus {i + 1}"
        L, B, H = mm(6000), mm(9000), mm(5800)
        vorne = [oeffnung(mm(1500), 0, mm(1100), mm(2200), "tuer"), oeffnung(mm(4200), mm(900), mm(2000), mm(1300), cols=3, rows=1),
                 oeffnung(mm(1500), mm(3600), mm(1100), mm(1300), cols=2, rows=1), oeffnung(mm(4200), mm(3600), mm(1500), mm(1300), cols=2, rows=1)]
        hinten = [oeffnung(mm(2000), 0, mm(2400), mm(2200), "tuer"), oeffnung(mm(4600), mm(900), mm(1200), mm(1300), cols=2, rows=1),
                  oeffnung(mm(3000), mm(3600), mm(2400), mm(1300), cols=3, rows=1)]
        art = "klinker" if i % 2 == 0 else "putz"
        hs = gebaeude(nm, L, B, H, 42, art, "ziegel", vorne, hinten, [], [], ueberstand=3, sockel=mm(500))
        if i > 0: dach_anschluss(hs, nm, "anfang", 3)      # Daecher stossen buendig ueber der Trennwand
        if i < 3: dach_anschluss(hs, nm, "ende", 3)
        t += hs
        t.append(Teil(f"{nm} - Vordach", box(0, 0, mm(1800), mm(1000)), [], [[(x, 0.5), (x, mm(1000) - 0.5)] for x in frange(2, mm(1800), 2)]))
    return t

def lay_reihenhaeuser(t):
    for i in range(4):
        nm = f"Reihenhaus {i + 1}"
        x0 = i * mm(6000)
        platziere(gruppe(t, nm), x0, 0, 0)
        for q in finde(t, f"{nm} - Vordach"):
            setze(q, lambda x, y, x0=x0: (x0 + mm(600) + x, -mm(1000) + y, T + mm(2500)), (0, 0, 1))

# ---------- Kino (Saal mit Foyer, Vordach und Leuchtschild) ----------
def kino():
    Ls, Bs, Hs = mm(20000), mm(14000), mm(8500)
    t = gebaeude("Kinosaal", Ls, Bs, Hs, 12, "klinker", "pappe", [oeffnung(Ls * .85, 0, mm(1400), mm(2200), "tuer")],
                 [oeffnung(Ls * .85, 0, mm(1400), mm(2200), "tuer")], [], [], ueberstand=2, sockel=mm(600))
    Lf, Bf, Hf = mm(6000), mm(14000), mm(5200)
    front = [oeffnung(Bf * p, 0, mm(2200), mm(2600), "tuer") for p in (.35, .5, .65)] + \
            [oeffnung(Bf * p, mm(600), mm(2400), mm(2000), cols=3, rows=2) for p in (.13, .87)] + \
            [oeffnung(Bf * p, mm(3700), mm(2000), mm(900), cols=4, rows=1) for p in (.2, .4, .6, .8)]
    seite = [oeffnung(Lf / 2, mm(600), mm(2400), mm(2000), cols=3, rows=2)]
    t += gebaeude("Kinofoyer", Lf, Bf, Hf, 0, "putz", "pappe", seite, seite, front, [], ueberstand=2, sockel=mm(400), linien=(mm(3400),))
    t.append(Teil("Kino - Vordach", box(0, 0, mm(2800), mm(12000)), [], [list(box(1, 1, mm(2800) - 1, mm(12000) - 1).exterior.coords)]))
    t.append(_schild("Kino - Leuchtschild", mm(9000), mm(1600)))
    for k in (1, 2): t.append(_schild(f"Kino - Plakatkasten {k}", mm(1200), mm(1700)))
    return t

def lay_kino(t):
    Lf, Bf = mm(6000), mm(14000)
    platziere(gruppe(t, "Kinosaal"), Lf, 0, 0)
    for q in finde(t, "Kino - Vordach"):
        setze(q, lambda x, y: (-x, mm(1000) + y, T + mm(3200)), (0, 0, 1))
    for q in finde(t, "Kino - Leuchtschild"):
        setze(q, lambda x, y, d=dicke(q): (-mm(2800) - d, Bf / 2 + mm(4500) - x, T + mm(3200) + dicke(q) + y), (-1, 0, 0))
    for k, x in ((1, mm(1200)), (2, mm(3600))):
        for q in finde(t, f"Kino - Plakatkasten {k}"):
            setze(q, lambda a, b, x=x, d=dicke(q): (x + a, -d, T + mm(800) + b), (0, -1, 0))

# ---------- Hotel (Erdgeschoss mit Eingangshalle, vier Obergeschosse) ----------
def hotel():
    L, B, H = mm(18000), mm(12000), mm(16500)
    ogs = [mm(5000), mm(8000), mm(11000), mm(14000)]
    vorne = [oeffnung(L * p, mm(700), mm(1800), mm(2800), bogen=True, cols=2, rows=3) for p in (.12, .27, .73, .88)] + \
            [oeffnung(L / 2, 0, mm(2600), mm(3200), "tuer", bogen=True)] + \
            [oeffnung(L * p, y, mm(1200), mm(1800), cols=2, rows=3) for y in ogs for p in (.1, .25, .4, .6, .75, .9)]
    hinten = [oeffnung(L * p, y, mm(1200), mm(1600), cols=2, rows=2) for y in [mm(1500)] + ogs for p in (.15, .38, .62, .85)]
    gieb = [oeffnung(B * p, y, mm(1200), mm(1800), cols=2, rows=3) for y in ogs for p in (.3, .7)]
    t = gebaeude("Hotel", L, B, H, 35, "putz", "schiefer", vorne, hinten, gieb, gieb, ueberstand=3, sockel=mm(700),
                 linien=(mm(4400), mm(7600), mm(10600), mm(13600), H - mm(400)))
    t.append(Teil("Hotel - Vordach", box(0, 0, mm(5000), mm(2500)), [], [list(box(1, 1, mm(5000) - 1, mm(2500) - 1).exterior.coords)]))
    for k in (1, 2): t.append(Teil(f"Hotel - Vordachstuetze {k}", box(0, 0, mm(250), mm(3600))))
    t.append(_schild("Hotel - Schild", mm(1000), mm(6000)))
    return t

def lay_hotel(t):
    L = mm(18000)
    for q in finde(t, "Hotel - Vordach"):
        setze(q, lambda x, y: (L / 2 - mm(2500) + x, -mm(2500) + y, T + mm(3600)), (0, 0, 1))
    for k, x in ((1, L / 2 - mm(2300)), (2, L / 2 + mm(2300))):
        for q in finde(t, f"Hotel - Vordachstuetze {k}"):
            setze(q, lambda a, b, x=x: (x - mm(125) + a, -mm(2300), T + b))
    for q in finde(t, "Hotel - Schild"):                # senkrechtes Schild an der Ecke, quer zur Fassade
        setze(q, lambda a, b, d=dicke(q): (mm(600), -a, T + mm(5000) + b))

# ---------- Supermarkt (Flachbau mit Glasfront, Vordach, Werbepylon, Wagenbox) ----------
def supermarkt():
    L, B, H = mm(30000), mm(20000), mm(5500)
    front = [oeffnung(L * p, mm(300), mm(3600), mm(3000), cols=4, rows=2) for p in (.1, .23, .36, .64, .77, .9)] + \
            [oeffnung(L / 2, 0, mm(3600), mm(3000), "tuer")]
    hinten = [oeffnung(L * .2, 0, mm(3500), mm(3800), "tor"), oeffnung(L * .4, 0, mm(1100), mm(2200), "tuer")]
    t = gebaeude("Supermarkt", L, B, H, 5, "blech", "trapez", front, hinten, [], [], ueberstand=2, sockel=mm(500))
    t.append(Teil("Supermarkt - Vordach", box(0, 0, L - mm(2000), mm(3000)), [], textur(box(0, 0, L - mm(2000), mm(3000)), "trapez")))
    for k in range(5): t.append(Teil(f"Supermarkt - Vordachstuetze {k + 1}", box(0, 0, mm(250), mm(3800))))
    t.append(Teil("Supermarkt - Pylon Mast", box(0, 0, mm(600), mm(7000))))
    t.append(_schild("Supermarkt - Pylon Schild", mm(2500), mm(2500)))
    t.append(Teil("Supermarkt - Wagenbox Dach", box(0, 0, mm(4000), mm(2000))))
    for k in (1, 2): t.append(Teil(f"Supermarkt - Wagenbox Seite {k}", box(0, 0, mm(2000), mm(2200))))
    return t

def lay_supermarkt(t):
    L = mm(30000)
    for q in finde(t, "Supermarkt - Vordach"):
        setze(q, lambda x, y: (mm(1000) + x, -mm(3000) + y, T + mm(3800)), (0, 0, 1))
    for k in range(5):
        xk = mm(1500) + k * (L - mm(3000)) / 4
        for q in finde(t, f"Supermarkt - Vordachstuetze {k + 1}"):
            setze(q, lambda a, b, xk=xk: (xk - mm(125) + a, -mm(2700), b))
    for q in finde(t, "Supermarkt - Pylon Mast"): setze(q, lambda a, b: (-mm(4000) + a, -mm(6000), b))
    for q in finde(t, "Supermarkt - Pylon Schild"):
        setze(q, lambda a, b, d=dicke(q): (-mm(4000) + mm(300) - mm(1250) + a, -mm(6000) - T / 2 - d, mm(7000) - mm(2500) + b), (0, -1, 0))
    xw, yw = L + mm(1500), -mm(5000)
    for q in finde(t, "Supermarkt - Wagenbox Dach"): setze(q, lambda a, b: (xw + b, yw + a, mm(2200)), (0, 0, 1))
    for k, x in ((1, xw), (2, xw + mm(2000))):
        for q in finde(t, f"Supermarkt - Wagenbox Seite {k}"): setze(q, lambda a, b, x=x: (x - (dicke(q) if k == 1 else 0) + 0.0, yw + a, b), (-1, 0, 0) if k == 1 else (1, 0, 0))

# ---------- Baeckerei (Wohn- und Geschaeftshaus mit Backstube und Schornstein) ----------
def baeckerei():
    L, B, H = mm(9000), mm(8000), mm(6000)
    vorne = [oeffnung(L * .32, mm(600), mm(3400), mm(2200), cols=4, rows=2), oeffnung(L * .78, 0, mm(1200), mm(2400), "tuer")] + \
            [oeffnung(L * p, mm(3700), mm(1000), mm(1300), cols=2, rows=2) for p in (.22, .5, .78)]
    t = gebaeude("Baeckerei", L, B, H, 45, "putz", "ziegel", vorne, reihe(L, 2, mm(3700), mm(1000), mm(1300), cols=2, rows=2),
                 [oeffnung(B / 2, mm(3700), mm(1000), mm(1300), cols=2, rows=2)], [], ueberstand=3, sockel=mm(500), linien=(mm(3300),))
    t += gebaeude("Backstube", mm(5000), mm(6000), mm(3600), 15, "klinker", "pappe",
                  [oeffnung(mm(2500), mm(900), mm(2400), mm(1400), cols=4, rows=1)], [oeffnung(mm(1500), 0, mm(1100), mm(2200), "tuer")],
                  [], [oeffnung(mm(3000), mm(900), mm(1400), mm(1200), cols=2, rows=1)], ueberstand=2, sockel=mm(400))
    t += turm("Backofen Schornstein", mm(1000), mm(800), mm(9000), "klinker")
    t += _markise("Baeckerei", mm(3800))
    t.append(_schild("Baeckerei - Schild", mm(5000), mm(600)))
    return t

def lay_baeckerei(t):
    L, B = mm(9000), mm(8000)
    platziere(gruppe(t, "Backstube"), L, B - mm(6000), 0)
    platziere(gruppe(t, "Backofen Schornstein"), L + mm(5000), B - mm(1500), 0)
    _lay_markise(t, "Baeckerei", L * .32 - mm(1900), T + mm(3000), mm(3800))
    for q in finde(t, "Baeckerei - Schild"):
        setze(q, lambda x, y, d=dicke(q): (L / 2 - mm(2500) + x, -d, T + mm(3200) + y), (0, -1, 0))


# =====================================================================================
# BAHNMODELLE: Parabel-Fachwerkbruecke, Haltepunkt, Besandungsanlage, Gleiswaage, Bahnmeisterei
# =====================================================================================
PB_BR = dict(laenge=mm(30000), h_end=mm(2500), h_mitte=mm(7500), felder=10, lichtraum=62.0)

def parabel_traeger(name, L, h0, h1, n=10, gurt=2.6, stab=1.8):
    """Fachwerktraeger mit parabelfoermigem Obergurt (Schwedler-/Halbparabeltraeger), Pfosten und Streben."""
    top = lambda x: h0 + (h1 - h0) * (1 - (2 * x / L - 1) ** 2)
    pts = [(0, 0), (L, 0)] + [(L * (1 - i / 60), top(L * (1 - i / 60))) for i in range(61)]
    outer = unary_union([Polygon(pts)] + [box(x, -T, x + 8, 0.01) for x in tab_pos(L)])
    e = 2.5
    inner = Polygon([(e, gurt)] + [(e + (L - 2 * e) * i / 60, top(e + (L - 2 * e) * i / 60) - gurt) for i in range(61)] + [(L - e, gurt)])
    xs = [L * i / n for i in range(n + 1)]
    staebe = [LineString([(x, 0), (x, top(x))]).buffer(stab / 2) for x in xs[1:-1]]
    for i in range(n):                                  # Streben fallen zur Mitte hin (Zugstreben)
        a, b = xs[i], xs[i + 1]
        staebe.append((LineString([(a, top(a)), (b, 0)]) if i < n / 2 else LineString([(a, 0), (b, top(b))])).buffer(stab / 2))
    holes = [g for g in geoms(inner.difference(unary_union(staebe))) if g.area > 1.5]
    eng = [[(x, gurt / 2), (x + 0.01, gurt / 2)] for x in frange(2, L - 2, 2.5)]
    eng += [[(x, top(x) - gurt / 2), (x + 0.01, top(x) - gurt / 2)] for x in frange(2, L - 2, 2.5)]
    return Teil(name, outer, holes, eng), top

def fachwerkbruecke():
    p = PB_BR; L, W, z = p["laenge"], GL["deck_b"], GL["deck_z"]
    sl = [box(x, 2, x + 8, 2 + T) for x in tab_pos(L)] + [box(x, W - 2 - T, x + 8, W - 2) for x in tab_pos(L)]
    t = [Teil("Flussbruecke - Fahrbahn", box(0, 0, L, W), sl, [[(x, 6), (x, W - 6)] for x in frange(4, L - 4, 6)])]
    for k in (1, 2):
        tr, top = parabel_traeger(f"Flussbruecke - Haupttraeger {k}", L, p["h_end"], p["h_mitte"], p["felder"])
        t.append(tr)
    xs = [L * i / p["felder"] for i in range(1, p["felder"])]
    oben = [x for x in xs if top(x) - 2.6 >= p["lichtraum"]]
    for i, x in enumerate(oben):
        t.append(Teil(f"Flussbruecke - Querriegel {i + 1}", box(0, 0, W - 4, 3.0)))
    for k in (1, 2):
        b = W - 4 - 2 * T
        pr = box(0, 0, b, 10).difference(Point(b / 2, 0).buffer(b / 2 - 3.5, 48))
        t.append(Teil(f"Flussbruecke - Portal {k}", pr))
    for k in (1, 2):
        t += pfeiler(f"Widerlager {k}", 30, W + 20, z - T)
    return t

def lay_fachwerkbruecke(t):
    p = PB_BR; L, W, z = p["laenge"], GL["deck_b"], GL["deck_z"]
    top = lambda x: p["h_end"] + (p["h_mitte"] - p["h_end"]) * (1 - (2 * x / L - 1) ** 2)
    for k in finde(t, "Flussbruecke - Fahrbahn"): setze(k, lambda x, y: (x, y, z), (0, 0, 1))
    for k in finde(t, "Flussbruecke - Haupttraeger 1"): setze(k, lambda x, y: (x, 2.0, z + T + y), (0, -1, 0))
    for k in finde(t, "Flussbruecke - Haupttraeger 2"): setze(k, lambda x, y: (L - x, W - 2.0, z + T + y), (0, 1, 0))
    xs = [L * i / p["felder"] for i in range(1, p["felder"])]
    oben = [x for x in xs if top(x) - 2.6 >= p["lichtraum"]]
    for i, xq in enumerate(oben):                      # Obergurt-Querriegel knapp unter dem Obergurt
        zq = z + T + top(xq) - 2.6 - 3.0
        for k in finde(t, f"Flussbruecke - Querriegel {i + 1}"): setze(k, lambda x, y, xq=xq, zq=zq: (xq - 1.5 + y, 2 + x, zq), (0, 0, 1))
    if oben:
        for i, xe in ((1, oben[0]), (2, oben[-1])):
            zp = z + T + top(xe) - 2.6 - 3.0 - 10
            for k in finde(t, f"Flussbruecke - Portal {i}"): setze(k, lambda x, y, xe=xe, zp=zp: (xe + (2.0 if i == 1 else -2.0), 2 + T + x, zp + y))
    for k, x0 in ((1, -25.0), (2, L - 5.0)):
        platziere(gruppe(t, f"Widerlager {k}"), x0, -10, 0)
    gleis3d(t, "Gleis", [(-60, W / 2, 0, 1), (L + 60, W / 2, 0, 1)], z=z + T + 2.5)

# ---------- Haltepunkt (Bahnsteig mit Wartehaeuschen) ----------
def haltepunkt():
    H = bs_hoehe(); L, B = mm(28000), mm(3000)
    t = rampe("Haltepunkt Bahnsteig", L, B, H, "beton", "platten", schraege=40.0, treppe=False)
    t += gebaeude("Wartehaeuschen", mm(4500), mm(2000), mm(2600), 0, "bretter", "pappe",
                  [oeffnung(mm(2250), 0, mm(3000), mm(2300), "offen")], [oeffnung(mm(2250), mm(1000), mm(2600), mm(1000), cols=3, rows=1)],
                  [oeffnung(mm(1000), mm(1000), mm(900), mm(1000), cols=1, rows=1)], [oeffnung(mm(1000), mm(1000), mm(900), mm(1000), cols=1, rows=1)],
                  ueberstand=3, sockel=None)
    t += lampe(1) + lampe(2) + bank(1) + stationsschild(1)
    t.append(Teil("Fahrkartenautomat", box(0, 0, mm(800), mm(1700)), [], [list(box(1.5, 8, mm(800) - 1.5, 15).exterior.coords)]))
    return t

def lay_haltepunkt(t):
    H = bs_hoehe(); L, B = mm(28000), mm(3000); k0 = BS["kante"]
    for q in gruppe(t, "Haltepunkt Bahnsteig"):            # Vorderkante zum Gleis (y = 0 -> Gleisseite)
        if q.pose:
            f = q.pose
            q.pose = lambda x, y, f=f: (lambda P: (P[0], k0 + B - P[1], P[2]))(f(x, y))
            if q.aussen: q.aussen = (q.aussen[0], -q.aussen[1], q.aussen[2])
    xw = L / 2 - mm(2250); yw = k0 + B - mm(2000) - 3
    platziere(gruppe(t, "Wartehaeuschen"), xw, yw, H)       # offene Seite (Traufwand A) zeigt zum Gleis
    ym = k0 + B / 2
    for i, x in ((1, 30.0), (2, L - 30.0)):
        for q in finde(t, f"Lampe {i}"): setze(q, lambda a, b, x=x: (x + a, ym, H + T + b))
        for q in finde(t, f"Lampe {i} Fuss"): setze(q, lambda a, b, x=x: (x - 3 + a, ym - 3 + b, H), (0, 0, 1))
    x, y = L * 0.25, ym - 2.5
    for k, dx in ((1, 0.0), (2, mm(1800) - T)):
        for q in finde(t, f"Bank 1 Seite {k}"): setze(q, lambda a, b, dx=dx: (x + dx, y + a, H + b))
    for q in finde(t, "Bank 1 Sitz"): setze(q, lambda a, b: (x + a, y + b, H + mm(450)), (0, 0, 1))
    for q in finde(t, "Bank 1 Lehne"): setze(q, lambda a, b, d=dicke(q): (x + a, y + mm(450) + d / 2, H + mm(500) + b))
    for q in finde(t, "Stationsschild 1"): setze(q, lambda a, b: (L * 0.75 - mm(1500) + a, ym, H + b))
    for q in finde(t, "Fahrkartenautomat"): setze(q, lambda a, b: (L * 0.62 + a, ym + 6, H + b))
    gleis3d(t, "Gleis", [(-40, 0.0, 0, 1), (L + 40, 0.0, 0, 1)])

# ---------- Besandungsanlage (Sandtrockenhaus, Sandbunker auf Stahlgeruest, Fallrohr) ----------
def besandung():
    t = gebaeude("Sandtrockenhaus", mm(6000), mm(4000), mm(3500), 25, "klinker", "pappe",
                 [oeffnung(mm(1500), 0, mm(1200), mm(2200), "tuer"), oeffnung(mm(4200), mm(900), mm(1600), mm(1200), cols=3, rows=2)],
                 [oeffnung(mm(3000), mm(900), mm(1600), mm(1200), cols=3, rows=2)], [], [], ueberstand=2, sockel=mm(400))
    t += turm("Sandofen Schornstein", mm(1100), mm(900), mm(7500), "klinker")
    t += gebaeude("Sandbunker", mm(2600), mm(2600), mm(2800), 0, "blech", "blech", [], [], [], [], ueberstand=1.5, boden=True)
    hs = mm(5000)
    for k in range(4): t.append(Teil(f"Sandbunker - Stuetze {k + 1}", box(0, 0, mm(250), hs)))
    b = mm(2600) - 2 * mm(250)
    for k in (1, 2):                                    # Kreuzverband zwischen den Stuetzen
        x = unary_union([LineString([(0, 0), (b, hs * 0.8)]).buffer(0.8), LineString([(b, 0), (0, hs * 0.8)]).buffer(0.8),
                         box(0, 0, b, 1.6), box(0, hs * 0.8 - 1.6, b, hs * 0.8)]).intersection(box(0, 0, b, hs * 0.8))
        t.append(Teil(f"Sandbunker - Verband {k}", x))
    arm = unary_union([LineString([(0, 0), (mm(3200), -mm(1200))]).buffer(0.9), Point(mm(3200), -mm(1200)).buffer(1.5)])
    t.append(Teil("Sandbunker - Fallrohr", arm))
    return t

def lay_besandung(t):
    yb = mm(3600)                                       # Abstand Bunkermitte - Gleismitte
    hs = mm(5000); s = mm(2600); w = mm(250)
    xb = 0.0
    platziere(gruppe(t, "Sandbunker"), xb, yb - s / 2, hs)
    for k, (x, y) in enumerate(((xb, yb - s / 2), (xb + s - w, yb - s / 2), (xb, yb + s / 2 - 1.5), (xb + s - w, yb + s / 2 - 1.5)), 1):
        for q in finde(t, f"Sandbunker - Stuetze {k}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, b), (0, -1, 0))
    for k, y in ((1, yb - s / 2 - 1.5), (2, yb + s / 2)):
        for q in finde(t, f"Sandbunker - Verband {k}"): setze(q, lambda a, b, y=y: (xb + w + a, y, b + mm(300)), (0, -1, 0))
    for q in finde(t, "Sandbunker - Fallrohr"):         # vom Bunkerboden schraeg uebers Gleis
        setze(q, lambda a, b: (xb + s / 2, yb - s / 2 - a * 0.9, hs + b), (1, 0, 0))
    yh = mm(2700)                                       # Lichtraum zum Gleis freihalten
    platziere(gruppe(t, "Sandtrockenhaus"), xb + s + 25, yh, 0)
    platziere(gruppe(t, "Sandofen Schornstein"), xb + s + 25 + mm(6000), yh + mm(2500), 0)
    gleis3d(t, "Gleis", [(-60, 0.0, 0, 1), (160, 0.0, 0, 1)])

# ---------- Gleiswaage (Waaghaus und Waagbruecke) ----------
def gleiswaage():
    t = gebaeude("Waaghaus", mm(3500), mm(3000), mm(2700), 30, "putz", "ziegel",
                 [oeffnung(mm(1750), mm(900), mm(2000), mm(1200), cols=3, rows=2)], [oeffnung(mm(1200), 0, mm(1000), mm(2100), "tuer")],
                 [oeffnung(mm(1500), mm(900), mm(1000), mm(1100), cols=2, rows=2)], [], ueberstand=3, sockel=mm(400))
    Lw, Bw = mm(12000), mm(3200)
    t.append(Teil("Waagbruecke - Rahmen", box(0, 0, Lw + 4, Bw + 4).difference(box(2, 2, Lw + 2, Bw + 2))))
    t.append(Teil("Waagbruecke - Platte", box(0, 0, Lw - 0.4, Bw - 0.4), [], [[(x, 1), (x, Bw - 1.4)] for x in frange(6, Lw - 4, 6)]))
    t.append(_schild("Waaghaus - Schild", mm(2400), mm(500)))
    return t

def lay_gleiswaage(t):
    Lw, Bw = mm(12000), mm(3200)
    for q in finde(t, "Waagbruecke - Rahmen"): setze(q, lambda a, b: (-2 + a, -Bw / 2 - 2 + b, -dicke(q)), (0, 0, 1))
    for q in finde(t, "Waagbruecke - Platte"): setze(q, lambda a, b: (0.2 + a, -Bw / 2 + 0.2 + b, -dicke(q)), (0, 0, 1))
    xh, yh = Lw / 2 - mm(1750), Bw / 2 + mm(2500)
    platziere(gruppe(t, "Waaghaus"), xh, yh, 0)
    for q in finde(t, "Waaghaus - Schild"): setze(q, lambda a, b, d=dicke(q): (xh + mm(550) + a, yh - d, T + mm(2300) + b), (0, -1, 0))
    gleis3d(t, "Gleis", [(-50, 0.0, 0, 1), (Lw + 50, 0.0, 0, 1)])

# ---------- Bahnmeisterei (Dienstgebaeude, Geraeteschuppen, Draisinenschuppen) ----------
def bahnmeisterei():
    L, B, H = mm(12000), mm(8000), mm(3400)
    t = gebaeude("Bahnmeisterei", L, B, H, 38, "klinker", "ziegel",
                 reihe(L, 4, mm(900), mm(1200), mm(1500), cols=2, rows=2) + [oeffnung(L * .5, 0, mm(1200), mm(2300), "tuer")],
                 reihe(L, 4, mm(900), mm(1200), mm(1500), cols=2, rows=2), [oeffnung(B / 2, mm(900), mm(1200), mm(1500), cols=2, rows=2)],
                 [oeffnung(B / 2, mm(900), mm(1200), mm(1500), cols=2, rows=2)], ueberstand=3, sockel=mm(500))
    t += gebaeude("Geraeteschuppen", mm(8000), mm(5000), mm(3000), 20, "bretter", "pappe",
                  [oeffnung(mm(2500), 0, mm(3000), mm(2600), "holztor"), oeffnung(mm(6200), 0, mm(1000), mm(2100), "tuer")], [], [], [],
                  ueberstand=3, sockel=None)
    t += gebaeude("Draisinenschuppen", mm(7000), mm(3800), mm(3200), 18, "bretter", "pappe", [], [],
                  [oeffnung(mm(1900), mm(1200), mm(1200), mm(800), cols=2, rows=1)], [oeffnung(mm(1900), 0, mm(2800), mm(2800), "holztor")],
                  ueberstand=3, sockel=None)
    t.append(_schild("Bahnmeisterei - Schild", mm(4000), mm(500)))
    return t

def lay_bahnmeisterei(t):
    L, B = mm(12000), mm(8000)
    y0 = 35.0                                            # Abstand zum Gleis
    platziere(gruppe(t, "Bahnmeisterei"), 0, y0, 0)
    platziere(gruppe(t, "Geraeteschuppen"), L + 15, y0, 0)
    platziere(gruppe(t, "Draisinenschuppen"), -mm(7000) - 30, -mm(1900), 0)   # Gleis fuehrt hinein
    for q in finde(t, "Bahnmeisterei - Schild"): setze(q, lambda a, b, d=dicke(q): (L / 2 - mm(2000) + a, y0 - d, T + mm(2700) + b), (0, -1, 0))
    gleis3d(t, "Gleis", [(-mm(7000) - 20, 0.0, 0, 1), (L + mm(8000) + 40, 0.0, 0, 1)])

# ---------- Schiebebuehne (C-Gleis, Schrittmotor + GT2-Zahnriemen) ----------
SBU = dict(gleise=4, abstand=77.5,          # Gleise je Seite, Gleisabstand C-Gleis (parallel)
           gleis=188.3, spalt=1.0,          # Buehne mit C-Gleis 24188, Schienenluecke zum Abgang
           bettung=40.0, rand=8.0,
           rad=dict(d=3, D=10, B=4, bez="623ZZ"),       # Laufraeder: Kugellager auf M3-Schrauben
           riemen=dict(teil_d=12.73, z=20, breite=6.0, dicke=1.4, mm_je_u=40.0),   # GT2 20 Zaehne
           motor=dict(koerper=28.0, laenge=19.0, versatz=8.0, lochabstand=35.0, loch=4.2, bund=9.0))

def sbu_p():
    p = dict(SBU); F = TA()
    p["F"] = F                                    # Grubenboden (3 mm, traegt den Antrieb)
    p["Lb"] = p["gleis"]; p["Wb"] = p["bettung"] + 4.0
    p["weg"] = (p["gleise"] - 1) * p["abstand"]
    p["Lg"] = p["Lb"] + 2 * p["spalt"]            # Grube innen in Gleisrichtung (x)
    p["Yi"] = p["weg"] + p["Wb"] + 2.0            # Grube innen quer (y)
    p["tg"] = F + p["rad"]["D"] + 0.5             # Unterkante Buehnenbelag (Raeder laufen auf dem Boden)
    p["ebene"] = p["tg"] + T                      # Anlagenniveau = Oberkante Grubenrand = Oberkante Belag
    p["zw"] = F + p["rad"]["D"] / 2               # Radachsen
    p["xk"] = p["Lb"] / 2 - 6.0                   # Aussenflaeche Kopftraeger
    p["yw"] = p["Wb"] / 2 - 2 - T - 0.5 - p["rad"]["D"] / 2
    r = p["riemen"]; ta = TA()
    p["zbt"] = -1.0 - ta                          # Oberseite oberes Riementrum (unter der Riemenplatte)
    p["zr"] = p["zbt"] - r["teil_d"] / 2 - 0.75   # Riemenscheiben-Achsen
    p["ya"] = -(p["weg"] / 2 + 10 + 9)            # Motor (Gleis-1-Seite), Umlenkrolle gegenueber
    p["yb"] = -p["ya"]
    p["yf"] = abs(p["ya"]) + 27                   # halbe Bodenlaenge quer (Motorplatte liegt darunter)
    p["xf"] = p["Lg"] / 2 + T + 0.5
    return p

def sbu_pos(i):
    p = sbu_p(); return -p["weg"] / 2 + i * p["abstand"]

def schiebebuehne():
    p = sbu_p(); F, tg, Lg, Yi, Lb, Wb = p["F"], p["tg"], p["Lg"], p["Yi"], p["Lb"], p["Wb"]
    ta = TA(); t = []
    w = p["weg"] / 2 + 11
    sl = [box(-ta / 2 - 0.5, -w, ta / 2 + 0.5, w)]                          # Schlitz fuer den Mitnehmer
    xr = p["xk"] - T - 0.5 - p["rad"]["B"] / 2
    eng = [[(s * (xr + q), -Yi / 2 + 1), (s * (xr + q), Yi / 2 - 1)] for s in (-1, 1) for q in (-1.2, 1.2)]   # Laufbahnen
    eng += [list(box(-Lg / 2, -Yi / 2, Lg / 2, Yi / 2).exterior.coords)]
    t.append(trag(Teil("Grube - Boden", box(-p["xf"], -p["yf"], p["xf"], p["yf"]), sl, eng)))
    hw = tg - F
    for k in (1, 2):
        g = box(0, 0, Yi + 2 * T, hw)
        t.append(Teil(f"Grube - Laengswand {k}", g, [], textur(g, "beton")))
        g = box(0, 0, Lg, hw)
        t.append(Teil(f"Grube - Stirnwand {k}", g, [], textur(g, "beton")))
    ra = p["rand"]
    rand = box(-Lg / 2 - ra, -Yi / 2 - ra, Lg / 2 + ra, Yi / 2 + ra).difference(box(-Lg / 2, -Yi / 2, Lg / 2, Yi / 2))
    t.append(Teil("Grube - Rand", rand, [], [list(box(-Lg / 2 - ra / 2, -Yi / 2 - ra / 2, Lg / 2 + ra / 2, Yi / 2 + ra / 2).exterior.coords)]))
    # Buehne
    t.append(Teil("Buehne - Belag", box(0, 0, Lb, Wb), [Point(Lb / 2 + 12, Wb / 2).buffer(1.5, 24)],
                  [[(x, 2), (x, Wb - 2)] for x in frange(3, Lb - 3, 3)]))
    hk = tg - F - 1.0
    for k in (1, 2):
        t.append(blechtraeger(f"Buehne - Haupttraeger {k}", 2 * (p["xk"] - T), hk))
        yk = Wb / 2 - 2
        t.append(Teil(f"Buehne - Kopftraeger {k}", box(0, 0, 2 * yk, hk),
                      [Point(yk + s * p["yw"], p["zw"] - (F + 1)).buffer(1.6, 24) for s in (-1, 1)],
                      [[(1, hk - 2), (2 * yk - 1, hk - 2)]]))
    # Mitnehmer (3 mm): senkrecht durch den Schlitz, unten Riemenplatte + Klemme
    zo = p["zbt"] + ta
    t.append(trag(Teil("Antrieb - Mitnehmer", box(0, 0, 20, tg - zo))))
    rk = [Point(x, y).buffer(1.1, 16) for x in (-5, 5) for y in (-6, 6)]
    t.append(trag(Teil("Antrieb - Riemenplatte", box(-7, -10, 7, 10), rk)))
    t.append(trag(Teil("Antrieb - Riemenklemme", box(-7, -10, 7, 10), rk + [Point(-5, 0).buffer(1.55, 24)])))   # Magnet 3x2 mm
    # Motorplatte (Ebene y-z), Motor zeigt nach +x
    mo = p["motor"]; zr = p["zr"]; zk = zr - mo["versatz"]
    mp = box(-mo["lochabstand"] / 2 - 6, zk - 6, mo["lochabstand"] / 2 + 6, 0)
    hl = [Point(0, zr).buffer(mo["bund"] / 2 + 0.3, 48)] + [Point(s * mo["lochabstand"] / 2, zk).buffer(mo["loch"] / 2, 24) for s in (-1, 1)]
    t.append(trag(Teil("Antrieb - Motorplatte", mp, hl)))
    for k in (1, 2):
        t.append(trag(Teil(f"Antrieb - Rollenwange {k}", box(-8, zr - 7, 8, 0), [Point(0, zr).buffer(1.6, 24)])))
    t.append(trag(Teil("Antrieb - Sensorhalter", box(-10, -16, 10, 0))))
    t.append(trag(Teil("Antrieb - Sensorkonsole", box(0, -7, 6.0, 7), [box(1.0, -2.0, 4.0, -0.8)])))   # Schlitz fuer die Beinchen
    t += gebaeude("Bedienhaus", mm(2400), mm(2000), mm(2600), 25, "klinker", "pappe",
                  [oeffnung(mm(1200), mm(900), mm(1400), mm(1100), cols=2, rows=2)], [oeffnung(mm(1000), 0, mm(900), mm(2000), "tuer")],
                  [oeffnung(mm(1000), mm(900), mm(900), mm(1100), cols=2, rows=2)], [oeffnung(mm(1000), mm(900), mm(900), mm(1100), cols=2, rows=2)],
                  ueberstand=1.5, sockel=None)
    return t

def lay_schiebebuehne(t):
    p = sbu_p(); F, tg, Lg, Yi, Lb, Wb = p["F"], p["tg"], p["Lg"], p["Yi"], p["Lb"], p["Wb"]
    ta = TA(); hw = tg - F; hk = tg - F - 1.0
    for q in finde(t, "Grube - Boden"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Grube - Laengswand {k}"):
            setze(q, lambda a, b, s=s: (s * (Lg / 2 + T), -(Yi / 2 + T) + a, F + b), (s, 0, 0))
        for q in finde(t, f"Grube - Stirnwand {k}"):
            setze(q, lambda a, b, s=s: (-Lg / 2 + a, s * (Yi / 2 + T), F + b), (0, s, 0))
    for q in finde(t, "Grube - Rand"): setze(q, lambda x, y: (x, y, tg), (0, 0, 1))
    yb = sbu_pos(1)                                       # Buehne steht an Gleis 2
    for q in finde(t, "Buehne - Belag"): setze(q, lambda x, y: (x - Lb / 2, yb - Wb / 2 + y, tg), (0, 0, 1))
    xk = p["xk"]
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Buehne - Haupttraeger {k}"):
            if not getattr(q, "_unter_belag", False):
                q.outer = q.outer.intersection(box(-1e3, -1e3, 1e4, hk)); q._unter_belag = True
            setze(q, lambda a, b, s=s: (-(xk - T) + a, yb + s * (Wb / 2 - 2), F + 1 + b), (0, s, 0))
        for q in finde(t, f"Buehne - Kopftraeger {k}"):
            setze(q, lambda a, b, s=s: (s * xk, yb - (Wb / 2 - 2) + a, F + 1 + b), (s, 0, 0))
    zo = p["zbt"] + ta
    for q in finde(t, "Antrieb - Mitnehmer"): setze(q, lambda a, b: (-ta / 2, yb - 10 + a, zo + b), (-1, 0, 0))
    for q in finde(t, "Antrieb - Riemenplatte"): setze(q, lambda x, y: (x, yb + y, p["zbt"]), (0, 0, 1))
    zk_ = p["zbt"] - p["riemen"]["dicke"]
    for q in finde(t, "Antrieb - Riemenklemme"): setze(q, lambda x, y: (x, yb + y, zk_ - ta), (0, 0, 1))
    xm = 11.0                                             # Motorflansch (Aussenseite Motorplatte)
    for q in finde(t, "Antrieb - Motorplatte"): setze(q, lambda a, b: (xm, p["ya"] + a, b), (1, 0, 0))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Antrieb - Rollenwange {k}"): setze(q, lambda a, b, s=s: (s * 5.5, p["yb"] + a, b), (-s, 0, 0))
    yn = sbu_pos(0)
    for q in finde(t, "Antrieb - Sensorhalter"): setze(q, lambda a, b: (-7.5, yn + a, b), (1, 0, 0))
    zs = zk_ - ta - 1.0 - 1.5                             # Oberkante Konsole: Sensor 1 mm unter dem Magneten
    for q in finde(t, "Antrieb - Sensorkonsole"): setze(q, lambda x, y: (-7.5 + x, yn + y, zs), (0, 0, 1))
    # Kaufteile nur in 3D
    r = p["riemen"]; mo = p["motor"]; rp = r["teil_d"] / 2
    for nm, y in (("Antrieb - Riemenscheibe GT2 20Z", p["ya"]), ("Antrieb - Umlenkrolle GT2 20Z", p["yb"])):
        t += drehteile.stab3d(nm, (-4.5, y, p["zr"]), (4.5, y, p["zr"]), rp + 0.4)
    t += drehteile.stab3d("Antrieb - Schrittmotor 28BYJ-48", (xm, p["ya"], p["zr"] - mo["versatz"]),
                          (xm + mo["laenge"], p["ya"], p["zr"] - mo["versatz"]), mo["koerper"] / 2)
    lr = p["yb"] - p["ya"]
    t += quader3d("Antrieb - Zahnriemen oben", -3, p["ya"], p["zbt"] - r["dicke"], 6, lr, r["dicke"] - 0.05, "metall")
    t += quader3d("Antrieb - Zahnriemen unten", -3, p["ya"], p["zr"] - rp - 0.75, 6, lr, r["dicke"] - 0.05, "metall")
    t += quader3d("Antrieb - Hallsensor A3144", -6.5, yn - 2.0, zs, 3.0, 4.0, 1.5, "metall")
    xr = xk - T - 0.5
    for s in (-1, 1):
        for sy in (-1, 1):
            t += drehteile.stab3d("Buehne - Laufrad 623ZZ", (s * xr, yb + sy * p["yw"], p["zw"]),
                                  (s * (xr - p["rad"]["B"]), yb + sy * p["yw"], p["zw"]), p["rad"]["D"] / 2)
    platziere(gruppe(t, "Bedienhaus"), Lg / 2 - mm(2400), Yi / 2 + p["rand"] + 6, 0)
    # Grube ist eingelassen: Gebaeude steht auf Anlagenniveau
    for q in gruppe(t, "Bedienhaus"):
        if q.pose: q.pose = (lambda f: lambda x, y: (lambda P: (P[0], P[1], P[2] + p["ebene"]))(f(x, y)))(q.pose)
    zg = p["ebene"]
    for i in range(p["gleise"]):
        y = sbu_pos(i)
        gleis3d(t, f"Gleis {i+1} links", [(-Lg / 2 - 120, y, 0, 1), (-Lg / 2, y, 0, 1)], z=zg)
        gleis3d(t, f"Gleis {i+1} rechts", [(Lg / 2, y, 0, 1), (Lg / 2 + 120, y, 0, 1)], z=zg)
    gleis3d(t, "Buehnengleis", [(-Lb / 2, yb, 0, 1), (Lb / 2, yb, 0, 1)], z=zg)

# ---------- Bahnuebergang mit Halbschranken und Lichtzeichen (Servo unter der Anlage) ----------
BU = dict(so=8.0,            # Schienenoberkante ueber der Anlagenplatte (C-Gleis, nachmessen)
          schwelle=5.7,      # Oberkante Schwellen ueber der Anlagenplatte (nachmessen)
          strasse=mm(6000), laenge=60.0, rampe=40.0,
          rille=1.4,         # Spurrille neben der Schiene
          schleifer=7.0,     # freie Mitte fuer den Maerklin-Schleifer (Punktkontakte)
          bettung=20.5,      # halbe Bettungsbreite C-Gleis
          antrieb=(mm(800), mm(600)), drehpunkt=mm(900), lz_abstand=22.0, sb_abstand=10.0)

def bu_mass():
    p = dict(BU); rw = p["strasse"]
    p["n"] = max(1, int((p["so"] - p["schwelle"]) / T + 0.01))     # Lagen Gleisfuellung
    Lh, Bh = p["antrieb"]
    p["Lh"], p["Bh"], p["Hh"] = Lh, Bh, p["so"] + mm(1150)
    p["zp"] = p["so"] + p["drehpunkt"]
    p["lb"] = rw / 2 + 4 + Lh / 2 - 2
    # je Seite s: Antriebsgehaeuse rechts der Strasse (in Fahrtrichtung auf das Gleis zu)
    p["seiten"] = []
    for k, s in ((1, -1), (2, 1)):
        y0 = s * (p["bettung"] + p["sb_abstand"])
        xh = -s * (rw / 2 + 4) - (Lh if s > 0 else 0)          # linke Ecke des Gehaeuses
        xp = xh + Lh / 2
        yh = y0 - Bh if s < 0 else y0                           # Gehaeuse liegt auf der gleisabgewandten Seite von y0
        p["seiten"].append(dict(k=k, s=s, y0=y0, xh=xh, yh=yh, xp=xp, dirx=s,
                                yl=s * (p["bettung"] + p["lz_abstand"])))
    return p

def lichtzeichen_profil(H, so):
    zc = so + mm(2400); zk = so + mm(3300); a = mm(600)
    g = unary_union([box(-0.9, 0, 0.9, H), box(-3.0, zc - 6, 3.0, zc + 6),
                     LineString([(-a, zk - a * 0.7), (a, zk + a * 0.7)]).buffer(1.1),
                     LineString([(-a, zk + a * 0.7), (a, zk - a * 0.7)]).buffer(1.1)])
    return g, zc

def bahnuebergang():
    p = bu_mass(); rw = p["strasse"]; t = []
    for k in (1, 2):
        t += rampe(f"Strasse {k}", p["laenge"], rw, p["so"], wand_t="beton", top_t="", schraege=p["rampe"], treppe=False)
    # Gleisfuellung: aussen bis zur Bettungskante, innen zwei Streifen (Mitte frei fuer den Schleifer)
    ri = 16.5 / 2 - p["rille"]; ra = 16.5 / 2 + 1.0 + 0.4
    bi = ri - p["schleifer"] / 2
    for j in range(1, p["n"] + 1):
        for nm, b in (("innen A", bi), ("innen B", bi), ("aussen A", p["bettung"] - ra), ("aussen B", p["bettung"] - ra)):
            g = box(0, 0, rw, b)
            t.append(Teil(f"Gleisfuellung {nm} {j}", g, [], [[(x, 0.4), (x, b - 0.4)] for x in frange(mm(1000), rw - 1, mm(1000))] if j == 1 else []))
    H = p["so"] + mm(3800)
    for sd in p["seiten"]:
        k = sd["k"]
        t += gebaeude(f"Schrankenantrieb {k}", p["Lh"], p["Bh"], p["Hh"], 0, "blech", "blech", [], [], [], [],
                      ueberstand=0.4, boden=False, sockel=None)
        lb = p["lb"]
        g = unary_union([box(0, 0, lb, 1.8), box(-6, -1.2, 0.01, 3), Point(0, 0.9).buffer(1.8, 24)])
        hl = [Point(-4.5, 0.9).buffer(0.6, 16)]                        # Haken fuer den Stelldraht (Servo unter der Anlage)
        eng = []
        for i, x in enumerate(frange(2, lb - 2, mm(500))):           # rot-weisse Felder (rot = Flaechengravur)
            if i % 2 == 0: eng += flaeche(box(x, 0.25, min(x + mm(500), lb - 0.5), 1.55), 0.35)
        t.append(Teil(f"Schrankenbaum {k}", g, hl, eng))
        prof, zc = lichtzeichen_profil(H, 0.0)
        lz = Teil(f"Lichtzeichen {k}", unary_union([prof, box(-1.5, -T, 1.5, 0.01)]),
                  [Point(0, zc + 2.8).buffer(0.9, 20), Point(0, zc - 2.8).buffer(0.9, 20)],      # gelb oben, rot unten (SMD 0603)
                  [list(Point(0, zc + 2.8).buffer(1.9, 20).exterior.coords), list(Point(0, zc - 2.8).buffer(1.9, 20).exterior.coords)])
        lz.zc = zc; t.append(lz)
        t.append(Teil(f"Lichtzeichen {k} Rueckplatte", box(-3.0, -6, 3.0, 6), [box(-0.4, -6, 0.4, -2.0)]))   # Kerbe fuer den Lackdraht
        t.append(steckfuss(f"Lichtzeichen {k} Fuss"))
    t += gebaeude("Schalthaus", mm(1800), mm(1400), mm(2300), 0, "blech", "blech", [], [oeffnung(mm(700), 0, mm(800), mm(1900), "tuer")], [], [],
                  ueberstand=0.6, boden=True, sockel=None)
    return t

def lay_bahnuebergang(t):
    p = bu_mass(); rw = p["strasse"]; L, R, so, b = p["laenge"], p["rampe"], p["so"], p["bettung"]
    platziere(gruppe(t, "Strasse 1"), rw / 2, -b - L, 0, 90)          # Gleis 1-Seite (y < 0), Rampe nach aussen
    platziere(gruppe(t, "Strasse 2"), -rw / 2, b + L, 0, -90)
    ri = 16.5 / 2 - p["rille"]; ra = 16.5 / 2 + 1.0 + 0.4; bi = ri - p["schleifer"] / 2
    for j in range(1, p["n"] + 1):
        z = so - j * T
        for nm, y0 in (("innen A", p["schleifer"] / 2), ("innen B", -ri), ("aussen A", ra), ("aussen B", -b)):
            for q in finde(t, f"Gleisfuellung {nm} {j}"): setze(q, lambda x, y, y0=y0, z=z: (-rw / 2 + x, y0 + y, z), (0, 0, 1))
    for sd in p["seiten"]:
        k, s = sd["k"], sd["s"]
        platziere(gruppe(t, f"Schrankenantrieb {k}"), sd["xh"], sd["yh"], 0)
        zp = p["zp"]; yb = sd["y0"] - s * (0.3 + T)                # Aussenflaeche des Baums (gleisseitig)
        for q in finde(t, f"Schrankenbaum {k}"):
            setze(q, lambda a, c, sd=sd, yb=yb: (sd["xp"] + sd["dirx"] * a, yb, zp + c - 0.9), (0, -s, 0))
        xl, yl = sd["xp"], sd["yl"]
        for q in finde(t, f"Lichtzeichen {k}"): setze(q, lambda a, c, xl=xl, yl=yl: (xl + a, yl, T + c), (0, s, 0))
        # Rueckplatte auf der gleiszugewandten Seite (Strassenverkehr sieht die Lampen von aussen)
        zc = T + finde(t, f"Lichtzeichen {k}")[0].zc
        for q in finde(t, f"Lichtzeichen {k} Rueckplatte"):
            setze(q, lambda a, c, xl=xl, yl=yl, zc=zc: (xl + a, yl - s * T, zc + c), (0, s, 0))
        for q in finde(t, f"Lichtzeichen {k} Fuss"): setze(q, lambda a, c, xl=xl, yl=yl: (xl - 3 + a, yl - 3 + c, 0.0), (0, 0, 1))
    platziere(gruppe(t, "Schalthaus"), rw / 2 + 12, b + 6, 0)
    gleis3d(t, "Gleis", [(-130, 0.0, 0, 1), (130, 0.0, 0, 1)], z=so - 0.4)

def ach_bahnuebergang(t):
    p = bu_mass()
    for sd in p["seiten"]:
        s = sd["s"]; ya = sd["y0"] - s * (0.3 + T + 0.6)
        lg = (T + 0.3 + 0.6) + p["Bh"] + 0.6
        drehteile.achse(t, f"Schrankenbaum {sd['k']} Drehpunkt", (sd["xp"], ya, p["zp"]), (0, s, 0), lg, 1.0,
                        fest=(f"Schrankenbaum {sd['k']}",))

# ---------- Lokschuppen mit Servo-Toren (Torfluegel auf Messingachsen, SG90 unter der Anlage) ----------
LT = dict(L=mm(25000), B=mm(10500), H=mm(6500), tor_b=mm(4400), tor_h=mm(5000), abstand=mm(2500),
          achse=1.5, platte=10.0, kurbel=8.0, offen=(1,))
# achse = Messingdraht der Torangeln, platte = Staerke der Anlagenplatte (Kurbeln darunter), offen = in 3D offene Tore

def lt_tore():
    """Je Tor (k = 1, 2): Mitte y und die beiden Achsen (y, Richtung zur Tormitte)."""
    p = LT; out = []
    for k, d in ((1, -p["abstand"]), (2, p["abstand"])):
        yc = p["B"] / 2 + d
        out.append((k, yc, [(yc - p["tor_b"] / 2, 1), (yc + p["tor_b"] / 2, -1)]))
    return out

def lt_xa():
    return -0.3 - T - LT["achse"] / 2                       # Achsmitte vor der Giebelwand (x = 0 Aussenflaeche)

def lokschuppen_tore():
    p = LT; L, B, H = p["L"], p["B"], p["H"]; t = []
    fen = reihe(L, 5, mm(2300), mm(1800), mm(2600), bogen=True, cols=3, rows=3)
    tore = [oeffnung(B / 2 + d, 0, p["tor_b"], p["tor_h"], "offen") for d in (-p["abstand"], p["abstand"])]
    hinten = [oeffnung(B / 2 + d, mm(2300), mm(1800), mm(2600), bogen=True, cols=3, rows=3) for d in (-p["abstand"], p["abstand"])]
    t += gebaeude("Lokschuppen", L, B, H, 20, "klinker", "pappe", fen, fen, tore, hinten, ueberstand=3, boden=False, sockel=mm(800))
    wf, hf = p["tor_b"] / 2 - 0.6, p["tor_h"] - 0.6
    wb = 0.3 + T + p["achse"] / 2 + 3.0; bl = p["tor_b"] + 6.0
    for k, yc, achsen in lt_tore():
        for j in (1, 2):
            eng = [[(x, 1), (x, hf - 1)] for x in frange(1.6, wf - 0.5, 1.6)]
            eng += [[(1, hf * 0.2), (wf - 1, hf * 0.2)], [(1, hf * 0.55), (wf - 1, hf * 0.55)], [(1, hf * 0.2), (wf - 1, hf * 0.55)]]
            fe = box(wf * 0.25, hf * 0.64, wf * 0.85, hf * 0.8)             # Fensterband
            t.append(Teil(f"Tor {k} Fluegel {j}", box(0, 0, wf, hf), [fe], eng))
        hb = 0.3 + T + p["achse"] / 2
        t.append(Teil(f"Tor {k} Angelbock", box(0, 0, bl, wb),
                      [Point(3, hb).buffer(p["achse"] / 2 + 0.05, 20), Point(bl - 3, hb).buffer(p["achse"] / 2 + 0.05, 20)]))
        for j in (1, 2):                                                     # Kurbeln unter der Anlage (3 mm)
            kb = unary_union([Point(0, 0).buffer(3.0, 24), box(0, -2.0, p["kurbel"], 2.0), Point(p["kurbel"], 0).buffer(2.0, 20)])
            t.append(trag(Teil(f"Tor {k} Kurbel {j}", kb, [Point(0, 0).buffer(p["achse"] / 2 + 0.05, 20), Point(p["kurbel"], 0).buffer(0.5, 12)])))
    # Bohrschablone fuer die Anlagenplatte (Kante an die Giebelwand legen)
    hb = 0.3 + T + p["achse"] / 2
    hl = [Point(ya + 5, hb).buffer(p["achse"] / 2 + 0.1, 20) for k, yc, ach in lt_tore() for ya, d in ach]
    t.append(Teil("Werkzeug - Bohrschablone Tore", box(0, 0, B + 10, 12), hl, [[(0, hb), (B + 10, hb)]]))
    return t

def lay_lokschuppen_tore(t):
    p = LT; B = p["B"]; xa = lt_xa(); h = p["achse"] / 2
    platziere(gruppe(t, "Lokschuppen"), 0, 0, 0)
    bl = p["tor_b"] + 6.0
    for k, yc, achsen in lt_tore():
        auf = k in p["offen"]
        for j, (ya, d) in zip((1, 2), achsen):
            for q in finde(t, f"Tor {k} Fluegel {j}"):
                if auf:      # um 90 Grad nach aussen geschwenkt
                    setze(q, lambda a, b, ya=ya, d=d: (xa - a, ya + d * h, 0.3 + b), (0, -d, 0))
                else:
                    setze(q, lambda a, b, ya=ya, d=d: (xa + h, ya + d * a, 0.3 + b), (-1, 0, 0))
            for q in finde(t, f"Tor {k} Kurbel {j}"):
                setze(q, lambda a, b, ya=ya: (xa - a, ya + b, -p["platte"] - 4.0), (0, 0, 1))
            t += drehteile.stab3d(f"Tor {k} Achse {j}", (xa, ya, -p["platte"] - 5.0), (xa, ya, p["tor_h"] + 1.5 + T + 0.5), h)
        for q in finde(t, f"Tor {k} Angelbock"):
            setze(q, lambda a, b, yc=yc: (-b, yc - bl / 2 + a, p["tor_h"] + 1.5), (0, 0, 1))
    for g in ("Gleis 1", "Gleis 2"):
        y = B / 2 + (-1 if g.endswith("1") else 1) * p["abstand"]
        gleis3d(t, g, [(-120, y, 0, 1), (p["L"] - 10, y, 0, 1)])

# ---------- Klappbruecke (C-Gleis 24188 auf der Klappe, 28BYJ-48 mit Zahnsegment, Hall-Endlage) ----------
KB = dict(hw=45.0, gleis=188.3, schwanz=20.0, Wb=44.0, Bw=56.0, L1=62.0, L2=40.0, auflage=4.0,
          ritzel=12, segment=40, modul=1.0, winkel=80.0, hg=8.0,
          motor=dict(koerper=28.0, laenge=19.0, versatz=8.0, lochabstand=35.0, loch=4.2, bund=9.0, lage=150.0))
# hw = Hoehe der Widerlager (Wasser bei z = 0), schwanz = Klappe hinter der Drehachse (Gegengewicht),
# Bw = Breite der Widerlager, L1/L2 = Laenge Widerlager 1 (Antrieb) / 2, winkel = Oeffnungswinkel

def kb_p():
    p = dict(KB)
    p["xp"] = -6.0                                   # Drehachse hinter der Stirnwand (Stirnwand x = 0 ... T)
    p["za"] = p["hw"] - 4.0
    p["x0"] = p["xp"] - p["schwanz"]                 # Schwanzende der Klappe
    p["x1"] = p["x0"] + p["gleis"]                   # freies Ende
    p["G"] = p["x1"] - p["auflage"]                  # Stirnflaeche Widerlager 2
    a = (p["ritzel"] + p["segment"]) * p["modul"] / 2
    p["a"] = a; p["zr"] = p["za"] - a                # Ritzel senkrecht unter der Achse
    p["yg"] = p["Bw"] / 2 - T - 0.3                  # Aussenflaeche Zahnsegment/Ritzel (an der Seitenwand)
    return p

def klappbruecke():
    p = kb_p(); hw, Wb, Bw, L1, L2, G = p["hw"], p["Wb"], p["Bw"], p["L1"], p["L2"], p["G"]
    t = []; ta = TA()
    # Widerlager 1 (Antrieb, Gegengewichtskammer)
    st = box(0, 0, Bw - 2 * T, hw)
    za, yg = p["za"], p["yg"]
    aus = box((Bw - 2 * T) / 2 - Wb / 2 - 0.5, hw - p["hg"] - 2.5, (Bw - 2 * T) / 2 + Wb / 2 + 0.5, hw + 1)
    yloc = lambda y: (Bw - 2 * T) / 2 + y                 # globales y -> lokales u der Stirnwand
    seg = box(yloc(yg - ta - 0.6), za - 23, yloc(Bw / 2 - T), hw + 1)
    g1 = st.difference(unary_union([aus, seg]))
    t.append(Teil("Widerlager 1 - Stirnwand", g1, [], textur(g1, "naturstein")))
    g = box(0, 0, Bw - 2 * T, hw)
    t.append(Teil("Widerlager 1 - Rueckwand", g, [], textur(g, "naturstein")))
    for k in (1, 2):
        g = box(0, 0, L1 + T, hw)
        t.append(Teil(f"Widerlager 1 - Seitenwand {k}", g, [], textur(g, "naturstein")))
    dk = box(-L1, -Bw / 2, T, Bw / 2).difference(box(p["x0"] - 1.5, -Wb / 2 - 0.5, T + 1, Wb / 2 + 0.5))
    t.append(Teil("Widerlager 1 - Abdeckung", dk, [], textur(dk, "platten")))
    # Widerlager 2 mit Auflager und Hall-Sensor
    t.append(Teil("Widerlager 2 - Stirnwand", box(0, 0, Bw - 2 * T, hw - T).difference(box((Bw - 2 * T) / 2 - Wb / 2 - 0.5, hw - T - p["hg"] - 0.5, (Bw - 2 * T) / 2 + Wb / 2 + 0.5, hw)), [],
                  textur(box(0, 0, Bw - 2 * T, hw), "naturstein")))
    g = box(0, 0, Bw - 2 * T, hw - T)
    t.append(Teil("Widerlager 2 - Rueckwand", g, [], textur(g, "naturstein")))
    for k in (1, 2):
        g = box(0, 0, L2, hw - T)
        t.append(Teil(f"Widerlager 2 - Seitenwand {k}", g, [], textur(g, "naturstein")))
    dk2 = box(0, -Bw / 2, L2, Bw / 2).difference(box(-1, -Wb / 2 - 0.5, p["auflage"] + 0.5, Wb / 2 + 0.5))
    t.append(Teil("Widerlager 2 - Abdeckung", dk2, [], textur(dk2, "platten")))
    t.append(Teil("Widerlager 2 - Auflager", box(0, 0, p["auflage"] + 6, Wb + 1), [box(p["auflage"] / 2 - 1.5, Wb / 2 - 2, p["auflage"] / 2 + 1.5, Wb / 2 + 2)]))
    # Klappe
    Lk = p["gleis"]
    mg = Point(p["x1"] - p["x0"] - p["auflage"] / 2, Wb / 2).buffer(1.55, 24)            # Magnet 3x2 mm ueber dem Sensor
    t.append(Teil("Klappe - Belag", box(0, 0, Lk, Wb), [mg, Point(12, Wb / 2 + 8).buffer(1.5, 20)],
                  [[(x, 2), (x, Wb - 2)] for x in frange(3, Lk - 3, 3)]))
    lt = G - 0.6 - p["x0"]
    for k in (1, 2):
        t.append(blechtraeger(f"Klappe - Haupttraeger {k}", lt, p["hg"]))
    for j in range(1, 4):
        t.append(Teil(f"Klappe - Gegengewicht {j}", box(0, 0, p["schwanz"] - 4.5, Wb - 4 - 2 * T - 0.6), [Point((p["schwanz"] - 4.5) / 2, (Wb - 4 - 2 * T - 0.6) / 2).buffer(1.6, 20)]))
    # Antrieb
    sg = zahnrad("Antrieb - Zahnsegment", p["segment"], p["modul"], 3.0)
    sek = Polygon([(0, 0)] + [(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a))) for a in range(-180, -79, 5)])
    sg.outer = unary_union([sg.outer.intersection(sek), Point(0, 0).buffer(5, 32)])
    sg.engrave = [l for l in sg.engrave if False]
    t.append(trag(sg))
    rz = zahnrad("Antrieb - Ritzel", p["ritzel"], p["modul"], 3.0)
    rz.outer = affinity.rotate(rz.outer, 180.0 / p["ritzel"], origin=(0, 0))      # Zahn in Luecke
    rz.holes = [Point(0, 0).buffer(2.55, 32).intersection(box(-1.55, -5, 1.55, 5))]
    t.append(trag(rz))
    mo = p["motor"]; th = math.radians(mo["lage"])
    cx, cz = p["xp"] + mo["versatz"] * math.cos(th), p["zr"] + mo["versatz"] * math.sin(th)
    ex, ez = math.cos(th - math.pi / 2) * mo["lochabstand"] / 2, math.sin(th - math.pi / 2) * mo["lochabstand"] / 2
    xmin = -30.0
    mp = box(xmin, 0.5, -0.3, hw - 1.0)
    hl = [Point(p["xp"], p["za"]).buffer(1.6, 24), Point(p["xp"], p["zr"]).buffer(mo["bund"] / 2 + 0.3, 40),
          Point(cx + ex, cz + ez).buffer(mo["loch"] / 2, 24), Point(cx - ex, cz - ez).buffer(mo["loch"] / 2, 24)]
    t.append(trag(Teil("Antrieb - Motorplatte", affinity.translate(mp, -xmin, 0),
                       [affinity.translate(h_, -xmin, 0) for h_ in hl])))
    t.append(trag(Teil("Antrieb - Lagerplatte", box(0, 0, 16, 14), [Point(8, 9).buffer(1.6, 24)])))
    t += gebaeude("Brueckenwaerter", mm(2500), mm(2200), mm(2600), 30, "klinker", "ziegel",
                  [oeffnung(mm(1250), mm(900), mm(1400), mm(1100), cols=2, rows=2)], [oeffnung(mm(800), 0, mm(900), mm(2000), "tuer")],
                  [oeffnung(mm(1100), mm(900), mm(900), mm(1100), cols=2, rows=2)], [oeffnung(mm(1100), mm(900), mm(900), mm(1100), cols=2, rows=2)],
                  ueberstand=2, sockel=mm(400))
    w = box(0, 0, G - T, Bw + 80)
    t.append(Teil("Wasser", w, [], [[(x, y), (x + 6, y + 0.8), (x + 12, y)] for x in frange(4, G - T - 16, 22) for y in frange(6, Bw + 74, 9)]))
    return t

def lay_klappbruecke(t):
    p = kb_p(); hw, Wb, Bw, L1, L2, G = p["hw"], p["Wb"], p["Bw"], p["L1"], p["L2"], p["G"]; ta = TA()
    bi = Bw - 2 * T
    for q in finde(t, "Widerlager 1 - Stirnwand"): setze(q, lambda a, b: (T, -bi / 2 + a, b), (1, 0, 0))
    for q in finde(t, "Widerlager 1 - Rueckwand"): setze(q, lambda a, b: (-L1, bi / 2 - a, b), (-1, 0, 0))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Widerlager 1 - Seitenwand {k}"): setze(q, lambda a, b, s=s: (-L1 + a, s * Bw / 2, b), (0, s, 0))
    for q in finde(t, "Widerlager 1 - Abdeckung"): setze(q, lambda x, y: (x, y, hw), (0, 0, 1))
    for q in finde(t, "Widerlager 2 - Stirnwand"): setze(q, lambda a, b: (G, bi / 2 - a, b), (-1, 0, 0))
    for q in finde(t, "Widerlager 2 - Rueckwand"): setze(q, lambda a, b: (G + L2, -bi / 2 + a, b), (1, 0, 0))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Widerlager 2 - Seitenwand {k}"): setze(q, lambda a, b, s=s: (G + a, s * Bw / 2, b), (0, s, 0))
    for q in finde(t, "Widerlager 2 - Abdeckung"): setze(q, lambda x, y: (G + x, y, hw - T), (0, 0, 1))
    for q in finde(t, "Widerlager 2 - Auflager"): setze(q, lambda x, y: (G - T + x, -(Wb + 1) / 2 + y, hw - 2 * T), (0, 0, 1))
    x0 = p["x0"]
    for q in finde(t, "Klappe - Belag"): setze(q, lambda x, y: (x0 + x, -Wb / 2 + y, hw), (0, 0, 1))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Klappe - Haupttraeger {k}"):
            if not getattr(q, "_unter_belag", False):
                q.outer = q.outer.intersection(box(-1e3, -1e3, 1e4, p["hg"])); q._unter_belag = True
            setze(q, lambda a, b, s=s: (x0 + a, s * (Wb / 2 - 2), hw - p["hg"] + b), (0, s, 0))
    for j in range(1, 4):
        for q in finde(t, f"Klappe - Gegengewicht {j}"):
            setze(q, lambda x, y, j=j: (x0 + 0.5 + x, -(Wb - 4 - 2 * T - 0.6) / 2 + y, hw - j * T), (0, 0, 1))
    yg = p["yg"]
    for q in finde(t, "Antrieb - Zahnsegment"): setze(q, lambda a, b: (p["xp"] + a, yg, p["za"] + b), (0, 1, 0))
    for q in finde(t, "Antrieb - Ritzel"): setze(q, lambda a, b: (p["xp"] + a, yg, p["zr"] + b), (0, 1, 0))
    for q in finde(t, "Antrieb - Motorplatte"): setze(q, lambda a, b: (-30.0 + a, Bw / 2 + ta, b), (0, 1, 0))
    for q in finde(t, "Antrieb - Lagerplatte"): setze(q, lambda a, b: (p["xp"] - 8 + a, -Bw / 2 - ta, p["za"] - 9 + b), (0, -1, 0))
    mo = p["motor"]; th = math.radians(mo["lage"])
    cx, cz = p["xp"] + mo["versatz"] * math.cos(th), p["zr"] + mo["versatz"] * math.sin(th)
    t += drehteile.stab3d("Antrieb - Schrittmotor 28BYJ-48", (cx, Bw / 2 + ta, cz), (cx, Bw / 2 + ta + mo["laenge"], cz), mo["koerper"] / 2)
    t += quader3d("Antrieb - Hallsensor A3144", G - T + p["auflage"] / 2 - 1.5, -2, hw - 2 * T, 3.0, 4.0, 1.5, "metall")
    platziere(gruppe(t, "Brueckenwaerter"), -L1 + 2, -Bw / 2 - mm(2200) - 12, 0)
    for q in finde(t, "Wasser"): setze(q, lambda x, y: (T + x, -Bw / 2 - 40 + y, 0.0), (0, 0, 1))
    zg = hw + T
    gleis3d(t, "Gleis Widerlager 1", [(-L1 - 60, 0.0, 0, 1), (x0, 0.0, 0, 1)], z=zg)
    gleis3d(t, "Gleis Klappe", [(x0, 0.0, 0, 1), (p["x1"], 0.0, 0, 1)], z=zg)
    gleis3d(t, "Gleis Widerlager 2", [(p["x1"], 0.0, 0, 1), (G + L2 + 60, 0.0, 0, 1)], z=zg)

def ach_klappbruecke(t):
    p = kb_p(); ta = TA(); y0 = -p["Bw"] / 2 - ta - 0.6
    drehteile.achse(t, "Klappbruecke Drehachse", (p["xp"], y0, p["za"]), (0, 1, 0), p["Bw"] + 2 * ta + 1.2, 3.0,
                    fest=("Klappe - Haupttraeger", "Antrieb - Zahnsegment"))

# ---------- Drehkran mit Servo (Saeulendrehkran, Drehen SG90 ueber Zahnraeder, Seilwinde FS90R) ----------
DK = dict(hs=mm(5000), ws=16.0, laenge=mm(13000), winkel=35.0, b=8.0, platte=10.0, zahn=24, rohr=4.0)
# hs = Saeulenhoehe, laenge/winkel = Ausleger, platte = Staerke Anlagenplatte, rohr = Messingrohr 4 x 0,5 (Drehachse, Seil innen)

def dk_p():
    p = dict(DK); ta = TA()
    p["zk"] = T + p["hs"]                          # Unterkante Saeulenkopf
    p["zd"] = p["zk"] + 2 * T                      # Unterkante Drehbuehne (Anlaufscheibe dazwischen)
    p["zr"] = p["zd"] + T                          # Fuss Ausleger
    a = math.radians(p["winkel"]); p["dir"] = (math.cos(a), math.sin(a)); p["perp"] = (-math.sin(a), math.cos(a))
    p["xr"] = 9.0
    p["zlp"] = -p["platte"] - ta                   # Unterkante Lagerplatte
    p["zg"] = p["zlp"] - 1.0 - ta                  # Unterkante Zahnraeder
    p["zsp"] = p["zg"] - 9.0 - ta                  # Unterkante Servoplatte
    p["ag"] = p["zahn"] * 1.0                      # Achsabstand (2 x 24 Z. Modul 1)
    return p

def drehkran():
    p = dk_p(); ws, hs, L, b = p["ws"], p["hs"], p["laenge"], p["b"]; t = []; ta = TA()
    t.append(Teil("Drehkran - Sockel", box(-15, -15, 15, 15), [], [list(box(-13, -13, 13, 13).exterior.coords)]))
    for k in (1, 2):
        g = box(0, 0, ws, hs); t.append(Teil(f"Drehkran - Saeule {k}", g, [], textur(g, "naturstein")))
        g = box(0, 0, ws - 2 * T, hs); t.append(Teil(f"Drehkran - Saeule {k + 2}", g, [], textur(g, "naturstein")))
    t.append(Teil("Drehkran - Saeulenkopf", box(-ws / 2 - 1.5, -ws / 2 - 1.5, ws / 2 + 1.5, ws / 2 + 1.5)))
    t.append(Teil("Drehkran - Anlaufscheibe", Point(0, 0).buffer(4.5, 32)))
    t.append(Teil("Drehkran - Drehbuehne", box(-22, -11, 17, 11), [], [[(x, -10), (x, 10)] for x in frange(-20, 16, 3)]))
    t += gebaeude("Kranhaus", 24, 18, 15, 0, "blech", "blech",
                  [oeffnung(12, 6, 10, 6, cols=2, rows=1)], [oeffnung(8, 0, 5, 10, "tuer")],
                  [oeffnung(9, 6, 8, 6, cols=2, rows=1)], [], ueberstand=1.0, boden=True)
    # Ausleger: zwei Gitterstaebe, unten waagerecht abgeschnitten
    dx, dz = p["dir"]; px, pz = p["perp"]
    for k in (1, 2):
        s = lattice_strip(f"Ausleger - Gurt {k}", L + b, b, tab=False)
        s.outer = affinity.translate(s.outer, 0, -b); s.holes = [affinity.translate(h_, 0, -b) for h_ in s.holes]
        R = 1e3; k_ = pz / dz          # Halbebene "Hoehe ueber dem Fuss >= 0": c >= -a * pz / dz
        hp = Polygon([(-R, R * k_), (R, -R * k_), (R, 5 * R), (-R, 5 * R)])
        s.outer = s.outer.intersection(hp); s.holes = [h_.intersection(hp) for h_ in s.holes if not h_.intersection(hp).is_empty]
        t.append(s)
    for j in range(1, 4):
        t.append(Teil(f"Ausleger - Steg {j}", box(-(5 - T) + 0.05, -b / 2 + 1.5, 5 - T - 0.05, b / 2 - 1.5)))
    t.append(seilscheibe("Ausleger - Seilrolle", 7.0))
    t.append(Teil("Haken - Flasche", unary_union([box(-3, 0, 3, 6), Polygon([(-1, 0), (1, 0), (0.6, -3)])]), [Point(0, 4).buffer(0.6, 12)],
                  [[(-2, 3), (2, 3)]]))
    # Antrieb unter der Anlage
    ag = p["ag"]
    t.append(trag(Teil("Antrieb - Lagerplatte", box(-10, -17, ag + 20, 17))))
    cut = box(ag - 5.9, -6.3, ag - 5.9 + 23.0, 6.3)                          # SG90 von oben einsetzen
    mh = [Point(ag - 5.9 + 11.4 + s * 13.9, 0).buffer(1.0, 12) for s in (-1, 1)]
    t.append(trag(Teil("Antrieb - Servoplatte", box(-10, -17, ag + 20, 17), [cut] + mh)))
    for k in (1, 2):
        t.append(trag(Teil(f"Antrieb - Wange {k}", box(0, 0, ag + 30, p["zlp"] - p["zsp"] - ta))))
    t.append(trag(zahnrad("Antrieb - Drehkranz", p["zahn"], 1.0, p["rohr"])))
    sr = zahnrad("Antrieb - Servorad", p["zahn"], 1.0, 2.2)
    sr.outer = affinity.rotate(sr.outer, 180.0 / p["zahn"], origin=(0, 0))
    sr.engrave.append(list(box(-1.2, -9, 1.2, 9).exterior.coords))            # Servohebel aufkleben
    t.append(trag(sr))
    wh = [box(5 - 5.9, -6.2, 5 - 5.9 + 23.0, 6.2)] + [Point(5 - 5.9 + 11.4 + s * 13.9, 0).buffer(1.0, 12) for s in (-1, 1)]
    t.append(trag(Teil("Antrieb - Windenplatte", box(-12, -30, 32, 0), [affinity.translate(h_, 0, -16) for h_ in wh])))
    for nm, r in (("Bordscheibe 1", 9.0), ("Trommel", 5.0), ("Bordscheibe 2", 9.0)):
        t.append(Teil(f"Antrieb - Seiltrommel {nm}", Point(0, 0).buffer(r, 48), [Point(0, 0).buffer(1.1, 12)]))
    return t

def lay_drehkran(t):
    p = dk_p(); ws, hs, L, b = p["ws"], p["hs"], p["laenge"], p["b"]; ta = TA()
    for q in finde(t, "Drehkran - Sockel"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    h = ws / 2
    for q in finde(t, "Drehkran - Saeule 1"): setze(q, lambda a, c: (-h + a, -h, T + c), (0, -1, 0))
    for q in finde(t, "Drehkran - Saeule 2"): setze(q, lambda a, c: (h - a, h, T + c), (0, 1, 0))
    for q in finde(t, "Drehkran - Saeule 3"): setze(q, lambda a, c: (h, -h + T + a, T + c), (1, 0, 0))
    for q in finde(t, "Drehkran - Saeule 4"): setze(q, lambda a, c: (-h, h - T - a, T + c), (-1, 0, 0))
    for q in finde(t, "Drehkran - Saeulenkopf"): setze(q, lambda x, y: (x, y, p["zk"]), (0, 0, 1))
    for q in finde(t, "Drehkran - Anlaufscheibe"): setze(q, lambda x, y: (x, y, p["zk"] + T), (0, 0, 1))
    for q in finde(t, "Drehkran - Drehbuehne"): setze(q, lambda x, y: (x, y, p["zd"]), (0, 0, 1))
    platziere(gruppe(t, "Kranhaus"), -22, -9, p["zd"] + T)
    for q in gruppe(t, "Kranhaus"):
        if q.name.endswith("Bodenplatte"): t.remove(q)              # steht direkt auf der Drehbuehne
    dx, dz = p["dir"]; px, pz = p["perp"]; xr, zr = p["xr"], p["zr"]
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Ausleger - Gurt {k}"):
            setze(q, lambda a, c, s=s: (xr + c * dx + a * px, s * 5.0, zr + c * dz + a * pz), (0, s, 0))
    for j, c in ((1, 35.0), (2, 75.0), (3, 115.0)):
        for q in finde(t, f"Ausleger - Steg {j}"):
            setze(q, lambda u, v, c=c: (xr + c * dx + v * px, u, zr + c * dz + v * pz), (dx, 0, dz))
    ct = L - 5.0; xt, zt = xr + ct * dx, zr + ct * dz
    for q in finde(t, "Ausleger - Seilrolle"): setze(q, lambda a, c: (xt + a, T / 2, zt + c), (0, 1, 0))
    xh = xt + 3.5; zh = zt - 55
    for q in finde(t, "Haken - Flasche"): setze(q, lambda a, c: (xh + a, T / 2, zh + c), (0, 1, 0))
    t.append(seil("Hubseil 1", (xh, 0, zh + 4), (xh, 0, zt)))
    t.append(seil("Hubseil 2", (xt - 3.5 * dz, 0, zt + 3.5 * dx), (xr + 4, 0, zr + 6)))
    t.append(seil("Hubseil 3", (xr + 4, 0, zr + 6), (0, 0, zr + 4)))
    # unter der Anlage
    ag = p["ag"]
    for q in finde(t, "Antrieb - Lagerplatte"): setze(q, lambda x, y: (x, y, p["zlp"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Servoplatte"): setze(q, lambda x, y: (x, y, p["zsp"]), (0, 0, 1))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Antrieb - Wange {k}"): setze(q, lambda a, c, s=s: (-10 + a * (ag + 30) / (ag + 30), s * 17, p["zsp"] + ta + c), (0, s, 0))
    for q in finde(t, "Antrieb - Drehkranz"): setze(q, lambda x, y: (x, y, p["zg"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Servorad"): setze(q, lambda x, y: (ag + x, y, p["zg"]), (0, 0, 1))
    t += quader3d("Antrieb - Servo SG90", ag - 5.9, -6.2, p["zsp"] + ta - 15.9, 22.8, 12.4, 22.7, "fenster")
    yw = -17 + ta + 4.0                                     # Windenplatte (Ebene x-z), FS90R zeigt nach +y
    zw0 = p["zsp"]
    for q in finde(t, "Antrieb - Windenplatte"): setze(q, lambda a, c: (a, yw, zw0 + c), (0, -1, 0))
    yt = yw + 9.0
    for i, nm in enumerate(("Bordscheibe 1", "Trommel", "Bordscheibe 2")):
        for q in finde(t, f"Antrieb - Seiltrommel {nm}"): setze(q, lambda a, c, i=i: (-5 + a, yt + i * T, zw0 - 16 + c), (0, 1, 0))
    t += quader3d("Antrieb - Servo FS90R", 5 - 5.9, yw - ta - 22.7 + 6, zw0 - 16 - 6.2, 22.8, 22.7 - 6 + ta * 0, 12.4, "fenster")
    t.append(seil("Hubseil 4", (0, 0, p["zsp"]), (0, 0, zw0 - 16 + 5)))

def ach_drehkran(t):
    p = dk_p(); z0 = p["zsp"] - 0.5; z1 = p["zd"] + T + 3.0
    drehteile.achse(t, "Drehkran Rohr", (0, 0, z0), (0, 0, 1), z1 - z0, p["rohr"],
                    fest=("Drehkran - Drehbuehne", "Antrieb - Drehkranz"))
    dx, dz = p["dir"]; ct = p["laenge"] - 5.0; xt, zt = p["xr"] + ct * dx, p["zr"] + ct * dz
    drehteile.achse(t, "Seilrolle Achse", (xt, -5.6, zt), (0, 1, 0), 11.2, 1.5, fest=("Ausleger - Gurt",))

# ---------- Kettenkarussell (MG996R 360 Grad unter der Anlage, Zahnraeder 1:1) ----------
KK = dict(rs=48.0, hm=mm(7000), ws=12.0, sitze=16, kette=40.0, ausschlag=25.0, dach_h=20.0, platte=10.0, zahn=30, rohr=4.0)
# rs = Umkreis des Schirms, hm = Masthoehe, kette = Kettenlaenge, ausschlag = Winkel der Sitze in der 3D-Ansicht

def kk_p():
    p = dict(KK); ta = TA()
    p["zf"] = 3 * T                                  # Unterkante Mastfuss (Sockel 2 Lagen + Anlaufscheibe)
    p["zm"] = p["zf"] + T
    p["zs"] = p["zm"] + p["hm"]                      # Unterkante Schirmscheibe
    p["zlp"] = -p["platte"] - ta; p["zg"] = p["zlp"] - 1.0 - ta; p["zsp"] = p["zg"] - 12.0 - ta
    p["ag"] = p["zahn"] * 1.0
    return p

def kettenkarussell():
    p = kk_p(); t = []; ta = TA(); rs, ws, hm = p["rs"], p["ws"], p["hm"]
    for k in (1, 2):
        g = Point(0, 0).buffer(58 - (k - 1) * 2, 128)
        t.append(Teil(f"Kettenkarussell - Sockel {k}", g, [], [list(Point(0, 0).buffer(r, 128).exterior.coords) for r in (50, 30)] if k == 2 else []))
    t.append(Teil("Kettenkarussell - Anlaufscheibe", Point(0, 0).buffer(5, 32)))
    t.append(Teil("Kettenkarussell - Mastfuss", achteck(10, 22.5)))
    for k in (1, 2):
        for w, nm in ((ws, k), (ws - 2 * T, k + 2)):
            g = box(0, 0, w, hm)
            eng = [list(affinity.scale(Point(w / 2, y).buffer(1, 24), w / 2 - 1.6, 5).exterior.coords) for y in frange(10, hm - 8, 14)]
            t.append(Teil(f"Kettenkarussell - Mast {nm}", g, [], eng))
    hl = [Point(*radial(rs - 3, 22.5 * k)).buffer(0.5, 12) for k in range(p["sitze"])]
    t.append(Teil("Kettenkarussell - Schirm", achteck(rs, 0.0), hl, [list(achteck(rs - 6, 0.0).exterior.coords)]))
    zd = p["zs"] + T
    for k in range(8):
        a0, a1 = math.radians(45 * k), math.radians(45 * (k + 1))
        P0 = (rs * math.cos(a0), rs * math.sin(a0), zd); P1 = (rs * math.cos(a1), rs * math.sin(a1), zd)
        f = flaeche3d(f"Kettenkarussell - Dach {k + 1}", [P0, P1, (0, 0, zd + p["dach_h"])])
        cs = list(f.outer.exterior.coords)[:-1]
        tip = max(cs, key=lambda q: abs(q[1])); bx = [q[0] for q in cs if abs(q[1]) < 1e-6]
        f.engrave = [[((min(bx) * (4 - i) + max(bx) * i) / 4, 0.0), tip] for i in (1, 2, 3)]
        t.append(f)
    wb = 2 * rs * math.sin(math.pi / 8)
    bog = unary_union([box(0, 3, wb, 8)] + [Point(wb * (i + 0.5) / 6, 3).buffer(wb / 12, 24) for i in range(6)]).intersection(box(0, 0, wb, 8))
    beh = []
    for k in range(8):
        a = math.radians(45 * k + 22.5); c, s = math.cos(a), math.sin(a); rb = rs * math.cos(math.pi / 8)
        P0 = (rb * c + wb / 2 * s, rb * s - wb / 2 * c, zd - 8.0)
        tt = Teil(f"Kettenkarussell - Behang {k + 1}", bog, [], [[(1, 6.5), (wb - 1, 6.5)]] +
                  [list(Point(wb * (i + 0.5) / 6, 5).buffer(0.8, 12).exterior.coords) for i in range(6)])
        e = (-s, c, 0); v = (0, 0, 1)
        setze(tt, lambda x, y, P0=P0, e=e: (P0[0] + x * e[0], P0[1] + x * e[1], P0[2] + y), (c, s, 0))
        tt._ebene = (P0, e, v, (c, s, 0)); beh.append(tt)
    t += grat_kappen(beh)
    t.append(Teil("Kettenkarussell - Spitze", unary_union([box(-0.8, 0, 0.8, 12), Point(0, 7).buffer(2, 16), Polygon([(0.8, 12), (7, 10.5), (0.8, 9)])])))
    sitz = unary_union([box(0, 0, 5.5, 1.2), box(0, 0, 1.2, 6.5), box(4.3, -3.5, 5.5, 0.01), box(4.3, -3.5, 7, -2.5)])
    for k in range(1, p["sitze"] + 1):
        for j in ("A", "B"):
            t.append(Teil(f"Kettenkarussell - Sitz {k} {j}", sitz, [Point(0.6, 5.6).buffer(0.35, 10)]))
    t += gebaeude("Kassenhaeuschen", 16, 12, 14, 30, "bretter", "pappe", [oeffnung(8, 5, 9, 6, cols=2, rows=1)], [], [], [oeffnung(6, 0, 5, 10, "tuer")], ueberstand=1.5)
    # Antrieb unter der Anlage: MG996R (360 Grad), Zahnraeder 30 Z. 1:1
    ag = p["ag"]
    t.append(trag(Teil("Antrieb - Lagerplatte", box(-20, -21, ag + 42, 21))))
    x0 = ag - 10.2
    cut = box(x0, -10.0, x0 + 40.9, 10.0)
    mh = [Point(x0 + 20.35 + sx * 24.35, sy * 5.0).buffer(1.6, 16) for sx in (-1, 1) for sy in (-1, 1)]
    t.append(trag(Teil("Antrieb - Servoplatte", box(-20, -21, ag + 42, 21), [cut] + mh)))
    for k in (1, 2):
        t.append(trag(Teil(f"Antrieb - Wange {k}", box(0, 0, ag + 62, p["zlp"] - p["zsp"] - ta))))
    t.append(trag(zahnrad("Antrieb - Zahnrad Achse", p["zahn"], 1.0, p["rohr"])))
    sr = zahnrad("Antrieb - Zahnrad Servo", p["zahn"], 1.0, 2.5)
    sr.outer = affinity.rotate(sr.outer, 180.0 / p["zahn"], origin=(0, 0))
    sr.engrave.append(list(Point(0, 0).buffer(10.5, 48).exterior.coords))        # Servoscheibe aufkleben
    t.append(trag(sr))
    return t

def lay_kettenkarussell(t):
    p = kk_p(); ta = TA(); rs, ws, hm = p["rs"], p["ws"], p["hm"]
    for k in (1, 2):
        for q in finde(t, f"Kettenkarussell - Sockel {k}"): setze(q, lambda x, y, k=k: (x, y, (k - 1) * T), (0, 0, 1))
    for q in finde(t, "Kettenkarussell - Anlaufscheibe"): setze(q, lambda x, y: (x, y, 2 * T), (0, 0, 1))
    for q in finde(t, "Kettenkarussell - Mastfuss"): setze(q, lambda x, y: (x, y, p["zf"]), (0, 0, 1))
    h = ws / 2; zm = p["zm"]
    for q in finde(t, "Kettenkarussell - Mast 1"): setze(q, lambda a, c: (-h + a, -h, zm + c), (0, -1, 0))
    for q in finde(t, "Kettenkarussell - Mast 2"): setze(q, lambda a, c: (h - a, h, zm + c), (0, 1, 0))
    for q in finde(t, "Kettenkarussell - Mast 3"): setze(q, lambda a, c: (h, -h + T + a, zm + c), (1, 0, 0))
    for q in finde(t, "Kettenkarussell - Mast 4"): setze(q, lambda a, c: (-h, h - T - a, zm + c), (-1, 0, 0))
    for q in finde(t, "Kettenkarussell - Schirm"): setze(q, lambda x, y: (x, y, p["zs"]), (0, 0, 1))
    for q in finde(t, "Kettenkarussell - Spitze"): setze(q, lambda a, c: (a, 0, p["zs"] + T + p["dach_h"] - 3 + c))
    th = math.radians(p["ausschlag"]); lc = p["kette"]
    for k in range(p["sitze"]):
        ph = math.radians(22.5 * k); c, s = math.cos(ph), math.sin(ph)
        r = rs - 3 + lc * math.sin(th); zs_ = p["zs"] - lc * math.cos(th)
        P = (r * c, r * s, zs_ - 6.5)
        for j, w, sg in (("A", T, 1), ("B", -T, -1)):
            for q in finde(t, f"Kettenkarussell - Sitz {k + 1} {j}"):
                # Sitz blickt in Fahrtrichtung: Profil in der Tangentialebene, Lagen radial versetzt
                setze(q, lambda u, v, P=P, c=c, s=s, w=w: (P[0] - (u - 0.6) * s + w * c, P[1] + (u - 0.6) * c + w * s, P[2] + v), (c * sg, s * sg, 0))
        t.append(seil(f"Kette {k + 1}", ((rs - 3) * c, (rs - 3) * s, p["zs"]), (P[0], P[1], P[2] + 5.6)))
    platziere(gruppe(t, "Kassenhaeuschen"), 78, -6, 0)
    ag = p["ag"]
    for q in finde(t, "Antrieb - Lagerplatte"): setze(q, lambda x, y: (x, y, p["zlp"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Servoplatte"): setze(q, lambda x, y: (x, y, p["zsp"]), (0, 0, 1))
    for k, s in ((1, -1), (2, 1)):
        for q in finde(t, f"Antrieb - Wange {k}"): setze(q, lambda a, c, s=s: (-20 + a, s * 21, p["zsp"] + ta + c), (0, s, 0))
    for q in finde(t, "Antrieb - Zahnrad Achse"): setze(q, lambda x, y: (x, y, p["zg"]), (0, 0, 1))
    for q in finde(t, "Antrieb - Zahnrad Servo"): setze(q, lambda x, y: (ag + x, y, p["zg"]), (0, 0, 1))
    t += quader3d("Antrieb - Servo MG996R", ag - 10.2, -9.85, p["zsp"] + ta - 28.0, 40.7, 19.7, 28.0, "fenster")

def ach_kettenkarussell(t):
    p = kk_p(); z0 = p["zsp"] - 0.5; z1 = p["zs"] + T + 2.0
    drehteile.achse(t, "Kettenkarussell Achse", (0, 0, z0), (0, 0, 1), z1 - z0, p["rohr"],
                    fest=("Kettenkarussell - Mastfuss", "Kettenkarussell - Schirm", "Antrieb - Zahnrad Achse"))

# ---------- Leuchtturm (WS2812-Ring in der Laterne, Drehfeuer elektronisch) ----------
LH = dict(h=mm(25000), r0=40.0, r1=26.0, rl=21.0, baender=7, sockel_h=8.0, glas_h=24.0, kuppel_h=14.0)
# r0/r1 = Umkreis des achteckigen Turms unten/oben, rl = Umkreis der Laterne (WS2812-Ring 8 LEDs, 32 mm passt hinein)

def lh_r(z):
    p = LH; return p["r0"] + (p["r1"] - p["r0"]) * (z - T) / p["h"]

def leuchtturm():
    p = LH; t = []; h, r0, r1 = p["h"], p["r0"], p["r1"]
    t.append(Teil("Leuchtturm - Sockel", achteck(r0 + 8, 0.0), [], [list(achteck(r0 + 5, 0.0).exterior.coords)]))
    pan = []
    for k in range(8):
        a0, a1 = math.radians(45 * k), math.radians(45 * (k + 1))
        pts = [(r0 * math.cos(a0), r0 * math.sin(a0), T), (r0 * math.cos(a1), r0 * math.sin(a1), T),
               (r1 * math.cos(a1), r1 * math.sin(a1), T + h), (r1 * math.cos(a0), r1 * math.sin(a0), T + h)]
        f = flaeche3d(f"Leuchtturm - Turm {k + 1}", pts, oben=False)
        g = f.outer; x0, y0, x1, y1 = g.bounds; xm = (x0 + x1) / 2; H = y1
        eng = []
        for i in range(1, p["baender"], 2):                     # rote Baender als Flaechengravur
            eng += flaeche(g.intersection(box(x0 - 1, H * i / p["baender"], x1 + 1, H * (i + 1) / p["baender"])).buffer(-0.6), 0.4)
        hl = []
        if k == 0: hl.append(box(xm - 5, 0.0 if False else 2.0, xm + 5, 2.0 + mm(2200)))
        if k in (0, 4):
            for fy in (0.32, 0.58, 0.84): hl.append(box(xm - 2.5, H * fy, xm + 2.5, H * fy + 7))
        if k in (2, 6):
            for fy in (0.45, 0.71): hl.append(box(xm - 2.5, H * fy, xm + 2.5, H * fy + 7))
        f.holes = hl; f.engrave = eng
        P0 = pts[0]; e = tuple((pts[1][i] - P0[i]) / math.dist(pts[1], P0) for i in range(3))
        f._ebene = (P0, e, None, f.aussen); pan.append(f)
    for f in pan:                                               # v fuer grat_kappen aus der Pose
        P0, e, _, n = f._ebene; Q = f.pose(0, 1); v = tuple(Q[i] - P0[i] for i in range(3)); f._ebene = (P0, e, v, n)
    t += grat_kappen(pan)
    for j, fz in enumerate((0.25, 0.5, 0.75), 1):              # Spanten (Montagehilfe, Kabeldurchgang)
        z = T + h * fz; ri = lh_r(z + T) * math.cos(math.pi / 8) - T - 0.6
        t.append(Teil(f"Leuchtturm - Spant {j}", achteck(ri / math.cos(math.pi / 8), 0.0), [Point(0, 0).buffer(4, 24)]))
    t.append(Teil("Leuchtturm - Galerie", achteck(r1 + 7, 0.0), [Point(0, 0).buffer(4, 24)], [list(achteck(r1 + 5, 0.0).exterior.coords)]))
    rg = r1 + 6.5; wg = 2 * rg * math.sin(math.pi / 8); zg = T + h + T
    gel = box(0, 0, wg, 9).difference(unary_union([box(x, 1.0, x + 2.2, 7.8) for x in frange(1.0, wg - 3.0, 3.2)]))
    rl = p["rl"]; wl = 2 * rl * math.sin(math.pi / 8)
    glas = box(0, 0, wl, p["glas_h"]).difference(unary_union([box(1.0, 1.0, wl / 2 - 0.4, p["glas_h"] - 1.0), box(wl / 2 + 0.4, 1.0, wl - 1.0, p["glas_h"] - 1.0)]))
    zl = zg; zb = zl + p["sockel_h"]; zk = zb + T + p["glas_h"]
    for nm, R, w, g, z, mat in (("Gelaender", rg, wg, gel, zg, None), ("Laternensockel", rl, wl, box(0, 0, wl, p["sockel_h"]), zl, None),
                                ("Laterne", rl, wl, glas, zb + T, "fenster")):
        ring = []
        for k in range(8):
            a = math.radians(45 * k + 22.5); c, s = math.cos(a), math.sin(a); ra = R * math.cos(math.pi / 8)
            P0 = (ra * c + w / 2 * s, ra * s - w / 2 * c, z); e = (-s, c, 0)
            tt = Teil(f"Leuchtturm - {nm} {k + 1}", g)
            setze(tt, lambda x, y, P0=P0, e=e: (P0[0] + x * e[0], P0[1] + x * e[1], P0[2] + y), (c, s, 0), mat)
            tt._ebene = (P0, e, (0, 0, 1), (c, s, 0)); ring.append(tt)
        t += grat_kappen(ring)
    t.append(Teil("Leuchtturm - Laternenboden", achteck(rl * math.cos(math.pi / 8) - T - 0.3, 22.5) if False else achteck(rl - T / math.cos(math.pi / 8) - 0.4, 0.0), [Point(0, 0).buffer(3, 24)]))
    t.append(Teil("Leuchtturm - Laternendecke", achteck(rl + 1.5, 0.0)))
    for k in range(8):
        a0, a1 = math.radians(45 * k), math.radians(45 * (k + 1)); R = rl + 1.5; zd = zk + T
        t.append(flaeche3d(f"Leuchtturm - Kuppel {k + 1}", [(R * math.cos(a0), R * math.sin(a0), zd), (R * math.cos(a1), R * math.sin(a1), zd), (0, 0, zd + p["kuppel_h"])]))
    t.append(Teil("Leuchtturm - Spitze", unary_union([box(-0.7, 0, 0.7, 10), Point(0, 6).buffer(2.2, 20)])))
    t += gebaeude("Waerterhaus", mm(8000), mm(6000), mm(3000), 40, "putz", "ziegel",
                  reihe(mm(8000), 2, mm(900), mm(1000), mm(1300), cols=2, rows=2), [oeffnung(mm(4000), 0, mm(1000), mm(2100), "tuer")],
                  [oeffnung(mm(3000), mm(900), mm(1000), mm(1300), cols=2, rows=2)], [], ueberstand=3, sockel=mm(500))
    return t

def lay_leuchtturm(t):
    p = LH; h, r1, rl = p["h"], p["r1"], p["rl"]
    for q in finde(t, "Leuchtturm - Sockel"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for j, fz in enumerate((0.25, 0.5, 0.75), 1):
        for q in finde(t, f"Leuchtturm - Spant {j}"): setze(q, lambda x, y, fz=fz: (x, y, T + h * fz), (0, 0, 1))
    for q in finde(t, "Leuchtturm - Galerie"): setze(q, lambda x, y: (x, y, T + h), (0, 0, 1))
    zb = T + h + T + p["sockel_h"]; zk = zb + T + p["glas_h"]
    for q in finde(t, "Leuchtturm - Laternenboden"): setze(q, lambda x, y: (x, y, zb), (0, 0, 1))
    for q in finde(t, "Leuchtturm - Laternendecke"): setze(q, lambda x, y: (x, y, zk), (0, 0, 1))
    for q in finde(t, "Leuchtturm - Spitze"): setze(q, lambda a, c: (a, 0, zk + T + p["kuppel_h"] - 2 + c))
    t += quader3d("LED-Ring WS2812 (8 LEDs)", -16, -16, zb + T, 32, 32, 3.0, "metall")
    platziere(gruppe(t, "Waerterhaus"), p["r0"] + 25, -mm(3000), 0)

# ---------- Ampelkreuzung (SMD-LEDs, Steuerung mit Phasenfolge) ----------
AK = dict(strasse=mm(7000), gehweg=mm(2500), arm=100.0, rk=10.0, mast=mm(3500))

def ak_ansaetze():
    """Zufahrten: Fahrtrichtung a, rechte Seite r."""
    return [(k, (ax, ay), (ay, -ax)) for k, (ax, ay) in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0)), 1)]

def ampel_profil():
    H = AK["mast"]
    g = unary_union([box(-0.9, 0, 0.9, H), box(-3.0, H - 16, 3.0, H), box(-1.5, -T, 1.5, 0.01)])
    hl = [Point(0, H - 3 - 5 * i).buffer(0.85, 16) for i in range(3)]       # rot, gelb, gruen (SMD 0603)
    eng = [list(Point(0, H - 3 - 5 * i).buffer(1.9, 16).exterior.coords) for i in range(3)]
    return g, hl, eng

def ampelkreuzung():
    p = AK; s, g, A, rk = p["strasse"], p["gehweg"], p["arm"], p["rk"]; t = []
    e = s / 2 + rk
    mid = box(-e, -e, e, e).difference(unary_union([Point(sx * e, sy * e).buffer(rk, 48) for sx in (-1, 1) for sy in (-1, 1)]))
    t.append(Teil("Kreuzung - Mitte", mid, [], []))
    for k in range(1, 5):
        arm = box(0, 0, A, s)
        eng = []
        for x in frange(4, A - 20, 34): eng += flaeche(box(x, s / 2 - 0.6, x + 17, s / 2 + 0.6), 0.3)   # Leitlinie
        for x in frange(2, 2 + mm(4000), 3.4):                                                   # Fussgaengerfurt
            eng += flaeche(box(x, 0.8, x + 1.7, 2.0), 0.3) + flaeche(box(x, s - 2.0, x + 1.7, s - 0.8), 0.3)
        xh = 2 + mm(4000) + 4
        eng += flaeche(box(xh, s / 2 + 1.0, xh + 3.4, s - 0.8), 0.3)                             # Haltelinie (Zufahrt = rechte Spur)
        xp, yp = xh + 10, 3 * s / 4                                                              # Pfeil zur Kreuzung hin
        eng += flaeche(unary_union([box(xp + 4, yp - 0.6, xp + 16, yp + 0.6), Polygon([(xp + 4, yp - 2.5), (xp + 4, yp + 2.5), (xp, yp)])]).buffer(0), 0.3)
        t.append(Teil(f"Kreuzung - Arm {k}", arm, [], eng))
    L = unary_union([box(s / 2, s / 2, s / 2 + g, e + A), box(s / 2, s / 2, e + A, s / 2 + g)])
    L = L.difference(box(s / 2 - 1, s / 2 - 1, e, e).difference(Point(e, e).buffer(rk, 48)))
    for k in range(1, 5):
        t.append(Teil(f"Gehweg {k} Unterlage", L))
        t.append(Teil(f"Gehweg {k}", L, [], textur(L, "platten") + [list(L.buffer(-1.0).exterior.coords)]))
    pg, hl, eng = ampel_profil()
    for k, a, r in ak_ansaetze():
        t.append(Teil(f"Ampel {k}", pg, hl, eng))
        t.append(Teil(f"Ampel {k} Rueckplatte", box(-3.0, -8, 3.0, 8), [box(-0.4, -8, 0.4, -4.0)]))
        t.append(steckfuss(f"Ampel {k} Fuss"))
    return t

def lay_ampelkreuzung(t):
    p = AK; s, g, A, rk = p["strasse"], p["gehweg"], p["arm"], p["rk"]; e = s / 2 + rk
    for q in finde(t, "Kreuzung - Mitte"): setze(q, lambda x, y: (x, y, 0.0), (0, 0, 1))
    for k, rot in ((1, 0), (2, 90), (3, 180), (4, 270)):
        c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for q in finde(t, f"Kreuzung - Arm {k}"):
            # Arm k zeigt in Richtung rot; lokal x = vom Kreuzungsrand nach aussen, y = quer (0 .. s)
            setze(q, lambda x, y, c=c, sn=sn: ((e + x) * c - (y - s / 2) * sn, (e + x) * sn + (y - s / 2) * c, 0.0), (0, 0, 1))
        for nm, z in (("Unterlage", 0.0), ("", T)):
            for q in finde(t, f"Gehweg {k}" + (f" {nm}" if nm else "")):
                setze(q, lambda x, y, c=c, sn=sn, z=z: (x * c - y * sn, x * sn + y * c, z), (0, 0, 1))
    H = p["mast"]
    for k, (ax, ay), (rx, ry) in ak_ansaetze():
        px, py = -ax * (e + 6) + rx * (s / 2 + 3), -ay * (e + 6) + ry * (s / 2 + 3)
        zf = 2 * T
        for q in finde(t, f"Ampel {k}"): setze(q, lambda u, v, px=px, py=py, rx=rx, ry=ry: (px + u * rx, py + u * ry, zf + T + v), (-ax, -ay, 0))
        for q in finde(t, f"Ampel {k} Rueckplatte"):
            setze(q, lambda u, v, px=px, py=py, rx=rx, ry=ry, ax=ax, ay=ay: (px + ax * T + u * rx, py + ay * T + u * ry, zf + T + H - 8 + v), (-ax, -ay, 0))
        for q in finde(t, f"Ampel {k} Fuss"): setze(q, lambda u, v, px=px, py=py: (px - 3 + u, py - 3 + v, zf), (0, 0, 1))

# ---------- Foerderband (Hilfsfunktion; mit N20-Getriebemotor beweglich) ----------
def _tf(x0, y0, z0, rich):
    c, s = math.cos(math.radians(rich)), math.sin(math.radians(rich))
    P = lambda u, v, w: (x0 + u * c - v * s, y0 + u * s + v * c, z0 + w)
    V = lambda u, v, w: (u * c - v * s, u * s + v * c, w)
    return P, V

def foerderband(name, L, winkel, b=12.0, motor=False, stuetzen=(0.35, 0.75)):
    """Schraeges Foerderband: Wangen (Fachwerk), Trommeln, Gleitblech, Stuetzen; motor=True: Kopftrommel mit D-Loch fuer N20."""
    t = []; rd = 3.5
    for k in (1, 2):
        t.append(fw_traeger(f"{name} - Wange {k}", L + 8, 6.0, gurt=1.3, stab=1.0, end=2.0))
    n = max(2, int(round((b - 0.6) / T)))
    for j in range(1, n + 1):
        t.append(Teil(f"{name} - Kopftrommel {j}", Point(0, 0).buffer(rd, 48),
                      [Point(0, 0).buffer(1.55, 24).intersection(box(-1.55, -1.55, 1.05, 1.55))] if motor else [Point(0, 0).buffer(1.05, 20)]))
        t.append(Teil(f"{name} - Umlenktrommel {j}", Point(0, 0).buffer(rd, 48), [Point(0, 0).buffer(1.05, 20)]))
    t.append(Teil(f"{name} - Gleitblech", box(0, 0, L - 2 * rd - 3, b - 0.8)))
    a = math.radians(winkel)
    for i, f in enumerate(stuetzen, 1):
        hs = f * L * math.sin(a) - 4.0 / math.cos(a) + 0.0
        for k in (1, 2):
            if hs > 6: t.append(lattice_strip(f"{name} - Stuetze {i}{'ab'[k - 1]}", hs, 6.0, tab=False))
    if motor:
        t.append(trag(Teil(f"{name} - Motorplatte", box(-8, -8, 8, 8), [Point(0, 0).buffer(2.2, 24)] + [Point(s * 4.5, 0).buffer(0.9, 12) for s in (-1, 1)])))
    return t

def lay_foerderband(t, name, x0, y0, z0, rich, L, winkel, b=12.0, motor=False, stuetzen=(0.35, 0.75)):
    P, V = _tf(x0, y0, z0, rich); a = math.radians(winkel); ca, sa = math.cos(a), math.sin(a)
    ax = lambda s: (s * ca, s * sa)                       # Trommelachse ueber dem Fusspunkt
    nu, nw = -sa, ca                                      # Normale in der Bandebene (nach oben)
    yo = b / 2 + 0.3 + T; rd = 3.5
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"{name} - Wange {k}"):
            setze(q, lambda p_, q_, sg=sg: P(ax(p_ - 4)[0] + (q_ - 4) * nu, sg * yo, ax(p_ - 4)[1] + (q_ - 4) * nw), V(0, sg, 0))
    n = max(2, int(round((b - 0.6) / T)))
    for j in range(1, n + 1):
        v0 = -b / 2 + 0.3 + j * T
        for nm, s in (("Kopftrommel", L), ("Umlenktrommel", 0.0)):
            for q in finde(t, f"{name} - {nm} {j}"):
                setze(q, lambda p_, q_, s=s, v0=v0: P(ax(s)[0] + p_, v0, ax(s)[1] + q_), V(0, 1, 0))
    for q in finde(t, f"{name} - Gleitblech"):
        s0 = rd + 1.5; wb = rd - 0.2 - T
        setze(q, lambda p_, q_: P(ax(s0 + p_)[0] + wb * nu, -(b - 0.8) / 2 + q_, ax(s0 + p_)[1] + wb * nw), V(nu, 0, nw))
    for i, f in enumerate(stuetzen, 1):
        s = f * L
        for k, sg in ((1, -1), (2, 1)):
            for q in finde(t, f"{name} - Stuetze {i}{'ab'[k - 1]}"):
                setze(q, lambda p_, q_, s=s, sg=sg: P(s * ca + p_, sg * (yo + T), q_), V(0, sg, 0))
    # Gurt nur in 3D (Textilband 10 mm, endlos geklebt)
    for nm, w in (("oben", rd), ("unten", -rd - 0.4)):
        p0 = P(ax(0)[0] + w * nu, -b / 2 + 1, ax(0)[1] + w * nw); p1 = P(ax(L)[0] + w * nu, -b / 2 + 1, ax(L)[1] + w * nw)
        p2 = P(ax(L)[0] + w * nu, b / 2 - 1, ax(L)[1] + w * nw); p3 = P(ax(0)[0] + w * nu, b / 2 - 1, ax(0)[1] + w * nw)
        g = flaeche3d(f"{name} - Gurt {nm}", [p0, p1, p2, p3]); g.nur3d = True; g.mat = "fenster"; t.append(g)
    if motor:
        ta = TA()
        for q in finde(t, f"{name} - Motorplatte"):
            setze(q, lambda p_, q_: P(ax(L)[0] + p_, yo + ta, ax(L)[1] + q_), V(0, 1, 0))
        c = P(ax(L)[0], yo + ta, ax(L)[1])
        t += drehteile.stab3d(f"{name} - Getriebemotor N20", c, P(ax(L)[0], yo + ta + 24, ax(L)[1]), 5.5)

# ---------- Steinbruch ----------
STB = dict(L=260.0, stufen=3, sh=24.0, tiefe=26.0, band_L=150.0, band_w=18.0)

def _risse(g, rnd, n):
    x0, y0, x1, y1 = g.bounds; out = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); pl = [(x, y)]
        for _ in range(rnd.randint(2, 4)):
            x += rnd.uniform(-6, 6); y += rnd.uniform(-5, 2); pl.append((x, y))
        ls = LineString(pl).intersection(g.buffer(-0.8))
        for gg in geoms(ls):
            if gg.geom_type == "LineString" and gg.length > 2: out.append(list(gg.coords))
    return out

def steinbruch():
    import random
    p = STB; L, n, sh, D = p["L"], p["stufen"], p["sh"], p["tiefe"]; t = []; rnd = random.Random(7)
    for k in range(1, n + 1):
        h = k * sh
        top = [(0, h)] + [(x, h + rnd.uniform(-2.5, 2.5)) for x in frange(12, L - 12, 12)] + [(L, h)]
        g = Polygon([(0, 0), (L, 0)] + top[::-1]).buffer(0)
        t.append(Teil(f"Felswand {k}", g, [], _risse(g, rnd, 40)))
        if k < n:
            t.append(Teil(f"Sohle {k}", box(0, 0, L, D - T), [], [[(x, 1), (x + rnd.uniform(3, 8), rnd.uniform(2, D - 3))] for x in frange(6, L - 12, 9)]))
    ye = (n - 1) * D + T
    pts = [(0, 0), (ye, 0), (ye, n * sh)]
    for k in range(n, 1, -1): pts += [((k - 1) * D, k * sh), ((k - 1) * D, (k - 1) * sh)]
    pts += [(0, sh)]
    prof = Polygon(pts).buffer(0)
    for k in (1, 2):
        t.append(Teil(f"Seitenwand {k}", prof, [], _risse(prof, rnd, 12)))
    t += gebaeude("Brecherhaus", mm(6000), mm(5000), mm(7000), 0, "blech", "blech",
                  [oeffnung(mm(3000), mm(4200), mm(2000), mm(1200), cols=3, rows=1)], [oeffnung(mm(2500), 0, mm(3200), mm(3500), "offen")],
                  [oeffnung(mm(2500), mm(4200), mm(1500), mm(1000), cols=2, rows=1)], [], ueberstand=1.0)
    # Aufgabetrichter auf dem Dach (4 Trapezflaechen)
    w0, w1, ht = 26.0, 10.0, 14.0
    t.append(Teil("Trichter - Rahmen", box(-w0 / 2 - 2, -w0 / 2 - 2, w0 / 2 + 2, w0 / 2 + 2).difference(box(-w0 / 2 + 0.5, -w0 / 2 + 0.5, w0 / 2 - 0.5, w0 / 2 - 0.5))))
    t += foerderband("Foerderband", p["band_L"], p["band_w"], motor=True)
    t.append(biege_kegel("Schotterhalde", 38, 3, 26))
    t.append(Teil("Halde - Boden", Point(0, 0).buffer(38, 96), [], []))
    return t

def lay_steinbruch(t):
    p = STB; L, n, sh, D = p["L"], p["stufen"], p["sh"], p["tiefe"]
    for k in range(1, n + 1):
        y = (k - 1) * D
        for q in finde(t, f"Felswand {k}"): setze(q, lambda a, b, y=y: (a, y, b), (0, -1, 0))
        if k < n:
            for q in finde(t, f"Sohle {k}"): setze(q, lambda a, b, y=y, k=k: (a, y + T + b, k * sh - T), (0, 0, 1))
    for k, x, sx in ((1, -T, -1), (2, L + T, 1)):
        for q in finde(t, f"Seitenwand {k}"): setze(q, lambda a, b, x=x: (x, a, b), (sx, 0, 0))
    xb, yb = 40.0, -70.0
    platziere(gruppe(t, "Brecherhaus"), xb, yb, 0)
    H = mm(7000); w0, w1, ht = 26.0, 10.0, 14.0
    xc, yc = xb + mm(3000), yb + mm(2500)
    for q in finde(t, "Trichter - Rahmen"): setze(q, lambda a, b: (xc + a, yc + b, H + T + ht), (0, 0, 1))
    for k in range(4):
        ang = math.radians(90 * k); c, s = math.cos(ang), math.sin(ang)
        R = lambda u, v, z: (xc + u * c - v * s, yc + u * s + v * c, z)
        f = flaeche3d(f"Trichter - Wand {k + 1}", [R(-w1 / 2, -w1 / 2, H + T), R(w1 / 2, -w1 / 2, H + T), R(w0 / 2, -w0 / 2, H + T + ht), R(-w0 / 2, -w0 / 2, H + T + ht)], "blech", oben=False)
        f._ebene = (f.pose(0, 0), tuple(f.pose(1, 0)[i] - f.pose(0, 0)[i] for i in range(3)), tuple(f.pose(0, 1)[i] - f.pose(0, 0)[i] for i in range(3)), f.aussen)
        t.append(f)
    tr = [q for q in t if q.name.startswith("Trichter - Wand")]
    for q in tr: t.remove(q)
    t += grat_kappen(tr)
    xf = xb + mm(6000) + 4
    lay_foerderband(t, "Foerderband", xf, yc, 4.0, 0, p["band_L"], p["band_w"], motor=True)
    a = math.radians(p["band_w"]); xh = xf + p["band_L"] * math.cos(a) + 8
    t += zylinder3d("Schotterhalde", xh, yc, T, 38, 3, 26, n=32)
    for q in finde(t, "Halde - Boden"): setze(q, lambda a, b: (xh + a, yc + b, 0.0), (0, 0, 1))

# ---------- Kieswerk ----------
KW = dict(silos=3, r=12.0, hs=45.0, zt=32.0)

def kieswerk():
    p = KW; t = []; r = p["r"]
    t += turm("Siebgeruest", 52, 52, 36, "glatt", fachwerk_loecher(52, 36))
    t.append(Teil("Siebgeruest - Kopfplatte", box(0, 0, 52, 52)))
    t += gebaeude("Siebhaus", mm(4500), mm(4500), mm(3800), 0, "blech", "blech",
                  reihe(mm(4500), 2, mm(1500), mm(1200), mm(1000), cols=2, rows=1), reihe(mm(4500), 2, mm(1500), mm(1200), mm(1000), cols=2, rows=1),
                  [oeffnung(mm(2300), mm(1500), mm(1200), mm(1000), cols=2, rows=1)], [], ueberstand=1.0, boden=False)
    for k in range(1, p["silos"] + 1):
        t += mantel(f"Silo {k}", r, p["hs"])
        t.append(biege_kegel(f"Silo {k} Trichter", r, 2.5, 10))
        t.append(scheibe(f"Silo {k} - Deckel", r + 1.0))
        t.append(scheibe(f"Silo {k} - Spant", r - T - 0.2, 2.0))
    Wt = p["silos"] * (2 * r + 4) + 4; Dt = 46.0
    t.append(Teil("Silotisch - Platte", box(0, 0, Wt, Dt), [Point(4 + r + (k - 1) * (2 * r + 4), Dt / 2).buffer(r - 0.5, 64) for k in range(1, p["silos"] + 1)]))
    for i in range(1, 5):
        t.append(lattice_strip(f"Silotisch - Stuetze {i}", p["zt"], 8.0, tab=False))
    t += foerderband("Zufuehrband", 130.0, 22.0)
    t += foerderband("Silo-Band", 80.0, 0.001, stuetzen=())
    t.append(biege_kegel("Kieshalde 1", 32, 3, 20)); t.append(biege_kegel("Kieshalde 2", 26, 3, 16))
    t += gebaeude("Waage", mm(3000), mm(2500), mm(2600), 0, "blech", "pappe", [oeffnung(mm(1500), mm(900), mm(1200), mm(1000), cols=2, rows=1)],
                  [oeffnung(mm(1250), 0, mm(900), mm(2000), "tuer")], [], [], ueberstand=1.0)
    return t

def lay_kieswerk(t):
    p = KW; r = p["r"]
    platziere(gruppe(t, "Siebgeruest"), 0, 0, 0)
    for q in finde(t, "Siebgeruest - Kopfplatte"): setze(q, lambda a, b: (a, b, 36), (0, 0, 1))
    platziere(gruppe(t, "Siebhaus"), 0, 0, 36 + T)
    Wt = p["silos"] * (2 * r + 4) + 4; Dt = 46.0; xs, ys, zt = 80.0, 0.0, p["zt"]
    for q in finde(t, "Silotisch - Platte"): setze(q, lambda a, b: (xs + a, ys + b, zt), (0, 0, 1))
    for i, (sx, sy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1)), 1):
        x = xs + 4 + sx * (Wt - 8); y = ys + Dt * sy; sg = 1 if sy else -1
        for q in finde(t, f"Silotisch - Stuetze {i}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, b), (0, sg, 0))
    for k in range(1, p["silos"] + 1):
        cx, cy = xs + 4 + r + (k - 1) * (2 * r + 4), ys + Dt / 2
        t += zylinder3d(f"Silo {k}", cx, cy, zt + T, r, r, p["hs"], n=28, deckel=False)
        t += zylinder3d(f"Silo {k} Trichter", cx, cy, zt - 10 + T, 2.5, r, 10, n=28, deckel=False)
        for q in finde(t, f"Silo {k} - Deckel"): setze(q, lambda a, b, cx=cx, cy=cy: (cx + a, cy + b, zt + T + p["hs"]), (0, 0, 1))
        for q in finde(t, f"Silo {k} - Spant"): setze(q, lambda a, b, cx=cx, cy=cy: (cx + a, cy + b, zt + T + p["hs"] / 2), (0, 0, 1))
    lay_foerderband(t, "Zufuehrband", -125.0, 26.0, 3.0, 0, 130.0, 22.0)
    lay_foerderband(t, "Silo-Band", 46.0, ys + Dt / 2, zt + 2 * T + p["hs"] + 4.5, 0, 80.0, 0.001, stuetzen=())
    t += zylinder3d("Kieshalde 1", -40, 75, 0, 32, 3, 20, n=32)
    t += zylinder3d("Kieshalde 2", 30, 80, 0, 26, 3, 16, n=32)
    platziere(gruppe(t, "Waage"), 150, 50, 0)
    gleis3d(t, "Verladegleis", [(xs - 30, ys + Dt / 2, 0, 1), (xs + Wt + 60, ys + Dt / 2, 0, 1)])

# ---------- Klaeranlage ----------
KL = dict(rn=48.0, hn=10.0, lb=150.0, bb=44.0, hb=12.0, rf=15.0, hf=52.0)

def klaeranlage():
    p = KL; t = []; rn, hn = p["rn"], p["hn"]
    # Nachklaerbecken (rund) mit Raeumerbruecke
    t += mantel("Nachklaerbecken", rn, hn, teile=2)
    for k, z in (("unten", 0), ("oben", 1)):
        t.append(Teil(f"Nachklaerbecken - Ring {k}", Point(0, 0).buffer(rn + 3, 128).difference(Point(0, 0).buffer(rn - T - 4, 128))))
    w = Point(0, 0).buffer(rn - T - 0.3, 128).difference(Point(0, 0).buffer(6.5, 48))
    t.append(Teil("Nachklaerbecken - Wasser", w, [], [list(Point(0, 0).buffer(r, 96).exterior.coords) for r in frange(12, rn - 4, 7)]))
    t.append(Teil("Nachklaerbecken - Boden", Point(0, 0).buffer(rn - T - 0.3, 128)))
    t.append(Teil("Mittelbauwerk", Point(0, 0).buffer(6.0, 48), [], [list(Point(0, 0).buffer(4, 32).exterior.coords)]))
    for k in (1, 2):
        t.append(fw_traeger(f"Raeumerbruecke - Traeger {k}", rn + 2, 7.0, gurt=1.4, stab=1.0, end=2.0))
    t.append(Teil("Raeumerbruecke - Laufsteg", box(0, 0, rn + 2, 8.0), [], [[(x, 0.5), (x, 7.5)] for x in frange(2, rn, 2)]))
    t.append(Teil("Raeumerbruecke - Fahrwerk", box(0, 0, 12, 7)))
    # Belebungsbecken (rechteckig) mit Steg
    L, B, H = p["lb"], p["bb"], p["hb"]
    for nm, l in (("vorn", L), ("hinten", L), ("links", B - 2 * T), ("rechts", B - 2 * T), ("Mitte", L - 2 * T)):
        g = box(0, 0, l, H); t.append(Teil(f"Belebungsbecken - Wand {nm}", g, [], textur(g, "beton")))
    t.append(Teil("Belebungsbecken - Boden", box(0, 0, L, B)))
    for k in (1, 2):
        wg = box(0, 0, L - 2 * T - 0.6, (B - 3 * T) / 2 - 0.6)
        t.append(Teil(f"Belebungsbecken - Wasser {k}", wg, [], [list(Point(x, y).buffer(0.8, 8).exterior.coords) for x in frange(5, L - 8, 9) for y in frange(4, (B - 3 * T) / 2 - 3, 6)]))
    t.append(Teil("Belebungsbecken - Steg", box(0, 0, L - 2 * T, 9), [], [[(x, 0.5), (x, 8.5)] for x in frange(2, L - 4, 2)]))
    for k in (1, 2): t.append(Teil(f"Belebungsbecken - Gelaender {k}", zaun_gelaender(L - 2 * T, 9)))
    # Faulturm
    t += mantel("Faulturm", p["rf"], p["hf"], teile=1)
    t.append(biege_kegel("Faulturm Dach", p["rf"] + 1, 4, 9))
    for nm in ("unten", "Mitte", "oben"): t.append(scheibe(f"Faulturm - Spant {nm}", p["rf"] - T - 0.2, 3))
    t.append(Teil("Faulturm - Treppenturm", box(0, 0, 8, p["hf"] + 4).difference(unary_union([box(1.2, y, 6.8, y + 3.5) for y in frange(3, p["hf"] - 2, 7)]))))
    t += gebaeude("Betriebsgebaeude", mm(14000), mm(8000), mm(4000), 0, "klinker", "pappe",
                  reihe(mm(14000), 5, mm(1600), mm(900), mm(1400), cols=2, rows=2), reihe(mm(14000), 5, mm(1600), mm(900), mm(1400), cols=2, rows=2),
                  [oeffnung(mm(4000), 0, mm(1100), mm(2200), "tuer")], [oeffnung(mm(4000), mm(900), mm(1600), mm(1400), cols=2, rows=2)], ueberstand=2)
    t += gebaeude("Rechenhaus", mm(6000), mm(4000), mm(3500), 25, "klinker", "ziegel", [oeffnung(mm(3000), mm(900), mm(1200), mm(1200), cols=2, rows=2)],
                  [oeffnung(mm(2000), 0, mm(2400), mm(2800), "holztor")], [], [], ueberstand=2)
    return t

def lay_klaeranlage(t):
    p = KL; rn, hn = p["rn"], p["hn"]; cx, cy = rn + 5, rn + 5
    t += zylinder3d("Nachklaerbecken", cx, cy, T, rn, rn, hn, n=48, deckel=False)
    for k, z in (("unten", 0.0), ("oben", T + hn)):
        for q in finde(t, f"Nachklaerbecken - Ring {k}"): setze(q, lambda a, b, z=z: (cx + a, cy + b, z), (0, 0, 1))
    for q in finde(t, "Nachklaerbecken - Boden"): setze(q, lambda a, b: (cx + a, cy + b, T), (0, 0, 1))
    zw = hn - 1.5
    for q in finde(t, "Nachklaerbecken - Wasser"): setze(q, lambda a, b: (cx + a, cy + b, zw), (0, 0, 1))
    for q in finde(t, "Mittelbauwerk"): setze(q, lambda a, b: (cx + a, cy + b, hn + T), (0, 0, 1))
    zb = hn + 2 * T
    for q in finde(t, "Raeumerbruecke - Laufsteg"): setze(q, lambda a, b: (cx + a, cy - 4 + b, zb + 7), (0, 0, 1))
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Raeumerbruecke - Traeger {k}"): setze(q, lambda a, b, sg=sg: (cx + a, cy + sg * 4, zb + b), (0, sg, 0))
    for q in finde(t, "Raeumerbruecke - Fahrwerk"): setze(q, lambda a, b: (cx + rn - 4, cy - 6 + a, hn + 2 * T + b - 7 + 7), (1, 0, 0))
    L, B, H = p["lb"], p["bb"], p["hb"]; x0, y0 = 2 * rn + 25, 10.0
    for q in finde(t, "Belebungsbecken - Boden"): setze(q, lambda a, b: (x0 + a, y0 + b, 0.0), (0, 0, 1))
    for nm, f, n in (("vorn", lambda a, b: (x0 + a, y0, T + b), (0, -1, 0)), ("hinten", lambda a, b: (x0 + L - a, y0 + B, T + b), (0, 1, 0)),
                     ("links", lambda a, b: (x0, y0 + B - T - a, T + b), (-1, 0, 0)), ("rechts", lambda a, b: (x0 + L, y0 + T + a, T + b), (1, 0, 0)),
                     ("Mitte", lambda a, b: (x0 + T + a, y0 + B / 2 - T / 2, T + b), (0, -1, 0))):
        for q in finde(t, f"Belebungsbecken - Wand {nm}"): setze(q, f, n)
    wb = (B - 3 * T) / 2
    for k, yy in ((1, y0 + T + 0.3), (2, y0 + B / 2 + T / 2 + 0.3)):
        for q in finde(t, f"Belebungsbecken - Wasser {k}"): setze(q, lambda a, b, yy=yy: (x0 + T + 0.3 + a, yy + b, H - 1.5), (0, 0, 1))
    for q in finde(t, "Belebungsbecken - Steg"): setze(q, lambda a, b: (x0 + T + a, y0 + B / 2 - 4.5 + b, T + H), (0, 0, 1))
    for k, yy, sg in ((1, y0 + B / 2 - 4.5, -1), (2, y0 + B / 2 + 4.5, 1)):
        for q in finde(t, f"Belebungsbecken - Gelaender {k}"): setze(q, lambda a, b, yy=yy: (x0 + T + a, yy, 2 * T + H + b), (0, sg, 0))
    fx, fy = x0 + L + p["rf"] + 18, y0 + B / 2
    t += zylinder3d("Faulturm", fx, fy, 0, p["rf"], p["rf"], p["hf"], n=32, deckel=False)
    t += zylinder3d("Faulturm Dach", fx, fy, p["hf"], p["rf"] + 1, 4, 9, n=32)
    for nm, z in (("unten", 2.0), ("Mitte", p["hf"] / 2), ("oben", p["hf"] - T)):
        for q in finde(t, f"Faulturm - Spant {nm}"): setze(q, lambda a, b, z=z: (fx + a, fy + b, z), (0, 0, 1))
    for q in finde(t, "Faulturm - Treppenturm"): setze(q, lambda a, b: (fx - p["rf"] - 1 - T, fy - 4 + a, b), (-1, 0, 0))
    platziere(gruppe(t, "Betriebsgebaeude"), x0, y0 + B + 15, 0)
    platziere(gruppe(t, "Rechenhaus"), 5, 2 * rn + 25, 0)

# ---------- Umspannwerk ----------
UW = dict(L=280.0, B=170.0, hp=mm(11000), wp=8.0, zaun=mm(2000))

def isolator_profil(n=5, w=3.2):
    return unary_union([box(-0.6, 0, 0.6, n * 2.2 + 1)] + [Polygon([(-w / 2, 1 + i * 2.2), (w / 2, 1 + i * 2.2), (0.8, 2.0 + i * 2.2), (-0.8, 2.0 + i * 2.2)]) for i in range(n)])

def umspannwerk():
    p = UW; t = []; L, B = p["L"], p["B"]
    t.append(Teil("Grundplatte 1", box(0, 0, L / 2, B), [], [list(Point(x, y).buffer(0.4, 6).exterior.coords) for x in frange(3, L / 2 - 2, 5.5) for y in frange(3, B - 2, 5.5)]))
    t.append(Teil("Grundplatte 2", box(0, 0, L / 2, B), [], [list(Point(x, y).buffer(0.4, 6).exterior.coords) for x in frange(3, L / 2 - 2, 5.5) for y in frange(3, B - 2, 5.5)]))
    for k in (1, 2):
        t += gebaeude(f"Trafo {k}", 34, 22, 26, 0, "blech", "blech", [], [], [], [], ueberstand=0.0, boden=False)
        for j in (1, 2):
            g = box(0, 0, 18, 20)
            t.append(Teil(f"Trafo {k} - Kuehler {j}", g, [], [[(x, 0.5), (x, 19.5)] for x in frange(1.2, 17, 1.2)]))
        t.append(Teil(f"Trafo {k} - Ausdehnungsgefaess", unary_union([box(0, 0, 22, 7), box(3, -6, 4.5, 0.01), box(17.5, -6, 19, 0.01)])))
        for j in range(1, 7):
            t.append(Teil(f"Trafo {k} - Durchfuehrung {j}", unary_union([isolator_profil(5 if j <= 3 else 3), box(-1.5, -T, 1.5, 0.01)])))
    for k in range(1, 5):
        t += turm(f"Portalmast {k}", p["wp"], p["wp"], p["hp"], "glatt", fachwerk_konisch(rand=1.2, feld=8, stab=0.9))
        t.append(Teil(f"Portalmast {k} - Fuss", box(0, 0, p["wp"] + 4, p["wp"] + 4)))
    for k in (1, 2):
        for j in (1, 2):
            t.append(fw_traeger(f"Portal {k} Traverse {j}", B - 60 + p["wp"], 6.0, gurt=1.3, stab=0.9, end=1.5))
        for j in range(1, 4):
            t.append(Teil(f"Portal {k} Isolatorkette {j}", isolator_profil(6, 3.6)))
    t += gebaeude("Schalthaus", mm(12000), mm(7000), mm(4500), 0, "klinker", "pappe",
                  reihe(mm(12000), 4, mm(1500), mm(2500), mm(800), cols=3, rows=1), [oeffnung(mm(3500), 0, mm(2000), mm(3000), "holztor")],
                  reihe(mm(12000), 4, mm(1500), mm(2500), mm(800), cols=3, rows=1), [oeffnung(mm(3500), 0, mm(1100), mm(2200), "tuer")], ueberstand=1.5)
    for nm, l in (("vorn", L), ("hinten", L), ("links", B), ("rechts", B)):
        t.append(Teil(f"Zaun {nm}", zaun_jaeger(l, p["zaun"])))
    return t

def lay_umspannwerk(t):
    p = UW; L, B, hp, wp = p["L"], p["B"], p["hp"], p["wp"]
    for k, x in ((1, 0.0), (2, L / 2)):
        for q in finde(t, f"Grundplatte {k}"): setze(q, lambda a, b, x=x: (x + a, b, 0.0), (0, 0, 1))
    z0 = T
    for k, x in ((1, 120.0), (2, 190.0)):
        y = 30.0
        platziere(gruppe(t, f"Trafo {k}"), x, y, z0)
        for j, (yy, sg) in ((1, (y, -1)), (2, (y + 22, 1))):
            for q in finde(t, f"Trafo {k} - Kuehler {j}"): setze(q, lambda a, b, x=x, yy=yy, sg=sg: (x + 8 + a, yy + sg * (1.0 + T), z0 + 3 + b), (0, sg, 0))
        for q in finde(t, f"Trafo {k} - Ausdehnungsgefaess"): setze(q, lambda a, b, x=x, y=y: (x + 6 + a, y + 4, z0 + 26 + T + 6 + b), (0, -1, 0))
        for j in range(1, 7):
            xx = x + 7 + ((j - 1) % 3) * 10; yy = y + (6 if j <= 3 else 16)
            for q in finde(t, f"Trafo {k} - Durchfuehrung {j}"): setze(q, lambda a, b, xx=xx, yy=yy: (xx + a, yy, z0 + 26 + T + T + b), (0, -1, 0))
    for k, (x, y) in enumerate(((40, 30 - wp / 2), (40, B - 30 - wp / 2), (90, 30 - wp / 2), (90, B - 30 - wp / 2)), 1):
        platziere(gruppe(t, f"Portalmast {k}"), x, y, z0 + T)
        for q in finde(t, f"Portalmast {k} - Fuss"): setze(q, lambda a, b, x=x, y=y: (x - 2 + a, y - 2 + b, z0), (0, 0, 1))
    for k, x in ((1, 40.0), (2, 90.0)):
        for j, xx, sg in ((1, x, -1), (2, x + wp, 1)):
            for q in finde(t, f"Portal {k} Traverse {j}"): setze(q, lambda a, b, xx=xx, sg=sg: (xx, 30 - wp / 2 + a, z0 + T + hp + b), (sg, 0, 0))
        for j in range(1, 4):
            yy = 30 + (B - 60) * j / 4
            for q in finde(t, f"Portal {k} Isolatorkette {j}"): setze(q, lambda a, b, x=x, yy=yy: (x + wp / 2 + a, yy, z0 + hp - 14 + b), (0, -1, 0))
    for j in range(1, 4):
        yy = 30 + (B - 60) * j / 4
        t.append(seil(f"Leiterseil {j} Einspeisung", (-30, yy, z0 + hp - 14), (40 + wp / 2, yy, z0 + hp - 14)))
        t.append(seil(f"Leiterseil {j}", (40 + wp / 2, yy, z0 + hp - 14), (90 + wp / 2, yy, z0 + hp - 14)))
        t.append(seil(f"Leiterseil {j} Trafo", (90 + wp / 2, yy, z0 + hp - 14), (127 + (j - 1) * 10, 36, z0 + 26 + 2 * T + 12)))
    platziere(gruppe(t, "Schalthaus"), L - mm(12000) - 10, B - mm(7000) - 12, z0)
    h = p["zaun"]
    for nm, f, n in (("vorn", lambda a, b: (a, -1.0, b + T), (0, -1, 0)), ("hinten", lambda a, b: (L - a, B + 1.0, b + T), (0, 1, 0)),
                     ("links", lambda a, b: (-1.0, B - a, b + T), (-1, 0, 0)), ("rechts", lambda a, b: (L + 1.0, a, b + T), (1, 0, 0))):
        for q in finde(t, f"Zaun {nm}"): setze(q, f, n)

# ---------- Winzerhaus mit Weinberg-Terrassen ----------
WZ = dict(L=220.0, stufen=4, D=34.0, hm=mm(1800), reben=2)

def rebzeile(L, h=mm(1600)):
    import random
    rnd = random.Random(int(L * 10))
    pf = [box(x - 0.45, 0, x + 0.45, h) for x in frange(2, L - 1, 9)]
    top = [(x, h - 2 + rnd.uniform(-1.2, 1.2)) for x in frange(0, L, 2.5)] + [(L, h - 2)]
    bot = [(x, h * 0.38 + rnd.uniform(-1.0, 1.0)) for x in frange(L, 0, -2.5)] + [(0, h * 0.38)]
    laub = Polygon(top + bot).buffer(0)
    g = unary_union(pf + [laub, box(0, 0, L, 0.9)])
    eng = [list(Point(rnd.uniform(1, L - 1), rnd.uniform(h * 0.45, h - 3)).buffer(0.7, 8).exterior.coords) for _ in range(int(L / 3))]
    return g, eng

def winzerhaus():
    p = WZ; L, n, D, hm = p["L"], p["stufen"], p["D"], p["hm"]; t = []
    for k in range(1, n + 1):
        g = box(0, 0, L, k * hm); t.append(Teil(f"Weinberg - Mauer {k}", g, [], textur(g, "naturstein")))
        t.append(Teil(f"Weinberg - Terrasse {k}", box(0, 0, L, D - T), [], [[(x, 1), (x + 0.01, D - 2)] for x in frange(4, L - 3, 7)][:0]))
        for j in range(1, p["reben"] + 1):
            g, e = rebzeile(L - 12 - (mm(3000) + 18 if k == n else 0))     # oben Platz fuer das Weinbergshaeuschen
            t.append(Teil(f"Weinberg - Rebzeile {k}.{j}", g, [], e))
    g = box(0, 0, L, n * hm); t.append(Teil("Weinberg - Rueckwand", g))
    pts = [(0, 0), (n * D + T, 0), (n * D + T, n * hm)]
    for k in range(n, 1, -1): pts += [((k - 1) * D, k * hm), ((k - 1) * D, (k - 1) * hm)]
    pts += [(0, hm)]
    prof = Polygon(pts).buffer(0)
    for k in (1, 2): t.append(Teil(f"Weinberg - Seitenwand {k}", prof, [], textur(prof, "naturstein")))
    t += gebaeude("Winzerhaus", mm(12000), mm(9000), mm(6000), 48, "putz", "schiefer",
                  reihe(mm(12000), 4, mm(1300), mm(900), mm(1300), cols=2, rows=2) + reihe(mm(12000), 4, mm(1300), mm(3700), mm(1300), cols=2, rows=2),
                  reihe(mm(12000), 4, mm(1300), mm(3700), mm(1300), cols=2, rows=2),
                  [oeffnung(mm(4500), 0, mm(1200), mm(2200), "tuer"), oeffnung(mm(4500), mm(3700), mm(1000), mm(1300), cols=2, rows=2)],
                  [oeffnung(mm(4500), mm(3700), mm(1000), mm(1300), cols=2, rows=2)], ueberstand=3, sockel=mm(1000))
    t += gebaeude("Kelterhaus", mm(10000), mm(7000), mm(4000), 35, "naturstein", "ziegel",
                  [], [oeffnung(mm(5000), 0, mm(3000), mm(3000), "holztor")], [oeffnung(mm(3500), mm(1200), mm(1000), mm(1000), cols=2, rows=2)], [], ueberstand=2)
    t += gebaeude("Weinbergshaeuschen", mm(3000), mm(2500), mm(2800), 40, "naturstein", "schiefer",
                  [], [oeffnung(mm(1250), 0, mm(900), mm(1900), "tuer")], [], [], ueberstand=1.5)
    for k in range(1, 5):
        t.append(Teil(f"Weinfass {k} A", Point(0, 0).buffer(4.2, 32), [], [list(Point(0, 0).buffer(r, 32).exterior.coords) for r in (3.4, 1.0)]))
        t.append(Teil(f"Weinfass {k} B", Point(0, 0).buffer(4.2, 32), [], []))
    return t

def lay_winzerhaus(t):
    p = WZ; L, n, D, hm = p["L"], p["stufen"], p["D"], p["hm"]
    for k in range(1, n + 1):
        y = (k - 1) * D
        for q in finde(t, f"Weinberg - Mauer {k}"): setze(q, lambda a, b, y=y: (a, y, b), (0, -1, 0))
        for q in finde(t, f"Weinberg - Terrasse {k}"): setze(q, lambda a, b, y=y, k=k: (a, y + T + b, k * hm - T), (0, 0, 1))
        for j in range(1, p["reben"] + 1):
            yr = y + T + (D - T) * j / (p["reben"] + 1)
            for q in finde(t, f"Weinberg - Rebzeile {k}.{j}"): setze(q, lambda a, b, yr=yr, k=k: (6 + a, yr, k * hm + b), (0, -1, 0))
    for q in finde(t, "Weinberg - Rueckwand"): setze(q, lambda a, b: (L - a, n * D + T, b), (0, 1, 0))
    for k, x, sx in ((1, -T, -1), (2, L + T, 1)):
        for q in finde(t, f"Weinberg - Seitenwand {k}"): setze(q, lambda a, b, x=x: (x, a, b), (sx, 0, 0))
    platziere(gruppe(t, "Winzerhaus"), 20, -mm(9000) - 40, 0)
    platziere(gruppe(t, "Kelterhaus"), 20 + mm(12000) + 30, -mm(7000) - 40, 0)
    platziere(gruppe(t, "Weinbergshaeuschen"), L - mm(3000) - 10, (n - 1) * D + 8, n * hm)
    for k in range(1, 5):
        x = 20 + mm(12000) + 12 + (k - 1) % 2 * 10; zk = 4.2 + ((k - 1) // 2) * 8.4
        if k > 2: x += 5
        for q in finde(t, f"Weinfass {k} A"): setze(q, lambda a, b, x=x, zk=zk: (x + a, -26.0, zk + b), (0, 1, 0))
        for q in finde(t, f"Weinfass {k} B"): setze(q, lambda a, b, x=x, zk=zk: (x + a, -35.0, zk + b), (0, -1, 0))
        t += drehteile.stab3d(f"Weinfass {k}", (x, -35 + T, zk), (x, -26 - T, zk), 4.6)

# ---------- Sportplatz mit Tribuene ----------
SPP = dict(Lf=mm(40000), Bf=mm(20000), lt=150.0, reihen=5, d=7.0, h=4.5, hd=24.0, mast=mm(12000))

def _linie(geom, b=0.9):
    return flaeche(geom.buffer(b / 2), 0.3)

def sportplatz():
    p = SPP; Lf, Bf = p["Lf"], p["Bf"]; t = []; hl = Lf / 2
    for k in (1, 2):
        eng = []
        eng += _linie(LineString([(0, 2), (hl, 2)])) + _linie(LineString([(0, Bf - 2), (hl, Bf - 2)])) + _linie(LineString([(2, 2), (2, Bf - 2)]))
        eng += _linie(LineString([(hl - 0.45, 2), (hl - 0.45, Bf - 2)]))
        arc = [(hl + mm(3000) * math.cos(math.radians(a)), Bf / 2 + mm(3000) * math.sin(math.radians(a))) for a in range(90, 271, 6)]
        eng += _linie(LineString(arc))
        sr = box(2, Bf / 2 - mm(6000), 2 + mm(8000), Bf / 2 + mm(6000)); tr = box(2, Bf / 2 - mm(3000), 2 + mm(3000), Bf / 2 + mm(3000))
        eng += _linie(sr.exterior) + _linie(tr.exterior)
        eng += flaeche(Point(2 + mm(6000), Bf / 2).buffer(0.8, 12), 0.3) + flaeche(Point(hl - 0.5, Bf / 2).buffer(0.8, 12).intersection(box(0, 0, hl, Bf)), 0.3)
        for x in frange(6, hl - 4, 12): eng.append([(x, 3), (x, Bf - 3)])          # Maehstreifen (Gravurlinie)
        t.append(Teil(f"Spielfeld {k}", box(0, 0, hl, Bf), [], eng))
    gb, gh, gt = mm(5000), mm(2000), 12.0
    for k in (1, 2):
        t.append(Teil(f"Tor {k} - Rahmen", unary_union([box(-gb / 2 - 0.6, 0, -gb / 2 + 0.6, gh), box(gb / 2 - 0.6, 0, gb / 2 + 0.6, gh), box(-gb / 2 - 0.6, gh - 1.2, gb / 2 + 0.6, gh)])))
        for j in (1, 2):
            g = Polygon([(0, 0), (gt, 0), (gt, gh * 0.4), (1.2, gh), (0, gh)]).difference(Polygon([(1.2, 1.0), (gt - 1.2, 1.0), (gt - 1.2, gh * 0.4 - 0.5), (1.2, gh - 2)]))
            t.append(Teil(f"Tor {k} - Seite {j}", g))
        t.append(Teil(f"Tor {k} - Netz", box(0, 0, gb, gh * 0.4), [box(x, y, x + 1.2, y + 1.2) for x in frange(0.8, gb - 2, 2) for y in frange(0.8, gh * 0.4 - 2, 2)]))
    n, d, h, lt = p["reihen"], p["d"], p["h"], p["lt"]
    pts = [(0, 0)]
    for i in range(n): pts += [(i * d, (i + 1) * h), ((i + 1) * d, (i + 1) * h)]
    pts += [(n * d, 0)]
    prof = Polygon(pts).buffer(0)
    for k in (1, 2): t.append(Teil(f"Tribuene - Wange {k}", prof, [], textur(prof, "beton")))
    for i in range(1, n + 1):
        t.append(Teil(f"Tribuene - Sitzstufe {i}", box(0, 0, lt - 2 * T, d), [], [[(x, d - 1.5), (x + 4.5, d - 1.5)] for x in frange(1, lt - 8, 5.2)]))
        t.append(Teil(f"Tribuene - Setzstufe {i}", box(0, 0, lt - 2 * T, h - T)))
    H = n * h + p["hd"]
    g = box(0, 0, lt, H); t.append(Teil("Tribuene - Rueckwand", g, [], textur(g, "beton")))
    t.append(Teil("Tribuene - Dach", box(0, 0, lt + 4, n * d + 10), [], textur(box(0, 0, lt + 4, n * d + 10), "trapez")))
    for k in range(1, 5): t.append(Teil(f"Tribuene - Stuetze {k}", unary_union([box(-0.9, 0, 0.9, H), box(-1.5, -T, 1.5, 0.01)])))
    hm_ = p["mast"]
    for k in range(1, 5):
        g = unary_union([box(-1.1, 0, 1.1, hm_), box(-7, hm_ - 7, 7, hm_), box(-1.5, -T, 1.5, 0.01)])
        t.append(Teil(f"Flutlicht {k}", g, [Point(x, y).buffer(0.85, 12) for x in (-4, 0, 4) for y in (hm_ - 2.3, hm_ - 4.8)]))
        t.append(Teil(f"Flutlicht {k} Rueckplatte", box(-7, -3.5, 7, 3.5), [box(-0.4, -3.5, 0.4, -1.0)]))
        t.append(steckfuss(f"Flutlicht {k} Fuss"))
    t += gebaeude("Vereinsheim", mm(15000), mm(8000), mm(3200), 0, "klinker", "pappe",
                  reihe(mm(15000), 5, mm(1600), mm(900), mm(1300), cols=2, rows=2), reihe(mm(15000), 5, mm(1600), mm(900), mm(1300), cols=2, rows=2),
                  [oeffnung(mm(4000), 0, mm(1100), mm(2200), "tuer")], [], ueberstand=2.5)
    for k in (1, 2): t.append(Teil(f"Ballfangzaun {k}", zaun_jaeger(Bf, mm(4000))))
    return t

def lay_sportplatz(t):
    p = SPP; Lf, Bf = p["Lf"], p["Bf"]; hl = Lf / 2
    for q in finde(t, "Spielfeld 1"): setze(q, lambda a, b: (a, b, 0.0), (0, 0, 1))
    for q in finde(t, "Spielfeld 2"): setze(q, lambda a, b: (Lf - a, Bf - b, 0.0), (0, 0, 1))
    gb, gh, gt = mm(5000), mm(2000), 12.0
    for k, xg, sx in ((1, 2.0, -1), (2, Lf - 2.0, 1)):
        for q in finde(t, f"Tor {k} - Rahmen"): setze(q, lambda a, b, xg=xg: (xg, Bf / 2 + a, T + b), (-sx, 0, 0))
        for j, sy in ((1, -1), (2, 1)):
            yy = Bf / 2 + sy * (gb / 2 + 0.6)
            for q in finde(t, f"Tor {k} - Seite {j}"): setze(q, lambda a, b, xg=xg, yy=yy, sx=sx: (xg + sx * (T + a), yy, T + b), (0, sy, 0))
        xn = xg + sx * (T + gt)
        for q in finde(t, f"Tor {k} - Netz"): setze(q, lambda a, b, xn=xn: (xn, Bf / 2 - gb / 2 + a, T + b), (sx, 0, 0))
    n, d, h, lt = p["reihen"], p["d"], p["h"], p["lt"]; xt, y0 = (Lf - lt) / 2, -10.0
    for k, x, sx in ((1, xt, -1), (2, xt + lt, 1)):
        for q in finde(t, f"Tribuene - Wange {k}"): setze(q, lambda a, b, x=x: (x, y0 - a, b), (sx, 0, 0))
    for i in range(1, n + 1):
        for q in finde(t, f"Tribuene - Sitzstufe {i}"): setze(q, lambda a, b, i=i: (xt + T + a, y0 - i * d + b, i * h - T), (0, 0, 1))
        for q in finde(t, f"Tribuene - Setzstufe {i}"): setze(q, lambda a, b, i=i: (xt + T + a, y0 - (i - 1) * d, (i - 1) * h + b), (0, 1, 0))
    H = n * h + p["hd"]
    for q in finde(t, "Tribuene - Rueckwand"): setze(q, lambda a, b: (xt + lt - a, y0 - n * d - T, b), (0, -1, 0))
    for q in finde(t, "Tribuene - Dach"): setze(q, lambda a, b: (xt - 2 + a, y0 + 10 - b, H), (0, 0, 1))
    for k in range(1, 5):
        xs = xt + 2 + (lt - 4) * (k - 1) / 3
        for q in finde(t, f"Tribuene - Stuetze {k}"): setze(q, lambda a, b, xs=xs: (xs + a, y0 + 6, b), (0, 1, 0))
    for k, (x, y) in enumerate(((-12, -12), (Lf + 12, -12), (-12, Bf + 12), (Lf + 12, Bf + 12)), 1):
        for q in finde(t, f"Flutlicht {k}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, T + b), (0, 1 if y < 0 else -1, 0))
        yb = y - T if y < 0 else y + T
        for q in finde(t, f"Flutlicht {k} Rueckplatte"): setze(q, lambda a, b, x=x, yb=yb: (x + a, yb, T + p["mast"] - 3.5 + b), (0, 1 if y < 0 else -1, 0))
        for q in finde(t, f"Flutlicht {k} Fuss"): setze(q, lambda a, b, x=x, y=y: (x - 3 + a, y - 3 + b, 0.0), (0, 0, 1))
    platziere(gruppe(t, "Vereinsheim"), Lf + 30, 20, 0)
    for k, x, sx in ((1, -22.0, -1), (2, Lf + 22, 1)):
        for q in finde(t, f"Ballfangzaun {k}"): setze(q, lambda a, b, x=x, sx=sx: (x, a if sx > 0 else Bf - a, b), (sx, 0, 0))

# ---------- Freibad ----------
FB = dict(L=mm(25000), B=mm(12500), hb=12.0, bahnen=6, ende=34.0, rand=10.0, wiese=70.0)

def schirm_profil(h=mm(2400), r=mm(1300)):
    return unary_union([box(-0.5, 0, 0.5, h), Polygon([(-r, h - 2), (r, h - 2), (0, h + 3)])])

def freibad():
    p = FB; L, B, hb, e, rd = p["L"], p["B"], p["hb"], p["ende"], p["rand"]; t = []
    t.append(Teil("Becken - Boden", box(0, 0, L, B)))
    for nm, l in (("vorn", L), ("hinten", L), ("links", B - 2 * T), ("rechts", B - 2 * T)):
        g = box(0, 0, l, hb - T); t.append(Teil(f"Becken - Wand {nm}", g, [], textur(g, "platten")))
    wb = (B - 2 * T - 0.6) / p["bahnen"]
    eng = []
    for i in range(p["bahnen"]):
        yc = 0.3 + wb * (i + 0.5); eng += flaeche(box(8, yc - 0.5, L - 2 * T - 8.6, yc + 0.5), 0.3)
        eng += flaeche(box(4, yc - 2, 5, yc + 2), 0.3) + flaeche(box(L - 2 * T - 5.6, yc - 2, L - 2 * T - 4.6, yc + 2), 0.3)
    t.append(Teil("Becken - Wasser", box(0, 0, L - 2 * T - 0.6, B - 2 * T - 0.6), [], eng))
    outer = box(-rd, -rd, L + e, B + rd)
    ug = outer.difference(box(0, 0, L, B))
    t.append(Teil("Beckenumgang", ug, [], textur(ug, "platten")))
    for nm, l in (("vorn", L + e + rd), ("hinten", L + e + rd), ("links", B + 2 * rd - 2 * T), ("rechts", B + 2 * rd - 2 * T)):
        g = box(0, 0, l, hb); t.append(Teil(f"Umgang - Sockel {nm}", g, [], textur(g, "beton")))
    for k in range(1, p["bahnen"] + 1):
        for j in range(1, 3): t.append(Teil(f"Startblock {k}.{j}", box(0, 0, 5.5, 5.0) if j == 1 else box(0, 0, 6.5, 5.0)))
    # Sprunganlage: 3-m-Plattform auf 4 Stuetzen mit Leiter, 1-m-Brett auf Sockel
    h3 = mm(3000)
    t.append(Teil("Sprungturm - Plattform", box(0, 0, 14, 12), [], textur(box(0, 0, 14, 12), "platten")))
    for k in range(1, 5): t.append(lattice_strip(f"Sprungturm - Stuetze {k}", h3, 3.0, tab=False))
    t.append(Teil("Sprungturm - Leiter", box(0, 0, 6, h3 + 8).difference(unary_union([box(1.0, y, 5.0, y + 1.6) for y in frange(1.5, h3 + 6, 3.2)]))))
    for k, lb in (("3m", 26.0), ("1m", 24.0)):
        t.append(Teil(f"Sprungbrett {k}", box(0, 0, lb, 5.5), [], [[(x, 0.6), (x, 4.9)] for x in frange(2, lb - 1, 2)]))
    for j in range(1, 4): t.append(Teil(f"Sprungbrett 1m - Sockel {j}", box(0, 0, 10, 7)))
    t.append(Teil("Liegewiese", box(0, 0, L + e, p["wiese"]), [], [list(Point(x, y).buffer(0.35, 6).exterior.coords) for x in frange(3, L + e - 3, 4.5) for y in frange(3, p["wiese"] - 3, 4.5)]))
    for k in range(1, 5):
        g = schirm_profil(); h = mm(2400)
        t.append(Teil(f"Sonnenschirm {k} A", g.difference(box(-T / 2, h + 0.5, T / 2, h + 4))))
        t.append(Teil(f"Sonnenschirm {k} B", Polygon([(-mm(1300), 0), (mm(1300), 0), (0, 5)]).difference(box(-T / 2, -0.1, T / 2, 2.5))))
    t += gebaeude("Umkleide", mm(20000), mm(5000), mm(3000), 0, "bretter", "pappe",
                  reihe(mm(20000), 8, mm(1000), mm(2000), mm(600), cols=2, rows=1), [oeffnung(mm(2500), 0, mm(1200), mm(2200), "tuer")],
                  [oeffnung(mm(10000), 0, mm(1500), mm(2200), "tuer")], [], ueberstand=2.5)
    t += gebaeude("Kiosk", mm(4000), mm(3000), mm(2800), 0, "bretter", "pappe", [oeffnung(mm(2000), mm(900), mm(2500), mm(1200), "offen")], [],
                  [oeffnung(mm(1500), 0, mm(900), mm(2000), "tuer")], [], ueberstand=3)
    return t

def lay_freibad(t):
    p = FB; L, B, hb, e, rd = p["L"], p["B"], p["hb"], p["ende"], p["rand"]
    for q in finde(t, "Becken - Boden"): setze(q, lambda a, b: (a, b, 0.0), (0, 0, 1))
    for nm, f, n in (("vorn", lambda a, b: (a, 0.0, T + b), (0, -1, 0)), ("hinten", lambda a, b: (L - a, B, T + b), (0, 1, 0)),
                     ("links", lambda a, b: (0.0, B - T - a, T + b), (-1, 0, 0)), ("rechts", lambda a, b: (L, T + a, T + b), (1, 0, 0))):
        for q in finde(t, f"Becken - Wand {nm}"): setze(q, f, n)
    for q in finde(t, "Becken - Wasser"): setze(q, lambda a, b: (T + 0.3 + a, T + 0.3 + b, hb - 3.0), (0, 0, 1))
    for q in finde(t, "Beckenumgang"): setze(q, lambda a, b: (a, b, hb), (0, 0, 1))
    X0, X1, Y0, Y1 = -rd, L + e, -rd, B + rd
    for nm, f, n in (("vorn", lambda a, b: (X0 + a, Y0, b), (0, -1, 0)), ("hinten", lambda a, b: (X1 - a, Y1, b), (0, 1, 0)),
                     ("links", lambda a, b: (X0, Y1 - T - a, b), (-1, 0, 0)), ("rechts", lambda a, b: (X1, Y0 + T + a, b), (1, 0, 0))):
        for q in finde(t, f"Umgang - Sockel {nm}"): setze(q, f, n)
    wb = (B - 2 * T - 0.6) / p["bahnen"]
    for k in range(1, p["bahnen"] + 1):
        yc = T + 0.3 + wb * (k - 0.5)
        for j in range(1, 3):
            for q in finde(t, f"Startblock {k}.{j}"): setze(q, lambda a, b, yc=yc, j=j: (-6.0 + a, yc - 2.5 + b, hb + T + (j - 1) * T), (0, 0, 1))
    h3 = mm(3000); z0 = hb + T; xt, yt = L + 6, B / 2 - 6
    for q in finde(t, "Sprungturm - Plattform"): setze(q, lambda a, b: (xt + a, yt + b, z0 + h3), (0, 0, 1))
    for k, (sx, sy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1)), 1):
        x = xt + 2.5 + sx * 9; y = yt + (12 if sy else 0); sg = 1 if sy else -1
        for q in finde(t, f"Sprungturm - Stuetze {k}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, z0 + b), (0, sg, 0))
    for q in finde(t, "Sprungturm - Leiter"): setze(q, lambda a, b: (xt + 14, yt + 3 + a, z0 + b), (1, 0, 0))
    for q in finde(t, "Sprungbrett 3m"): setze(q, lambda a, b: (xt + 2 - a, yt + 3.25 + b, z0 + h3 + T), (0, 0, 1))
    yb = B / 2 + 14
    for j in range(1, 4):
        for q in finde(t, f"Sprungbrett 1m - Sockel {j}"): setze(q, lambda a, b, j=j: (L + 2 + a, yb + b, z0 + (j - 1) * T), (0, 0, 1))
    for q in finde(t, "Sprungbrett 1m"): setze(q, lambda a, b: (L + 12 - a, yb + 0.75 + b, z0 + 3 * T), (0, 0, 1))
    yw = B + rd + 2
    for q in finde(t, "Liegewiese"): setze(q, lambda a, b: (X0 + a, yw + b, 0.0), (0, 0, 1))
    for k in range(1, 5):
        x, y = 30 + (k - 1) * 70, yw + 35
        for q in finde(t, f"Sonnenschirm {k} A"): setze(q, lambda a, b, x=x, y=y: (x + a, y + T / 2, T + b), (0, 1, 0))
        for q in finde(t, f"Sonnenschirm {k} B"): setze(q, lambda a, b, x=x, y=y: (x + T / 2, y + a, T + mm(2400) - 2 + b), (1, 0, 0))
    platziere(gruppe(t, "Umkleide"), 10, -rd - mm(5000) - 15, 0)
    platziere(gruppe(t, "Kiosk"), L - 20, -rd - mm(3000) - 15, 0)

# ---------- Campingplatz ----------
CP = dict(L=mm(6000), B=mm(2300), H=mm(2100), r=7.0, frei=4.5, parz=90.0, tiefe=80.0)

def ww_profil():
    p = CP; L, H, r = p["L"], p["H"], p["r"]
    return unary_union([box(0, 0, L, H - r), box(r, 0, L - r, H), Point(r, H - r).buffer(r, 32), Point(L - r, H - r).buffer(r, 32)]).intersection(box(0, 0, L, H))

def ww_pfad(n=8):
    p = CP; L, H, r = p["L"], p["H"], p["r"]
    pts = [(0.0, 0.0), (0.0, H - r)] + [(r - r * math.cos(math.radians(a)), H - r + r * math.sin(math.radians(a))) for a in range(90 // n, 91, 90 // n)]
    pts += [(L - r + r * math.sin(math.radians(a)), H - r + r * math.cos(math.radians(a))) for a in range(0, 91, 90 // n)] + [(L, 0.0)]
    return pts

def campingplatz():
    p = CP; L, B, H = p["L"], p["B"], p["H"]; t = []
    pf = ww_pfad(); ul = sum(math.dist(pf[i], pf[i + 1]) for i in range(len(pf) - 1))
    for k in range(1, 3):
        pr = ww_profil()
        fe = [box(8, H * 0.5, 22, H * 0.8), box(L - 24, H * 0.5, L - 10, H * 0.8)]
        t.append(Teil(f"Wohnwagen {k} - Seite A", pr, fe + [box(30, 1.5, 37, H - 4)], [[(1, H * 0.35), (L - 1, H * 0.35)]]))
        t.append(Teil(f"Wohnwagen {k} - Seite B", pr, fe + [box(36, H * 0.5, 48, H * 0.8)], [[(1, H * 0.35), (L - 1, H * 0.35)]]))
        t.append(biege_rechteck(f"Wohnwagen {k} - Huelle", ul, B - 2 * T))
        t.append(Teil(f"Wohnwagen {k} - Boden", box(0, 0, L - 2 * T, B - 2 * T)))
        for j in (1, 2): t.append(Teil(f"Wohnwagen {k} - Rad {j}", Point(0, 0).buffer(4.0, 32), [], [list(Point(0, 0).buffer(2.4, 24).exterior.coords)]))
        t.append(Teil(f"Wohnwagen {k} - Deichsel", Polygon([(0, 0), (16, B / 2 - 1.5), (16, B / 2 + 1.5), (0, B - 0.01)]).difference(Polygon([(2.5, 3), (12, B / 2 - 0.5), (12, B / 2 + 0.5), (2.5, B - 3)]))))
    for k in range(1, 4):
        t.append(Teil(f"Zelt {k} - Giebel vorn", Polygon([(0, 0), (mm(2000), 0), (mm(1000), mm(1500))]), [Polygon([(mm(700), 0), (mm(1300), 0), (mm(1000), mm(1100))])]))
        t.append(Teil(f"Zelt {k} - Giebel hinten", Polygon([(0, 0), (mm(2000), 0), (mm(1000), mm(1500))])))
    for k in range(1, 5):
        import random
        rnd = random.Random(k); l = p["tiefe"]; h = mm(1200)
        top = [(x, h + rnd.uniform(-1, 1)) for x in frange(0, l, 2.5)] + [(l, h)]
        t.append(Teil(f"Hecke {k}", Polygon([(0, 0), (l, 0)] + top[::-1]).buffer(0), [], [list(Point(rnd.uniform(1, l - 1), rnd.uniform(1, h - 2)).buffer(0.8, 8).exterior.coords) for _ in range(40)]))
        t.append(Teil(f"Hecke {k} Fuss", box(0, 0, l, 4)))
    t += gebaeude("Rezeption", mm(8000), mm(6000), mm(3000), 30, "bretter", "ziegel",
                  reihe(mm(8000), 2, mm(1500), mm(900), mm(1200), cols=2, rows=2), [oeffnung(mm(3000), 0, mm(1100), mm(2100), "tuer")],
                  [oeffnung(mm(3000), mm(900), mm(1200), mm(1200), cols=2, rows=2)], [], ueberstand=3)
    t += gebaeude("Sanitaergebaeude", mm(12000), mm(6000), mm(3000), 20, "putz", "ziegel",
                  reihe(mm(12000), 5, mm(1000), mm(2000), mm(600), cols=2, rows=1), reihe(mm(12000), 5, mm(1000), mm(2000), mm(600), cols=2, rows=1),
                  [oeffnung(mm(3000), 0, mm(1100), mm(2100), "tuer")], [oeffnung(mm(3000), 0, mm(1100), mm(2100), "tuer")], ueberstand=2)
    return t

def lay_campingplatz(t):
    p = CP; L, B, H, fr = p["L"], p["B"], p["H"], p["frei"]; P_, D = p["parz"], p["tiefe"]
    for k in range(1, 5):
        x = (k - 1) * P_
        for q in finde(t, f"Hecke {k}"): setze(q, lambda a, b, x=x: (x + T / 2, a, T + b), (1, 0, 0))
        for q in finde(t, f"Hecke {k} Fuss"): setze(q, lambda a, b, x=x: (x - 2 + b, a, 0.0), (0, 0, 1))
    pf = ww_pfad()
    for k, (x0, y0, rich) in enumerate(((20.0, 30.0, 0), (P_ + 15, 40.0, 0)), 1):
        zb = fr
        for nm, y in (("Seite A", y0), ("Seite B", y0 + B)):
            sg = -1 if nm.endswith("A") else 1
            for q in finde(t, f"Wohnwagen {k} - {nm}"): setze(q, lambda a, b, x0=x0, y=y: (x0 + a, y, zb + b), (0, sg, 0))
        for q in finde(t, f"Wohnwagen {k} - Boden"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + T + a, y0 + T + b, zb), (0, 0, 1))
        s = 0.0
        for i in range(len(pf) - 1):
            (u0, w0), (u1, w1) = pf[i], pf[i + 1]
            du, dw = u1 - u0, w1 - w0; ln = math.hypot(du, dw); nu, nw = dw / ln, -du / ln     # Normale nach aussen
            f = flaeche3d(f"Wohnwagen {k} - Huelle 3D {i}", [(x0 + u0, y0 + T, zb + w0), (x0 + u1, y0 + T, zb + w1), (x0 + u1, y0 + B - T, zb + w1), (x0 + u0, y0 + B - T, zb + w0)])
            f.nur3d = True; t.append(f)
        for j, y, sg in ((1, y0 - 0.3 - T, -1), (2, y0 + B + 0.3 + T, 1)):
            for q in finde(t, f"Wohnwagen {k} - Rad {j}"): setze(q, lambda a, b, x0=x0, y=y: (x0 + L / 2 + 3 + a, y, 4.0 + b), (0, sg, 0))
        for q in finde(t, f"Wohnwagen {k} - Deichsel"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 - a, y0 + b, zb - T), (0, 0, 1))
    zl, zb_, zh = mm(2500), mm(2000), mm(1500)
    for k, (x0, y0) in enumerate(((2 * P_ + 15, 20.0), (2 * P_ + 50, 25.0), (2 * P_ + 25, 55.0)), 1):
        A, Bp, C = (x0, y0, 0.0), (x0 + zl, y0, 0.0), (x0 + zl, y0 + zb_ / 2, zh)
        D_, E_, F_ = (x0, y0 + zb_ / 2, zh), (x0 + zl, y0 + zb_, 0.0), (x0, y0 + zb_, 0.0)
        t.append(flaeche3d(f"Zelt {k} - Dach 1", [A, Bp, C, D_], "bretter"))
        t.append(flaeche3d(f"Zelt {k} - Dach 2", [E_, F_, D_, C], "bretter"))
        for q in finde(t, f"Zelt {k} - Giebel vorn"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + 0.8, y0 + a, b), (-1, 0, 0))
        for q in finde(t, f"Zelt {k} - Giebel hinten"): setze(q, lambda a, b, x0=x0, y0=y0: (x0 + zl - 0.8, y0 + zb_ - a, b), (1, 0, 0))
    platziere(gruppe(t, "Rezeption"), -mm(8000) - 20, 0, 0)
    platziere(gruppe(t, "Sanitaergebaeude"), 3 * P_ + 20, 0, 0)

# ---------- Verfahrbare Krane: Fahrwerk (28BYJ-48, GT2-Omega-Antrieb), Drehwerk ----------
# Fahrwerk-Koordinaten: Fahrt in +x, Schienen bei y = -R (Seite A, Antrieb) und y = +R, z = 0 Unterkante Schiene
FW = dict(lf=56.0, xw=22.0, rad=10.0, rb=4.0, s_om=11.0, rp=6.37, ri=5.0)

def fw_hoehen():
    hr = T; ta = TA()
    zw = hr + FW["rad"] / 2                     # Radachse
    zb = hr + 7.0                               # Mitte des fest gespannten Riemens
    zf = zb + 28.0                              # Unterkante Fussplatte
    return dict(hr=hr, zw=zw, zb=zb, zf=zf, top=zf + ta, zi=zb + 0.7 + FW["ri"], zp=zb + 15.0)

MF105 = dict(d=5.0, D=10.0, B=4.0, bund_D=11.2, bund_B=0.6, bez="MF105ZZ")   # Kugellager mit Bund (Bund = Spurkranz)

def fahrwerk(name, R, mf105=False):
    p = FW; h = fw_hoehen(); ta = TA(); t = []; lf = p["lf"]
    hl = h["zf"] - (h["hr"] + 1.5)
    for s in ("A", "B"):
        t.append(trag(Teil(f"{name} - Laengstraeger {s}", box(0, 0, lf, hl), [], [[(2, hl - 2), (lf - 2, hl - 2)]])))
        yb = 2.5 + ta + (14.0 + ta if s == "A" else 0.0) + 1.0
        t.append(trag(Teil(f"{name} - Fussplatte {s}", box(0, 0, lf, yb))))
    # Antriebsplatte (Ebene x-z): Ritzel oben, zwei Umlenkrollen (623ZZ) unten -> Omega-Umschlingung
    z0 = h["zb"] + 2.0; hp = h["zf"] - z0
    mo = SBU["motor"]; zk = h["zp"] + mo["versatz"] - z0; xc = lf / 2
    hol = [Point(xc, h["zp"] - z0).buffer(mo["bund"] / 2 + 0.3, 40)] + [Point(xc + s * mo["lochabstand"] / 2, zk).buffer(mo["loch"] / 2, 24) for s in (-1, 1)]
    g = unary_union([box(0, 0, lf, hp), box(xc - p["s_om"] - 5, h["zi"] - z0 - 5, xc + p["s_om"] + 5, 0.01)])
    ap = trag(Teil(f"{name} - Antriebsplatte", g, hol)); ap.keine_zinken = True     # stumpf unter die Fussplatte geleimt
    t.append(ap)
    for s in (1, 2):
        n = max(2, int(round((h["zb"] + 2.0) / T)))
        for j in range(1, n + 1):
            t.append(Teil(f"{name} - Riemenhalter {s}.{j}", box(0, 0, 10, 10), [box(2, 1.5, 8, 2.9)] if j == n - 1 else []))
    for j in range(1, max(2, int(round(6.0 / T))) + 1):
        t.append(Teil(f"{name} - Sensorblock {j}", box(0, 0, 8, 8), [box(2.5, 2.0, 5.5, 6.0)] if j == max(2, int(round(6.0 / T))) else []))
    if not mf105:                                   # MF105ZZ: der Bund ersetzt die Spurscheibe
        for j in range(1, 5): t.append(Teil(f"{name} - Spurscheibe {j}", Point(0, 0).buffer(6.5, 32), [Point(0, 0).buffer(1.6, 16)]))
    return t

def lay_fahrwerk(t, name, R, x0, y0, z0, rich, pos, bahn, xs=34.0, mf105=False):
    """pos = Lage des Fahrwerks auf der Bahn (x), bahn = Laenge der Bahn (Riemenhalter an den Enden)."""
    p = FW; h = fw_hoehen(); ta = TA(); lf = p["lf"]
    P, V = _tf(x0, y0, z0, rich)
    xa = pos - lf / 2
    ylA = -R - 2.5                    # Innenseite Laengstraeger A (aussen am Rad), Rad liegt innen davon
    for s, yo, sg in (("A", -R - 2.5, -1), ("B", R + 2.5, 1)):
        for q in finde(t, f"{name} - Laengstraeger {s}"):
            setze(q, lambda a, b, yo=yo, sg=sg: P(xa + a, yo + sg * ta, h["hr"] + 1.5 + b), V(0, sg, 0))
    yd = -R + 11.0                    # Antriebsplatte (Aussenflaeche zum Riemen hin)
    for q in finde(t, f"{name} - Antriebsplatte"): setze(q, lambda a, b: P(xa + a, yd, h["zb"] + 2.0 + b), V(0, -1, 0))
    for s in ("A", "B"):
        sg = -1 if s == "A" else 1
        for q in finde(t, f"{name} - Fussplatte {s}"):
            if s == "A": setze(q, lambda a, b: P(xa + a, -R - 2.5 - ta + b, h["zf"]), V(0, 0, 1))
            else: setze(q, lambda a, b: P(xa + a, R + 2.5 + ta - b, h["zf"]), V(0, 0, 1))
    # Raeder (623ZZ) innen an den Laengstraegern, Spurscheibe dahinter
    k = 0
    for s, sg in (("A", -1), ("B", 1)):
        for xw in (-p["xw"], p["xw"]):
            k += 1; y1 = sg * (R + 2.5); y2 = sg * (R - 1.5)
            if mf105:
                m = MF105
                t += drehteile.stab3d(f"{name} - Laufrad MF105ZZ {k}", P(pos + xw, y1, h["zw"]), P(pos + xw, y2 + sg * m["bund_B"], h["zw"]), m["D"] / 2)
                t += drehteile.stab3d(f"{name} - Laufrad MF105ZZ {k} Bund", P(pos + xw, y2 + sg * m["bund_B"], h["zw"]), P(pos + xw, y2, h["zw"]), m["bund_D"] / 2)
                continue
            t += drehteile.stab3d(f"{name} - Laufrad 623ZZ {k}", P(pos + xw, y1, h["zw"]), P(pos + xw, y2, h["zw"]), p["rad"] / 2)
            for q in finde(t, f"{name} - Spurscheibe {k}"):
                setze(q, lambda a, b, xw=xw, y2=y2, sg=sg: P(pos + xw + a, y2, h["zw"] + b), V(0, sg, 0))
    # Antrieb: Motor nach innen, Ritzel und Umlenkrollen zwischen Antriebsplatte und Laengstraeger A
    mo = SBU["motor"]
    t += drehteile.stab3d(f"{name} - Schrittmotor 28BYJ-48", P(pos, yd + ta, h["zp"] + mo["versatz"]), P(pos, yd + ta + mo["laenge"], h["zp"] + mo["versatz"]), mo["koerper"] / 2)
    t += drehteile.stab3d(f"{name} - Riemenscheibe GT2 20Z", P(pos, yd - 0.5, h["zp"]), P(pos, yd - 7.5, h["zp"]), p["rp"] + 0.4)
    for s in (-1, 1):
        t += drehteile.stab3d(f"{name} - Umlenkrolle 623ZZ {2 + s}", P(pos + s * p["s_om"], yd - 1.0, h["zi"]), P(pos + s * p["s_om"], yd - 5.0, h["zi"]), p["ri"])
    yr = yd - 4.0; n = max(2, int(round((h["zb"] + 2.0) / T)))
    for s, xr in ((1, 0.0), (2, bahn - 10.0)):
        for j in range(1, n + 1):
            for q in finde(t, f"{name} - Riemenhalter {s}.{j}"):
                setze(q, lambda a, b, xr=xr, j=j: P(xr + a, yr - 4 + b, (j - 1) * T), V(0, 0, 1))
    for seg in ((10.0, pos - p["s_om"] - p["ri"]), (pos + p["s_om"] + p["ri"], bahn - 10.0)):
        a0, a1 = sorted(seg)
        if a1 - a0 > 1:
            c0, c1 = P(a0, yr - 3, h["zb"] - 0.7), P(a1, yr + 3, h["zb"] + 0.7)
            t += quader3d(f"{name} - Zahnriemen {int(a0)}", min(c0[0], c1[0]), min(c0[1], c1[1]), c0[2], abs(c1[0] - c0[0]), abs(c1[1] - c0[1]), 1.4, "metall")
    n = max(2, int(round(6.0 / T)))
    for j in range(1, n + 1):
        for q in finde(t, f"{name} - Sensorblock {j}"): setze(q, lambda a, b, j=j: P(xs + a, yd + 2 + b, (j - 1) * T), V(0, 0, 1))

def ach_fahrwerk(t, name, R, x0, y0, z0, rich, pos, mf105=False):
    p = FW; h = fw_hoehen(); ta = TA(); P, V = _tf(x0, y0, z0, rich)
    for s, sg in (("A", -1), ("B", 1)):
        for xw in (-p["xw"], p["xw"]):
            if mf105: drehteile.achse(t, f"{name} Radschraube M5", P(pos + xw, sg * (R + 2.5 + ta + 0.5), h["zw"]), V(0, -sg, 0), ta + 5.5, 5.0, melden=False)
            else: drehteile.achse(t, f"{name} Radschraube M3", P(pos + xw, sg * (R + 2.5 + ta + 0.5), h["zw"]), V(0, -sg, 0), ta + 9.0, 3.0, melden=False)
    yd = -R + 11.0
    for s in (-1, 1):
        drehteile.achse(t, f"{name} Umlenkrolle M3", P(pos + s * p["s_om"], yd + ta + 0.5, h["zi"]), V(0, -1, 0), ta + 7.0, 3.0, melden=False)

# ---------- Lastaufnahme: Elektro-Haftmagnet 20 x 15 mm (5 V), wahlweise in einem Greifer ----------
LAST = dict(rm=10.0, hm=15.0, ra=11.5, gy=11.5)        # Magnet-Radius/-Hoehe, Ring aussen, Greifer-Seitenabstand innen

def last_teile(name, art):
    """art = "magnet" (Lasthebemagnet) oder "greifer" (Kohlengreifer mit Magnet innen)."""
    p = LAST; t = []; n = math.ceil(p["hm"] / T)
    if art == "greifer":
        g = Polygon([(-7, 22), (7, 22), (13.5, 10), (14, 5), (12, 0), (-12, 0), (-14, 5), (-13.5, 10)])
        for k in (1, 2): t.append(Teil(f"{name} - Greifer Schale {k}", g, [], [[(0, 1), (0, 21)], [(-12, 1), (12, 1)]]))
        t.append(Teil(f"{name} - Greifer Joch", box(-7, -p["gy"] - T, 7, p["gy"] + T), [Point(0, 0).buffer(0.8, 12)]))
    else:
        t.append(Teil(f"{name} - Lastmagnet Deckel", Point(0, 0).buffer(p["ra"], 48), [Point(s_ * 1.5, 0).buffer(0.6, 12) for s_ in (-1, 1)]))
    for j in range(1, n + 1):
        t.append(Teil(f"{name} - Lastmagnet Ring {j}", Point(0, 0).buffer(p["ra"] if art != "greifer" else 11.0, 48),
                      [Point(0, 0).buffer(p["rm"] + 0.2, 48)]))
    return t

def lay_last(t, name, P, V, cx, cy, ztop):
    """Lastaufnahme unter dem Haken: P/V = lokales Kransystem -> Welt, (cx, cy) Seilachse, ztop = Oberkante."""
    p = LAST; n = math.ceil(p["hm"] / T)
    schale = finde(t, f"{name} - Greifer Schale 1")
    if schale:
        zb = ztop - T - 22.0
        for q in finde(t, f"{name} - Greifer Joch"): setze(q, lambda a, b: P(cx + a, cy + b, ztop - T), V(0, 0, 1))
        for k, sg in ((1, -1), (2, 1)):
            for q in finde(t, f"{name} - Greifer Schale {k}"):
                setze(q, lambda a, b, sg=sg: P(cx + a, cy + sg * (p["gy"] + T), zb + b), V(0, sg, 0))
    else:
        zb = ztop - T - n * T
        for q in finde(t, f"{name} - Lastmagnet Deckel"): setze(q, lambda a, b: P(cx + a, cy + b, ztop - T), V(0, 0, 1))
    if not schale and not finde(t, f"{name} - Lastmagnet Deckel"): return
    for j in range(1, n + 1):
        for q in finde(t, f"{name} - Lastmagnet Ring {j}"): setze(q, lambda a, b, j=j: P(cx + a, cy + b, zb + (j - 1) * T), V(0, 0, 1))
    t += drehteile.stab3d(f"{name} - Elektromagnet 20x15", P(cx, cy, zb + 0.2), P(cx, cy, zb + 0.2 + p["hm"]), p["rm"])

def drehwerk(name, last=None):
    """Drehwerk auf einem Kasten: unter dem Deck Zahnraeder + SG90, oben Drehbuehne, Kranhaus mit Winde (FS90R), Ausleger."""
    t = []; ta = TA(); L, b = 120.0, 8.0
    t.append(Teil(f"{name} - Anlaufscheibe", Point(0, 0).buffer(5, 32)))
    t.append(Teil(f"{name} - Drehbuehne", box(-30, -15, 22, 15), [], [[(x, -14), (x, 14)] for x in frange(-28, 20, 3)]))
    t += gebaeude(f"{name} Kranhaus", 34, 28, 26, 0, "blech", "blech",
                  [oeffnung(17, 12, 14, 8, cols=2, rows=1)], [oeffnung(9, 0, 6, 14, "tuer")], [oeffnung(14, 12, 10, 8, cols=2, rows=1)], [],
                  ueberstand=1.0, boden=False)
    for k in (1, 2):
        s = lattice_strip(f"{name} - Gurt {k}", L + b, b, tab=False)
        s.outer = affinity.translate(s.outer, 0, -b); s.holes = [affinity.translate(h_, 0, -b) for h_ in s.holes]
        a = math.radians(35); k_ = math.cos(a) / math.sin(a); R_ = 1e3
        hp = Polygon([(-R_, R_ * k_), (R_, -R_ * k_), (R_, 5 * R_), (-R_, 5 * R_)])
        s.outer = s.outer.intersection(hp); s.holes = [h_.intersection(hp) for h_ in s.holes if not h_.intersection(hp).is_empty]
        t.append(s)
    for j in range(1, 4): t.append(Teil(f"{name} - Steg {j}", box(-(5 - T) + 0.05, -b / 2 + 1.5, 5 - T - 0.05, b / 2 - 1.5)))
    t.append(seilscheibe(f"{name} - Seilrolle", 7.0))
    t.append(Teil(f"{name} - Haken", unary_union([box(-3, 0, 3, 6), Polygon([(-1, 0), (1, 0), (0.6, -3)])]), [Point(0, 4).buffer(0.6, 12)]))
    for j in range(1, max(2, int(round(4.0 / T))) + 1): t.append(Teil(f"{name} - Windensockel {j}", box(0, 0, 16, 14)))
    for nm, r in (("Bordscheibe 1", 9.0), ("Trommel", 5.0), ("Bordscheibe 2", 9.0)):
        t.append(Teil(f"{name} - Seiltrommel {nm}", Point(0, 0).buffer(r, 48), [Point(0, 0).buffer(1.1, 12)]))
    t.append(trag(zahnrad(f"{name} - Drehkranz", 24, 1.0, 4.0)))
    sr = zahnrad(f"{name} - Servorad", 24, 1.0, 2.2); sr.outer = affinity.rotate(sr.outer, 7.5, origin=(0, 0))
    sr.engrave.append(list(box(-1.2, -9, 1.2, 9).exterior.coords)); t.append(trag(sr))
    cut = box(-6.3, 24 - 5.9, 6.3, 24 - 5.9 + 23.0)
    mh = [Point(0, 24 - 5.9 + 11.4 + s * 13.9).buffer(1.0, 12) for s in (-1, 1)]
    t.append(trag(Teil(f"{name} - Servoplatte", box(-19.5, -14, 19.5, 46), [cut] + mh)))
    if last: t += last_teile(name, last)
    return t

def dw_hoehen(z0):
    ta = TA(); zg = z0 - ta - 1.0 - ta; zsp = zg - 9.0 - ta
    return dict(zg=zg, zsp=zsp, kasten=36.0)

def lay_drehwerk(t, name, xc, yc, z0, rot=0.0):
    """z0 = Oberkante Deck (Kasten), Drehachse bei (xc, yc); rot = Stellung des Auslegers (Grad)."""
    ta = TA(); hh = dw_hoehen(z0)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = lambda x, y, z: (xc + x * c - y * s, yc + x * s + y * c, z)
    Rv = lambda x, y, z: (x * c - y * s, x * s + y * c, z)
    for q in finde(t, f"{name} - Anlaufscheibe"): setze(q, lambda a, b: R(a, b, z0), (0, 0, 1))
    zd = z0 + T
    for q in finde(t, f"{name} - Drehbuehne"): setze(q, lambda a, b: R(a, b, zd), (0, 0, 1))
    for q in gruppe(t, f"{name} Kranhaus"):
        if q.pose:
            f0 = q.pose; q.pose = (lambda f0: lambda a, b: (lambda P_: R(P_[0] - 28, P_[1] - 14, P_[2] + zd + T))(f0(a, b)))(f0)
            if q.aussen: q.aussen = Rv(*q.aussen)
    a = math.radians(35); dx, dz = math.cos(a), math.sin(a); px, pz = -math.sin(a), math.cos(a); xr, zr = 13.0, zd + T
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"{name} - Gurt {k}"):
            setze(q, lambda u, w, sg=sg: R(xr + w * dx + u * px, sg * 5.0, zr + w * dz + u * pz), Rv(0, sg, 0))
    for j, cc in ((1, 35.0), (2, 70.0), (3, 100.0)):
        for q in finde(t, f"{name} - Steg {j}"):
            setze(q, lambda u, v, cc=cc: R(xr + cc * dx + v * px, u, zr + cc * dz + v * pz), Rv(dx, 0, dz))
    ct = 115.0; xt, zt = xr + ct * dx, zr + ct * dz
    for q in finde(t, f"{name} - Seilrolle"): setze(q, lambda u, v: R(xt + u, T / 2, zt + v), Rv(0, 1, 0))
    for q in finde(t, f"{name} - Haken"): setze(q, lambda u, v: R(xt + 3.5 + u, T / 2, zt - 50 + v), Rv(0, 1, 0))
    t.append(seil(f"{name} Hubseil 1", R(xt + 3.5, 0, zt - 46), R(xt + 3.5, 0, zt)))
    lay_last(t, name, R, Rv, xt + 3.5, 0.0, zt - 53.0)
    t.append(seil(f"{name} Hubseil 2", R(xt - 3.5 * dz, 0, zt + 3.5 * dx), R(xr + 3, 0, zr + 4)))
    n = max(2, int(round(4.0 / T)))
    for j in range(1, n + 1):
        for q in finde(t, f"{name} - Windensockel {j}"): setze(q, lambda u, v, j=j: R(-26 + u, -7 + v, zd + T + (j - 1) * T), (0, 0, 1))
    zw = zd + T + n * T + 6.2
    t += quader3d(f"{name} - Servo FS90R", *R(-26, -6.2, 0)[:2], zd + T + n * T, 22.7, 12.4, 12.4, "fenster") if abs(rot) < 1 else []
    for i, nm in enumerate(("Bordscheibe 1", "Trommel", "Bordscheibe 2")):
        for q in finde(t, f"{name} - Seiltrommel {nm}"): setze(q, lambda u, v, i=i: R(-8 + i * T, u, zw + v), Rv(1, 0, 0))
    t.append(seil(f"{name} Hubseil 3", R(-8 + T, 0, zw + 5), R(xr + 3, 0, zr + 4)))
    for q in finde(t, f"{name} - Drehkranz"): setze(q, lambda a, b: (xc + a, yc + b, hh["zg"]), (0, 0, 1))
    for q in finde(t, f"{name} - Servorad"): setze(q, lambda a, b: (xc + a, yc + 24 + b, hh["zg"]), (0, 0, 1))
    for q in finde(t, f"{name} - Servoplatte"): setze(q, lambda a, b: (xc + a, yc + b, hh["zsp"]), (0, 0, 1))
    t += quader3d(f"{name} - Servo SG90", xc - 6.2, yc + 24 - 5.9, hh["zsp"] + ta - 15.9, 12.4, 22.8, 22.7, "fenster")

def ach_drehwerk(t, name, xc, yc, z0):
    hh = dw_hoehen(z0); zb = z0 - hh["kasten"] - 0.5
    drehteile.achse(t, f"{name} Rohr", (xc, yc, zb), (0, 0, 1), z0 + 2 * T + 3 - zb, 4.0, fest=(f"{name} - Drehbuehne", f"{name} - Drehkranz"))

# ---------- Portaldrehkran ----------
PDK = dict(R=54.0, bahn=320.0, z0=106.0, lw=21.0, pos=150.0, drehung=30.0)

def pdk_W():
    return 2 * (19.5 + T)

def portal_kasten(pre, Sp, Hf, hk, lw, W):
    """Zwei Portalrahmen (Ebene y-z), Deck und Kastenboden; Rahmen Sp breit, Hf hoch, Kasten hk."""
    t = []; ta = TA()
    for k in (1, 2):
        g = box(0, 0, Sp, Hf).difference(box(lw, -1, Sp - lw, Hf - hk))
        g = g.difference(unary_union([box(4, y, lw - 4, y + 12) for y in frange(6, Hf - hk - 14, 18)] + [box(Sp - lw + 4, y, Sp - 4, y + 12) for y in frange(6, Hf - hk - 14, 18)]))
        t.append(Teil(f"{pre}Portal - Rahmen {k}", g, [], [[(lw, Hf - hk + 3), (Sp - lw, Hf - hk + 3)]]))
    t.append(trag(Teil(f"{pre}Portal - Deck", box(-W / 2 - T, -Sp / 2, W / 2 + T, Sp / 2), [], [[(x, -Sp / 2 + 2), (x, Sp / 2 - 2)] for x in frange(-W / 2 + 2, W / 2, 3)])))
    t.append(Teil(f"{pre}Portal - Kastenboden", box(-W / 2 + T, -Sp / 2 + 2, W / 2 - T, Sp / 2 - 2)))
    return t

def lay_portal_kasten(t, pre, Sp, W, xc, yc, zfuss, z0, hk):
    ta = TA()
    for k, x, sx in ((1, xc - W / 2, -1), (2, xc + W / 2, 1)):
        for q in finde(t, f"{pre}Portal - Rahmen {k}"): setze(q, lambda a, b, x=x: (x, yc - Sp / 2 + a, zfuss + b), (sx, 0, 0))
    for q in finde(t, f"{pre}Portal - Deck"): setze(q, lambda a, b: (xc + a, yc + b, z0 - ta), (0, 0, 1))
    for q in finde(t, f"{pre}Portal - Kastenboden"): setze(q, lambda a, b: (xc + a, yc + b, z0 - hk), (0, 0, 1))

def portaldrehkran(p=None, pre="", last=None):
    p = p or PDK; R, z0 = p["R"], p["z0"]; ta = TA(); t = []; h = fw_hoehen()
    for s in (1, 2): t.append(Teil(f"{pre}Kranschiene {s}", box(0, 0, p["bahn"], 4.0), [], [[(x, 0.6), (x, 3.4)] for x in frange(5, p["bahn"] - 2, 6)]))
    t += fahrwerk(f"{pre}Fahrwerk", R)
    Sp = 2 * (R + 2.5 + ta); Hf = z0 - ta - h["top"]; hk = dw_hoehen(z0)["kasten"]
    t += portal_kasten(pre, Sp, Hf, hk, p["lw"], pdk_W())
    t += drehwerk(f"{pre}Drehwerk", last)
    return t

def lay_portaldrehkran(t, p=None, pre="", x0=0.0, y0=0.0, zg=0.0, gleis=True):
    """x0, y0, zg = Anfang der Kranbahn (Mitte zwischen den Schienen) und Hoehe des Untergrunds."""
    p = p or PDK; R, W, z0, pos = p["R"], pdk_W(), p["z0"], p["pos"]; ta = TA(); h = fw_hoehen(); hk = dw_hoehen(z0)["kasten"]
    for s, y in ((1, -R - 2.5), (2, R - 1.5)):
        for q in finde(t, f"{pre}Kranschiene {s}"): setze(q, lambda a, b, y=y: (x0 + a, y0 + y + b, zg), (0, 0, 1))
    lay_fahrwerk(t, f"{pre}Fahrwerk", R, x0, y0, zg, 0, pos, p["bahn"])
    Sp = 2 * (R + 2.5 + ta)
    lay_portal_kasten(t, pre, Sp, W, x0 + pos, y0, zg + h["top"], zg + z0, hk)
    lay_drehwerk(t, f"{pre}Drehwerk", x0 + pos, y0, zg + z0, p["drehung"])
    if gleis: gleis3d(t, f"{pre}Gleis unter dem Portal", [(x0 - 30, y0, 0, 1), (x0 + p["bahn"] + 30, y0, 0, 1)], z=BS["so"] + zg)

def ach_portaldrehkran(t, p=None, pre="", x0=0.0, y0=0.0, zg=0.0):
    p = p or PDK
    ach_fahrwerk(t, f"{pre}Fahrwerk", p["R"], x0, y0, zg, 0, p["pos"])
    ach_drehwerk(t, f"{pre}Drehwerk", x0 + p["pos"], y0, zg + p["z0"])

# ---------- Brueckenkran mit Drehkatze ----------
BK = dict(R=62.0, bahn=320.0, hb=72.0, Rk=18.0, pos=140.0, katze=-12.0, drehung=-40.0)

def bk_hoehen():
    p = BK; h = fw_hoehen(); ta = TA()
    zbr = p["hb"] + ta                     # Oberkante Kranbahngurt = Unterkante Kranschiene (Fahrwerk z = 0)
    zbt = zbr + h["top"]                   # Oberkante Fussplatten der Bruecke
    zk = zbt + 16.0                        # Oberkante Brueckentraeger = Unterkante Katzschiene
    zkt = zk + h["top"]                    # Oberkante Katzfahrwerk
    z0 = zkt + dw_hoehen(0)["kasten"]      # Oberkante Katzdeck
    return dict(zbr=zbr, zbt=zbt, zk=zk, zkt=zkt, z0=z0)

def brueckenkran():
    p = BK; R, Rk, hb = p["R"], p["Rk"], p["hb"]; ta = TA(); t = []
    for s in (1, 2):
        t.append(blechtraeger(f"Kranbahn {s} - Traeger", p["bahn"], 12.0))
        t.append(trag(Teil(f"Kranbahn {s} - Gurt", box(0, 0, p["bahn"], 28.0 if s == 1 else 12.0))))
        t.append(Teil(f"Kranbahn {s} - Schiene", box(0, 0, p["bahn"], 4.0)))
        for j in range(1, 4):
            t.append(lattice_strip(f"Kranbahn {s} - Stuetze {j}", hb - T, 10.0, tab=False))
            t.append(Teil(f"Kranbahn {s} - Fuss {j}", box(0, 0, 16, 16)))
    t += fahrwerk("Brueckenfahrwerk", R)
    Sb = 2 * (R + 2.5 + ta)
    for k in (1, 2):
        t.append(blechtraeger(f"Bruecke - Traeger {k}", Sb, 16.0))
        t.append(Teil(f"Bruecke - Katzschiene {k}", box(0, 0, Sb - 4, 4.0)))
        t.append(Teil(f"Bruecke - Endplatte {k}", box(0, 0, 2 * Rk - T, 32.0)))
    for k in (1, 2): t.append(Teil(f"Bruecke - Querverband {k}", box(0, 0, 2 * Rk - T, 16.0 - 0.2)))
    t += fahrwerk("Katzfahrwerk", Rk)
    W = 19.5 + T
    t.append(trag(Teil("Katze - Deck", box(-W, -16, W, 48))))
    t.append(Teil("Katze - Kastenboden", box(-W, -16, W, 48)))
    hw = dw_hoehen(0)["kasten"] - T - ta
    for k in (1, 2): t.append(Teil(f"Katze - Kastenwand {k}", box(0, 0, 64, hw), [], [[(2, hw - 2), (62, hw - 2)]]))
    t += drehwerk("Katzdrehwerk")
    return t

def lay_brueckenkran(t):
    p = BK; R, Rk, hb, pos = p["R"], p["Rk"], p["hb"], p["pos"]; ta = TA(); h = fw_hoehen(); bh = bk_hoehen()
    for s, sg in ((1, -1), (2, 1)):
        y = sg * R
        y0g = -R - 6 if s == 1 else R - 6
        for q in finde(t, f"Kranbahn {s} - Gurt"): setze(q, lambda a, b, y0g=y0g: (a, y0g + b, hb), (0, 0, 1))
        for q in finde(t, f"Kranbahn {s} - Traeger"):
            if not getattr(q, "_kurz", False): q.outer = q.outer.intersection(box(-1e3, -1e3, 1e4, 12.0)); q._kurz = True
            setze(q, lambda a, b, y=y: (a, y + T / 2, hb - 12 + b), (0, 1, 0))
        yrs = -R - 2.5 if s == 1 else R - 1.5
        for q in finde(t, f"Kranbahn {s} - Schiene"): setze(q, lambda a, b, yrs=yrs: (a, yrs + b, hb + ta), (0, 0, 1))
        for j, x in ((1, 20.0), (2, p["bahn"] / 2), (3, p["bahn"] - 20)):
            for q in finde(t, f"Kranbahn {s} - Stuetze {j}"): setze(q, lambda a, b, x=x, y=y: (x + a, y + T / 2 + T, T + b), (0, 1, 0))
            for q in finde(t, f"Kranbahn {s} - Fuss {j}"): setze(q, lambda a, b, x=x, y=y: (x - 8 + a, y - 8 + b, 0.0), (0, 0, 1))
    lay_fahrwerk(t, "Brueckenfahrwerk", R, 0.0, 0.0, bh["zbr"], 0, pos, p["bahn"])
    Sb = 2 * (R + 2.5 + ta)
    for k, sx in ((1, 1), (2, -1)):
        xg = pos + sx * (Rk + T / 2)
        for q in finde(t, f"Bruecke - Traeger {k}"):
            if not getattr(q, "_kurz", False): q.outer = q.outer.intersection(box(-1e3, -1e3, 1e4, 16.0)); q._kurz = True
            setze(q, lambda a, b, xg=xg: (xg, -Sb / 2 + a, bh["zbt"] + b), (sx, 0, 0))
        xr0 = pos + Rk - 1.5 if sx > 0 else pos - Rk - 2.5
        for q in finde(t, f"Bruecke - Katzschiene {k}"): setze(q, lambda a, b, xr0=xr0: (xr0 + b, -Sb / 2 + 2 + a, bh["zk"]), (0, 0, 1))
    xi = pos - Rk + T / 2
    for k, y0e in ((1, -Sb / 2 + 2), (2, Sb / 2 - 34)):
        for q in finde(t, f"Bruecke - Endplatte {k}"): setze(q, lambda a, b, y0e=y0e: (xi + a, y0e + b, bh["zk"] - T), (0, 0, 1))
    for k, yq in ((1, -R + 40), (2, R - 40)):
        for q in finde(t, f"Bruecke - Querverband {k}"): setze(q, lambda a, b, yq=yq: (xi + a, yq, bh["zbt"] + b), (0, 1, 0))
    yk = p["katze"]; ya = -Sb / 2 + 10; bahn_k = Sb - 20
    lay_fahrwerk(t, "Katzfahrwerk", Rk, pos, ya, bh["zk"], 90, yk - ya, bahn_k, xs=12.0)
    z0 = bh["z0"]; W = 19.5 + T
    for q in finde(t, "Katze - Deck"): setze(q, lambda a, b: (pos + a, yk + b, z0 - ta), (0, 0, 1))
    for q in finde(t, "Katze - Kastenboden"): setze(q, lambda a, b: (pos + a, yk + b, bh["zkt"]), (0, 0, 1))
    for k, sx in ((1, -1), (2, 1)):
        for q in finde(t, f"Katze - Kastenwand {k}"): setze(q, lambda a, b, sx=sx: (pos + sx * W, yk - 16 + a, bh["zkt"] + T + b), (sx, 0, 0))
    lay_drehwerk(t, "Katzdrehwerk", pos, yk, z0, p["drehung"])

def ach_brueckenkran(t):
    p = BK; ta = TA(); bh = bk_hoehen(); Sb = 2 * (p["R"] + 2.5 + ta); ya = -Sb / 2 + 10
    ach_fahrwerk(t, "Brueckenfahrwerk", p["R"], 0.0, 0.0, bh["zbr"], 0, p["pos"])
    ach_fahrwerk(t, "Katzfahrwerk", p["Rk"], p["pos"], ya, bh["zk"], 90, p["katze"] - ya)
    ach_drehwerk(t, "Katzdrehwerk", p["pos"], p["katze"], bh["z0"])

# ---------- Schaufelradbagger (Tagebau), fahrbar, Akku, WLAN-Steuerung mit ESP32 ----------
SRB = dict(Ri=24.0, bw=6.0, lr=92.0, xr=36.0, rr=9.0, z0=38.0, ausleger=130.0, winkel=-12.5, rad=34.0, schaufeln=10,
           band_L=150.0, band_w=12.0, drehung=0.0, bock_h=34.0, band_x=32.0, band_y=36.0, band_z=4.5)
# Ri = Innenseite der Raupen, bw = Radbreite, xr = Radabstand von der Mitte, rr = Radradius (Antrieb N20),
# z0 = Oberkante Unterbau-Deck, ausleger/winkel = Schaufelradausleger, rad = Schaufelradradius
# Materialweg wie beim Vorbild: Schaufeln -> Schurre -> Auslegerband -> Uebergabe an der Drehachse -> Abwurfband.
# bock_h = Hoehe des Ausleger-Drehpunkts ueber der Drehbuehne; band_x/y/z = Umlenktrommel des Abwurfbands
# (unter der Uebergabe, z ueber der Drehbuehne), der N20 sitzt wie bisher an der Kopftrommel am hinteren Ende.

SRB_BS = 12.0                                          # Breite des Schaufelrads (Abstand der Radscheiben aussen)
SRB_PROFIL = [(26, -6), (30, -7.8), (34.5, -7.2), (37.8, -4.2), (39.0, 0.0), (38.6, 3.2), (30, 3.2), (26, 1.5)]   # Schaufel-Seitenwand (radial, tangential)
SRB_RUECKEN = ((28.2, -7.0), (37.3, -4.3))             # Aussenflaeche des Schaufelrueckens
SRB_SCHNEIDE = (34.0, 38.6, 3.2)                       # Schneide: radial von/bis, tangentiale Lage der Vorderkante

def srb_p():
    p = dict(SRB); ta = TA()
    p["yo"] = p["Ri"] + 2 * T + 1.0 + p["bw"]          # Aussenkante Raupe
    p["zg"] = p["z0"] - ta - 1.0 - ta                  # Unterkante Zahnraeder Drehwerk
    p["zsp"] = p["zg"] - 9.0 - ta                      # Unterkante Servoplatte (SG90)
    p["zd"] = p["z0"] + T                              # Unterkante Drehbuehne (Anlaufscheibe darunter)
    p["zo"] = p["zd"] + ta                             # Oberkante Drehbuehne
    a = math.radians(p["winkel"]); p["dir"] = (math.cos(a), math.sin(a)); p["perp"] = (-math.sin(a), math.cos(a))
    p["xa"], p["za"] = 14.0, p["zo"] + p["bock_h"]    # Fusspunkt Schaufelradausleger (Bolzen im Bock)
    p["ys"] = 8.0; p["xs"] = -math.sqrt(24.0 ** 2 - p["ys"] ** 2)   # SG90-Welle (24 mm von der Drehachse)
    return p

def srb_ausleger(p, s, n, y):
    """Punkt im Ausleger: s entlang, n senkrecht (nach oben), y quer -> Welt."""
    dx, dz = p["dir"]; px, pz = p["perp"]
    return (p["xa"] + s * dx + n * px, y, p["za"] + s * dz + n * pz)

def srb_schurre(p):
    """Schurre vom Schaufelrad aufs Auslegerband: oberes und unteres Ende (s, n), Breite, Wandhoehe."""
    L = p["ausleger"]
    return (L - 13.0, 21.0), (L - 37.0, 5.5), 12.0, 5.0

def srb_uebergabe(p):
    """Uebergabeschurre unter dem Auslegerende zum Abwurfband: x-Bereich, y von/bis, z oben/unten (absolut)."""
    zo = p["zo"]
    return (26.0, 38.0), (-6.0, p["band_y"]), (zo + p["bock_h"] - 14.5, zo + p["band_z"] + 5.5), zo + p["bock_h"] - 11.5

def schaufelradbagger():
    p = srb_p(); ta = TA(); t = []; Ri, bw, lr, rr = p["Ri"], p["bw"], p["lr"], p["rr"]
    # Raupen (Attrappe aussen, innen je Seite ein angetriebenes und ein mitlaufendes Rad)
    hk = p["z0"] - ta - 2.0
    for s in ("links", "rechts"):
        rs = unary_union([box(9, 0, lr - 9, 18), Point(9, 9).buffer(9, 32), Point(lr - 9, 9).buffer(9, 32)])
        eng = [[(x, 0.8), (x, 3.0)] for x in frange(4, lr - 4, 3.2)] + [[(x, 15.0), (x, 17.2)] for x in frange(10, lr - 10, 3.2)]
        eng += [list(Point(x, 9).buffer(4.5, 24).exterior.coords) for x in frange(9, lr - 8, (lr - 18) / 4)]
        t.append(Teil(f"Raupe {s} - aussen", rs, [], eng))
        gi = unary_union([rs, box(4, 0, lr - 4, hk)])
        t.append(Teil(f"Raupe {s} - innen", gi, [], eng[:len(eng) // 2]))
        n = max(2, int(round(bw / T)))
        for w in ("Antrieb", "Lauf"):
            for j in range(1, n + 1):
                hl = [Point(0, 0).buffer(1.55, 24).intersection(box(-1.55, -1.55, 1.05, 1.55))] if w == "Antrieb" else [Point(0, 0).buffer(1.65, 24)]
                t.append(Teil(f"Raupe {s} - Rad {w} {j}", Point(0, 0).buffer(rr, 48), hl, [[(x, -rr + 0.6), (x, -rr + 1.6)] for x in ()] ))
        t.append(trag(Teil(f"Raupe {s} - Motorhalter", box(0, 0, 16, 16), [Point(8, 8).buffer(2.0, 20), Point(3.5, 8).buffer(0.9, 12), Point(12.5, 8).buffer(0.9, 12)])))
    for nm in ("vorn", "hinten"):
        t.append(Teil(f"Unterbau - Stirnwand {nm}", box(0, 0, 2 * Ri, hk - T)))
    t.append(Teil("Unterbau - Boden", box(-lr / 2 + 4, -Ri, lr / 2 - 4, Ri)))
    t.append(trag(Teil("Unterbau - Deck", box(-lr / 2, -p["yo"], lr / 2, p["yo"]), [], [[(x, -p["yo"] + 2), (x, p["yo"] - 2)] for x in frange(-lr / 2 + 3, lr / 2 - 2, 4)])))
    cut = box(-23.0 + 5.9, -6.3, 5.9, 6.3)                                    # SG90 laengs, Welle bei (xs, ys)
    cut = affinity.translate(cut, p["xs"], p["ys"])
    mh = [Point(p["xs"] + 5.9 - 11.4 + s * 13.9, p["ys"]).buffer(1.0, 12) for s in (-1, 1)]
    t.append(trag(Teil("Unterbau - Servoplatte", box(-42, -6, 6, 20), [cut] + mh)))
    t.append(trag(zahnrad("Drehwerk - Drehkranz", 24, 1.0, 4.0)))
    sr = zahnrad("Drehwerk - Servorad", 24, 1.0, 2.2)
    g1 = t[-1].outer; best = min(((g1.intersection(affinity.translate(affinity.rotate(sr.outer, w_ * 0.5, origin=(0, 0)), p["xs"], p["ys"])).area, w_ * 0.5) for w_ in range(30)))
    sr.outer = affinity.rotate(sr.outer, best[1], origin=(0, 0)); t.append(trag(sr))       # Zahn in Luecke
    # Oberbau
    t.append(Teil("Oberbau - Anlaufscheibe", Point(0, 0).buffer(6, 32)))
    t.append(trag(Teil("Oberbau - Drehbuehne", box(-62, -24, 42, 24).union(box(-58, 0, 42, 48)), [], [[(x, -23), (x, 47)] for x in frange(-60, 40, 3)])))
    t += gebaeude("Maschinenhaus", 62, 44, 34, 0, "blech", "blech",
                  reihe(62, 4, 7, 22, 6, cols=2, rows=1), reihe(62, 4, 7, 22, 6, cols=2, rows=1),
                  [oeffnung(22, 0, 8, 16, "tuer")], [oeffnung(22, 22, 14, 6, cols=2, rows=1)], ueberstand=1.0, boden=False)
    t.append(Teil("Oberbau - Elektronikboden", box(0, 0, 62 - 2 * T - 0.4, 44 - 2 * T - 0.4), [box(4, 4, 12, 10)]))
    hb = p["bock_h"]
    for k in (1, 2):
        g = box(0, 0, 22, hb + 2).union(Point(11, hb).buffer(6, 32)).intersection(box(0, 0, 22, hb + 6))
        t.append(trag(Teil(f"Ausleger - Bock {k}", g)))
    # Schaufelradausleger: zwei Gitterstaebe, an der Spitze voll (Motor N20 quer durch)
    L, b = p["ausleger"], 12.0
    for k in (1, 2):
        s = lattice_strip(f"Ausleger - Gurt {k}", L, b, tab=False)
        s.outer = unary_union([s.outer, box(-b / 2, L - 22, b / 2, L + 4)])
        s.holes = [h_ for h_ in s.holes if h_.bounds[3] < L - 23]
        if k == 2: s.holes.append(box(-6.1, L - 9 - 5.1, 6.1, L - 9 + 5.1))     # N20 steckt durch
        t.append(s)
    for j in range(1, 5): t.append(Teil(f"Ausleger - Steg {j}", box(-9 + T + 0.05, -b / 2 + 2, 9 - T - 0.05, b / 2 - 2)))
    lb = L - 22 - 16                                                          # Auslegerband von s = 16 (Uebergabe) bis L - 22
    t.append(Teil("Ausleger - Auslegerband", box(0, 0, lb, 18 - 2 * T - 0.4), [], [[(x, 1), (x, 18 - 2 * T - 1.4)] for x in frange(3, lb - 2, 4)]))
    (s1, n1), (s2, n2), bs, hw = srb_schurre(p); ls = math.hypot(s1 - s2, n1 - n2)
    t.append(Teil("Schurre - Boden", box(0, -bs / 2, ls, bs / 2)))
    for k in (1, 2): t.append(Teil(f"Schurre - Wand {k}", box(0, 0, ls, hw)))
    t.append(Teil("Schurre - Rueckwand", box(-bs / 2 - T, 0, bs / 2 + T, hw + 2)))
    # Uebergabeschurre (Trichter unter dem Auslegerende, Rutsche zum Abwurfband)
    (xu0, xu1), (yu0, yu1), (zu0, zu1), ztop = srb_uebergabe(p); lu = math.hypot(yu1 - yu0, zu0 - zu1)
    t.append(Teil("Uebergabe - Rutsche", box(0, 0, lu, xu1 - xu0 - 2 * T)))
    for k in (1, 2):
        t.append(Teil(f"Uebergabe - Wand {k}", Polygon([(yu0, zu0 - T), (yu1, zu1 - T), (yu1, zu1 + 5), (yu0, ztop)])))
    t.append(Teil("Uebergabe - Rueckwand", box(0, 0, xu1 - xu0 - 2 * T, ztop - zu0 + T)))
    t.append(trag(Teil("Ausleger - Motorplatte", box(0, 0, 18, 16), [box(9 - 6.1, 8 - 5.1, 9 + 6.1, 8 + 5.1).buffer(0)] if False else
                       [Point(9, 8).buffer(2.0, 20), Point(9 - 4.5, 8).buffer(0.9, 12), Point(9 + 4.5, 8).buffer(0.9, 12)])))
    # Schaufelrad: zwei Radscheiben mit den Seitenwaenden der Schaufeln, dazwischen Nabe; je Schaufel Ruecken und Schneide mit Zaehnen
    n = p["schaufeln"]; Bs = SRB_BS; w = Bs - 2 * T
    def drehe(g, a): return affinity.rotate(g, a, origin=(0, 0), use_radians=True)
    prof = Polygon(SRB_PROFIL)
    teile_s = [drehe(prof, 2 * math.pi * i / n) for i in range(n)]
    speichen = [drehe(box(5, -1.6, 24, 1.6), 2 * math.pi * (i + 0.5) / 5) for i in range(5)]
    rad = unary_union([Point(0, 0).buffer(28.5, 96).difference(Point(0, 0).buffer(23.5, 96)), Point(0, 0).buffer(7.5, 48)] + speichen + teile_s)
    d_loch = Point(0, 0).buffer(1.55, 24).intersection(box(-1.55, -1.55, 1.05, 1.55))
    t.append(Teil("Schaufelrad - Scheibe 1", rad, [d_loch], [list(Point(0, 0).buffer(26, 96).exterior.coords)]))
    t.append(Teil("Schaufelrad - Scheibe 2", rad, [Point(0, 0).buffer(1.6, 24)], [list(Point(0, 0).buffer(26, 96).exterior.coords)]))
    for j in range(1, max(1, int(round(w / T))) + 1):
        t.append(Teil(f"Schaufelrad - Nabe {j}", Point(0, 0).buffer(6.5, 40), [Point(0, 0).buffer(1.6, 24)]))
    (P0, P1) = SRB_RUECKEN; lr_ = math.dist(P0, P1)
    zahn = unary_union([Polygon([(x - 0.7, 0), (x + 0.7, 0), (x, 2.4)]) for x in frange(-w / 2 + 1.0, w / 2 - 0.9, (w - 2.0) / 3)])
    for i in range(1, n + 1):
        t.append(Teil(f"Schaufel {i} - Ruecken", box(0, -w / 2, lr_, w / 2)))
        lip = unary_union([box(-w / 2, 0, w / 2, SRB_SCHNEIDE[1] - SRB_SCHNEIDE[0]),
                           affinity.translate(zahn, 0, SRB_SCHNEIDE[1] - SRB_SCHNEIDE[0] - 0.01)])
        t.append(Teil(f"Schaufel {i} - Schneide", lip))
    # Mast und Gegengewichtsausleger
    for k in (1, 2): t.append(lattice_strip(f"Mast - Stab {k}", 70.0, 8.0, tab=False))
    t.append(Teil("Mast - Kopf", box(-6, -9, 6, 9), [Point(x, 0).buffer(0.6, 10) for x in (-3.5, 3.5)]))
    for k in (1, 2): t.append(lattice_strip(f"Gegengewicht - Ausleger {k}", 42.0, 8.0, tab=False))
    nk = max(3, int(round(12.0 / T)))
    for j in range(1, nk + 1):
        t.append(Teil(f"Gegengewicht - Kasten {j}", box(0, 0, 18, 22), [box(4, 5, 14, 17)] if 1 < j < nk else []))
    t += gebaeude("Fuehrerhaus", 14, 12, 12, 0, "blech", "blech", [oeffnung(7, 4, 10, 6, cols=2, rows=1)], [], [oeffnung(6, 4, 8, 6)], [], ueberstand=0.8)
    # Abwurfband (beweglich, N20) nach hinten
    t += foerderband("Abwurfband", p["band_L"], 12.0, b=p["band_w"], motor=True, stuetzen=())
    for nm, sb in srb_bandboecke(p):
        for k in (1, 2):
            bk = trag(Teil(f"Abwurfband - Bock {nm} {k}", box(0, 0, 16, srb_bandachse(p, sb + 8) - p["zo"] + 2.0)))
            bk.keine_zinken = True; t.append(bk)                                       # seitlich an die Wangen geleimt
    return t

def srb_bandachse(p, s):
    """Hoehe der Abwurfband-Trommelachse (absolut) im Abstand s von der Umlenktrommel."""
    return p["zo"] + p["band_z"] + s * math.sin(math.radians(12.0))

def srb_bandboecke(p):
    """Boecke unter dem Abwurfband: Name, Abstand des Bockanfangs von der Umlenktrommel."""
    return (("vorn", 12.0), ("hinten", p["band_x"] + 40.0))

def lay_schaufelradbagger(t):
    p = srb_p(); ta = TA(); Ri, bw, lr, rr, z0 = p["Ri"], p["bw"], p["lr"], p["rr"], p["z0"]; hk = z0 - ta - 2.0
    for s, sg in (("links", 1), ("rechts", -1)):
        yi = sg * Ri; ya = sg * (Ri + 2 * T + 1.0 + bw)
        for q in finde(t, f"Raupe {s} - innen"): setze(q, lambda a, b, yi=yi: (-lr / 2 + a, yi, 2.0 + b), (0, -sg, 0))
        for q in finde(t, f"Raupe {s} - aussen"): setze(q, lambda a, b, ya=ya: (-lr / 2 + a, ya, 2.0 + b), (0, sg, 0))
        n = max(2, int(round(bw / T)))
        xa = sg * p["xr"]                                                   # angetriebenes Rad (links vorn, rechts hinten)
        for w, x in (("Antrieb", xa), ("Lauf", -xa)):
            for j in range(1, n + 1):
                y = sg * (Ri + T + 0.5 + j * T)
                for q in finde(t, f"Raupe {s} - Rad {w} {j}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, rr + b), (0, sg, 0))
        for q in finde(t, f"Raupe {s} - Motorhalter"): setze(q, lambda a, b, xa=xa, yi=yi: (xa - 8 + a, yi, rr - 8 + b), (0, sg, 0))
        t += quader3d(f"Raupe {s} - Getriebemotor N20", xa - 6, min(yi - sg * ta, yi - sg * (ta + 22)), rr - 5, 12, 22, 10, "metall")
    for nm, x, sx in (("vorn", lr / 2 - 4, 1), ("hinten", -lr / 2 + 4, -1)):
        for q in finde(t, f"Unterbau - Stirnwand {nm}"): setze(q, lambda a, b, x=x: (x, -Ri + a, 2.0 + T + b), (sx, 0, 0))
    for q in finde(t, "Unterbau - Boden"): setze(q, lambda a, b: (a, b, 2.0), (0, 0, 1))
    for q in finde(t, "Unterbau - Deck"): setze(q, lambda a, b: (a, b, z0 - ta), (0, 0, 1))
    for q in finde(t, "Unterbau - Servoplatte"): setze(q, lambda a, b: (a, b, p["zsp"]), (0, 0, 1))
    for q in finde(t, "Drehwerk - Drehkranz"): setze(q, lambda a, b: (a, b, p["zg"]), (0, 0, 1))
    for q in finde(t, "Drehwerk - Servorad"): setze(q, lambda a, b: (p["xs"] + a, p["ys"] + b, p["zg"]), (0, 0, 1))
    t += quader3d("Unterbau - Servo SG90", p["xs"] - 23.0 + 5.9, p["ys"] - 6.2, p["zsp"] + ta - 15.9, 22.8, 12.4, 22.7, "fenster")
    # Oberbau (Stellung p["drehung"] = 0: Ausleger zeigt in +x)
    for q in finde(t, "Oberbau - Anlaufscheibe"): setze(q, lambda a, b: (a, b, z0), (0, 0, 1))
    for q in finde(t, "Oberbau - Drehbuehne"): setze(q, lambda a, b: (a, b, p["zd"]), (0, 0, 1))
    zo = p["zo"]
    platziere(gruppe(t, "Maschinenhaus"), -60, -22, zo)
    for q in finde(t, "Oberbau - Elektronikboden"): setze(q, lambda a, b: (-60 + T + 0.2 + a, -22 + T + 0.2 + b, zo + 17), (0, 0, 1))
    t += quader3d("Oberbau - Akku 2S LiPo", -56, -15, zo, 55, 30, 13, "metall")
    t += quader3d("Oberbau - ESP32 + Motortreiber", -50, -14, zo + 17 + T, 52, 28, 8, "fenster")
    xa, za = p["xa"], p["za"]
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Ausleger - Bock {k}"): setze(q, lambda a, b, sg=sg: (xa - 11 + a, sg * (9 + ta), zo + b), (0, sg, 0))
    dx, dz = p["dir"]; px, pz = p["perp"]; L = p["ausleger"]
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Ausleger - Gurt {k}"):
            setze(q, lambda u, w, sg=sg: (xa + w * dx + u * px, sg * 9.0, za + w * dz + u * pz), (0, sg, 0))
    for j, c in enumerate((22.0, 50.0, 78.0, 100.0), 1):
        for q in finde(t, f"Ausleger - Steg {j}"):
            setze(q, lambda u, v, c=c: (xa + c * dx + v * px, u, za + c * dz + v * pz), (dx, 0, dz))
    for q in finde(t, "Ausleger - Auslegerband"):
        hb = 18 - 2 * T - 0.4
        setze(q, lambda u, v: (xa + (16 + u) * dx + 2.5 * px, -hb / 2 + v, za + (16 + u) * dz + 2.5 * pz), (px, 0, pz))
    # Schurre: Boden (Unterseite auf der Linie oben -> unten), Waende seitlich, Rueckwand am oberen Ende
    (s1, n1), (s2, n2), bs, hw = srb_schurre(p); ls = math.hypot(s1 - s2, n1 - n2)
    es, en = (s2 - s1) / ls, (n2 - n1) / ls                     # Richtung im Ausleger (nach unten)
    ns, nn = en, -es                                            # Normale des Bodens (nach oben)
    if nn < 0: ns, nn = -ns, -nn
    W = lambda s_, n_, y_: srb_ausleger(p, s_, n_, y_)
    V = lambda vs, vn: (vs * dx + vn * px, 0.0, vs * dz + vn * pz)
    for q in finde(t, "Schurre - Boden"):
        setze(q, lambda u, v: W(s1 + u * es, n1 + u * en, v), V(ns, nn))
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Schurre - Wand {k}"):
            setze(q, lambda u, w, sg=sg: (lambda P: (P[0], sg * (bs / 2 + T), P[2]))(W(s1 + u * es + w * ns, n1 + u * en + w * nn, 0)), (0, sg, 0))
    for q in finde(t, "Schurre - Rueckwand"):
        setze(q, lambda v, w: W(s1 + w * ns + 0.0, n1 + w * nn, v), V(-es, -en))
    # Uebergabeschurre
    (xu0, xu1), (yu0, yu1), (zu0, zu1), ztop = srb_uebergabe(p); lu = math.hypot(yu1 - yu0, zu0 - zu1)
    ey, ez = (yu1 - yu0) / lu, (zu1 - zu0) / lu; my, mz = -ez, ey
    for q in finde(t, "Uebergabe - Rutsche"):
        setze(q, lambda u, v: (xu0 + T + v, yu0 + u * ey, zu0 + u * ez), (0, my, mz))
    for k, xx, sx in ((1, xu0, -1), (2, xu1, 1)):
        for q in finde(t, f"Uebergabe - Wand {k}"): setze(q, lambda a, b, xx=xx: (xx, a, b), (sx, 0, 0))
    for q in finde(t, "Uebergabe - Rueckwand"): setze(q, lambda a, b: (xu0 + T + a, yu0, zu0 - T + b), (0, -1, 0))
    cm = L - 9                                                           # Motorachse N20 (quer, y)
    xm, zm = xa + cm * dx, za + cm * dz
    for q in finde(t, "Ausleger - Motorplatte"):
        setze(q, lambda u, v: (xm - 9 + u, -9 + T + ta, zm - 8 + v), (0, 1, 0))
    t += quader3d("Ausleger - Getriebemotor N20", xm - 6, -9 + T + ta, zm - 5, 12, 22, 10, "metall")
    yr = -9.0 - 0.8; Bs = SRB_BS; w = Bs - 2 * T; yc = yr - Bs / 2
    for q in finde(t, "Schaufelrad - Scheibe 1"): setze(q, lambda a, b: (xm + a, yr, zm + b), (0, 1, 0))
    for q in finde(t, "Schaufelrad - Scheibe 2"): setze(q, lambda a, b: (xm + a, yr - Bs + T, zm + b), (0, 1, 0))
    for j in range(1, max(1, int(round(w / T))) + 1):
        for q in finde(t, f"Schaufelrad - Nabe {j}"): setze(q, lambda a, b, j=j: (xm + a, yr - j * T, zm + b), (0, 1, 0))
    def platte(q, P, e, nrm):
        """Platte im Rad: P = Punkt auf der Aussenflaeche (lokal x/z), e = Richtung in der Radebene, nrm = Normale nach aussen."""
        sx, sz = (P[0] - T * nrm[0], P[1] - T * nrm[1]) if nrm[1] > 0.3 else P
        setze(q, lambda u, v: (xm + sx + u * e[0], yc + v, zm + sz + u * e[1]), (nrm[0], 0, nrm[1]))
    n = p["schaufeln"]; (P0, P1) = SRB_RUECKEN; lr_ = math.dist(P0, P1)
    for i in range(1, n + 1):
        a = 2 * math.pi * (i - 1) / n; c, s_ = math.cos(a), math.sin(a)
        rot = lambda q_: (q_[0] * c - q_[1] * s_, q_[0] * s_ + q_[1] * c)
        e = rot(((P1[0] - P0[0]) / lr_, (P1[1] - P0[1]) / lr_)); nr = (e[1], -e[0])
        for q in finde(t, f"Schaufel {i} - Ruecken"): platte(q, rot(P0), e, nr)
        r0, r1, tl = SRB_SCHNEIDE
        for q in finde(t, f"Schaufel {i} - Schneide"):
            er = rot((1.0, 0.0)); nt = rot((0.0, 1.0))
            Pq = rot((r0, tl))
            sx, sz = (Pq[0] - T * nt[0], Pq[1] - T * nt[1]) if nt[1] > 0.3 else Pq
            setze(q, lambda u, v, sx=sx, sz=sz, er=er: (xm + sx + v * er[0], yc + u, zm + sz + v * er[1]), (nt[0], 0, nt[1]))
    # Mast schraeg nach hinten auf dem Maschinenhaus
    zt = zo + 34 + T
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Mast - Stab {k}"): setze(q, lambda u, w, sg=sg: (-6 + u - w * 0.25, sg * 8.0, zt + w), (0, sg, 0))
    xk, zk = -6 - 70 * 0.25, zt + 70
    for q in finde(t, "Mast - Kopf"): setze(q, lambda a, b: (xk + a, b, zk), (0, 0, 1))
    t.append(seil("Abspannung Ausleger 1", (xk + 5, 0, zk), (xm - 4, 0, zm + 6)))     # unter der Schurre an der Spitze
    t.append(seil("Abspannung Ausleger 2", (xk + 5, 0, zk), (xa + 60 * dx, 0, za + 60 * dz + 6)))
    # Gegengewichtsausleger vom Maschinenhausdach nach hinten
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Gegengewicht - Ausleger {k}"): setze(q, lambda u, w, sg=sg: (-56 - w + 0.15 * u, sg * 8.0, zt + 4 + u + w * 0.15), (0, sg, 0))
    xg = -56 - 42; nk = max(3, int(round(12.0 / T)))
    for j in range(1, nk + 1):
        for q in finde(t, f"Gegengewicht - Kasten {j}"): setze(q, lambda a, b, j=j: (xg + 2 - (j - 1) * T, -9 + a, zt + 42 * 0.15 - 22 + b), (-1, 0, 0))
    t.append(seil("Abspannung Gegengewicht", (xk - 5, 0, zk), (xg, 0, zt + 4 + 42 * 0.15 + 4)))
    platziere(gruppe(t, "Fuehrerhaus"), 27, -24, zo)
    # Abwurfband: beginnt vorn unter der Uebergabe, laeuft neben dem Maschinenhaus nach hinten
    yb = p["band_y"]; zb_ = zo + p["band_z"]; xb = p["band_x"]
    lay_foerderband(t, "Abwurfband", xb, yb, zb_, 180, p["band_L"], 12.0, b=p["band_w"], motor=True, stuetzen=())
    for nm, sb in srb_bandboecke(p):
        for k, sg in ((1, -1), (2, 1)):
            yy = yb + sg * (p["band_w"] / 2 + 0.3 + T + ta + 0.2)
            for q in finde(t, f"Abwurfband - Bock {nm} {k}"):
                setze(q, lambda a, b, yy=yy, sb=sb: (xb - sb - 16 + a, yy, zo + b), (0, 1 if yy > yb else -1, 0))

def ach_schaufelradbagger(t):
    p = srb_p(); ta = TA(); z1 = p["zo"] + 4.0; z0_ = p["zsp"] - 0.5
    drehteile.achse(t, "Bagger Drehachse", (0, 0, z0_), (0, 0, 1), z1 - z0_, 4.0, fest=("Oberbau - Drehbuehne", "Drehwerk - Drehkranz"))
    for s, sg in (("links", 1), ("rechts", -1)):
        x = -sg * p["xr"]; ya = sg * (p["Ri"] + 2 * T + 1.0 + p["bw"] + 0.5)
        drehteile.achse(t, f"Raupe {s} Laufrad M3", (x, ya, p["rr"]), (0, -sg, 0), 2 * T + 1.0 + p["bw"] + 1.0, 3.0, melden=False)
        xa_ = sg * p["xr"]; drehteile.achse(t, f"Raupe {s} Antriebswelle", (xa_, sg * (p["Ri"] - ta - 0.3), p["rr"]), (0, sg, 0), ta + T + 1.0, 4.0, melden=False, ohne=("Rad Antrieb",))
    L = p["ausleger"]; dx, dz = p["dir"]; xm, zm = p["xa"] + (L - 9) * dx, p["za"] + (L - 9) * dz
    drehteile.achse(t, "Schaufelrad Welle", (xm, -9 + T + ta + 0.3, zm), (0, -1, 0), ta + T + 0.8, 4.0, melden=False, ohne=("Schaufelrad",))

from shapely.ops import substring
# ---------- Car-System mit Fahrdraht (Fahrbahnen, Abzweig mit Servo, Ladestation, Fahrzeuge mit Akku) ----------
CS = dict(B=mm(6500), spur=19.0, nut=1.0, R=150.0, L=200.0, rs=150.0, mag=3.1, mv=7.0, dh=25.0, dc=60.0, kontakt=6.0)
# B = Fahrbahnbreite (2 Spuren), spur = Abstand Spurmitte (Fahrdraht) von der Strassenmitte, nut = Breite Drahtnut (Stahldraht 0,8 mm)
# R = Kurvenradius (Strassenmitte), rs = Radius der S-Kurven am Abzweig, mv = Abstand der Markenmagnete rechts neben dem Draht
# dh/dc = Abstand Hall-Sensor / Ladekontakte hinter der Fahrzeugfront, kontakt = Abstand der Ladekontakte vom Draht

def _nut(linie):
    return linie.buffer(CS["nut"] / 2, cap_style=2, join_style=2)

def _strasse_gravur(g, linien_mitte=(), raender=()):
    eng = []
    for ln in linien_mitte:                                      # Leitlinie gestrichelt
        L = ln.length; s = 3.0
        while s < L - 10:
            seg = substring(ln, s, min(s + 17, L - 3)); eng += flaeche(seg.buffer(0.55, cap_style=2), 0.3); s += 34
    for ln in raender: eng += flaeche(ln.buffer(0.5, cap_style=2).intersection(g), 0.3)
    return eng

def cs_stueck(name, g, drahte, marken_s=(), marken_n=(), extra_holes=(), eng=(), unten_holes=()):
    """Fahrbahnstueck: Unterlage mit Rille fuer den Fahrdraht (Flaechengravur, tief) und Loechern fuer
    Markenmagnete 3 x 1 mm; darueber die geschlossene Deckschicht (Fahrbahn) - der Draht liegt darunter."""
    rillen = []
    for d in drahte: rillen += flaeche(_nut(d).intersection(g), 0.25)
    mag = [Point(p).buffer(CS["mag"] / 2, 24) for p in list(marken_s) + list(marken_n)]
    u = Teil(f"{name} - Unterlage", g, mag + list(unten_holes) + list(extra_holes),
             rillen + [list(Point(p).buffer(2.6, 16).exterior.coords) for p in marken_s])
    d = Teil(f"{name} - Deckschicht", g, list(extra_holes), list(eng))
    u.marken = (list(marken_s), list(marken_n))
    return [u, d]

def cs_gerade(name, L=None):
    p = CS; L = L or p["L"]; B, sp = p["B"], p["spur"]
    g = box(0, -B / 2, L, B / 2)
    dr = [LineString([(0, sp), (L, sp)]), LineString([(0, -sp), (L, -sp)])]
    eng = _strasse_gravur(g, [LineString([(0, 0), (L, 0)])], [LineString([(0, B / 2 - 2), (L, B / 2 - 2)]), LineString([(0, -B / 2 + 2), (L, -B / 2 + 2)])])
    return cs_stueck(name, g, dr, eng=eng)

def _bogen(cx, cy, r, a0, a1, n=48):
    return LineString([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)])

def cs_kurve(name, winkel=90.0):
    p = CS; R, B, sp = p["R"], p["B"], p["spur"]
    # Mittelpunkt (0, R): Kurve beginnt bei (0, 0) in +x und biegt nach links
    d_ = math.degrees(0.15 / (R + B / 2))
    keil = Polygon([(0, R)] + [((R + B) * math.cos(math.radians(a)), R + (R + B) * math.sin(math.radians(a))) for a in
                               [-90 + d_ + (winkel - 2 * d_) * i / 48 for i in range(49)]])
    g = _bogen(0, R, R, -90, -90 + winkel, 96).buffer(B / 2, cap_style=2).intersection(keil)
    dr = [_bogen(0, R, R - sp, -90, -90 + winkel), _bogen(0, R, R + sp, -90, -90 + winkel)]
    eng = _strasse_gravur(g, [_bogen(0, R, R, -90, -90 + winkel)], [_bogen(0, R, R + B / 2 - 2, -90, -90 + winkel), _bogen(0, R, R - B / 2 + 2, -90, -90 + winkel)])
    return cs_stueck(name, g, dr, eng=eng)

def cs_spurweg(x0):
    """Weg der rechten Spur (y = -spur) vom Zungen-Drehpunkt x0 in die Parallelspur (S-Kurve, 2 x 30 Grad)."""
    p = CS; r = p["rs"]; y0 = -p["spur"]
    c1 = (x0, y0 - r); a = _bogen(c1[0], c1[1], r, 90, 60, 32)
    P1 = a.coords[-1]; c2 = (P1[0] + r * 0.5, P1[1] + r * math.sqrt(3) / 2)
    b = _bogen(c2[0], c2[1], r, 240, 270, 32)
    return LineString(list(a.coords) + list(b.coords)[1:]), b.coords[-1]

def cs_abzweig(name, gespiegelt=False):
    """Abzweig der rechten Spur in eine Parallelspur (Ladestation). gespiegelt = Einmuendung (ohne Zunge)."""
    p = CS; B, sp, L = p["B"], p["spur"], 260.0; x0 = 80.0; lz = 36.0
    weg, P2 = cs_spurweg(x0)
    ys = P2[1]
    weg_ganz = LineString(list(weg.coords) + [(L, ys)])
    g = unary_union([box(0, -B / 2, L, B / 2), weg_ganz.buffer(20, cap_style=2), box(P2[0] - 20, ys - 20, L, -B / 2 + 0.5)]).buffer(0)
    g = g.intersection(box(0, -1e3, L, 1e3))
    dr = [LineString([(0, sp), (L, sp)]), LineString([(0, -sp), (x0, -sp)]), LineString([(x0 + lz, -sp), (L, -sp)])]
    # Zungenbereich: Faecher zwischen gerader Spur und Abzweigbogen
    zw = substring(weg, 0, lz + 2)
    fan = Polygon(list(LineString([(x0, -sp), (x0 + lz + 2, -sp)]).coords) + list(zw.coords)[::-1]).buffer(p["nut"] / 2 + 0.1)
    rest = substring(weg_ganz, lz, weg_ganz.length)
    dr.append(rest)
    xt = x0 + lz; yt = weg.interpolate(lz).y
    unten = [Point(x0, -sp).buffer(0.55, 16), LineString([(xt, -sp + 0.6), (xt, yt - 0.6)]).buffer(0.7, cap_style=1)]
    eng = _strasse_gravur(g, [LineString([(0, 0), (L, 0)])], [LineString([(0, B / 2 - 2), (L, B / 2 - 2)])])
    ms = []                                                       # (Halte-Marke nur am Ladeplatz)
    mn = [(20.0, -sp - p["mv"])]                                  # Meldemarke vor dem Abzweig (Nordpol nach oben)
    melder = [box(18.5, -sp + 1.2, 21.5, -sp + 5.2)]              # Fahrzeugmelder: Hall-Sensor im Boden erkennt den Lenkmagneten
    t = cs_stueck(name, g, dr, ms, mn, [], eng, [fan] + unten + melder)
    if gespiegelt:
        for q in t:
            q.outer = affinity.scale(q.outer, -1, 1, origin=(L / 2, 0))
            q.holes = [affinity.scale(h_, -1, 1, origin=(L / 2, 0)) for h_ in q.holes]
            q.engrave = [[(L - x, y) for x, y in e] for e in q.engrave]
            q.name = q.name.replace("Abzweig", "Einmuendung")
        # Einmuendung: keine Zunge, keine Marken - Draehte laufen spitz zusammen
        u = t[0]; dr2 = [LineString([(0, sp), (L, sp)]), LineString([(0, -sp), (L, -sp)]),
                         LineString([(L - x, y) for x, y in weg_ganz.coords])]
        u.holes = []; u.engrave = [e for d_ in dr2 for e in flaeche(_nut(d_).intersection(u.outer), 0.25)]; u.marken = ([], [])
    return t

def cs_ladestation_fahrbahn(name):
    p = CS; B, sp, L = p["B"], p["spur"], p["L"]; _, P2 = cs_spurweg(80.0); ys = P2[1]
    g = unary_union([box(0, -B / 2, L, B / 2), box(0, ys - 20, L, -B / 2 + 0.5)])
    dr = [LineString([(0, sp), (L, sp)]), LineString([(0, -sp), (L, -sp)]), LineString([(0, ys), (L, ys)])]
    xm = 140.0                                                    # Ladeplatz-Marke
    xc = xm - (p["dc"] - p["dh"])                                # Ladekontakte stehen hier
    eng = _strasse_gravur(g, [LineString([(0, 0), (L, 0)])], [LineString([(0, B / 2 - 2), (L, B / 2 - 2)]), LineString([(0, -B / 2 + 2), (L, -B / 2 + 2)])])
    xh = 110.0; xch = xh + (p["dc"] - p["dh"])                  # Haltestelle Gegenrichtung (faehrt in -x)
    for s in (-1, 1):                                            # Kupferband 5 mm (Plus/Minus) als Lagehilfe
        eng.append(list(box(xc - 25, ys + s * p["kontakt"] - 2.5, xc + 25, ys + s * p["kontakt"] + 2.5).exterior.coords))
        eng.append(list(box(xch - 25, sp + s * p["kontakt"] - 2.5, xch + 25, sp + s * p["kontakt"] + 2.5).exterior.coords))
    kab = [Point(xc - 22, ys + s * p["kontakt"]).buffer(0.8, 12) for s in (-1, 1)]
    kab += [Point(xch + 22, sp + s * p["kontakt"]).buffer(0.8, 12) for s in (-1, 1)]
    ms = [(xm, ys - p["mv"]), (110.0, sp + p["mv"])]             # Ladeplatz, Haltestelle Gegenrichtung
    spulen = [Point(xm, ys + p["mv"]).buffer(4.2, 32), Point(110.0, sp - p["mv"]).buffer(4.2, 32)]   # Stopp-Spulen fuer PKW (links)
    t = cs_stueck(name, g, dr, ms, [], kab, eng, kab + spulen)
    return t

def cs_fahrbahn_modell():
    t = []
    t += cs_gerade("Gerade 1"); t += cs_gerade("Gerade 2"); t += cs_kurve("Kurve 1"); t += cs_kurve("Kurve 2")
    return t

def lay_cs_fahrbahn(t):
    p = CS; R, L = p["R"], p["L"]
    def lege(name, x, y, rot):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for j, nm in enumerate(("Unterlage", "Deckschicht")):
            for q in finde(t, f"{name} - {nm}"): setze(q, lambda a, b, j=j: (x + a * c - b * s, y + a * s + b * c, j * T), (0, 0, 1))
    lege("Gerade 1", 0, 0, 0); lege("Kurve 1", L, 0, 0); lege("Kurve 2", L + R, R, 90); lege("Gerade 2", L, 2 * R, 180)

def cs_ladestation_modell():
    p = CS; t = []
    t += cs_abzweig("Abzweig"); t += cs_ladestation_fahrbahn("Ladestation"); t += cs_abzweig("Abzweig", gespiegelt=True)
    # Ladestation: Dach auf 4 Stuetzen, Ladesaeule, Technikhaus
    H = mm(4500)
    for k in range(1, 5):
        t.append(Teil(f"Ladedach - Stuetze {k}", unary_union([box(-1.0, 0, 1.0, H), box(-1.5, -T, 1.5, 0.01)])))
        t.append(steckfuss(f"Ladedach - Fuss {k}"))
    t.append(Teil("Ladedach - Dach", box(0, 0, 80, 52), [], [list(box(2, 2, 78, 50).exterior.coords)] + [[(2, 6), (78, 6)]]))
    t.append(Teil("Ladedach - Blende", box(0, 0, 80, 6), [], [[(4, 3), (34, 3)]]))
    for j in range(1, 4): t.append(Teil(f"Ladesaeule {j}", box(0, 0, 6, 16), [box(1.5, 10, 4.5, 13.5)] if j == 1 else []))
    t += gebaeude("Technikhaus", mm(3000), mm(2400), mm(2600), 0, "blech", "blech", [], [oeffnung(mm(1500), 0, mm(1000), mm(2000), "tuer")], [], [], ueberstand=1.0)
    return t

def lay_cs_ladestation(t):
    p = CS; B, sp = p["B"], p["spur"]; _, P2 = cs_spurweg(80.0); ys = P2[1]
    xs = (0.0, 260.0, 460.0)
    for nm, x in (("Abzweig", 0.0), ("Ladestation", 260.0), ("Einmuendung", 460.0)):
        for j, part in enumerate(("Unterlage", "Deckschicht")):
            for q in finde(t, f"{nm} - {part}"): setze(q, lambda a, b, x=x, j=j: (x + a, b, j * T), (0, 0, 1))
    xm = 260 + 140.0; xc = xm - (p["dc"] - p["dh"]); H = mm(4500); z = 2 * T
    for k, (x, y) in enumerate(((xc - 34, ys - 24), (xc + 34, ys - 24), (xc - 34, ys + 22), (xc + 34, ys + 22)), 1):
        for q in finde(t, f"Ladedach - Stuetze {k}"): setze(q, lambda a, b, x=x, y=y: (x + a, y, z + T + b), (0, -1, 0))
        for q in finde(t, f"Ladedach - Fuss {k}"): setze(q, lambda a, b, x=x, y=y: (x - 3 + a, y - 3 + b, z), (0, 0, 1))
    for q in finde(t, "Ladedach - Dach"): setze(q, lambda a, b: (xc - 40 + a, ys - 26 + b, z + T + H), (0, 0, 1))
    for q in finde(t, "Ladedach - Blende"): setze(q, lambda a, b: (xc - 40 + a, ys - 26, z + T + H - 6 + b), (0, -1, 0))
    for j in range(1, 4):
        for q in finde(t, f"Ladesaeule {j}"): setze(q, lambda a, b, j=j: (xc - 3 + a, ys - 20 - 4 - (j - 1) * T, z + b), (0, -1, 0))
    platziere(gruppe(t, "Technikhaus"), xc + 45, ys - 20 - mm(2400) - 4, z)
    # Fahrdraht und Markenmagnete nur in 3D
    for nm, x in (("Abzweig", 0.0), ("Ladestation", 260.0), ("Einmuendung", 460.0)):
        d = finde(t, f"{nm} - Unterlage")
        if d and hasattr(d[0], "marken"):
            for i, (mx, my) in enumerate(d[0].marken[0] + d[0].marken[1]):
                if nm == "Einmuendung": continue
                t += drehteile.stab3d(f"{nm} Marke {i}", (x + mx, my, T), (x + mx, my, T + 2.0), 1.5)

# Fahrzeuge
CSF = dict(rw=5.5, bw=3.0)
FZ = {"Bus": dict(L=mm(12000), W=mm(2550), H=mm(3100), vorn=mm(2700), radstand=mm(6000), farbe="Bus"),
      "Lkw": dict(L=mm(10000), W=mm(2550), H=mm(3600), vorn=mm(1500), radstand=mm(5200), farbe="Lkw")}

def cs_fahrzeug(name):
    f = FZ[name]; p = CS; L, W, H = f["L"], f["W"], f["H"]; rw = CSF["rw"]; ta = TA(); t = []
    xa_h = L - f["vorn"] - f["radstand"]; xa_v = L - f["vorn"]
    wc = W - 2 * T                                             # Innenbreite
    hc = W / 2 - T - 2 * T - 0.8                               # halbe Chassisbreite (Raeder 2 Lagen innen am Aufbau)
    ch = box(0, -hc, L - 2.0, hc)
    hl = [box(xa_h - 16, -6.2, xa_h + 14, 6.2)]                # Ausschnitt fuer Motor/Schnecke (N20 liegt laengs)
    hl += [Point(xa_v, 0).buffer(1.1, 16)]                     # Drehpunkt Lenkschemel (M2)
    hl += [box(L - p["dh"] - 2, -p["mv"] - 2.5, L - p["dh"] + 2, -p["mv"] + 2.5)]   # Hall-Sensor nach unten
    hl += [Point(L - p["dc"], s * p["kontakt"]).buffer(0.8, 12) for s in (-1, 1)]    # Ladekontakte
    t.append(trag(Teil(f"{name} - Chassis", ch, hl)))
    t.append(Teil(f"{name} - Lenkschemel", unary_union([box(-4, -hc, 4, hc), box(0, -2, f["vorn"] - 3, 2)]),
                  [Point(0, 0).buffer(1.1, 16), Point(f["vorn"] - 6, 0).buffer(1.55, 16)]))
    for s in ("A", "B"):
        t.append(trag(Teil(f"{name} - Achshalter {s}", box(0, 0, 12, 8))))      # Hinterachse (Draht 2 mm)
        t.append(Teil(f"{name} - Lenkachse {s}", box(0, 0, 8, 8 - T)))           # Vorderachse am Lenkschemel
    t.append(trag(Teil(f"{name} - Motorbock", box(0, 0, 14, 12), [Point(7, 6).buffer(2.0, 16), Point(2.5, 6).buffer(0.9, 10), Point(11.5, 6).buffer(0.9, 10)])))
    for k in range(1, 5):
        for j in (1, 2): t.append(Teil(f"{name} - Rad {k}.{j}", Point(0, 0).buffer(rw - 0.8, 32) if j == 1 else Point(0, 0).buffer(rw, 32), [Point(0, 0).buffer(1.05, 16)]))
    # Aufbau
    if name == "Bus":
        fen = [box(x, H * 0.45, x + 9, H * 0.82) for x in frange(4, L - 26, 10.5)]
        tuer = [box(L - 20, 1.5 + rw * 0, L - 12, H * 0.82), box(L * 0.45, 1.5, L * 0.45 + 8, H * 0.82)]
        rad = [Point(xa_h, 0).buffer(rw + 0.8, 24), Point(xa_v, 0).buffer(rw + 0.8, 24)]
        sw = box(0, 0, L, H - T).difference(unary_union(rad))
        t.append(Teil(f"{name} - Seite rechts", sw, fen + tuer, [[(1, H * 0.35), (L - 1, H * 0.35)]]))
        t.append(Teil(f"{name} - Seite links", sw, fen, [[(1, H * 0.35), (L - 1, H * 0.35)]]))
        t.append(Teil(f"{name} - Front", box(0, 0, wc, H - T), [box(2, H * 0.45, wc - 2, H * 0.88)], [list(Point(x, 4).buffer(1.2, 12).exterior.coords) for x in (4, wc - 4)]))
        t.append(Teil(f"{name} - Heck", box(0, 0, wc, H - T), [box(3, H * 0.6, wc - 3, H * 0.85)], [list(box(x - 1.5, 3, x + 1.5, 6).exterior.coords) for x in (4, wc - 4)]))
        t.append(Teil(f"{name} - Dach", box(0, 0, L, W), [], [[(3, 3), (L - 3, 3)], [(3, W - 3), (L - 3, W - 3)]]))
    else:
        hk = H - 2.0; lk = L - mm(2400)
        sw = box(0, 0, lk, hk - T).difference(Point(xa_h, 0).buffer(rw + 0.8, 24))
        for s in ("rechts", "links"): t.append(Teil(f"{name} - Koffer {s}", sw, [], [[(x, 1), (x, hk - 1)] for x in frange(4, lk - 2, 6)]))
        t.append(Teil(f"{name} - Koffer hinten", box(0, 0, wc, hk - T), [], [[(wc / 2, 1), (wc / 2, hk - 2)]]))
        t.append(Teil(f"{name} - Koffer vorn", box(0, 0, wc, hk - T)))
        t.append(Teil(f"{name} - Koffer Dach", box(0, 0, lk, W)))
        lf = L - lk - 1.0; hf = mm(2900)
        fh = box(0, 0, lf, hf - T).difference(Point(xa_v - lk - 1.0, 0).buffer(rw + 0.8, 24))
        for s in ("rechts", "links"): t.append(Teil(f"{name} - Fahrerhaus {s}", fh, [box(lf * 0.35, hf * 0.55, lf - 2, hf * 0.85)]))
        t.append(Teil(f"{name} - Fahrerhaus Front", box(0, 0, wc, hf - T), [box(2, hf * 0.55, wc - 2, hf * 0.88)], [[(3, 4), (wc - 3, 4)]]))
        t.append(Teil(f"{name} - Fahrerhaus Dach", box(0, 0, lf, W)))
    return t

def cs_fahrzeuge_modell():
    return cs_fahrzeug("Bus") + cs_fahrzeug("Lkw")

def lay_cs_fahrzeug(t, name, x0, y0):
    f = FZ[name]; p = CS; L, W, H = f["L"], f["W"], f["H"]; rw = CSF["rw"]; ta = TA(); wc = W - 2 * T
    xa_h = L - f["vorn"] - f["radstand"]; xa_v = L - f["vorn"]; hc = W / 2 - T - 2 * T - 0.8
    zc = rw + 2.0                                               # Unterkante Chassis
    P = lambda x, y, z: (x0 + x, y0 + y, z)
    for q in finde(t, f"{name} - Chassis"): setze(q, lambda a, b: P(a, b, zc), (0, 0, 1))
    for q in finde(t, f"{name} - Lenkschemel"): setze(q, lambda a, b: P(xa_v + a, b, zc - T), (0, 0, 1))
    for s, sg in (("A", -1), ("B", 1)):
        for q in finde(t, f"{name} - Achshalter {s}"): setze(q, lambda a, b, sg=sg: P(xa_h - 6 + a, sg * hc, zc - 8 + b), (0, sg, 0))
        for q in finde(t, f"{name} - Lenkachse {s}"): setze(q, lambda a, b, sg=sg: P(xa_v - 4 + a, sg * hc, zc - T - (8 - T) + b), (0, sg, 0))
    for q in finde(t, f"{name} - Motorbock"): setze(q, lambda a, b: P(xa_h + 14, -7 + a, zc + ta + b), (1, 0, 0))
    t += quader3d(f"{name} - Getriebemotor N20", xa_h + 14 + ta, -6, zc + ta + 1, 24, 12, 10, "metall")
    for k, (x, sg) in enumerate(((xa_h, -1), (xa_h, 1), (xa_v, -1), (xa_v, 1)), 1):
        for j in (1, 2):
            y = sg * (W / 2 - (j - 1) * T)
            for q in finde(t, f"{name} - Rad {k}.{j}"): setze(q, lambda a, b, x=x, y=y, sg=sg: P(x + a, y, rw + b), (0, sg, 0))
    t += quader3d(f"{name} - Akku und ESP32-C3", 6, -9, zc + ta, 40, 18, 9, "fenster")
    t += quader3d(f"{name} - Lenkmagnet", L - 6.5 - 1.5, -1.5, zc - T - 2.0, 3, 3, 2, "metall")
    zb = zc + ta
    if name == "Bus":
        for s, sg in (("rechts", -1), ("links", 1)):
            for q in finde(t, f"{name} - Seite {s}"): setze(q, lambda a, b, sg=sg: P(a, sg * W / 2, zc - 2 + b), (0, sg, 0))
        for q in finde(t, f"{name} - Front"): setze(q, lambda a, b: P(L, -wc / 2 + a, zc - 2 + b), (1, 0, 0))
        for q in finde(t, f"{name} - Heck"): setze(q, lambda a, b: P(0, wc / 2 - a, zc - 2 + b), (-1, 0, 0))
        for q in finde(t, f"{name} - Dach"): setze(q, lambda a, b: P(a, -W / 2 + b, zc - 2 + H - T), (0, 0, 1))
    else:
        hk = H - 2.0; lk = L - mm(2400); lf = L - lk - 1.0; hf = mm(2900)
        for s, sg in (("rechts", -1), ("links", 1)):
            for q in finde(t, f"{name} - Koffer {s}"): setze(q, lambda a, b, sg=sg: P(a, sg * W / 2, zc - 2 + b), (0, sg, 0))
            for q in finde(t, f"{name} - Fahrerhaus {s}"): setze(q, lambda a, b, sg=sg: P(lk + 1.0 + a, sg * W / 2, zc - 2 + b), (0, sg, 0))
        for q in finde(t, f"{name} - Koffer hinten"): setze(q, lambda a, b: P(0, wc / 2 - a, zc - 2 + b), (-1, 0, 0))
        for q in finde(t, f"{name} - Koffer vorn"): setze(q, lambda a, b: P(lk, -wc / 2 + a, zc - 2 + b), (1, 0, 0))
        for q in finde(t, f"{name} - Koffer Dach"): setze(q, lambda a, b: P(a, -W / 2 + b, zc - 2 + hk - T), (0, 0, 1))
        for q in finde(t, f"{name} - Fahrerhaus Front"): setze(q, lambda a, b: P(L, -wc / 2 + a, zc - 2 + b), (1, 0, 0))
        for q in finde(t, f"{name} - Fahrerhaus Dach"): setze(q, lambda a, b: P(lk + 1.0 + a, -W / 2 + b, zc - 2 + hf - T), (0, 0, 1))

def lay_cs_fahrzeuge(t):
    lay_cs_fahrzeug(t, "Bus", 0.0, 0.0)
    lay_cs_fahrzeug(t, "Lkw", 0.0, 50.0)

# ---------- Car-System PKW (ohne Funk: Halt ueber Stopp-Spulen links neben dem Draht; Transporter mit ESP32-C3) ----------
PKW = {
    "Limousine": dict(L=mm(4700), W=mm(1800), vorn=mm(900), radstand=mm(2750), funk=False,
                      profil=[(0, 2.6), (0, 8.6), (1.5, 9.8), (11, 10.4), (17.5, 16.2), (33.5, 16.7), (40.5, 10.8), (51.5, 9.8), (54, 7.4), (54, 2.6)],
                      fenster=[[(13, 10.9), (18, 15.5), (26.5, 15.9), (26.5, 10.9)], [(27.5, 10.9), (27.5, 15.9), (33, 15.9), (38.5, 10.9)]]),
    "Kombi": dict(L=mm(4700), W=mm(1800), vorn=mm(900), radstand=mm(2750), funk=False,
                  profil=[(0, 2.6), (0, 14.8), (1.5, 16.4), (33.5, 16.7), (40.5, 10.8), (51.5, 9.8), (54, 7.4), (54, 2.6)],
                  fenster=[[(2.5, 10.9), (2.5, 15.6), (13.5, 15.8), (13.5, 10.9)], [(14.5, 10.9), (14.5, 15.8), (26.5, 15.9), (26.5, 10.9)],
                           [(27.5, 10.9), (27.5, 15.9), (33, 15.9), (38.5, 10.9)]]),
    "Transporter": dict(L=mm(4900), W=mm(1900), vorn=mm(800), radstand=mm(3000), funk=True,
                        profil=[(0, 2.2), (0, 20.6), (1.6, 22.4), (49.5, 22.4), (54.5, 18.0), (56.3, 10.5), (56.3, 2.2)],
                        fenster=[[(3, 13.5), (3, 20.5), (16, 20.5), (16, 13.5)], [(17, 13.5), (17, 20.5), (31, 20.5), (31, 13.5)],
                                 [(41, 13.5), (41, 20.5), (49, 20.5), (53.5, 16.5), (53.5, 13.5)]]),
}
PKW_RW = 3.8          # Radradius (Rad 0,65 m)
PKW_DH = 10.0         # Hall-Sensor hinter der Front; Ladekontakte 35 mm dahinter (wie bei Bus und Lkw)

def _pkw_pfad(pr):
    return pr[:]                                             # Profil von hinten unten ueber das Dach nach vorn unten

def cs_pkw(name):
    f = PKW[name]; p = CS; L, W = f["L"], f["W"]; rw = PKW_RW; t = []; T = min(h0lib.T, 1.5)     # PKW immer aus 1,5 mm
    xa_h = L - f["vorn"] - f["radstand"]; xa_v = L - f["vorn"]
    hc = W / 2 - T - 2 * T - 0.5
    pr = Polygon(f["profil"]).buffer(0)
    boegen = unary_union([Point(xa_h, rw).buffer(rw + 0.6, 24), Point(xa_v, rw).buffer(rw + 0.6, 24)])
    sw = pr.difference(boegen).difference(box(-1, -5, L + 1, 2.2 - 0.01))
    fen = [Polygon(q) for q in f["fenster"]]
    for s in ("rechts", "links"):
        eng = [[(1, 7.6), (L - 1, 7.6)]] + [list(Point(L - 1.6, 8.2).buffer(0.9, 10).exterior.coords), list(box(0.4, 7.0, 1.6, 9.0).exterior.coords)]
        t.append(Teil(f"{name} - Seite {s}", sw, fen, eng))
    # Huelle: Biegeholz ueber Heck, Dach, Front (zwischen den Seiten)
    pf = [pt for pt in f["profil"] if pt[1] > 2.3]
    ul = sum(math.dist(pf[i], pf[i + 1]) for i in range(len(pf) - 1))
    t.append(biege_rechteck(f"{name} - Huelle", ul, W - 2 * T, laenge=10))
    ch = box(0.6, -hc, L - 0.6, hc)
    hl = [Point(xa_v, 0).buffer(0.8, 12), box(xa_h - 3, -3.2, xa_h + 18, 3.2)]           # Lenkschemel, Motor mit Schnecke
    ys = -p["mv"] if f["funk"] else p["mv"]                                               # Funkfahrzeug rechts, PKW links
    hl += [box(L - PKW_DH - 1.5, ys - 1.8, L - PKW_DH + 1.5, ys + 1.8)]                  # Hall-Sensor nach unten
    hl += [Point(L - PKW_DH - 35, s * p["kontakt"]).buffer(0.6, 10) for s in (-1, 1)]    # Ladekontakte
    t.append(Teil(f"{name} - Chassis", ch, hl))
    t.append(Teil(f"{name} - Lenkschemel", unary_union([box(-2.5, -hc, 2.5, hc), box(0, -1.6, f["vorn"] - 2, 1.6)]),
                  [Point(0, 0).buffer(0.8, 12), Point(f["vorn"] - 4, 0).buffer(1.05, 16)]))
    for s in ("A", "B"):
        t.append(Teil(f"{name} - Achshalter {s}", box(0, 0, 7, 4.6)))
        t.append(Teil(f"{name} - Lenkachse {s}", box(0, 0, 5, 4.6 - T)))
    for k in range(1, 5):
        for j in (1, 2): t.append(Teil(f"{name} - Rad {k}.{j}", Point(0, 0).buffer(rw - (0.7 if j == 1 else 0), 28), [Point(0, 0).buffer(0.8, 12)]))
    for q in t: q.duenn = True
    return t

def cs_pkw_modell():
    return cs_pkw("Limousine") + cs_pkw("Kombi") + cs_pkw("Transporter")

def lay_cs_pkw(t, name, x0, y0):
    f = PKW[name]; p = CS; L, W = f["L"], f["W"]; rw = PKW_RW; T = min(h0lib.T, 1.5)
    xa_h = L - f["vorn"] - f["radstand"]; xa_v = L - f["vorn"]; hc = W / 2 - T - 2 * T - 0.5
    zc = rw + 0.6
    P = lambda x, y, z: (x0 + x, y0 + y, z)
    for s, sg in (("rechts", -1), ("links", 1)):
        for q in finde(t, f"{name} - Seite {s}"): setze(q, lambda a, b, sg=sg: P(a, sg * W / 2, b), (0, sg, 0))
    for q in finde(t, f"{name} - Chassis"): setze(q, lambda a, b: P(a, b, zc), (0, 0, 1))
    for q in finde(t, f"{name} - Lenkschemel"): setze(q, lambda a, b: P(xa_v + a, b, zc - T), (0, 0, 1))
    for s, sg in (("A", -1), ("B", 1)):
        for q in finde(t, f"{name} - Achshalter {s}"): setze(q, lambda a, b, sg=sg: P(xa_h - 3.5 + a, sg * hc, zc - 4.6 + b), (0, sg, 0))
        for q in finde(t, f"{name} - Lenkachse {s}"): setze(q, lambda a, b, sg=sg: P(xa_v - 2.5 + a, sg * hc, zc - T - (4.6 - T) + b), (0, sg, 0))
    for k, (x, sg) in enumerate(((xa_h, -1), (xa_h, 1), (xa_v, -1), (xa_v, 1)), 1):
        for j in (1, 2):
            y = sg * (W / 2 - (j - 1) * T)
            for q in finde(t, f"{name} - Rad {k}.{j}"): setze(q, lambda a, b, x=x, y=y, sg=sg: P(x + a, y, rw + b), (0, sg, 0))
    pf = [pt for pt in f["profil"] if pt[1] > 2.3]
    for i in range(len(pf) - 1):
        (u0, w0), (u1, w1) = pf[i], pf[i + 1]
        g = flaeche3d(f"{name} - Huelle 3D {i}", [P(u0, -W / 2 + T, w0), P(u1, -W / 2 + T, w1), P(u1, W / 2 - T, w1), P(u0, W / 2 - T, w0)])
        g.nur3d = True; t.append(g)
    t += quader3d(f"{name} - Motor mit Schnecke", x0 + xa_h + 3, y0 - 3, zc + T, 14, 6, 6, "metall")
    t += quader3d(f"{name} - Akku", x0 + xa_h + 18, y0 - 6, zc + T, 18 if not f["funk"] else 22, 12, 4, "fenster")

def lay_cs_pkws(t):
    lay_cs_pkw(t, "Limousine", 0.0, 0.0); lay_cs_pkw(t, "Kombi", 0.0, 32.0); lay_cs_pkw(t, "Transporter", 0.0, 64.0)

# ---------- Car-System Portalhubwagen (Straddle Carrier) ----------
# Faehrt ueber den Container, hebt ihn zwischen den Seitenrahmen an und setzt ihn woanders ab. Der Fahrdraht
# liegt unter dem RECHTEN Seitenrahmen (Terminalstrecke), weil in der Mitte der Container steht. Ein Tastarm mit
# Lenkmagnet folgt dem Draht, der ESP32-C3 misst seinen Winkel (Hall-Sensor) und lenkt ueber die Drehzahl der
# beiden Hinterraeder (je ein N20-Schneckengetriebemotor im Seitenrahmen). Vorn Kugelrollen. Hubwerk: SG90 mit
# Seiltrommel, Spreader laeuft in Schlitzen der inneren Seitenwaende. Ladekontakte und Marken-Sensor liegen wie bei
# den anderen Fahrzeugen relativ zum Draht (6 mm links/rechts, Sensor 7 mm rechts).
PHW = dict(L=110.0, yi=17.0, yo=31.0, zf=8.0, zk=34.0, zd=80.0, rw=11.0, xr=16.0, hub=64.0)
# yi/yo = Innen-/Aussenflaeche der Seitenrahmen, zf = Unterkante der Seitenwaende = Oberkante Schemelboden,
# zk = Schemeldeckel, zd = Oberdeck, rw = Radius Hinterrad (Reifen 1,9 m), hub = Unterkante Spreader.
# Kugelrollen vorn: Bauhoehe = zf - T (6,5 mm bei 1,5 mm Material).

def phw_draht():
    """y-Lage des Fahrdrahts (Mitte rechter Seitenrahmen)."""
    return -(PHW["yi"] + PHW["yo"]) / 2

def cs_portalhubwagen():
    p = PHW; T = min(h0lib.T, 1.5); L, yi, yo = p["L"], p["yi"], p["yo"]; t = []
    H = p["zd"] - p["zf"]; zl = lambda z: z - p["zf"]
    bi = yo - yi - 2 * T                                   # lichte Weite im Seitenrahmen
    fenster = [box(8, zl(40), L / 2 - 6, zl(72)), box(L / 2 + 6, zl(40), L - 8, zl(72))]
    bw = yo - yi; yd_b = bw / 2                            # Draht in Boden-Koordinaten (Mitte des Bodens)
    for sd in ("rechts", "links"):
        t.append(Teil(f"Portalhubwagen - Seite aussen {sd}", box(0, 0, L, H), fenster + [Point(p["xr"], zl(p["rw"])).buffer(2.0, 16)],
                      [[(2, zl(p["zk"]) + 2), (L - 2, zl(p["zk"]) + 2)]]))
        t.append(Teil(f"Portalhubwagen - Seite innen {sd}", box(0, 0, L, H), fenster + [box(L / 2 - 1.6, zl(38), L / 2 + 1.6, zl(76))]))
        g = box(0, 0, L, bw); hb = [Point(L - 12 + sx * 4, yd_b).buffer(1.1, 12) for sx in (-1, 1)]     # Kugelrolle (M2)
        if sd == "rechts":                                 # b = 0 aussen (y = -yo)
            g = g.union(box(L - 16, -5, L, 0.01))           # Lasche fuer den Marken-Sensor (7 mm rechts vom Draht)
            hb += [Point(L - 6, yd_b).buffer(1.1, 12)]                                             # Tastarm-Drehpunkt (M2)
            hb += [Point(L - CS["dc"], yd_b + sy * CS["kontakt"]).buffer(0.8, 12) for sy in (-1, 1)]
            t.append(Teil(f"Portalhubwagen - Sensorklotz 1", box(0, 0, 6, 6))); t.append(Teil(f"Portalhubwagen - Sensorklotz 2", box(0, 0, 6, 6)))
        t.append(Teil(f"Portalhubwagen - Schemelboden {sd}", g, hb))
        t.append(Teil(f"Portalhubwagen - Schemeldeckel {sd}", box(0, 0, L, bi)))
        for j in (1, 2, 3):
            r = p["rw"] - (0.8 if j == 2 else 0.0)                                       # mittlere Scheibe: Rille fuer O-Ring
            t.append(Teil(f"Portalhubwagen - Rad {sd} {j}", Point(0, 0).buffer(r, 40), [Point(0, 0).buffer(1.55, 16).intersection(box(-1.55, -1.2, 1.55, 5))]))
    t.append(Teil("Portalhubwagen - Tastarm", unary_union([Point(0, 0).buffer(3, 24), box(0, -2, 16, 2), Point(16, 0).buffer(3, 24)]),
                  [Point(0, 0).buffer(1.1, 12), Point(16, 0).buffer(1.6, 16)]))
    t.append(Teil("Portalhubwagen - Oberdeck", box(0, -yo, L - 8, yo), [Point(L / 2 - 4 - 4, 0).buffer(1.5, 16)],
                  [[(x, -yo + 1), (x, yo - 1)] for x in frange(3, L - 10, 4)]))
    # Hubwerk: SG90 liegend, Trommel auf dem Servohebel (Achse y), Seil mittig durch das Oberdeck
    for nm, r in (("Bord 1", 13.0), ("Kern", 11.0), ("Bord 2", 13.0)):
        t.append(Teil(f"Portalhubwagen - Hubtrommel {nm}", Point(0, 0).buffer(r, 48), [Point(0, 0).buffer(1.1, 12)]))
    t.append(Teil("Portalhubwagen - Servobock", box(0, 0, 24, 18), [box(5.5, 2, 18.5, 14)]))
    # Spreader 20 ft mit Haftmagnet, Fuehrungszapfen in den Schlitzen
    Ls, Bs = mm(6058), mm(2438) - 2
    t.append(Teil("Portalhubwagen - Spreader", unary_union([box(-Ls / 2, -Bs / 2, Ls / 2, Bs / 2), box(-1.3, -yi - 1.2, 1.3, yi + 1.2)]),
                  [box(-Ls / 2 + 4, -Bs / 2 + 4, -14, Bs / 2 - 4), box(14, -Bs / 2 + 4, Ls / 2 - 4, Bs / 2 - 4), Point(0, 0).buffer(1.6, 16)]))
    for j in (1, 2): t.append(Teil(f"Portalhubwagen - Magnetring {j}", Point(0, 0).buffer(12, 48), [Point(0, 0).buffer(10.2, 48)]))
    # Kabine vorn rechts, Maschinenhaus (Akku, ESP32-C3, Motortreiber, Servo) in der Mitte
    t += gebaeude("Portalhubwagen Kabine", 22, 20, 18, 0, "blech", "blech", [oeffnung(11, 7, 16, 8)], [], [oeffnung(10, 7, 14, 8)], [],
                  ueberstand=0.8, boden=True)
    t += gebaeude("Portalhubwagen Maschinenhaus", 40, 48, 30, 0, "blech", "blech", [oeffnung(20, 18, 24, 6, cols=3, rows=1)],
                  [oeffnung(20, 18, 24, 6, cols=3, rows=1)], [oeffnung(12, 0, 7, 16, "tuer")], [], ueberstand=0.8, boden=False)
    c = gebaeude("Portalhubwagen Container", mm(6058), mm(2438), mm(2591) - 2 * T, 0, "blech", "glatt", [], [], [], [], ueberstand=0)
    container_haftmarke(c); t += c
    for q in t: q.duenn = True                             # Fahrzeug immer aus 1,5 mm (Gewicht)
    return t

def lay_cs_portalhubwagen(t, x0=0.0, y0=0.0):
    p = PHW; T = min(h0lib.T, 1.5); L, yi, yo = p["L"], p["yi"], p["yo"]; zf = p["zf"]
    P = lambda x, y, z: (x0 + x, y0 + y, z)
    for sd, sg in (("rechts", -1), ("links", 1)):
        for q in finde(t, f"Portalhubwagen - Seite aussen {sd}"): setze(q, lambda a, b, sg=sg: P(a, sg * yo, zf + b), (0, sg, 0))
        for q in finde(t, f"Portalhubwagen - Seite innen {sd}"): setze(q, lambda a, b, sg=sg: P(a, sg * yi, zf + b), (0, -sg, 0))
        for q in finde(t, f"Portalhubwagen - Schemelboden {sd}"):                     # unter beiden Waenden, b = 0 aussen
            setze(q, lambda a, b, sg=sg: P(a, sg * (yo - b), zf - T), (0, 0, 1))
        y0d = -(yo - T) if sg < 0 else yi + T
        for q in finde(t, f"Portalhubwagen - Schemeldeckel {sd}"): setze(q, lambda a, b, y0d=y0d: P(a, y0d + b, p["zk"]), (0, 0, 1))
        for j in (1, 2, 3):                                                               # Hinterrad aussen auf der Abtriebswelle
            yy = sg * (yo + 0.5 + j * T)
            for q in finde(t, f"Portalhubwagen - Rad {sd} {j}"): setze(q, lambda a, b, yy=yy: P(p["xr"] + a, yy, p["rw"] + b), (0, sg, 0))
        yc = sg * (yi + yo) / 2
        t += quader3d(f"Portalhubwagen - Schneckengetriebe {sd}", x0 + p["xr"] - 6, y0 + yc - 5, zf + 0.2, 12, 10, 11, "metall")
        t += drehteile.stab3d(f"Portalhubwagen - Motor N20 {sd}", P(p["xr"] + 6, yc, zf + 6.5), P(p["xr"] + 26, yc, zf + 6.5), 5.0)
        t += drehteile.stab3d(f"Portalhubwagen - Abtriebswelle {sd}", P(p["xr"], sg * (yo - T - 0.2), p["rw"]), P(p["xr"], sg * (yo + 0.5 + 3 * T + 1), p["rw"]), 1.5)
        t += drehteile.stab3d(f"Portalhubwagen - Kugelrolle {sd}", P(L - 12, yc, 0.3), P(L - 12, yc, zf - T), 4.0)
    yd = phw_draht()
    for q in finde(t, "Portalhubwagen - Tastarm"): setze(q, lambda a, b: P(L - 6 + a, yd + b, zf - 2 * T - 0.3), (0, 0, 1))
    t += drehteile.stab3d("Portalhubwagen - Lenkmagnet 3x5", P(L + 10, yd, 1.0), P(L + 10, yd, 6.0), 1.5)
    for j in (1, 2):
        for q in finde(t, f"Portalhubwagen - Sensorklotz {j}"): setze(q, lambda a, b, j=j: P(L - 13 + a, yd - 7 - 3 + b, zf - T - j * T), (0, 0, 1))
    t += quader3d("Portalhubwagen - Marken-Sensor", x0 + L - 12, y0 + yd - 7 - 2, zf - 4 * T - 0.1, 4, 4, 1.4, "metall")
    for sy in (-1, 1):
        t += drehteile.stab3d(f"Portalhubwagen - Ladekontakt {sy:+d}", P(L - CS["dc"], yd + sy * CS["kontakt"], 0.3), P(L - CS["dc"], yd + sy * CS["kontakt"], zf - T), 0.6)
    # Oberdeck, Hubwerk, Aufbauten
    for q in finde(t, "Portalhubwagen - Oberdeck"): setze(q, lambda a, b: P(4 + a, b, p["zd"]), (0, 0, 1))
    zt = p["zd"] + T; xs = L / 2 - 4.0; zh = zt + 16.0                               # Trommelachse (y-Richtung)
    for q in finde(t, "Portalhubwagen - Servobock"): setze(q, lambda a, b: P(xs - 12 + a, -12.0, zt + b), (0, -1, 0))
    t += quader3d("Portalhubwagen - Servo SG90", x0 + xs - 6, y0 - 12.0 + 0.2, zt + 4, 12, 23, 12, "metall")
    for i, nm in enumerate(("Bord 1", "Kern", "Bord 2")):
        yy = 11.2 + (i + 1) * T
        for q in finde(t, f"Portalhubwagen - Hubtrommel {nm}"): setze(q, lambda a, b, yy=yy: P(xs + a, yy, zh + b), (0, 1, 0))
    # Spreader und Container (Seil laeuft von der Trommel senkrecht durch das Oberdeck)
    zs = p["hub"]; xsp = xs - 4.0
    for q in finde(t, "Portalhubwagen - Spreader"): setze(q, lambda a, b: P(xsp + a, b, zs), (0, 0, 1))
    t += drehteile.stab3d("Portalhubwagen - Haftmagnet 20 mm", P(xsp, 0, zs - 6.0), P(xsp, 0, zs - 0.01), 10.0)
    for j in (1, 2):
        for q in finde(t, f"Portalhubwagen - Magnetring {j}"): setze(q, lambda a, b, j=j: P(xsp + a, b, zs - j * T), (0, 0, 1))
    platziere(gruppe(t, "Portalhubwagen Container"), x0 + xsp - mm(6058) / 2, y0 - mm(2438) / 2, zs - 6.0 - mm(2591) - 0.2)
    t.append(seil("Portalhubwagen Hubseil", P(xsp, 0, zs + T), P(xsp, 0, p["zd"] + T + 1)))
    platziere(gruppe(t, "Portalhubwagen Kabine"), x0 + L - 30, y0 - yo + 1, zt)
    platziere(gruppe(t, "Portalhubwagen Maschinenhaus"), x0 + xs - 20, y0 - 24, zt)

# ---------- Containerbruecke (Portal-Containerkran) ueber drei Spuren ----------
# Portal faehrt auf zwei Kranschienen in x (Gleisrichtung) und ueberspannt drei Spuren im Abstand "abstand":
# Gleis 1 (y = 0), Gleis 2 (y = abstand) und eine Abstellflaeche ohne Gleis (y = 2 * abstand).
# Katze und Fahrerkabine laufen UNTER der Bruecke zwischen den beiden Traegern: Laufraeder MF105ZZ auf
# Laufschienen am Unterrand der Traeger, Antrieb 28BYJ-48 mit Ritzel auf einer Zahnstange, Hubwerk auf dem
# Katzdeck, Kabine darunter. Spreader mit Haftmagnet; Container brauchen eine Stahl-Unterlegscheibe (M4)
# in der Dachmitte (Markierung im Container-Modell).
CB = dict(abstand=77.5, zft=165.0, hg=34.0, xg=40.0, wl=6.0, pos=150.0, katze=77.5, hub=95.0, bahn=320.0,
          lk=70.0, yw=25.0, deck=40.0, W0=10.0, xo=-15.0)
# zft = Unterkante Brueckentraeger ueber der Kranschiene, hg = Traegerhoehe, xg = Aussenseite der Traeger (von der
# Kranmitte), wl = Breite der Laufschienen, katze = Lage der Katzmitte (y), hub = Unterkante Spreader (z)

def cb_h():
    p = CB; h = fw_hoehen(); ta = TA(); T_ = T
    yc = p["abstand"]; R = 1.5 * p["abstand"]                 # Mitte der drei Spuren, halber Schienenabstand
    yA, yB = yc - R - 2.5, yc + R + 2.5                        # Aussenflaechen der Portalstuetzen
    xl0 = p["xg"] - T_ - p["wl"]                               # Innenkante der Laufschienen
    xs = xl0 - MF105["bund_B"] - 0.5                           # Aussenflaeche der Katz-Seitenwaende
    zd = p["zft"] - p["deck"]                                  # Unterkante Katzdeck
    nr = max(1, int(round(3.0 / T_)))                          # Lagen von Zahnstange und Ritzel
    return dict(yc=yc, R=R, yA=yA, yB=yB, Lg=yB - yA, xl0=xl0, xs=xs, zd=zd, nr=nr,
                zw=p["zft"] + T_ + MF105["D"] / 2,             # Radachse der Katze
                zp=p["zft"] + 12.0,                            # Ritzelachse (Motorwelle)
                y0l=yA + 2 * ta, Ll=yB - yA - 4 * ta,          # Laufschienen/Zahnstange zwischen den Endtraegern
                Hf=p["zft"] - h["top"], XT=p["xg"] + 1.5, XB=FW["lf"] / 2)

def cb_W0():
    """Halber Abstand der Lagerwangen des Hubwerks (bei 3 mm breiter, damit die Seilbahnen Platz haben)."""
    return max(CB["W0"], 3 * T + (TA() + 0.3) / 2 + 0.5)

def cb_seile():
    """x-Lage der beiden Hubseile (Mitte der Trommelkerne) relativ zur Kranmitte."""
    p = CB; ta = TA(); W0 = cb_W0()
    return (p["xo"] - W0 + ta + 1.5 * T, p["xo"] + W0 - 0.3 - 1.5 * T)

def zahnstange(name, L, m=1.0, hk=4.0):
    """Zahnstange, Zaehne nach unten (b = 0 Zahnkopf, Teilungslinie bei b = m)."""
    tn = math.tan(math.radians(20)); pt = math.pi * m
    zaehne = []
    for i in range(int(L / pt)):
        xc = pt * (i + 0.5); sp = 0.25 * m                        # Flankenspiel
        wt = pt / 2 - 2 * m * tn - sp; wr = pt / 2 + 2 * 1.25 * m * tn - sp
        zaehne.append(Polygon([(xc - wt / 2, 0), (xc + wt / 2, 0), (xc + wr / 2, 2.25 * m), (xc - wr / 2, 2.25 * m)]))
    return Teil(name, unary_union([box(0, 2.25 * m - 0.01, L, 2.25 * m + hk)] + zaehne))

def containerbruecke():
    p = CB; ch = cb_h(); ta = TA(); h = fw_hoehen(); t = []
    for s in (1, 2): t.append(Teil(f"Kranschiene {s}", box(0, 0, p["bahn"], 4.0), [], [[(x, 0.6), (x, 3.4)] for x in frange(5, p["bahn"] - 2, 6)]))
    t += fahrwerk("Portalfahrwerk", ch["R"], mf105=True)
    # Portalstuetzen (A-Rahmen) auf den Fussplatten, Traeger liegen oben auf
    XT, XB, Hf = ch["XT"], ch["XB"], ch["Hf"]
    for s in ("A", "B"):
        g = Polygon([(XT - XB, 0), (XT + XB, 0), (2 * XT, Hf), (0, Hf)])
        g = g.difference(Polygon([(XT - XB + 12, -1), (XT + XB - 12, -1), (2 * XT - 14, Hf - 16), (14, Hf - 16)]))
        t.append(trag(Teil(f"Portal - Stuetze {s}", g, [], [[(16, Hf - 8), (2 * XT - 16, Hf - 8)]])))
    # Bruecke: zwei Fachwerktraeger, Endtraeger, Laufschienen unten innen, Zahnstange an Traeger 1
    for k in (1, 2):
        q = fw_traeger(f"Bruecke - Traeger {k}", ch["Lg"], p["hg"], gurt=2.0, stab=1.2, end=2.5)
        q.outer = q.outer.intersection(box(0, 0, ch["Lg"], p["hg"])); t.append(q)
        t.append(trag(Teil(f"Bruecke - Endtraeger {k}", box(0, 0, 2 * (p["xg"] - T), p["hg"]), [box(8, 6, 2 * (p["xg"] - T) - 8, p["hg"] - 6)])))
        t.append(Teil(f"Bruecke - Laufschiene {k}", box(0, 0, ch["Ll"], p["wl"])))
    t.append(Teil("Bruecke - Zahnstangenleiste", box(0, 0, ch["Ll"], 2.25 + 4.0)))
    for j in range(1, ch["nr"] + 1): t.append(zahnstange(f"Bruecke - Zahnstange {j}", ch["Ll"]))
    t.append(Teil("Bruecke - Maschinenhausboden", box(0, 0, 2 * p["xg"], 40.0)))
    t += gebaeude("Maschinenhaus", 2 * p["xg"] - 6, 34, 22, 0, "blech", "blech", [oeffnung(20, 10, 14, 6, cols=2, rows=1)], [],
                  [oeffnung(10, 0, 6, 14, "tuer")], [], ueberstand=1.0, boden=False)
    # Katze: zwei Seitenwaende mit je zwei Raedern MF105ZZ, Fahrmotor mit Ritzel an Seitenwand 1, Deck mit Hubwerk
    lk, yw, zd, xs = p["lk"], p["yw"], ch["zd"], ch["xs"]; mo = SBU["motor"]; hs = p["zft"] + 26.0 - zd
    for k in (1, 2):
        hol = [Point(lk / 2 + sy * yw, ch["zw"] - zd).buffer(MF105["d"] / 2 + 0.05, 24) for sy in (-1, 1)]
        if k == 1:
            ym = lk / 2 - 10.0
            hol += [Point(ym, ch["zp"] - zd).buffer(mo["bund"] / 2 + 0.3, 32)] + [Point(ym + sy * mo["lochabstand"] / 2, ch["zp"] + mo["versatz"] - zd).buffer(mo["loch"] / 2, 24) for sy in (-1, 1)]
        t.append(trag(Teil(f"Katze - Seitenwand {k}", box(0, 0, lk, hs), hol)))
    for j in range(1, ch["nr"] + 1):
        q = zahnrad(f"Katze - Ritzel {j}", 12, 1.0, 3.0)
        q.holes = [Point(0, 0).buffer(2.55, 32).intersection(box(-1.55, -5, 1.55, 5))]; t.append(q)
    xi = xs - ta; ys_ = cb_seile()
    t.append(trag(Teil("Katze - Deck", box(-xi, -lk / 2, xi, lk / 2), [Point(x, 0).buffer(1.5, 16) for x in ys_])))
    W0 = cb_W0()
    for k in (1, 2): t.append(trag(Teil(f"Hubwerk - Lagerwange {k}", box(0, 0, 24, 16))))
    for nm, r in (("Bord 1", 7.0), ("Kern 1", 4.0), ("Bord 2", 7.0), ("Bord 3", 7.0), ("Kern 2", 4.0), ("Bord 4", 7.0)):
        t.append(Teil(f"Hubwerk - Trommel {nm}", Point(0, 0).buffer(r, 40), [Point(0, 0).buffer(1.5, 16)]))
    t.append(trag(zahnrad("Hubwerk - Zahnrad", 24, 1.0, 3.0)))
    rz = zahnrad("Hubwerk - Ritzel", 12, 1.0, 3.0); rz.outer = affinity.rotate(rz.outer, 15.0, origin=(0, 0))
    rz.holes = [Point(0, 0).buffer(2.55, 32).intersection(box(-1.55, -5, 1.55, 5))]; t.append(trag(rz))
    t.append(trag(Teil("Hubwerk - Motorplatte", box(0, 0, 42, 34),
                       [Point(21, 10).buffer(mo["bund"] / 2 + 0.3, 40)] + [Point(21 + sy * mo["lochabstand"] / 2, 10 + mo["versatz"]).buffer(mo["loch"] / 2, 24) for sy in (-1, 1)])))
    # Fahrerkabine unter dem Katzdeck (am Ende ohne Spreader)
    t += gebaeude("Kabine", 24, 18, 18, 0, "blech", "blech", [oeffnung(12, 7, 16, 8)], [oeffnung(12, 7, 16, 8)],
                  [oeffnung(9, 7, 12, 8)], [], ueberstand=0, boden=True)
    # Spreader (40 ft) mit Haftmagnet in der Mitte
    Ls = mm(12192); Bs = mm(2438) - 2
    for k in (1, 2): t.append(Teil(f"Spreader - Laengstraeger {k}", box(0, 0, Ls, 6.0), [], [[(x, 1), (x, 5)] for x in frange(6, Ls - 4, 12)]))
    for k in range(1, 5): t.append(Teil(f"Spreader - Quertraeger {k}", box(0, 0, Bs - 2 * T, 6.0)))
    xsm = (ys_[0] + ys_[1]) / 2
    t.append(Teil("Spreader - Kopfplatte", box(-16, -Bs / 2, 16, Bs / 2), [Point(x - xsm, 0).buffer(0.8, 12) for x in ys_] + [Point(0, 0).buffer(1.6, 16), Point(-3.5, 0).buffer(1.55, 16)]))
    for j in range(1, 3): t.append(Teil(f"Spreader - Magnetring {j}", Point(0, 0).buffer(12, 48), [Point(0, 0).buffer(10.2, 48)]))
    for k in range(1, 5):
        t.append(Teil(f"Spreader - Fuehrung {k}", Polygon([(0, 0), (4, 0), (4, 6), (0, 9)])))      # Flipper an den Ecken (40 ft)
    # Abstellflaeche (dritte Spur ohne Gleis) und Beispiel-Container am Spreader
    t.append(Teil("Abstellflaeche", box(0, 0, p["bahn"], p["abstand"] - 12), [], textur(box(0, 0, p["bahn"], p["abstand"] - 12), "beton")))
    c = gebaeude("Beispielcontainer", mm(12192), mm(2438), mm(2591) - 2 * T, 0, "blech", "glatt", [], [], [], [], ueberstand=0)
    container_haftmarke(c); t += c
    return t

def lay_containerbruecke(t):
    p = CB; ch = cb_h(); ta = TA(); h = fw_hoehen(); pos = p["pos"]; yc, R = ch["yc"], ch["R"]
    for s, y in ((1, yc - R - 2.5), (2, yc + R - 1.5)):
        for q in finde(t, f"Kranschiene {s}"): setze(q, lambda a, b, y=y: (a, y + b, 0.0), (0, 0, 1))
    lay_fahrwerk(t, "Portalfahrwerk", R, 0.0, yc, 0.0, 0, pos, p["bahn"], mf105=True)
    XT = ch["XT"]
    for s, yy, sg in (("A", ch["yA"], -1), ("B", ch["yB"], 1)):
        for q in finde(t, f"Portal - Stuetze {s}"): setze(q, lambda a, b, yy=yy: (pos - XT + a, yy, h["top"] + b), (0, sg, 0))
    zft, xg = p["zft"], p["xg"]
    for k, sx in ((1, 1), (2, -1)):
        for q in finde(t, f"Bruecke - Traeger {k}"): setze(q, lambda a, b, sx=sx: (pos + sx * xg, ch["yA"] + a, zft + b), (sx, 0, 0))
        x0k = pos + (xg - T - p["wl"] if sx > 0 else -(xg - T))
        for q in finde(t, f"Bruecke - Laufschiene {k}"): setze(q, lambda a, b, x0k=x0k: (x0k + b, ch["y0l"] + a, zft), (0, 0, 1))
    for k, (ye, sg) in enumerate(((ch["yA"] + ta, -1), (ch["yB"] - ta, 1)), 1):
        for q in finde(t, f"Bruecke - Endtraeger {k}"): setze(q, lambda a, b, ye=ye: (pos - (xg - T) + a, ye, zft + b), (0, sg, 0))
    zr = ch["zp"] + 6.0 - 1.0                                   # Zahnkopf der Zahnstange (Teilungslinie = Ritzel oben)
    for q in finde(t, "Bruecke - Zahnstangenleiste"): setze(q, lambda a, b: (pos + xg - T, ch["y0l"] + a, zr + b), (1, 0, 0))
    for j in range(1, ch["nr"] + 1):
        xj = pos + xg - 2 * T - (j - 1) * T
        for q in finde(t, f"Bruecke - Zahnstange {j}"): setze(q, lambda a, b, xj=xj: (xj, ch["y0l"] + a, zr + b), (1, 0, 0))
    ym = ch["yB"] - 2 * ta - 40.0
    for q in finde(t, "Bruecke - Maschinenhausboden"): setze(q, lambda a, b: (pos - xg + a, ym + b, zft + p["hg"]), (0, 0, 1))
    platziere(gruppe(t, "Maschinenhaus"), pos - xg + 3, ym + 3, zft + p["hg"] + T)
    # Katze
    yk, lk, yw, zd, xs = p["katze"], p["lk"], p["yw"], ch["zd"], ch["xs"]; mo = SBU["motor"]
    for k, sx in ((1, 1), (2, -1)):
        for q in finde(t, f"Katze - Seitenwand {k}"): setze(q, lambda a, b, sx=sx: (pos + sx * xs, yk - lk / 2 + a, zd + b), (sx, 0, 0))
        xl0 = ch["xl0"]
        for sy in (-1, 1):
            yy = yk + sy * yw; m = MF105
            t += drehteile.stab3d(f"Katze - Laufrad MF105ZZ {k}{'vh'[sy > 0]}", (pos + sx * xl0, yy, ch["zw"]), (pos + sx * (xl0 + m["B"] - m["bund_B"]), yy, ch["zw"]), m["D"] / 2)
            t += drehteile.stab3d(f"Katze - Laufrad MF105ZZ {k}{'vh'[sy > 0]} Bund", (pos + sx * (xl0 - m["bund_B"]), yy, ch["zw"]), (pos + sx * xl0, yy, ch["zw"]), m["bund_D"] / 2)
    yr = yk - 10.0                                                # Fahrmotor und Ritzel
    t += drehteile.stab3d("Katze - Fahrmotor 28BYJ-48", (pos + xs - ta, yr, ch["zp"] + mo["versatz"]), (pos + xs - ta - mo["laenge"], yr, ch["zp"] + mo["versatz"]), mo["koerper"] / 2)
    # Zahnphase: Ritzel so drehen, dass es in die Zahnstange greift (kleinste Ueberschneidung)
    zs_ = finde(t, "Bruecke - Zahnstange 1")
    if zs_:
        rack = affinity.translate(zs_[0].outer, ch["y0l"] - yr, zr - ch["zp"])
        for q in [q for j in range(1, ch["nr"] + 1) for q in finde(t, f"Katze - Ritzel {j}")]:
            if getattr(q, "_phase", False): continue
            fl = [(affinity.rotate(q.outer, w, origin=(0, 0)).intersection(rack).area, w) for w in [i * 0.25 for i in range(120)]]
            amin = min(a for a, _ in fl); frei = [w for a, w in fl if a <= amin + 1e-6]
            q.outer = affinity.rotate(q.outer, (min(frei) + max(frei)) / 2, origin=(0, 0)); q._phase = True
    for j in range(1, ch["nr"] + 1):
        xj = pos + xg - 2 * T - (j - 1) * T
        for q in finde(t, f"Katze - Ritzel {j}"): setze(q, lambda a, b, xj=xj: (xj, yr + a, ch["zp"] + b), (1, 0, 0))
    for q in finde(t, "Katze - Deck"): setze(q, lambda a, b: (pos + a, yk + b, zd), (0, 0, 1))
    # Hubwerk auf dem Deck: Trommelachse in x, Seile bei y = yk
    W0, xo = cb_W0(), p["xo"]; zk = zd; zh = zk + ta + 10.0; yd = yk - 4.0
    for k, x in ((1, xo - W0), (2, xo + W0 + ta)):
        for q in finde(t, f"Hubwerk - Lagerwange {k}"): setze(q, lambda a, b, x=x: (pos + x, yd - 12 + a, zk + ta + b), (-1, 0, 0) if k == 1 else (1, 0, 0))
    x1 = xo - W0 + ta; x2 = xo + W0 - 0.3 - 3 * T
    for nm, x in (("Bord 1", x1), ("Kern 1", x1 + T), ("Bord 2", x1 + 2 * T), ("Bord 3", x2), ("Kern 2", x2 + T), ("Bord 4", x2 + 2 * T)):
        for q in finde(t, f"Hubwerk - Trommel {nm}"): setze(q, lambda a, b, x=x: (pos + x + T, yd + a, zh + b), (1, 0, 0))
    xz = pos + xo + W0 + ta + 1.0 + ta
    for q in finde(t, "Hubwerk - Zahnrad"): setze(q, lambda a, b: (xz, yd + a, zh + b), (1, 0, 0))
    for q in finde(t, "Hubwerk - Ritzel"): setze(q, lambda a, b: (xz, yd + 18 + a, zh + b), (1, 0, 0))
    xmp = xz + ta + 1.0
    for q in finde(t, "Hubwerk - Motorplatte"): setze(q, lambda a, b: (xmp, yd + 18 - 21 + a, zk + ta + b), (1, 0, 0))
    t += drehteile.stab3d("Hubwerk - Schrittmotor 28BYJ-48", (xmp, yd + 18, zh + mo["versatz"]), (xmp + mo["laenge"], yd + 18, zh + mo["versatz"]), mo["koerper"] / 2)
    # Kabine unter dem Deck am Ende ohne Spreader
    platziere(gruppe(t, "Kabine"), pos - 12, yk - lk / 2, zd - 18 - 2 * T)
    # Spreader mit Container an den Seilen (y = yk)
    zs = p["hub"]; Ls = mm(12192); Bs = mm(2438) - 2; ys = yk; sl = cb_seile(); xsm = pos + (sl[0] + sl[1]) / 2
    for k, sg in ((1, -1), (2, 1)):
        for q in finde(t, f"Spreader - Laengstraeger {k}"): setze(q, lambda a, b, sg=sg: (xsm - Ls / 2 + a, ys + sg * Bs / 2, zs + b), (0, sg, 0))
    for k, x in ((1, -Ls / 2 + 6), (2, -20.0), (3, 20.0), (4, Ls / 2 - 6)):
        for q in finde(t, f"Spreader - Quertraeger {k}"): setze(q, lambda a, b, x=x: (xsm + x, ys - Bs / 2 + T + a, zs + b), (1, 0, 0))
    for q in finde(t, "Spreader - Kopfplatte"): setze(q, lambda a, b: (xsm + a, ys + b, zs + 6), (0, 0, 1))
    t += drehteile.stab3d("Spreader - Haftmagnet 20 mm", (xsm, ys, zs), (xsm, ys, zs + 6.0 - 0.01), 10.0)
    for j in (1, 2):
        for q in finde(t, f"Spreader - Magnetring {j}"): setze(q, lambda a, b, j=j: (xsm + a, ys + b, zs + 6 - j * T), (0, 0, 1))
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)), 1):
        for q in finde(t, f"Spreader - Fuehrung {k}"):
            setze(q, lambda a, b, sx=sx, sy=sy: (xsm + sx * (Ls / 2 + T), ys + sy * (Bs / 2 + a), zs + 6 - b), (sx, 0, 0))
    platziere(gruppe(t, "Beispielcontainer"), xsm - mm(12192) / 2, ys - mm(2438) / 2, zs - mm(2591) - 0.2)
    for x in (pos + sl[0], pos + sl[1]):
        t.append(seil(f"Hubseil {x - pos:+.0f}", (x, ys, zs + 6 + T), (x, yd + 4.0, zh)))
    # Spuren: Gleis 1 und 2, Abstellflaeche
    for q in finde(t, "Abstellflaeche"): setze(q, lambda a, b: (a, 2 * p["abstand"] - (p["abstand"] - 12) / 2 + b, 0.0), (0, 0, 1))
    gleis3d(t, "Gleis 1", [(-30, 0.0, 0, 1), (p["bahn"] + 30, 0.0, 0, 1)])
    gleis3d(t, "Gleis 2", [(-30, p["abstand"], 0, 1), (p["bahn"] + 30, p["abstand"], 0, 1)])

def ach_containerbruecke(t):
    p = CB; ch = cb_h(); ta = TA(); pos = p["pos"]
    ach_fahrwerk(t, "Portalfahrwerk", ch["R"], 0.0, ch["yc"], 0.0, 0, pos, mf105=True)
    for k, sx in ((1, 1), (2, -1)):
        for sy in (-1, 1):
            drehteile.achse(t, "Katze Radschraube M5", (pos + sx * (ch["xs"] - ta - 0.5), p["katze"] + sy * p["yw"], ch["zw"]), (sx, 0, 0),
                            ta + 0.5 + MF105["B"] + 1.5, 5.0, melden=False)
    zh = ch["zd"] + ta + 10.0
    drehteile.achse(t, "Hubwerk Trommelachse", (pos + p["xo"] - cb_W0() - ta - 0.5, p["katze"] - 4.0, zh), (1, 0, 0), 2 * cb_W0() + 3 * ta + 2.5, 3.0,
                    fest=("Hubwerk - Trommel", "Hubwerk - Zahnrad"))

# Teile unter der Anlagenplatte: in der Gesamtansicht ausgeblendet, eigene Detailansicht (detail/funktion_detail.py)
UNTER_ANLAGE = {"Kettenkarussell": ("Antrieb - ", "Kettenkarussell Achse"), "Drehkran": ("Antrieb - ", "Hubseil 4", "Drehkran Rohr"), "Lokschuppen_Tore": ("Kurbel", "Achse")}

LAYOUT = {"Containerbruecke": lay_containerbruecke, "CarSystem_Portalhubwagen": lay_cs_portalhubwagen, "CarSystem_PKW": lay_cs_pkws, "CarSystem_Fahrbahn": lay_cs_fahrbahn, "CarSystem_Ladestation": lay_cs_ladestation, "CarSystem_Fahrzeuge": lay_cs_fahrzeuge, "Schaufelradbagger": lay_schaufelradbagger, "Portaldrehkran": lay_portaldrehkran, "Brueckenkran": lay_brueckenkran, "Freibad": lay_freibad, "Campingplatz": lay_campingplatz, "Winzerhaus": lay_winzerhaus, "Sportplatz": lay_sportplatz, "Klaeranlage": lay_klaeranlage, "Umspannwerk": lay_umspannwerk, "Steinbruch": lay_steinbruch, "Kieswerk": lay_kieswerk, "Kettenkarussell": lay_kettenkarussell, "Leuchtturm": lay_leuchtturm, "Ampelkreuzung": lay_ampelkreuzung, "Drehkran": lay_drehkran, "Klappbruecke": lay_klappbruecke, "Lokschuppen_Tore": lay_lokschuppen_tore, "Schiebebuehne": lay_schiebebuehne, "Bahnuebergang": lay_bahnuebergang, "Flussbruecke_Fachwerk": lay_fachwerkbruecke, "Haltepunkt": lay_haltepunkt, "Besandungsanlage": lay_besandung,
          "Gleiswaage": lay_gleiswaage, "Bahnmeisterei": lay_bahnmeisterei,
          "Eckhaus_Gruenderzeit": lay_eckhaus, "Plattenbau": lay_plattenbau, "Reihenhauszeile": lay_reihenhaeuser,
          "Kino": lay_kino, "Hotel": lay_hotel, "Supermarkt": lay_supermarkt, "Baeckerei": lay_baeckerei,
          "Kesselhaus_Schornstein": lay_kesselhaus, "Silo_Verladebruecke": lay_silo, "Bahnhof": lay_bahnhof,
          "Saegewerk": lay_saegewerk, "Wassermuehle": lay_wassermuehle, "Kraftwerk": lay_kraftwerk,
          "Hochhaus": lay_hochhaus, "Wasserturm": lay_wasserturm, "Brueckenstellwerk": lay_brueckenstellwerk,
          "Seilbahn": lay_seilbahn,
          "Tunnelportal_1gleisig": lambda t: lay_tunnel(t, "Tunnelportal 1-gleisig"),
          "Tunnelportal_2gleisig": lambda t: lay_tunnel(t, "Tunnelportal 2-gleisig"),
          "Bruecke_gerade": lay_bruecke_gerade, "Bruecke_Kurve_R2": lay_bruecke_kurve,
          "Fussgaengerueberfuehrung": lay_fussgaenger,
          "Kirche": lay_kirche, "Tankstelle": lay_tankstelle, "Baeume": lay_baeume, "Windrad": lay_windrad,
          "Portalkran": lay_portalkran, "Burgruine": lay_burgruine, "Bogenviadukt": lay_bogenviadukt, "Natursteinviadukt": lay_natursteinviadukt,
          "Kiosk": lay_kiosk,
          "Weichenantrieb_SG90": lay_weichenantrieb, "Signale_SMD": lay_signale, "Weichenantrieb_CGleis": lay_weichenantrieb_cgleis,
          "Riesenrad": lay_riesenrad, "Strassenlampen": lay_strassenlampen, "Karussell": lay_karussell, "Achterbahn": lay_achterbahn,
          "TiRail_Pi_Gehaeuse": lay_pi_gehaeuse, "TiRail_Servohalter_SG90": lay_servo_halter, "TiRail_Stellpult": lay_stellpult,
          "Felswaende_Stuetzmauern": lay_felsen_mauern, "Zaeune_Gelaender": lay_zaeune, "Masten_Trafoturm": lay_masten,
          "Bootshaus_Steg": lay_bootshaus, "Hochsitz_Jagdhuette": lay_jagd, "Spielplatz_Schrebergarten": lay_spiel_garten,
          "Baeume_Hecken_Straeucher": lay_baeume2,
          "Haeuserzeile": lay_haeuserzeile, "Bauernhof_Nebengebaeude": lay_bauernhof, "Rathaus": lay_rathaus,
          "Schule_Post_Polizei": lay_schule_post_polizei, "Laeden": lay_laeden, "Autowerkstatt_Garagen": lay_werkstatt,
          "Parkhaus": lay_parkhaus, "Kapelle_Wegkreuz_Bildstock": lay_kapelle, "Windmuehle": lay_windmuehle,
          "Gasometer": lay_gasometer, "Kuehlturm": lay_kuehlturm, "Zeche": lay_zeche, "Ziegelei": lay_ziegelei,
          "Brauerei": lay_brauerei, "Hafen": lay_hafen, "Tanklager": lay_tanklager, "Feuerwehr": lay_feuerwehr,
          "Drehscheibe_Ringlokschuppen": lay_drehscheibe_rls, "Bekohlung": lay_bekohlung, "Wasserkran_Schlackegrube": lay_wasserkran_schlacke,
          "Gueterschuppen": lay_gueterschuppen, "Schrankenposten": lay_schrankenposten, "Signalbruecke": lay_signalbruecke,
          "Prellboecke_Gleissperren": lay_prellboecke, "Oberleitung": lay_oberleitung, "Lokleitung_Bw": lay_lokleitung, "Bahnsteige": lay_bahnsteige, "Bahnsteige_Kurve": lay_bahnsteige_kurve,
          "Gasthaus": lay_gasthaus, "Schwarzwaldhof": lay_schwarzwaldhof, "Bushaltestelle": lay_bushaltestelle, "Fernsehturm": lay_fernsehturm, "Container": lay_container, "Schloss": lay_schloss, "Stahlwerk_Hochofen": lay_stahlwerk}

# ======================= STANDSEILBAHN mit Abt'scher Ausweiche =======================
SSB = dict(hoehe=300.0, neigung=25.0, spur=12.0, schiene=2.0,
           wagen_l=90.0, wagen_b=26.0, wagen_h=30.0, achsstand=50.0, abteile=3,
           e_max=17.0, uebergang=240.0, parallel=200.0, e_start=2.3,
           seil_ab=4.0, rinne=1.6, scheibe=36.0, ablenk=45.0, ende=85.0,
           z_tal=25.0, pfeiler_abst=110.0, rand=6.0, segment=360.0, breite_station=60.0,
           schwelle_abst=6.0, schwelle_b=2.5,
           lager=dict(D=10.0, B=4.0, bund_D=11.5, bund_B=1.0, bez="623ZZ / F623ZZ"),
           halle_tal=170.0, halle_berg=170.0, halle_h=58.0)
# hoehe = Hoehenunterschied zwischen den Schienenenden (mm), neigung = Steigung in Grad (25 Grad = 47 %)
# spur = Spurweite (H0m 12 mm), schiene = Messing-Vierkant 2 x 2 mm
# e_max = halber Gleisabstand in der Ausweiche, uebergang = Laenge je Uebergangsbogen, parallel = Laenge
#   der Parallelstrecke (mind. 2 x Wagenlaenge), e_start = Beginn der Innenschienen (halber Gleisabstand)
# seil_ab = Seil seitlich der Wagenmitte (Wagen 1 links, Wagen 2 rechts) - kreuzt so keine Schiene
# rinne = Breite der Seilrinne im Schwellenrost, scheibe = Antriebs-/Spannscheibe, ablenk = Abstand
#   Ablenkrollen - Scheibe, ende = Fahrbahn ueber die Schienenenden hinaus (Scheiben, Rollen)
# Raeder: Aussen F623ZZ (Bund = Spurkranz innen) + gelaserte Bordscheibe aussen, innen 2 x 623ZZ (8 mm breit)

def ssb_geo():
    p = SSB; a = math.radians(p["neigung"]); c, sn = math.cos(a), math.sin(a)
    Lr = p["hoehe"] / sn
    U, P = p["uebergang"], p["parallel"]
    if Lr / 2 < P / 2 + U + 10:
        U = max(120.0, Lr / 2 - P / 2 - 10)
        print(f"  Hinweis Standseilbahn: Uebergangsbogen auf {U:.0f} mm verkuerzt (Strecke zu kurz)")
    S = Lr + 2 * p["ende"]
    sr0, sr1 = p["ende"], p["ende"] + Lr
    sm = (sr0 + sr1) / 2
    rm = (p["spur"] + p["schiene"]) / 2                  # Schienenmitte ab Gleismitte
    z0 = p["z_tal"]
    W = lambda s, y, n=0.0: (s * c - n * sn, y, z0 + s * sn + n * c)   # n ab Fahrbahn-Unterseite
    def e(s):
        d = abs(s - sm)
        if d <= P / 2: return p["e_max"]
        if d <= P / 2 + U: return p["e_max"] * (1 + math.cos(math.pi * (d - P / 2) / U)) / 2
        return 0.0
    lw = p["wagen_l"]
    sb, st = sr0 + 8 + lw / 2, sr1 - 8 - lw / 2           # Wagenmitte im Tal / am Berg
    n_dk = TA(); n_rs = n_dk + L15; n_rt = n_rs + p["schiene"]  # Fahrbahn (3 mm) oben, Schwellenrost oben, Schienenoberkante
    return dict(a=a, c=c, sn=sn, Lr=Lr, U=U, P=P, S=S, sr0=sr0, sr1=sr1, sm=sm, rm=rm, z0=z0, W=W, e=e,
                sb=sb, st=st, n_dk=n_dk, n_rs=n_rs, n_rt=n_rt,
                n_ax=n_rt + p["lager"]["D"] / 2, n_fl=n_rt + 11.5)

def ssb_schienen(g):
    """Schienen-Mittellinien als Polylinien (s, y): Aussen 1/2 durchgehend, Innen nur in der Ausweiche."""
    p = SSB; rm = g["rm"]; ss = list(frange(g["sr0"], g["sr1"], 2.0))
    if ss[-1] < g["sr1"]: ss.append(g["sr1"])
    out = {"Aussen 1": [(s, -g["e"](s) - rm) for s in ss], "Aussen 2": [(s, g["e"](s) + rm) for s in ss]}
    for k, sg in (("Innen 1", 1), ("Innen 2", -1)):        # Innen 1 = rechte Schiene von Wagen 1
        stuecke, cur = [], []
        for s in ss:
            if g["e"](s) >= p["e_start"]:
                cur.append((s, sg * (rm - g["e"](s))))
            elif cur:
                stuecke.append(cur); cur = []
        if cur: stuecke.append(cur)
        for i, st_ in enumerate(stuecke, 1): out[f"{k}.{i}"] = st_
    return out

def ssb_seile(g):
    p = SSB; ss = list(frange(0, g["S"], 2.0))
    return {1: [(s, -g["e"](s) - p["seil_ab"]) for s in ss], 2: [(s, g["e"](s) + p["seil_ab"]) for s in ss]}

def ssb_zapfen_y(g, s):
    w = g["e"](s) + g["rm"] + 1
    return (-w + 2, w - 8)

def ssb_umriss(g, s0, s1, rand):
    """Umriss der Fahrbahn zwischen s0 und s1 (lokal s, y)."""
    p = SSB; pts_l, pts_r = [], []
    for s in list(frange(s0, s1, 4.0)) + [s1]:
        w = g["e"](s) + g["rm"] + 1 + rand
        if s < g["sr0"] + 20 or s > g["sr1"] - 20: w = max(w, p["breite_station"] / 2)
        pts_l.append((s, -w)); pts_r.append((s, w))
    return Polygon(pts_l + pts_r[::-1]).buffer(0)

def ssb_wagen(nr, g, s_c):
    """Wagen nr (1 = links, 2 = rechts) mit Mitte bei s_c. Stufenwagen mit senkrechten Waenden."""
    p = SSB; t = []; W = g["W"]; c, sn = g["c"], g["sn"]
    yc = -g["e"](s_c) if nr == 1 else g["e"](s_c)
    sg = -1 if nr == 1 else 1                              # Seite der Aussenschiene
    lw, bw, hw, ab = p["wagen_l"], p["wagen_b"], p["wagen_h"], p["achsstand"]
    N = f"Wagen {nr}"
    # Rahmenwangen (parallel zur Fahrbahn, senkrecht dazu stehend), Achsen bei +-ab/2
    nw0, nw1 = g["n_ax"] - 3.0, g["n_fl"]
    for k, yw in ((1, -2.5), (2, 1.0)):
        q = Teil(f"{N} - Rahmenwange {k}", box(-lw / 2 + 6, nw0, lw / 2 - 6, nw1),
                 [Point(x, g["n_ax"]).buffer(1.5, 24) for x in (-ab / 2, ab / 2)])
        setze(q, lambda a_, b_, yw=yw: W(s_c + a_, yc + yw, b_), (0, -1, 0))
        t.append(q)
    # Wagenboden parallel zur Fahrbahn
    q = Teil(f"{N} - Untergestell", box(-lw / 2, -bw / 2, lw / 2, bw / 2), [], [[(-lw / 2 + 2, y), (lw / 2 - 2, y)] for y in (-bw / 2 + 2, bw / 2 - 2)])
    setze(q, lambda a_, b_: W(s_c + a_, yc + b_, g["n_fl"]), (-sn, 0, c)); t.append(q)
    # Seilhalter unter dem Boden an beiden Enden (Messinghaken 1 mm bis in die Seilrinne)
    for k, x in ((1, -lw / 2 + 3), (2, lw / 2 - 7)):
        q = Teil(f"{N} - Seilhalter {k}", box(0, g["n_fl"] - 6, 4, g["n_fl"]), [Point(2, g["n_fl"] - 3.5).buffer(0.55, 12)])
        setze(q, lambda a_, b_, x=x: W(s_c + x + a_, yc + sg * p["seil_ab"] + 0.75, b_), (0, 1, 0)); t.append(q)
    # Wagenkasten: Stufenwagen, Seitenwaende senkrecht, Unterkante = Wagenboden, Dach parallel
    P0 = W(s_c - lw / 2, 0, g["n_fl"] + T); P1 = W(s_c + lw / 2, 0, g["n_fl"] + T)
    x0, z0_, x1, z1_ = P0[0], P0[2], P1[0], P1[2]
    dz = hw / c
    umr = Polygon([(x0, z0_), (x1, z1_), (x1, z1_ + dz), (x0, z0_ + dz)])
    ab_l = (x1 - x0) / p["abteile"]
    fenster = []
    for i in range(p["abteile"]):
        xa = x0 + i * ab_l + 3; xb = xa + ab_l - 6
        za = z0_ + (xa - x0) * (z1_ - z0_) / (x1 - x0)
        zb = z0_ + (xb - x0) * (z1_ - z0_) / (x1 - x0)
        fenster.append(Polygon([(xa, za + dz * 0.4), (xb, zb + dz * 0.4), (xb, zb + dz - 4), (xa, za + dz - 4)]))
    for k, ys in ((1, -bw / 2), (2, bw / 2)):
        q = Teil(f"{N} - Seitenwand {k}", translate(umr, -x0, -z0_), [translate(f, -x0, -z0_) for f in fenster],
                 textur(translate(umr, -x0, -z0_).difference(unary_union([translate(f, -x0, -z0_).buffer(1) for f in fenster])), "bretter"))
        setze(q, lambda a_, b_, ys=ys: (x0 + a_, yc + ys, z0_ + b_), (0, 1 if ys > 0 else -1, 0)); t.append(q)
    # Stirnwaende senkrecht
    for k, (xx, zz) in ((1, (x0, z0_)), (2, (x1, z1_))):
        g2 = box(-bw / 2 + T, 0, bw / 2 - T, dz)
        q = Teil(f"{N} - Stirnwand {k}", g2, [box(-bw / 2 + 5, dz * 0.4, bw / 2 - 5, dz - 4)], [])
        setze(q, lambda a_, b_, xx=xx, zz=zz: (xx, yc + a_, zz + b_), (-1 if k == 1 else 1, 0, 0)); t.append(q)
    # Stufenboeden (waagrecht) je Abteil
    for i in range(p["abteile"]):
        xa = x0 + i * ab_l; xb = xa + ab_l
        zt = z0_ + (xb - x0) * (z1_ - z0_) / (x1 - x0)
        a0_ = T if i == 0 else 0.0; a1_ = ab_l - (T if i == p["abteile"] - 1 else 0.0)   # zwischen den Stirnwaenden
        q = Teil(f"{N} - Stufe {i+1}", box(a0_, -bw / 2 + T, a1_, bw / 2 - T), [], [])
        setze(q, lambda a_, b_, xa=xa, zt=zt: (xa + a_, yc + b_, zt), (0, 0, 1)); t.append(q)
    # Dach
    q = Teil(f"{N} - Dach", box(-lw / 2 - 2, -bw / 2 - 2, lw / 2 + 2, bw / 2 + 2), [], [[(-lw / 2, y), (lw / 2, y)] for y in frange(-bw / 2 + 2, bw / 2 - 2, 3)])
    setze(q, lambda a_, b_: W(s_c + a_, yc + b_, g["n_fl"] + T + hw), (-sn, 0, c)); t.append(q)
    # Raeder, Achsen (Kaufteile, nur 3D) + Bordscheiben/Stellringe (Laser)
    L = p["lager"]; rm = g["rm"]
    quer = lambda ctr: (lambda a_, b_: (ctr[0] + a_ * c - b_ * sn, ctr[1], ctr[2] + a_ * sn + b_ * c))
    for k, xa in ((1, -ab / 2), (2, ab / 2)):
        yo = yc + sg * rm; yi = yc - sg * rm
        Pa = lambda y: W(s_c + xa, y, g["n_ax"])
        t += drehteile.stab3d(f"{N} - Achse {k}", Pa(yc + sg * 10.5), Pa(yc - sg * 12.5), 1.5, n=8)
        t += drehteile.stab3d(f"{N} - Rad aussen {k} (F623ZZ)", Pa(yo - sg * 2.5), Pa(yo + sg * 1.5), L["D"] / 2)
        t += drehteile.stab3d(f"{N} - Rad innen {k} (2x 623ZZ)", Pa(yi - 4), Pa(yi + 4), L["D"] / 2)
        q = Teil(f"{N} - Bordscheibe {k}", Point(0, 0).buffer(L["bund_D"] / 2, 48), [Point(0, 0).buffer(4.1, 48)])
        setze(q, quer(Pa(yo + sg * 3.0)), (0, sg, 0)); t.append(q)       # aussen auf den Lageraussenring geklebt
        for j, yy, au in ((1, yo + sg * 3.0, sg), (2, yi - sg * 5.5, -sg)):
            q = Teil(f"{N} - Stellring {k}.{j}", Point(0, 0).buffer(3.0, 32), [Point(0, 0).buffer(1.5, 24)])
            setze(q, quer(Pa(yy)), (0, au, 0)); t.append(q)
    return t

def standseilbahn():
    p = SSB; g = ssb_geo(); W = g["W"]; c, sn = g["c"], g["sn"]; t = []
    S = g["S"]; rails = ssb_schienen(g); seile = ssb_seile(g)
    # ---- Fahrbahn in Segmenten, darauf der Schwellenrost (Schienenauflage mit Seilrinnen)
    grenzen = [0.0]
    while grenzen[-1] + p["segment"] < S - 40: grenzen.append(grenzen[-1] + p["segment"])
    grenzen.append(S)
    rinnen = unary_union([LineString(pl).buffer(p["rinne"] / 2, cap_style=2) for pl in seile.values()])
    strg = unary_union([LineString(pl).buffer(p["schiene"] / 2, cap_style=2) for pl in rails.values()] +
                       [LineString([(g["sr0"], 0), (g["sr1"], 0)]).buffer(0.6, cap_style=2)])
    s_sh_b, s_sh_t = g["sr0"] - 8 - p["ablenk"], g["sr1"] + 8 + p["ablenk"]
    s_berg = S - p["halle_berg"] / c
    pfeiler_s = [s for s in frange(25, S - 25, p["pfeiler_abst"]) if not (abs(s - s_sh_t) < 35 or abs(s - s_sh_b) < 30)]
    def _weg_vom_stoss(s):                               # Pfeiler nicht unter die Laschen der Segmentstoesse
        for gz in grenzen[1:-1]:
            if abs(s - gz) < 26: return gz - 26 if s < gz else gz + 26
        return s
    pfeiler_s = [_weg_vom_stoss(s_) for s_ in pfeiler_s]
    for i in range(len(grenzen) - 1):
        s0, s1 = grenzen[i], grenzen[i + 1]
        um = ssb_umriss(g, s0, s1, p["rand"])
        loe = []
        # Schlitze fuer die Pfeiler-Zapfen
        for sp in pfeiler_s:
            if s0 + 5 < sp < s1 - 5:
                for yy in ssb_zapfen_y(g, sp):
                    loe.append(box(sp - TA() / 2 / c - 0.15, yy, sp + TA() / 2 / c + TA() * math.tan(g["a"]) + 0.15, yy + 6))
        if s0 < s_sh_t < s1: loe.append(Point(s_sh_t, 0).buffer(11.0, 48))       # Servohorn
        q = trag(Teil(f"Fahrbahn - Segment {i+1}", translate(um, -s0, 0), [translate(h, -s0, 0) for h in loe],
                 [[(g["sr0"] - s0, 0), (g["sr0"] - s0, 3)]] if i == 0 else []))
        setze(q, lambda a_, b_, s0=s0: W(s0 + a_, b_, 0.0), (-sn, 0, c)); t.append(q)
        # Lasche unter dem Stoss
        if i > 0:
            w = ssb_umriss(g, s0 - 20, s0 + 20, p["rand"] - 2)
            q = trag(Teil(f"Fahrbahn - Lasche {i}", translate(w, -(s0 - 20), 0), [], []))
            setze(q, lambda a_, b_, s0=s0: W(s0 - 20 + a_, b_, -TA()), (-sn, 0, c)); t.append(q)
        # Schwellenrost
        r0, r1 = max(s0, g["sr0"] - 4), min(s1, g["sr1"] + 4)
        if r1 - r0 < 5: continue
        schw = []
        for s in frange(r0 + 1, r1 - p["schwelle_b"] - 1, p["schwelle_abst"]):
            w = g["e"](s + 1) + g["rm"] + 1 + 3
            schw.append(box(s, -w, s + p["schwelle_b"], w))
        rost = unary_union(schw + [strg.intersection(box(r0, -60, r1, 60))]).difference(rinnen).intersection(box(r0, -60, r1, 60))
        teile_r = [x for x in getattr(rost, "geoms", [rost]) if x.area > 3]
        for j, x in enumerate(teile_r, 1):
            eng = []
            for nm, pl in rails.items():
                ln = LineString(pl).intersection(x)
                for l in getattr(ln, "geoms", [ln]):
                    if l.length > 1: eng.append([(a_ - s0, b_) for a_, b_ in l.coords])
            q = Teil(f"Schwellenrost {i+1}.{j}", translate(x, -s0, 0), [], eng)
            setze(q, lambda a_, b_, s0=s0: W(s0 + a_, b_, g["n_dk"]), (-sn, 0, c)); t.append(q)
    # ---- Messing-Schienen und Seil (nur 3D)
    for nm, pl in rails.items():
        pts = pl[::5] + ([pl[-1]] if (len(pl) - 1) % 5 else [])
        for k in range(len(pts) - 1):
            (sa, ya), (sb_, yb) = pts[k], pts[k + 1]
            seg = drehteile.stab3d(f"Schiene {nm} 3D {k}", W(sa, ya, g["n_rs"] + 1), W(sb_, yb, g["n_rs"] + 1), 1.0, n=4)
            for q in seg: q.mat = "metall"
            t += seg
    # ---- Pfeiler (senkrecht, quer zur Fahrbahn) mit Zapfen in die Fahrbahn
    Xb0, _, Zb0 = W(s_berg, 0, 0.0)
    z_decke = Zb0 - 1.0                                  # Oberkante Bergsockel
    k = 0
    for sp in pfeiler_s:
        X, _, Z = W(sp, 0, 0.0)
        basis = z_decke if sp > s_berg else 0.0
        h = Z - basis
        if h < 8: continue
        k += 1
        w = g["e"](sp) + g["rm"] + 1 + p["rand"] - 1
        th = TA() / c - 0.2
        g2 = unary_union([box(-w, 0, w, h)] + [box(yy, h - 0.1, yy + 6, h + th) for yy in ssb_zapfen_y(g, sp)])
        if h > 45:
            g2 = g2.difference(Polygon([(-w + 6, 0), (w - 6, 0), (w - 6, h * 0.5), (0, h * 0.5 + (w - 6) * 0.7), (-w + 6, h * 0.5)]))
        q = trag(Teil(f"Pfeiler {k}", g2, [], textur(box(-w, 0, w, h), "naturstein")))
        setze(q, lambda a_, b_, X=X, basis=basis: (X + TA() / 2, a_, basis + b_), (1, 0, 0)); t.append(q)
    # ---- Antriebsscheibe (Berg, auf dem Servohorn) und Spannscheibe (Tal, auf Spannschlitten)
    n_sb = g["n_dk"] + 0.5                     # Berg: Scheibe auf dem Servohorn knapp ueber der Fahrbahn
    n_st = g["n_dk"] + TA() + 0.5              # Tal: Scheibe auf dem Spannschlitten
    for nm, ss, nb in (("Bergstation - Antriebsscheibe", s_sh_t, n_sb), ("Talstation - Spannscheibe", s_sh_b, n_st)):
        for q in seilscheibe_lagen(nm, p["scheibe"]):
            lg = int(q.name[-1]); nn = nb + (lg - 1) * dicke(q)
            if "Antrieb" in nm and lg == 1: q.holes = [Point(0, 0).buffer(SB["servo_horn"] / 2 + 0.2, 48)]   # Horn eingelassen
            elif "Antrieb" in nm: q.holes = [h for h in q.holes if h.area > 20] + [Point(0, 0).buffer(1.6, 24)]
            else: q.holes = [h for h in q.holes if h.area > 20] + [Point(0, 0).buffer(1.6 + 0.125, 24)]
            setze(q, lambda a_, b_, ss=ss, nn=nn: W(ss + a_, b_, nn), (-sn, 0, c)); t.append(q)
    # Ablenkrollen (F623ZZ + Bordscheibe oben, auf 3-mm-Achse senkrecht zur Fahrbahn)
    for st_, sa, nb in (("Berg", g["sr1"] + 8, n_sb), ("Tal", g["sr0"] - 8, n_st)):
        for k, sg in ((1, -1), (2, 1)):
            yy = sg * (p["seil_ab"] + p["lager"]["D"] / 2)
            t += drehteile.stab3d(f"{st_}station - Ablenkrolle {k} (F623ZZ)", W(sa, yy, nb), W(sa, yy, nb + 4), 5.0)
            q = Teil(f"{st_}station - Ablenkrolle {k} Bordscheibe", Point(0, 0).buffer(p["lager"]["bund_D"] / 2, 48), [Point(0, 0).buffer(4.1, 48)])
            setze(q, lambda a_, b_, sa=sa, yy=yy, nb=nb: W(sa + a_, yy + b_, nb + 4), (-sn, 0, c)); t.append(q)
    # Spannschlitten (Tal): Platte mit Achse, gleitet zwischen zwei Leisten, Zug ueber M3-Gewindestange + Feder
    ls = 46.0
    q = trag(Teil("Talstation - Spannschlitten", box(-ls / 2, -ls / 2, ls / 2, ls / 2), [Point(0, 0).buffer(1.5, 24)], []))
    setze(q, lambda a_, b_: W(s_sh_b + a_, b_, g["n_dk"]), (-sn, 0, c)); t.append(q)
    for k, yy in ((1, -ls / 2 - 3), (2, ls / 2)):
        q = trag(Teil(f"Talstation - Fuehrungsleiste {k}", box(-ls / 2 - 12, 0, ls / 2 + 6, 3.0), [], []))
        setze(q, lambda a_, b_, yy=yy: W(s_sh_b + a_, yy + b_, g["n_dk"]), (-sn, 0, c)); t.append(q)
    sbk = s_sh_b - ls / 2 - 12
    q = trag(Teil("Talstation - Spannbock", box(-ls / 2 - 3, 0, ls / 2 + 3, 9.0 + TA()), [Point(0, 4.0 + TA()).buffer(1.7, 24)], []))
    setze(q, lambda a_, b_: W(sbk, a_, g["n_dk"] + b_), (-c, 0, -sn)); t.append(q)
    t.append(seil("Spannstange M3", W(sbk - 10, 0, g["n_dk"] + 4 + TA()), W(s_sh_b - ls / 2, 0, g["n_dk"] + 4 + TA())))
    t += drehteile.stab3d("Druckfeder", W(sbk - 9, 0, g["n_dk"] + 4 + TA()), W(sbk - 1 - TA(), 0, g["n_dk"] + 4 + TA()), 2.5, n=8)
    # Servo MG996R haengt unter der Fahrbahn der Bergstation: zwei Wangen + Bruecke, Welle durch die Fahrbahn
    sv = SB["servo"]; xs = SB["servo_achse"]
    s_bc = s_sh_t - (sv[0] / 2 - xs)                     # Mitte Servokoerper (Welle sitzt bergseitig)
    n_br = -9.0                                         # Oberkante Servobruecke = Auflage der Servolaschen
    lb = SB["servo_lochabstand"] + 10
    for k, yy, au in ((1, -sv[1] / 2 - TA() - 0.3, -1), (2, sv[1] / 2 + TA() + 0.3, 1)):
        q = trag(Teil(f"Bergstation - Servohalter {k}", box(-lb / 2, n_br, lb / 2, 0.0), [], []))
        setze(q, lambda a_, b_, yy=yy: W(s_bc + a_, yy, b_), (0, au, 0)); t.append(q)
    hl = [box(-sv[0] / 2 - 0.3, -sv[1] / 2 - 0.3, sv[0] / 2 + 0.3, sv[1] / 2 + 0.3)]
    hl += [Point(sx * SB["servo_lochabstand"] / 2, sy * SB["servo_lochquer"] / 2).buffer(SB["servo_loch"] / 2, 16) for sx in (-1, 1) for sy in (-1, 1)]
    br = trag(Teil("Bergstation - Servobruecke", box(-lb / 2, -sv[1] / 2 - TA() - 4, lb / 2, sv[1] / 2 + TA() + 4), hl, []))
    setze(br, lambda a_, b_: W(s_bc + a_, b_, n_br - TA()), (-sn, 0, c)); t.append(br)
    t += drehteile.stab3d("Servo MG996R 3D", W(s_bc, 0, -1.0), W(s_bc, 0, -1.0 - SB["servo_hoehe"] + 6), 11.0, n=4)
    # Endschalter an beiden Enden (Mikroschalter auf Halter neben dem Gleis)
    for st_, se, yy in (("Berg", g["st"] + p["wagen_l"] / 2 + 1, p["wagen_b"] / 2 + 3), ("Tal", g["sb"] - p["wagen_l"] / 2 - 1 - 20, p["wagen_b"] / 2 + 3)):
        q = Teil(f"{st_}station - Schalterhalter", box(0, 0, 20, 12.0),
                 [Point(5.25, 6).buffer(1.15, 16), Point(14.75, 6).buffer(1.15, 16)], [])
        setze(q, lambda a_, b_, se=se, yy=yy: W(se + a_, yy + b_, g["n_dk"]), (-sn, 0, c)); t.append(q)
    # ---- Seil (nur 3D): beide Straenge um die Scheiben geschlossen
    for nr, pl in seile.items():
        pts = [q for q in pl if g["sr0"] - 8 <= q[0] <= g["sr1"] + 8][::10]
        for k in range(len(pts) - 1):
            t.append(seil(f"Seil {nr} {k}", W(pts[k][0], pts[k][1], g["n_dk"] + 0.5), W(pts[k + 1][0], pts[k + 1][1], g["n_dk"] + 0.5)))
    for ss, sa, nb in ((s_sh_t, g["sr1"] + 8, n_sb), (s_sh_b, g["sr0"] - 8, n_st)):
        for sg in (-1, 1):
            t.append(seil(f"Seil Scheibe {ss:.0f} {sg}", W(sa, sg * p["seil_ab"], nb + 2.2), W(ss, sg * p["scheibe"] / 2, nb + 2.2)))
    # ---- Wagen: Wagen 1 im Tal, Wagen 2 am Berg
    t += ssb_wagen(1, g, g["sb"]) + ssb_wagen(2, g, g["st"])
    # ---- Stationshallen: senkrechte Seitenwaende, Dach parallel zur Fahrbahn
    for st_, sa_, sb2 in (("Talstation", 0.0, p["halle_tal"] / c), ("Bergstation", S - p["halle_berg"] / c, S)):
        Xa, _, Za = W(sa_, 0, 0.0); Xb, _, Zb = W(sb2, 0, 0.0)
        Za0 = 0.0 if st_ == "Talstation" else Za - 1.0
        nh = p["halle_h"]
        top = lambda X, Za=Za, Xa=Xa: Za + (X - Xa) * math.tan(g["a"]) + (nh + T) / c
        wy = p["breite_station"] / 2 + 1.0
        for k, yy in ((1, -wy - T), (2, wy + T)):
            poly = Polygon([(0, 0), (Xb - Xa, 0), (Xb - Xa, top(Xb) - Za0), (0, top(Xa) - Za0)])
            fe = [box(x, (top(Xa + x) - Za0) * 0.45, x + 12, (top(Xa + x) - Za0) - 10) for x in frange(14, Xb - Xa - 24, 26)]
            q = Teil(f"{st_} - Seitenwand {k}", poly, fe, textur(poly.difference(unary_union([f.buffer(1.2) for f in fe])), "klinker"))
            setze(q, lambda a_, b_, yy=yy, Xa=Xa, Za0=Za0: (Xa + a_, yy, Za0 + b_), (0, -1 if k == 1 else 1, 0)); t.append(q)
        # Dach
        q = Teil(f"{st_} - Dach", box(-4, -wy - T - 4, (sb2 - sa_) + 4, wy + T + 4), [], textur(box(-4, -wy - T - 4, (sb2 - sa_) + 4, wy + T + 4), "blech"))
        setze(q, lambda a_, b_, sa_=sa_: W(sa_ + a_, b_, nh + T), (-sn, 0, c)); t.append(q)
        # Stirnwand an der Talseite (Tal: mit Tuer), Bergseite der Bergstation geschlossen
        if st_ == "Talstation":
            ta_ = math.tan(g["a"])
            hgt = top(Xa) - Za0 - 2.1 * ta_ - 0.2            # unter der Dachflaeche (die faellt nach aussen)
            z_lo = Za - 2.1 * ta_ - 0.4 - Za0; z_hi = Za + TA() / c + 0.4 - Za0   # Durchlass fuer die Fahrbahn
            fb_ = box(-wy + 0.5, z_lo, wy - 0.5, z_hi)
            q = Teil(f"{st_} - Stirnwand", box(-wy - T, 0, wy + T, hgt), [box(-8, 0, 8, min(26, z_lo - 1)), fb_],
                     textur(box(-wy - T, 0, wy + T, hgt).difference(fb_), "klinker"))
            setze(q, lambda a_, b_, Xa=Xa, Za0=Za0: (Xa - 2, a_, Za0 + b_), (-1, 0, 0)); t.append(q)
        else:
            hgt = top(Xb) - Za0
            q = Teil(f"{st_} - Stirnwand", box(-wy - T, 0, wy + T, hgt), [], textur(box(-wy - T, 0, wy + T, hgt), "klinker"))
            setze(q, lambda a_, b_, Xb=Xb, Za0=Za0: (Xb + 2 + T, a_, Za0 + b_), (1, 0, 0)); t.append(q)
    # Bergsockel unter der Bergstation (bis zum Boden), oben eine Decke
    Xa, _, Za = W(s_berg, 0, 0.0); Xb = W(S, 0, 0.0)[0]
    Bs = p["breite_station"] + 2 * T + 2
    t += gebaeude("Bergsockel", Xb - Xa + 4, Bs, z_decke - 2 * T, 0, "naturstein", "glatt", [oeffnung((Xb - Xa) / 2, 0, 16, 26, "tuer")], [], [], [], ueberstand=0, dach=False)
    platziere(gruppe(t, "Bergsockel"), Xa - 2, -Bs / 2, 0)
    q = Teil("Bergsockel - Decke", box(0, 0, Xb - Xa + 4, Bs), [], [])
    setze(q, lambda a_, b_: (Xa - 2 + a_, -Bs / 2 + b_, z_decke - T), (0, 0, 1)); t.append(q)
    # Spurlehre (Werkzeug): 12 mm Spur, Kerben fuer die 2-mm-Schienen
    rm = g["rm"]
    sl = box(-rm - 5, 0, rm + 5, 14).difference(unary_union([box(sg * rm - 1.0 - 0.05, -1, sg * rm + 1.0 + 0.05, 3) for sg in (-1, 1)]))
    t.append(Teil("Werkzeug - Spurlehre", sl, [], []))
    return t

MODELLE = {
    "Werkhalle_Blech": lambda: werkhalle(False),
    "Werkhalle_Klinker": lambda: werkhalle(True),
    "Lokschuppen": lokschuppen,
    "Kesselhaus_Schornstein": kesselhaus,
    "Silo_Verladebruecke": silo,
    "Laderampe": laderampe,
    "Stellwerk": stellwerk,
    "Einfamilienhaus": einfamilienhaus,
    "Stadthaus": stadthaus,
    "Bahnhof": bahnhof,
    "Saegewerk": saegewerk,
    "Wassermuehle": wassermuehle,
    "Kraftwerk": kraftwerk,
    "Fachwerkhaus": fachwerkhaus,
    "Hochhaus": hochhaus,
    "Wasserturm": wasserturm,
    "Brueckenstellwerk": brueckenstellwerk,
    "Seilbahn": seilbahn,
    "Tunnelportal_1gleisig": tunnel1,
    "Tunnelportal_2gleisig": tunnel2,
    "Bruecke_gerade": bruecke_gerade,
    "Bruecke_Kurve_R2": bruecke_kurve,
    "Fussgaengerueberfuehrung": fussgaenger,
    "Kirche": kirche,
    "Tankstelle": tankstelle,
    "Baeume": baeume,
    "Windrad": windrad,
    "Portalkran": portalkran,
    "Container": container,
    "Schloss": schloss,
    "Stahlwerk_Hochofen": stahlwerk,
    "Burgruine": burgruine,
    "Fernsehturm": fernsehturm,
    "Bogenviadukt": bogenviadukt,
    "Natursteinviadukt": natursteinviadukt,
    "Gasthaus": gasthaus,
    "Schwarzwaldhof": schwarzwaldhof,
    "Bushaltestelle": bushaltestelle,
    "Bahnsteige": bahnsteige,
    "Bahnsteige_Kurve": bahnsteige_kurve,
    "Kiosk": kiosk,
    "Drehscheibe_Ringlokschuppen": drehscheibe_rls,
    "Bekohlung": bekohlung,
    "Wasserkran_Schlackegrube": wasserkran_schlacke,
    "Gueterschuppen": gueterschuppen,
    "Schrankenposten": schrankenposten,
    "Schiebebuehne": schiebebuehne,
    "Lokschuppen_Tore": lokschuppen_tore,
    "Klappbruecke": klappbruecke,
    "Drehkran": drehkran,
    "Kettenkarussell": kettenkarussell,
    "Leuchtturm": leuchtturm,
    "Ampelkreuzung": ampelkreuzung,
    "Steinbruch": steinbruch,
    "Kieswerk": kieswerk,
    "Klaeranlage": klaeranlage,
    "Umspannwerk": umspannwerk,
    "Winzerhaus": winzerhaus,
    "Sportplatz": sportplatz,
    "Freibad": freibad,
    "Campingplatz": campingplatz,
    "Portaldrehkran": portaldrehkran,
    "Brueckenkran": brueckenkran,
    "Schaufelradbagger": schaufelradbagger,
    "CarSystem_Fahrbahn": cs_fahrbahn_modell,
    "CarSystem_Ladestation": cs_ladestation_modell,
    "CarSystem_Fahrzeuge": cs_fahrzeuge_modell,
    "CarSystem_PKW": cs_pkw_modell,
    "CarSystem_Portalhubwagen": cs_portalhubwagen,
    "Containerbruecke": containerbruecke,
    "Bahnuebergang": bahnuebergang,
    "Signalbruecke": signalbruecke,
    "Prellboecke_Gleissperren": prellboecke,
    "Oberleitung": oberleitung,
    "Lokleitung_Bw": lokleitung,
    "Gasometer": gasometer,
    "Kuehlturm": kuehlturm,
    "Zeche": zeche,
    "Ziegelei": ziegelei,
    "Brauerei": brauerei,
    "Hafen": hafen,
    "Tanklager": tanklager,
    "Feuerwehr": feuerwehr,
    "Haeuserzeile": haeuserzeile,
    "Bauernhof_Nebengebaeude": bauernhof,
    "Rathaus": rathaus,
    "Schule_Post_Polizei": schule_post_polizei,
    "Laeden": laeden,
    "Autowerkstatt_Garagen": werkstatt,
    "Parkhaus": parkhaus,
    "Kapelle_Wegkreuz_Bildstock": kapelle,
    "Windmuehle": windmuehle,
    "Felswaende_Stuetzmauern": felsen_mauern,
    "Zaeune_Gelaender": zaeune,
    "Masten_Trafoturm": masten,
    "Bootshaus_Steg": bootshaus,
    "Hochsitz_Jagdhuette": jagd,
    "Spielplatz_Schrebergarten": spiel_garten,
    "Baeume_Hecken_Straeucher": baeume2,
    "TiRail_Pi_Gehaeuse": pi_gehaeuse,
    "TiRail_Servohalter_SG90": servo_halter,
    "TiRail_Stellpult": stellpult,
    "Weichenantrieb_SG90": weichenantrieb,
    "Signale_SMD": signale,
    "Weichenantrieb_CGleis": weichenantrieb_cgleis,
    "Riesenrad": riesenrad,
    "Standseilbahn": standseilbahn,
    "Strassenlampen": strassenlampen,
    "Karussell": karussell,
    "Achterbahn": achterbahn,
    "Eckhaus_Gruenderzeit": eckhaus,
    "Plattenbau": plattenbau,
    "Reihenhauszeile": reihenhaeuser,
    "Kino": kino,
    "Hotel": hotel,
    "Supermarkt": supermarkt,
    "Baeckerei": baeckerei,
    "Flussbruecke_Fachwerk": fachwerkbruecke,
    "Haltepunkt": haltepunkt,
    "Besandungsanlage": besandung,
    "Gleiswaage": gleiswaage,
    "Bahnmeisterei": bahnmeisterei,
}

# Weichenantrieb_CGleis braucht weiche_cgleis.json, die aus den STL-Dateien von Thingiverse 2155183
# erzeugt wird (siehe README, stl_zu_laser.py). Ohne die Datei ist das Modell nicht verfuegbar.
if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "weiche_cgleis.json")):
    MODELLE.pop("Weichenantrieb_CGleis", None); LAYOUT.pop("Weichenantrieb_CGleis", None)

# ======================= ACHSEN DREHENDER TEILE =======================
# Jede Funktion legt die Achse(n) ins fertig aufgestellte Modell; drehteile.achse bohrt alle
# gekreuzten Platten (fest = Bohrung d zum Einkleben, sonst Lagerbohrung d + Spiel).
def ach_windrad(t):
    hn = mm(15000); wu = 40.0
    mx, my, mz = wu / 2 - mm(1300), wu / 2 - mm(600), hn + T
    hx, hz = mx - 2, mz + mm(600)
    x0 = hx - 2 * T - 2.5; xe = mx + mm(2600) + T + 1.0
    drehteile.achse(t, "Windrad Rotorwelle", (x0, wu / 2, hz), (1, 0, 0), xe - x0, 3.0, fest=("Rotor", "Nabe"),
                    stellringe=(mx + T + 0.3 - x0, mx + mm(2600) + 0.2 - x0))
    drehteile.achse(t, "Windrad Gondel-Drehzapfen", (wu / 2, wu / 2, hn - 8), (0, 0, 1), mz + T - (hn - 8), 3.0,
                    fest=("Maschinenhaus - Bodenplatte",))

def ach_wassermuehle(t):
    L, B = mm(12000), mm(9000); d, br = mm(5000), mm(1200)
    cx, cz, y1 = L * 0.32, d / 2 + 2, B + 5
    yb2 = y1 + 2 * T + br + 3
    y0 = B + 2.5 - T / 2 - 0.4; ye = yb2 + T / 2 + 0.3 + T + 0.8
    drehteile.achse(t, "Wasserrad Welle", (cx, y0, cz), (0, 1, 0), ye - y0, 3.0, fest=("Radscheibe",),
                    stellringe=(yb2 + T / 2 + 0.3 - y0,))

def ach_drehscheibe(t):
    tg = DS["tiefe"]; zb = ds_p()["zb"]
    if not DS["antrieb"]:
        drehteile.achse(t, "Drehscheibe Koenigszapfen", (0, 0, 0.2), (0, 0, 1), zb + 2 * T + 0.5, 3.0,
                        fest=("Grube - Boden", "Koenigsstuhl"), stellringe=(zb + T - 0.2 + 0.1,))
        return
    # angetrieben: Zapfen fest in Buehne, Zahnrad und Anlaufscheibe; laeuft im Kugellager 623ZZ unter dem
    # Boden und unten in der Motorplatte; Anlaufscheibe traegt die Buehne auf dem Koenigsstuhl
    g = ds_mass(); z0 = g["z_mp"] - TA() - 1.0
    drehteile.achse(t, "Drehscheibe Koenigszapfen", (0, 0, z0), (0, 0, 1), zb + T - z0, 3.0,
                    fest=("Buehne - Belag", "Antrieb - Zahnrad", "Antrieb - Anlaufscheibe"),
                    ohne=("Grube - Boden", "Lagersitz", "Lagerdeckel"))

def ach_windmuehle(t):
    p = WM; rt, h = p["rt"], p["h"]; z0 = T; zh = z0 + h + T + 12
    x0 = -rt - 12 - 3 * T - 2.5; xe = -rt - 7 + 2 * rt + 14 + 1.0
    drehteile.achse(t, "Windmuehle Fluegelwelle", (x0, 0, zh), (1, 0, 0), xe - x0, 3.0, fest=("Fluegel", "Wellenkopf"),
                    stellringe=(-rt - 7 + T + 0.3 - x0,))

def ach_zeche(t):
    tw, th = 40.0, mm(22000); Ls, Bs = mm(16000), mm(11000)
    tx, ty = Ls + 5, (Bs - tw) / 2
    for k, y in ((1, ty + 10), (2, ty + tw - 10)):
        y0 = y - T / 2 - 1.0; ye = y + 2 + T / 2 + 0.3 + T + 0.6
        drehteile.achse(t, f"Seilscheibe {k} Achse", (tx + tw / 2, y0, th + T + 14), (0, 1, 0), ye - y0, 2.0,
                        fest=("Lagerbock",), stellringe=(y + 2 + T / 2 + 0.3 - y0,), ring_r=3.0)

def ach_schrankenposten(t):
    L = mm(6000); lb = mm(7500)
    for k, x0, y0, sg in ((1, L + 15, -12.0, 1), (2, L + 15 + lb + 25, 40.0, -1)):
        ya = y0 - T / 2 - 0.5
        drehteile.achse(t, f"Schrankenbaum {k} Drehpunkt", (x0 - 1.5 * sg, ya, 12 + T + 0.9), (0, 1, 0),
                        (y0 + T + 0.3 + T / 2 + 0.6) - ya, 1.0, fest=(f"Schrankenbock {k}",))

def ach_hafen(t):
    ach_portaldrehkran(t, hk_p(), "Hafenkran ", 10.0, HK_Y, T)

def ach_bekohlung(t):
    ach_drehwerk(t, "Kran", BEK["cx"], BEK["cy"], BEK["z0"])

def ach_karussell(t):
    m = ka_mass()
    drehteile.achse(t, "Karussell Mittelachse", (0, 0, 0.2), (0, 0, 1), m["zd"] + T - 0.4, 3.0,
                    fest=("Karussell - Sockel",))

ACHSEN = {"Windrad": ach_windrad, "Wassermuehle": ach_wassermuehle, "Drehscheibe_Ringlokschuppen": ach_drehscheibe,
          "Windmuehle": ach_windmuehle, "Zeche": ach_zeche, "Schrankenposten": ach_schrankenposten,
          "Hafen": ach_hafen, "Portalkran": ach_portalkran, "Bahnuebergang": ach_bahnuebergang, "Klappbruecke": ach_klappbruecke, "Drehkran": ach_drehkran, "Kettenkarussell": ach_kettenkarussell, "Schaufelradbagger": ach_schaufelradbagger, "Containerbruecke": ach_containerbruecke, "Portaldrehkran": ach_portaldrehkran, "Brueckenkran": ach_brueckenkran, "Bekohlung": ach_bekohlung, "Karussell": ach_karussell}

def aufbauen(name, zinken_an=True):
    """Modell erzeugen, im Raum aufstellen und Stossverbindungen (Zapfen/Zinken) ergaenzen."""
    teile = MODELLE[name]()
    if name in LAYOUT: LAYOUT[name](teile)
    if name in ACHSEN: ACHSEN[name](teile)
    import zinken
    for q in teile: q.outer0, q.holes0 = q.outer, list(q.holes)      # Umriss ohne Zinken (Druckvorlagen)
    import klebemarken
    klebemarken.berechne(teile)                                      # wo Fenster, Tueren, Schilder auf die Wand kommen
    zinken.ueberstaende_kappen(teile)
    zinken.ueberlappungen_aufloesen(teile)
    if zinken_an:
        zinken.verbinde(teile)
    return teile

if __name__ == "__main__":
    import argparse, h0lib
    ap = argparse.ArgumentParser()
    ap.add_argument("modelle", nargs="*", help="Modellnamen (leer = alle)")
    ap.add_argument("--t", type=float, default=1.5, help="Materialstaerke mm (z. B. 3)")
    ap.add_argument("--kerf", type=float, default=None, help="Schnittbreite mm")
    ap.add_argument("--massstab", type=float, default=87)
    ap.add_argument("--platte", default=None, help="Plattengroesse BxH mm (Standard 400x380 = Wabentisch)")
    ap.add_argument("--karton", action="store_true",
                    help="Karton-Faltsatz: zusammenhaengende Faltnetze mit Falzlinien statt Fingerzinken")
    ap.add_argument("--falz", choices=("perforation", "ritzen"), default="perforation",
                    help="Faltkanten: perforierter Schnitt oder durchgehende Ritzlinie")
    ap.add_argument("--ohne-nut", action="store_true", help="Karton: keine Nut auf der Rueckseite")
    ap.add_argument("--ordner", default=None)
    ap.add_argument("--png", action="store_true", help="3D-Ansicht auch als PNG")
    ap.add_argument("--ohne-gravur", action="store_true",
                    help="nur Schnitte, keine Gravuren/Flaechen (zum Bekleben mit den Druckvorlagen)")
    ap.add_argument("--biegung", choices=("schlitze", "rillen"), default="schlitze",
                    help="Biegeteile: Living-Hinge-Schlitze (Sperrholz) oder Gravurrillen (Finnkarton)")
    a = ap.parse_args()
    h0lib.T = a.t
    h0lib.KERF = a.kerf if a.kerf is not None else (0.10 if a.t <= 2 else 0.15)
    h0lib.M = a.massstab
    h0lib.FINGER = 8.0 if a.t <= 2 else 10.0
    h0lib.PLATTE = tuple(float(v) for v in (a.platte or "400x380").lower().split("x"))
    h0lib.BIEGUNG = "rillen" if a.karton else a.biegung
    if a.falz == "ritzen": h0lib.FALZ_STEG = 0.0
    h0lib.OHNE_GRAVUR = a.ohne_gravur
    globals().update(T=h0lib.T)
    ordner = a.ordner or (f"ausgabe_karton_{a.t:g}mm" if a.karton else
                          f"ausgabe_{a.t:g}mm" + ("_finnkarton" if a.biegung == "rillen" else "")
                          + ("_ohne_gravur" if a.ohne_gravur else ""))
    if a.karton:
        h0lib.SPERRHOLZ_PLATTEN = False; h0lib.GERADE_KANTEN = True
        import faltnetz, json
        statistik = {}
    import os, h03d
    for name in (a.modelle or list(MODELLE)):
        print(name)
        teile = aufbauen(name, zinken_an=not a.karton)
        os.makedirs(os.path.join(ordner, name), exist_ok=True)
        base = os.path.join(ordner, name, f"{name}_3D")
        sicht = teile
        if name == "Drehscheibe_Ringlokschuppen":     # Antrieb unter der Anlage in der Gesamtansicht ausblenden (eigene Detailansicht)
            sicht = [q for q in teile if not (q.name.startswith("Antrieb - ") or "Koenigszapfen" in q.name)]
        elif name in UNTER_ANLAGE:
            sicht = [q for q in teile if not any(w in q.name for w in UNTER_ANLAGE[name])]
        if not a.ohne_gravur: h03d.ansichten(name.replace("_", " "), sicht, base + ".pdf", base + ".png" if a.png else None, h0lib.PLATTE,
                       f"Massstab 1:{h0lib.M:g}  -  Material {h0lib.T:g} mm" + ("  -  Karton-Faltsatz" if a.karton else ""))
        if a.karton:
            teile, st = faltnetz.netz_teile(name, teile, nut=not a.ohne_nut)
            statistik[name] = st
            print(f"  Faltnetze: {st['netze']} Netze aus {st['in_netzen']} von {st['platten']} Platten, "
                  f"groesstes {st['groesstes'][0]:.0f} x {st['groesstes'][1]:.0f} mm, {st['laschen']} Klebelaschen")
        export(name, teile, ordner)
    if a.karton:
        open(os.path.join(ordner, "faltnetze_statistik.json"), "w").write(json.dumps(statistik, indent=1))
