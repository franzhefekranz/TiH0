#!/usr/bin/env python3
"""Schaltplan + Stueckliste Drehscheiben-Antrieb fuer TiRail -> PDF (A4 quer) und PNG."""
import cairocffi as cairo

W, H = 842, 595
ROT, SCHW, BLAU, GRUEN, BRAUN, GRAU = (0.8, 0.1, 0.1), (0.1, 0.1, 0.1), (0.1, 0.3, 0.8), (0.1, 0.55, 0.2), (0.5, 0.3, 0.1), (0.45, 0.45, 0.45)
ORANGE, GELB, ROSA = (0.95, 0.55, 0.1), (0.85, 0.75, 0.0), (0.95, 0.45, 0.7)

def text(c, x, y, s, gr=8, fett=False, farbe=SCHW, rechts=False, mitte=False):
    c.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if fett else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(gr); c.set_source_rgb(*farbe)
    w = c.text_extents(s)[4]
    c.move_to(x - w if rechts else x - w / 2 if mitte else x, y); c.show_text(s)

def kasten(c, x, y, w, h, titel, fuell=(0.96, 0.96, 0.93), unter=None):
    c.set_source_rgb(*fuell); c.rectangle(x, y, w, h); c.fill_preserve()
    c.set_source_rgb(*SCHW); c.set_line_width(1.2); c.stroke()
    text(c, x + 6, y + 13, titel, 9, True)
    if unter: text(c, x + 6, y + 24, unter, 7, farbe=GRAU)

def draht(c, pkte, farbe, breite=1.4):
    c.set_source_rgb(*farbe); c.set_line_width(breite)
    c.move_to(*pkte[0])
    for p in pkte[1:]: c.line_to(*p)
    c.stroke()

def punkt(c, x, y, farbe=SCHW):
    c.set_source_rgb(*farbe); c.new_path(); c.arc(x, y, 2.3, 0, 6.3); c.fill()

def pin(c, x, y, name, links=True):
    c.set_source_rgb(*SCHW); c.new_path(); c.arc(x, y, 1.8, 0, 6.3); c.fill()
    text(c, x + 5 if links else x - 5, y + 3, name, 7, rechts=not links)

