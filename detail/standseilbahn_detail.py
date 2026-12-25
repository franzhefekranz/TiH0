"""Detailansichten Standseilbahn: Abt'sche Ausweiche mit beiden Wagen, Wagen, Antrieb Berg, Spannschlitten Tal."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "generator"))
import sys, math, h0lib
T = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
h0lib.T = T
import h0_modelle as M, h03d
M.T = T
t = M.aufbauen("Standseilbahn")
g = M.ssb_geo(); W = g["W"]
d = f"ausgabe_{T:g}mm/Standseilbahn/"
def mitte_s(q):
    """Lage eines Teils entlang der Fahrbahn (s) ueber seinen Schwerpunkt."""
    try:
        c = q.outer.centroid; P = q.pose(c.x, c.y)
    except Exception:
        return None
    return (P[0] + (P[2] - g["z0"]) * g["sn"] / g["c"] * 0) / g["c"]
def bereich(s0, s1, ohne=()):
    out = []
    for q in t:
        if not q.pose or any(o in q.name for o in ohne) or q.name.startswith("Wagen"): continue
        s = mitte_s(q)
        if s is not None and s0 <= s <= s1: out.append(q)
    return out
ohne = ("Talstation - Seitenwand", "Bergstation - Seitenwand", "Dach", "Stirnwand", "Bergsockel", "Pfeiler")
# 1) Ausweiche: Wagen begegnen sich in der Mitte
sm = g["sm"]
wag = [q for q in M.ssb_wagen(1, g, sm - 2) + M.ssb_wagen(2, g, sm + 2) if q.pose]
aus = bereich(sm - g["P"] / 2 - g["U"] - 20, sm + g["P"] / 2 + g["U"] + 20, ohne) + wag
h03d.ansichten("Standseilbahn - Abt'sche Ausweiche", aus, d + "Standseilbahn_Detail_Ausweiche.pdf", d + "Standseilbahn_Detail_Ausweiche.png", h0lib.PLATTE,
               "Aussenraeder mit Bund + Bordscheibe fuehren an der Aussenschiene, die 8 mm breiten Innenraeder rollen ueber die Luecken")
# 2) Wagen im Tal mit Fahrwerk (Wagenkasten ausgeblendet)
fw = [q for q in t if q.pose and q.name.startswith("Wagen 1 - ") and not any(k in q.name for k in ("Seitenwand", "Stirnwand", "Dach", "Stufe"))]
fw += bereich(g["sb"] - 60, g["sb"] + 60, ohne + ("Talstation", "Seil ", "Fahrbahn", "Schwellenrost"))
h03d.ansichten("Standseilbahn - Fahrwerk", fw, d + "Standseilbahn_Detail_Fahrwerk.pdf", d + "Standseilbahn_Detail_Fahrwerk.png", h0lib.PLATTE,
               "Rahmenwangen mit 3-mm-Achsen; aussen F623ZZ + Bordscheibe, innen 2 x 623ZZ; Seilhalter mit Messinghaken in der Seilrinne")
# 3) Antrieb Bergstation
an = [q for q in t if q.pose and (q.name.startswith(("Bergstation - Antriebsscheibe", "Bergstation - Ablenkrolle", "Bergstation - Servo", "Servo MG996R", "Bergstation - Schalterhalter")))]
an += bereich(g["sr1"] - 30, g["S"], ohne + ("Bergstation - ", "Fahrbahn", "Schwellenrost"))
h03d.ansichten("Standseilbahn - Antrieb Bergstation", an, d + "Standseilbahn_Detail_Antrieb.pdf", d + "Standseilbahn_Detail_Antrieb.png", h0lib.PLATTE,
               "MG996R 360 Grad unter der Fahrbahn, Antriebsscheibe auf dem Horn, Ablenkrollen F623ZZ fuehren die Seile auf die Scheibe")
# 4) Spannschlitten Talstation
sp = [q for q in t if q.pose and q.name.startswith(("Talstation - Spann", "Talstation - Fuehrungsleiste", "Talstation - Ablenkrolle", "Spannstange", "Druckfeder"))]
sp += bereich(0, g["sr0"] + 30, ohne + ("Talstation - ", "Fahrbahn", "Schwellenrost"))
h03d.ansichten("Standseilbahn - Seilspanner Talstation", sp, d + "Standseilbahn_Detail_Spanner.pdf", d + "Standseilbahn_Detail_Spanner.png", h0lib.PLATTE,
               "Spannscheibe auf dem Schlitten, M3-Gewindestange mit Druckfeder zieht talwaerts und haelt das Seil straff")

# 5) Gleisplan (Draufsicht) mit Ausschnitt 1:1 am Weichenanfang - zum Pruefen und als Biegeschablone
import cairocffi as cairo
from shapely.geometry import LineString
rails = M.ssb_schienen(g); seile = M.ssb_seile(g)
PT = 72 / 25.4
def plan(pdf, png):
    Wp, Hp = 842, 595
    sur = cairo.PDFSurface(pdf, Wp, Hp)
    for seite in (1, 2):
        c = cairo.Context(sur)
        c.select_font_face("Sans"); c.set_font_size(14); c.move_to(30, 34)
        c.show_text("Standseilbahn - Gleisplan" + (" (Uebersicht, quer 3-fach ueberhoeht)" if seite == 1 else " - Weichenanfang 1:1 (Massstab beim Drucken: 100 %)"))
        c.set_font_size(8); c.move_to(Wp - 140, 34); c.show_text("Taxis Instruments")
        if seite == 1:
            sx = (Wp - 60) / g["S"]; sy = sx * 3; ox, oy = 30, Hp / 2
            s0, s1 = 0, g["S"]
        else:
            sx = sy = PT; s0 = g["sm"] - g["P"] / 2 - g["U"] - 15; s1 = s0 + (Wp - 60) / PT
            ox, oy = 30 - s0 * sx, Hp / 2
            if seite == 2: ox = 30 - s0 * sx
        tr = lambda s, y: (ox + s * sx, oy - y * sy) if seite == 1 else (30 + (s - s0) * sx, oy - y * sy)
        # Fahrbahnumriss
        um = M.ssb_umriss(g, max(0, s0), min(g["S"], s1), M.SSB["rand"])
        c.set_source_rgb(0.93, 0.88, 0.78)
        pts = list(um.exterior.coords); c.move_to(*tr(*pts[0]))
        for q in pts[1:]: c.line_to(*tr(*q))
        c.close_path(); c.fill()
        # Seilrinnen
        c.set_source_rgb(0.2, 0.45, 0.85); c.set_line_width(max(0.6, M.SSB["rinne"] * sy) if seite == 2 else 1.0)
        for pl in seile.values():
            pl = [q for q in pl if s0 <= q[0] <= s1]
            if not pl: continue
            c.move_to(*tr(*pl[0]))
            for q in pl[1:]: c.line_to(*tr(*q))
            c.stroke()
        # Schienen
        c.set_source_rgb(0.75, 0.55, 0.1); c.set_line_width(M.SSB["schiene"] * sy if seite == 2 else 1.2)
        for nm, pl in rails.items():
            pl = [q for q in pl if s0 <= q[0] <= s1]
            if len(pl) < 2: continue
            c.move_to(*tr(*pl[0]))
            for q in pl[1:]: c.line_to(*tr(*q))
            c.stroke()
            if seite == 2 and nm.startswith("Innen"):
                c.set_source_rgb(0, 0, 0); c.set_font_size(7)
                a = pl[0]; c.move_to(*tr(a[0], a[1] + (3 if a[1] > 0 else -5))); c.show_text(f"Anfang {nm.split('.')[0]}: s = {a[0]:.1f} mm")
                c.set_source_rgb(0.75, 0.55, 0.1)
        c.set_source_rgb(0, 0, 0); c.set_font_size(8)
        if seite == 1:
            for i, (s_, txt) in enumerate(((g["sr0"], "Schienenanfang"), (g["sb"], "Wagen Tal"), (g["sm"], "Mitte Ausweiche"), (g["st"], "Wagen Berg"), (g["sr1"], "Schienenende"))):
                x, _ = tr(s_, 0); dy = 0 if i % 2 == 0 else 26
                c.move_to(x, oy + 75 + dy); c.line_to(x, oy + 60); c.stroke()
                c.move_to(x - 20, oy + 86 + dy); c.show_text(f"{txt}"); c.move_to(x - 20, oy + 96 + dy); c.show_text(f"s = {s_:.0f}")
            y = Hp - 70
            for l in (f"Hoehe {M.SSB['hoehe']:.0f} mm, Neigung {M.SSB['neigung']:.0f} Grad, Schienenlaenge {g['Lr']:.0f} mm, Fahrbahn {g['S']:.0f} mm (s = entlang der Fahrbahn)",
                      f"Spur {M.SSB['spur']:.0f} mm (H0m), Messing-Vierkant {M.SSB['schiene']:.0f} x {M.SSB['schiene']:.0f} mm, Ausweiche: Uebergang {g['U']:.0f} mm, Parallelstrecke {g['P']:.0f} mm, Gleisabstand {2 * M.SSB['e_max']:.0f} mm",
                      "braun = Schienen (Aussenschienen durchgehend, Innenschienen nur in der Ausweiche), blau = Seilrinnen (Wagen 1 links, Wagen 2 rechts)"):
                c.move_to(30, y); c.show_text(l); y += 12
        else:
            c.move_to(30, Hp - 40)
            c.show_text("Die Schienen ueber diesem Ausdruck biegen und auf die gravierten Linien des Schwellenrosts kleben. Innenschienen-Anfang anspitzen (Spurkranzrille).")
            # Massstabsbalken 50 mm
            c.set_line_width(1); x0 = 30; y0 = Hp - 60
            c.move_to(x0, y0); c.line_to(x0 + 50 * PT, y0); c.stroke(); c.move_to(x0, y0 - 4); c.show_text("50 mm")
        sur.show_page()
    # Seite 3: Stueckliste und Bau
    c = cairo.Context(sur)
    from shapely.geometry import LineString as _LS
    schiene = sum(_LS(pl).length for pl in rails.values())
    seil = 2 * (g["sr1"] - g["sr0"] + 2 * (8 + M.SSB["ablenk"])) + math.pi * M.SSB["scheibe"] + 300
    c.select_font_face("Sans"); c.set_font_size(14); c.move_to(30, 34); c.show_text("Standseilbahn - Stueckliste und Bau")
    c.set_font_size(8); c.move_to(Wp - 140, 34); c.show_text("Taxis Instruments")
    links = [("Kaufteile", None),
             ("", f"Messing-Vierkant 2 x 2 mm, gesamt ca. {schiene / 1000 * 1.1:.1f} m (inkl. Innenschienen)"),
             ("8", "Kugellager mit Bund F623ZZ (3 x 10 x 4, Bund 11,5 x 1): 4 Aussenraeder + 4 Ablenkrollen"),
             ("8", "Kugellager 623ZZ (3 x 10 x 4): 4 Innenraeder aus je 2 Lagern"),
             ("", "Stahl-/Messingstab 3 mm: 4 Achsen je 23 mm, 4 Rollenachsen je 10 mm, 1 Scheibenachse 12 mm"),
             ("8", "M3-Unterlegscheiben (Abstand Rahmenwange - Rad)"),
             ("", "Messingdraht 1 mm fuer 4 Seilhaken (je ca. 25 mm)"),
             ("", f"Seil: geflochtene Angelschnur 0,3-0,5 mm (Dyneema), ca. {seil / 1000:.1f} m"),
             ("1", "Servo MG996R 360 Grad (Dauerdrehung) + PCA9685 oder Servo-Treiber"),
             ("2", "Mikroschalter mit Hebel (z. B. SS-5GL), Schrauben M2 x 8"),
             ("1", "M3-Gewindestange 40 mm, Raendelmutter, Druckfeder ca. 5 x 15 mm"),
             ("4", "Schrauben M3 x 10 fuer den Servo"),
             ("Laserteile", None),
             ("", "Fahrbahn-Segmente + Laschen, Schwellenrost (immer 1,5 mm), Pfeiler"),
             ("", "Wagen je: Untergestell, 2 Rahmenwangen, 2 Seilhalter, Seitenwaende, Stirnwaende,"),
             ("", "  Stufen, Dach, 2 Bordscheiben, 4 Stellringe"),
             ("", "Bergstation: Antriebsscheibe (3 Lagen), Servohalter + Bruecke, Hallenwaende, Sockel"),
             ("", "Talstation: Spannscheibe, Spannschlitten, Fuehrungsleisten, Spannbock, Halle"),
             ("", "Werkzeug: Spurlehre 12 mm")]
    y = 62
    for a_, b_ in links:
        if b_ is None:
            y += 6; c.set_font_size(10); c.move_to(30, y); c.show_text(a_); y += 14; continue
        c.set_font_size(8); c.move_to(30, y); c.show_text(a_); c.move_to(55, y); c.show_text(b_); y += 12
    schritte = ["1. Fahrbahn-Segmente mit Laschen verleimen, auf die Pfeiler stecken (Zapfen), Talhalle und Bergsockel stellen.",
                "2. Schwellenrost auf die Fahrbahn kleben (Seilrinnen frei lassen).",
                "3. Aussenschienen auf die gravierten Linien biegen (Gleisplan-Seite 2 im Massstab 1:1) und mit Sekundenkleber",
                "   aufkleben, Spur mit der Spurlehre pruefen. Innenschienen erst danach, Anfaenge spitz anfeilen.",
                "4. Raeder: Bordscheibe aussen auf den Aussenring des F623ZZ kleben (Bund zeigt zur Wagenmitte).",
                "   Innenrad = 2 x 623ZZ nebeneinander. Achsen in die Rahmenwangen kleben, Raeder mit Stellringen sichern.",
                "5. Probefahrt ohne Seil: beide Wagen muessen leicht durch die Ausweiche rollen, Wagen 1 immer links.",
                "6. Servo von unten in die Bruecke schrauben, Antriebsscheibe auf das Horn, Ablenkrollen auf ihre Achsen.",
                "7. Seil: an Wagen 1 oben einhaken, ueber Ablenkrolle - Antriebsscheibe - Ablenkrolle zu Wagen 2 oben,",
                "   von Wagen 2 unten ueber die Talstation (Ablenkrolle - Spannscheibe - Ablenkrolle) zu Wagen 1 unten.",
                "   Wagen 1 im Tal, Wagen 2 am Berg einhaengen, mit der Raendelmutter spannen.",
                "8. Endschalter so einstellen, dass der Wagen kurz vor den Ablenkrollen haelt.",
                "9. steuerung/standseilbahn_steuerung.py starten (Tempo, Pause, Pins oben im Skript)."]
    y2 = 62; c.set_font_size(10); c.move_to(460, y2 - 2); c.show_text("Bau"); y2 += 16; c.set_font_size(7.5)
    import textwrap
    zus = []
    for st_ in schritte:
        if st_.startswith("   ") and zus: zus[-1] += " " + st_.strip()
        else: zus.append(st_)
    for st_ in zus:
        for i, l in enumerate(textwrap.wrap(st_, 72)):
            c.move_to(460 + (10 if i else 0), y2); c.show_text(l); y2 += 10.5
    sur.show_page()
    sur.finish()
plan(d + "Standseilbahn_Gleisplan_Stueckliste.pdf", None)
