"""Detailansicht Schiebebuehne: Buehne mit Laufraedern und Zahnriemen-Antrieb unter der Grube."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "generator"))
import sys, h0lib
T = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
h0lib.T = T
import h0_modelle as M, h03d
M.T = T
t = M.aufbauen("Schiebebuehne")
d = f"ausgabe_{T:g}mm/Schiebebuehne/"
an = [q for q in t if q.pose and q.name.startswith(("Antrieb - ", "Buehne - "))]
h03d.ansichten("Schiebebuehne - Buehne und Antrieb", an, d + "Schiebebuehne_Detail_Antrieb.pdf", d + "Schiebebuehne_Detail_Antrieb.png", h0lib.PLATTE,
               "28BYJ-48 mit GT2-Riemenscheibe 20 Z., Umlenkrolle, Mitnehmer im Bodenschlitz, Laufraeder 623ZZ, Hall-Sensor A3144 an Gleis 1")