def seite_schaltplan(c):
    text(c, 30, 34, "Drehscheibe - Schrittmotor-Antrieb an TiRail (Raspberry Pi)", 15, True)
    text(c, W - 30, 34, "Taxis Instruments", 9, rechts=True, farbe=GRAU)
    # --- Raspberry Pi
    px, py = 40, 120
    kasten(c, px, py, 175, 250, "Raspberry Pi (TiRail)", unter="40-pol. Stiftleiste, BCM-Nummern")
    pins = [("Pin 1  3,3 V", 150), ("Pin 2  5 V", 170), ("Pin 6  GND", 190), ("Pin 29 GPIO5", 220), ("Pin 32 GPIO12", 240),
            ("Pin 33 GPIO13", 260), ("Pin 35 GPIO19", 280), ("Pin 37 GPIO26", 310)]
    P = {}
    for n, y in pins:
        pin(c, px + 175, py + y - 120 + 30, n, links=False); P[n] = (px + 175, py + y - 120 + 30)
    text(c, px + 8, py + 232, "belegt: SPI0 (GPIO8-11) + INT GPIO25 = CAN-HAT,", 6.5, farbe=GRAU)
    text(c, px + 8, py + 242, "GPIO2/3 = I2C (PCF8574, PCA9685)", 6.5, farbe=GRAU)
    # --- CAN-HAT und Gleisbox
    kasten(c, px, 62, 175, 42, "CAN-HAT (MCP2515)  - vorhanden", unter="auf dem Pi, can0")
    gx, gy = 560, 330
    kasten(c, gx, gy, 230, 70, "Maerklin Gleisbox 60116", unter="Gleisausgang B (rot) / 0 (braun)")
    draht(c, [(px + 175, 83), (gx + 205, 83), (gx + 205, gy)], GRAU, 2.2)
    text(c, 330, 78, "CAN-H / CAN-L / GND (wie bisher)", 7, farbe=GRAU)
    # --- 5 V Netzteil
    nx, ny = 40, 420
    kasten(c, nx, ny, 175, 60, "5-V-Netzteil >= 3 A", unter="Pi + Motor (28BYJ-48 ca. 250 mA)")
    pin(c, nx + 175, ny + 38, "+5 V", links=False); pin(c, nx + 175, ny + 52, "GND", links=False)
    # --- ULN2003
    ux, uy = 330, 120
    kasten(c, ux, uy, 120, 170, "ULN2003-Platine", unter="Treiber, Set mit Motor")
    U = {}
    for i, n in enumerate(("IN1", "IN2", "IN3", "IN4")):
        y = uy + 50 + i * 20; pin(c, ux, y, n); U[n] = (ux, y)
    pin(c, ux, uy + 140, "+ (5-12 V)"); U["+"] = (ux, uy + 140)
    pin(c, ux, uy + 158, "-  GND"); U["-"] = (ux, uy + 158)
    for i, n in enumerate(("A", "B", "C", "D", "+")):
        y = uy + 50 + i * 18; pin(c, ux + 120, y, n, links=False); U["M" + n] = (ux + 120, y)
    # Pi -> ULN
    for (pn, un), xo in zip((("Pin 29 GPIO5", "IN1"), ("Pin 32 GPIO12", "IN2"), ("Pin 33 GPIO13", "IN3"), ("Pin 35 GPIO19", "IN4")), (250, 262, 274, 286)):
        a, b = P[pn], U[un]
        draht(c, [a, (xo, a[1]), (xo, b[1]), b], BLAU)
    # --- Motor
    mx, my = 640, 200
    c.new_path(); c.set_source_rgb(0.93, 0.93, 0.95); c.arc(mx, my, 55, 0, 6.3); c.fill_preserve(); c.set_source_rgb(*SCHW); c.set_line_width(1.2); c.stroke()
    text(c, mx, my - 6, "M", 18, True, mitte=True); text(c, mx, my + 12, "28BYJ-48 (5 V)", 8, mitte=True)
    text(c, mx, my + 24, "Ritzel 12 Z. -> Rad 40 Z.", 7, mitte=True, farbe=GRAU)
    farben = [("MA", "blau", BLAU), ("MB", "rosa", ROSA), ("MC", "gelb", GELB), ("MD", "orange", ORANGE), ("M+", "rot", ROT)]
    for i, (k, fn, f) in enumerate(farben):
        a = U[k]; yy = my - 36 + i * 18; xe = mx - 55 + (55 - (55 ** 2 - (yy - my) ** 2) ** 0.5)
        draht(c, [a, (ux + 150 + i * 4, a[1]), (ux + 150 + i * 4, yy), (xe, yy)], f)
        text(c, xe - 32, yy - 2, fn, 6, farbe=f)
    text(c, ux + 125, uy + 145, "5-pol. Stecker", 7, farbe=GRAU)
    # --- Hall-Sensor
    hx, hy = 360, 360
    kasten(c, hx - 30, hy, 140, 120, "Hall-Sensor A3144", unter="TO-92, unter dem Zahnrad")
    S = {"1": (hx - 30, hy + 50), "2": (hx - 30, hy + 70), "3": (hx - 30, hy + 90)}
    pin(c, *S["1"], "1  VCC (5 V)"); pin(c, *S["3"], "3  OUT"); pin(c, *S["2"], "2  GND")
    text(c, hx - 22, hy + 110, "Magnet 3x2 mm im Zahnrad, Suedpol unten", 6.5, farbe=GRAU)
    # Pull-up 10k von OUT nach 3,3 V
    rx = 300
    c.set_source_rgb(*SCHW); c.set_line_width(1.2); c.rectangle(rx - 4, hy - 12, 8, 26); c.stroke()
    text(c, rx - 10, hy + 4, "R1 10 k", 7, rechts=True)
    draht(c, [P["Pin 1  3,3 V"], (238, P["Pin 1  3,3 V"][1]), (238, hy - 30), (rx, hy - 30), (rx, hy - 12)], ROT)
    draht(c, [(rx, hy + 14), (rx, S["3"][1]), S["3"]], GRUEN); punkt(c, rx, S["3"][1])
    draht(c, [P["Pin 37 GPIO26"], (226, P["Pin 37 GPIO26"][1]), (226, S["3"][1]), (rx, S["3"][1])], GRUEN)
    # C1 100 nF zwischen VCC und GND
    cx = 318
    draht(c, [(cx, S["1"][1]), (cx, S["1"][1] + 8)], SCHW, 1); draht(c, [(cx - 7, S["1"][1] + 8), (cx + 7, S["1"][1] + 8)], SCHW, 1.6)
    draht(c, [(cx - 7, S["1"][1] + 12), (cx + 7, S["1"][1] + 12)], SCHW, 1.6); draht(c, [(cx, S["1"][1] + 12), (cx, S["2"][1])], SCHW, 1)
    text(c, cx - 10, S["1"][1] + 13, "C1 100 nF", 6.5, rechts=True)
    # 5 V-Schiene
    v5 = (nx + 175, ny + 38); g0 = (nx + 175, ny + 52)
    draht(c, [v5, (290, v5[1]), (290, U["+"][1]), U["+"]], ROT)
    draht(c, [(290, S["1"][1]), (cx, S["1"][1]), S["1"]], ROT); punkt(c, 290, S["1"][1], ROT); punkt(c, cx, S["1"][1], ROT)
    draht(c, [P["Pin 2  5 V"], (232, P["Pin 2  5 V"][1]), (232, v5[1])], ROT); punkt(c, 232, v5[1], ROT)
    draht(c, [g0, (310, g0[1]), (310, U["-"][1]), U["-"]], SCHW)
    draht(c, [(310, S["2"][1]), S["2"]], SCHW); punkt(c, 310, S["2"][1]); punkt(c, cx, S["2"][1])
    draht(c, [P["Pin 6  GND"], (244, P["Pin 6  GND"][1]), (244, g0[1])], SCHW); punkt(c, 244, g0[1])
    text(c, 60, ny + 80, "Alternativ: Pi ueber eigenes Netzteil, Motor ueber 5-V-Wandler - GND immer verbinden!", 7, farbe=ROT)
    # --- Gleise
    tx, ty = 560, 440
    kasten(c, tx, ty, 230, 95, "Gleise", unter="Maerklin 3-Leiter: B = Mittelleiter, 0 = Schienen")
    draht(c, [(gx + 50, gy + 70), (gx + 50, ty)], ROT, 2); draht(c, [(gx + 80, gy + 70), (gx + 80, ty)], BRAUN, 2)
    text(c, gx + 30, gy + 85, "B", 8, True, ROT); text(c, gx + 84, gy + 85, "0", 8, True, BRAUN)
    text(c, tx + 8, ty + 50, "Zufahrt + Schuppengleise: B und 0 wie gewohnt", 7)
    text(c, tx + 8, ty + 64, "Buehnengleis: Litze durch Buehnenbelag und Grubenboden,", 7)
    text(c, tx + 8, ty + 75, "mit Schlaufe; Buehne dreht nur 360 Grad (kabel_min),", 7)
    text(c, tx + 8, ty + 86, "deshalb kein Schleifer noetig", 7)
    text(c, 30, H - 20, "Pins in drehscheibe.json aenderbar. Motor stromlos im Stillstand; das 64:1-Getriebe haelt die Buehne.", 7, farbe=GRAU)

