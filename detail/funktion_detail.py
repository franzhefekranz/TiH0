"""Detailansichten der Funktionsmodelle: Antriebe (auch unter der Anlage).
   Aufruf: python3 detail/funktion_detail.py [Staerke] [Modell ...]"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "generator"))
import sys, h0lib
T = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
h0lib.T = T
import h0_modelle as M, h03d
M.T = T

DETAIL = {
    "Drehkran": (("Antrieb - ", "Drehkran Rohr", "Drehkran - Sockel", "Drehkran - Saeulenkopf", "Hubseil 4"),
                 "Drehen: SG90 ueber 2 Zahnraeder 24 Z. auf das Messingrohr 4 mm; Seilwinde: FS90R mit Seiltrommel, Seil durch das Rohr"),
    "Klappbruecke": (("Antrieb - ", "Klappe - ", "Klappbruecke Drehachse", "Widerlager 1 - Seitenwand 2"),
                     "28BYJ-48, Ritzel 12 Z. auf Zahnsegment 40 Z. an der Drehachse, Gegengewicht im Schwanz der Klappe"),
    "Lokschuppen_Tore": (("Tor ", "Lokschuppen - Giebel A"),
                         "Torfluegel auf 1,5-mm-Messingachsen, Angelbock oben, Kurbeln unter der Anlage, Stelldraht zum SG90"),
    "Kettenkarussell": (("Antrieb - ", "Karussell Achse", "Kettenkarussell - Sockel"),
                        "MG996R (360 Grad) unter der Anlage, Zahnraeder 1:1, Achse 4 mm"),
}

modelle = sys.argv[2:] or list(DETAIL)
for m in modelle:
    if m not in DETAIL or m not in M.MODELLE: continue
    w, txt = DETAIL[m]
    t = M.aufbauen(m)
    d = f"ausgabe_{T:g}mm/{m}/"
    an = [q for q in t if q.pose and any(x in q.name for x in w)]
    h03d.ansichten(f"{m.replace('_', ' ')} - Antrieb", an, d + f"{m}_Detail_Antrieb.pdf", d + f"{m}_Detail_Antrieb.png", h0lib.PLATTE, txt)
    print(m, "Detail")
