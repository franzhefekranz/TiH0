"""Detailansichten der Seilbahn: Antrieb Talstation, Stuetzenkopf mit Kufen, Bergstation."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "generator"))
import sys, math, h0lib
T = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
h0lib.T = T
import h0_modelle as M, h03d
M.T = T
t = M.aufbauen("Seilbahn")
g = M.sb_geo()
def mitte(q):
    try:
        c = q.outer.centroid; return q.pose(c.x, c.y)
    except Exception:
        return None
def im_kasten(x0, x1, y0, y1, z0, z1, ohne=()):
    out = []
    for q in t:
        if not q.pose or any(o in q.name for o in ohne): continue
        c = mitte(q)
        if c and x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1: out.append(q)
    return out
d = f"ausgabe_{T:g}mm/Seilbahn/"
ohne_haus = ("Dach", "Traufwand B", "Giebel B", "Fenster", "Tuer", "Stuetzgiebel", "Giebel A")
tal = im_kasten(0, g["Lt"] + 5, -5, g["Bt"] + 5, -5, 300, ohne_haus) + [q for q in t if q.name == "Talstation - Giebel A"]
tal = [q for q in tal if not q.name.startswith("Talsockel") or "Bodenplatte" in q.name]
xs1, zs1 = g["kufen"][1][0], g["kufen"][1][1]
# Pruef-Laufwerk am Stuetzenkopf (Gondel 9, nur fuer die Ansicht)
t9 = [q for q in M.gondel(9) if not q.name.endswith("Gehaenge")] + M.laufwerk_teile(9)
M.sb_gondel_setzen(t9, g, 9, xs1 - 4.0, -1)
kopf = im_kasten(xs1 - 30, xs1 + 30, -5, g["Bt"] / 2 + 3, zs1 - 26, zs1 + 20) + [q for q in t9 if q.pose]
for nm, pl, off in (("Tragseil", g["tragseil"], 0), ("Zugseil", g["zugseil"], 0)):
    zk = dict(pl)[xs1] if xs1 in dict(pl) else None
    i = [k for k, (x, z) in enumerate(pl) if abs(x - xs1) < 1e-6][0]
    (xa_, za_), (xk, zk), (xb_, zb_) = pl[i - 1], pl[i], pl[i + 1]
    y = g["yc"] - g["sp"]
    f1 = 35 / (xk - xa_); f2 = 35 / (xb_ - xk)
    kopf.append(M.seil(nm + " a", (xk - 35, y, zk - (zk - za_) * f1), (xk, y, zk)))
    kopf.append(M.seil(nm + " b", (xk, y, zk), (xk + 35, y, zk + (zb_ - zk) * f2)))
kopf = [q for q in kopf if not q.name.startswith("Gondel 1 ")]
ber = im_kasten(g["xab"] - 5, g["xab"] + g["Lt"] + 5, -5, g["Bt"] + 5, M.SB["hs"] - 35, 400, ohne_haus + ("Bergsockel - Traufwand", "Bergsockel - Giebel"))
for titel, teile, datei, info in (
        ("Seilbahn - Antrieb Talstation", tal, "Seilbahn_Detail_Antrieb",
         "MG996R 360 Grad, Ritzel 15 Z. -> Zahnrad 36 Z. direkt unter der Antriebsscheibe; Welle in Lagerplatte, Servobruecke und Boden gefuehrt"),
        ("Seilbahn - Stuetzenkopf mit Kufen", kopf, "Seilbahn_Detail_Stuetze",
         "Tragseil auf der Kufe (Tragseilschuh), Zugseil auf 2 Rollen darunter; Laufwerk faehrt aussen vorbei"),
        ("Seilbahn - Bergstation", ber, "Seilbahn_Detail_Bergstation",
         "Abweiser mit Endschalter, Einfahrt mit Kufen und Zugseilrollen, Umlenkscheibe auf dem Spannschlitten")):
    h03d.ansichten(titel, teile, d + datei + ".pdf", d + datei + ".png", h0lib.PLATTE, info)
# Lager-Detail: Seilspanner und Antrieb (Wangen/Servo ausgeblendet)
sel = [q for q in t if q.pose and q.name.startswith(("Seilspanner", "Kugellager Seilspanner", "Bergstation - Umlenkscheibe"))]
h03d.ansichten("Seilbahn - Seilspanner mit Kugellagern", sel, d + "Seilbahn_Detail_Seilspanner.pdf", d + "Seilbahn_Detail_Seilspanner.png", h0lib.PLATTE,
               "Schlitten mit Lagerbock, 2 Kugellager 623ZZ, Knotenbleche; Spannstange M3 mit Feder aussen an der Rueckwand")
sel = [q for q in t if q.pose and q.name.startswith(("Antrieb - Lager", "Antrieb - oben", "Antrieb - unten", "Antrieb - Zahnrad", "Antrieb - Ritzel",
                                                     "Antrieb - Stellring", "Antrieb - Fuehrungsscheibe", "Antrieb - Servobruecke", "Antrieb Welle", "Kugellager Antrieb", "Talstation - Antriebsscheibe"))]
h03d.ansichten("Seilbahn - Antriebswelle mit Kugellagern", sel, d + "Seilbahn_Detail_Lager.pdf", d + "Seilbahn_Detail_Lager.png", h0lib.PLATTE,
               "Kugellager 623ZZ in Lagerplatte (unter dem Zahnrad) und Servobruecke; Wangen und Servo ausgeblendet")
# Bodenfuehrung Talstation mit Gondel 1, Schwert, Schaltwippe und Endschalter
sel = [q for q in t if q.pose and (q.name.startswith(("Talstation - Fuehrung", "Endschalter Talstation", "Schalthebel Talstation", "Gondel 1 - ")))]
sel = [q for q in sel if not any(k in q.name for k in ("Laufwerk", "Laufrolle", "Zugseilklemme", "Gehaenge"))]
h03d.ansichten("Seilbahn - Bodenfuehrung und Endschalter", sel, d + "Seilbahn_Detail_Fuehrung.pdf", d + "Seilbahn_Detail_Fuehrung.png", h0lib.PLATTE,
               "Schwert unter der Kabine laeuft im Kanal mit Einlauftrichter und drueckt am Kanalende direkt auf den Endschalter (in Fahrtrichtung)")