BOM = [
    ("Elektrik / Kaufteile", None),
    ("1", "Schrittmotor 28BYJ-48 5 V + ULN2003-Platine (Set)", "ca. 3 EUR"),
    ("1", "Hall-Sensor A3144 (TO-92), alternativ Modul KY-003", "< 1 EUR"),
    ("1", "Neodym-Magnet 3 x 2 mm", ""),
    ("1", "Widerstand 10 kOhm (R1), Kondensator 100 nF (C1)", ""),
    ("1", "Kugellager 623ZZ (3 x 10 x 4 mm)", ""),
    ("1", "Stahl- oder Messingstab 3 mm, 32 mm (1,5-mm-Satz) bzw. 39 mm (3-mm-Satz)", ""),
    ("2", "Schraube M3 x 10 mit Mutter und Scheibe (Motorlaschen, Loch 4,2)", ""),
    ("6", "Dupont-Kabel Buchse-Buchse (Pi <-> ULN2003)", ""),
    ("1", "3-adriges Kabel zum Hall-Sensor, ca. 50 cm", ""),
    ("1", "Litze 2 x 0,14 mm2, hochflexibel, ca. 30 cm (Buehnengleis)", ""),
    ("1", "5-V-Netzteil >= 3 A (oder 5-V-Wandler nur fuer den Motor)", ""),
    ("", "vorhanden: Raspberry Pi mit TiRail, CAN-HAT, Gleisbox 60116", ""),
    ("Laserteile (Platten im Ordner Drehscheibe_Ringlokschuppen)", None),
    ("3 / 2", "Antrieb - Lagersitz (1,5 / 3 mm), Bohrung 9,9 fuer 623ZZ", ""),
    ("1", "Antrieb - Lagerdeckel (haelt das Lager von unten)", ""),
    ("1", "Antrieb - Zahnrad 40 Z., Modul 1, immer 3 mm, mit Magnetbohrung", ""),
    ("1", "Antrieb - Ritzel 12 Z., immer 3 mm, D-Bohrung fuer die Motorwelle", ""),
    ("1", "Antrieb - Anlaufscheibe (traegt die Buehne auf dem Koenigsstuhl)", ""),
    ("1", "Antrieb - Motorplatte", ""),
    ("2 / 1", "Antrieb - Sensorhalter", ""),
    ("2", "Antrieb - Wange (mit Zapfen in den Grubenboden)", ""),
    ("3 / 2", "Koenigsstuhl (Lagen)", ""),
    ("Maerklin C-Gleis (Teilung 15 Grad)", None),
    ("1", "24088 Anschlussgleis 188,3 mm - Buehne, Litze anklemmen", ""),
    ("1", "24071 Gleis 70,8 mm, Boeschung abnehmbar - Buehne (Boeschung ab)", ""),
    ("je 1", "24071 (Boeschung ab) + 24188 (188,3 mm) je Abgang = 259,1 mm bis Schuppentor", ""),
    ("je 1", "24236 Gleis 236,1 mm im Schuppenstand", ""),
]

MONTAGE = [
    "1. Lagersitz-Lagen unter den Grubenboden kleben, Kugellager einpressen, Lagerdeckel darunter.",
    "2. Wangen mit den Zapfen in den Grubenboden, Motorplatte zwischen die Wangen kleben.",
    "3. Sensorhalter auf die Motorplatte, A3144 flach (Schrift nach oben) einlegen, Beinchen durch den Schlitz.",
    "4. Motor von unten an die Motorplatte schrauben, Ritzel auf die Welle druecken (bei Bedarf Sekundenkleber).",
    "5. Magnet buendig in das Zahnrad kleben (Pol testen: Sensor-LED/GPIO muss schalten).",
    "6. Koenigsstuhl und Anlaufscheibe auf den Zapfen, Zapfen von oben durch Buehne, Lager und Zahnrad;",
    "   in Buehne, Anlaufscheibe und Zahnrad einkleben - Zahnrad 0,5 mm unter dem Lagerdeckel.",
    "7. Kreisausschnitt Durchmesser 279 mm in die Anlagenplatte, Grubenrand buendig einsetzen.",
    "   Grubenboden liegt 13,5 / 15 mm unter Oberkante, Motor reicht ca. 51 / 56 mm tief.",
    "8. C-Gleise: Buehne 24088 + 24071 (Boeschung ab), Abgaenge 24071 (Boeschung ab) + 24188.",
    "   Anpassen fuers freie Drehen: an den beiden Buehnenenden und an jedem Abgang an der",
    "   Grube die Schienenverbinder herausziehen; an den Buehnenenden die Bettungsecken mit der",
    "   gelaserten Feillehre bis zum Bogen abfeilen (ca. 1,2 mm aussen, Schienen bleiben",
    "   unberuehrt). Luecke Buehne - Abgang 1 mm. Keine Trennstellen noetig (3-Leiter).",
    "9. Einmessen: python3 steuerung/drehscheibe_steuerung.py --lernen  (Gleise anfahren, 'g N' speichern, 's').",
    "10. Betrieb: in TiRail ist die Drehscheibe eingebaut (config.json, turntables); ohne TiRail mit  --can can0  (Maerklin-App: Drehscheibe 7686, Adresse 225).",
]

def seite_stueckliste(c):
    text(c, 30, 34, "Stueckliste und Einbau", 15, True)
    text(c, W - 30, 34, "Taxis Instruments", 9, rechts=True, farbe=GRAU)
    y = 62
    for z in BOM:
        if z[1] is None:
            y += 6; text(c, 30, y, z[0], 9.5, True); y += 14; continue
        text(c, 30, y, z[0], 8); text(c, 70, y, z[1], 8); text(c, 470, y, z[2], 8, rechts=True, farbe=GRAU); y += 12.5
    y = 62
    text(c, 500, y, "Einbau", 9.5, True); y += 16
    import textwrap
    schritte = []
    for z in MONTAGE:
        if z.startswith("   ") and schritte: schritte[-1] += " " + z.strip()
        else: schritte.append(z)
    for z in schritte:
        for i, l in enumerate(textwrap.wrap(z, 62)):
            text(c, 500 + (10 if i else 0), y, l, 7.5); y += 11
    y += 10
    text(c, 500, y, "Maerklin-Befehle (7686, ab Adresse 225)", 9.5, True); y += 15
    for l in ("225 rot: End (Halt)", "226 rot: Clear (Nullpunkt)   gruen: Turn 180", "227 rot: Step links   gruen: Step rechts",
              "228 rot/gruen: Drehrichtung", "229..240: Gleis 1/2 ... 23/24 direkt"):
        text(c, 500, y, l, 7.5); y += 11

def bauen(pdf="Drehscheibe_Schaltplan_Stueckliste.pdf", png="Drehscheibe_Schaltplan.png"):
    s = cairo.PDFSurface(pdf, W, H); c = cairo.Context(s)
    seite_schaltplan(c); c.show_page(); seite_stueckliste(c); c.show_page(); s.finish()
    i = cairo.ImageSurface(cairo.FORMAT_RGB24, W * 2, H * 2); c = cairo.Context(i)
    c.set_source_rgb(1, 1, 1); c.paint(); c.scale(2, 2); seite_schaltplan(c); i.write_to_png(png)
    i = cairo.ImageSurface(cairo.FORMAT_RGB24, W * 2, H * 2); c = cairo.Context(i)
    c.set_source_rgb(1, 1, 1); c.paint(); c.scale(2, 2); seite_stueckliste(c); i.write_to_png(png.replace(".png", "_Stueckliste.png"))

if __name__ == "__main__":
    bauen()
