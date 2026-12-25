"""Detailansichten Drehscheibe: Schrittmotor-Antrieb unter der Grube."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "generator"))
import sys, h0lib
T = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
h0lib.T = T
import h0_modelle as M, h03d
M.T = T
t = M.aufbauen("Drehscheibe_Ringlokschuppen")
d = f"ausgabe_{T:g}mm/Drehscheibe_Ringlokschuppen/"
an = [q for q in t if q.pose and (q.name.startswith(("Antrieb - ", "Koenigsstuhl", "Drehscheibe Koenigszapfen")))]
h03d.ansichten("Drehscheibe - Schrittmotor-Antrieb", an, d + "Drehscheibe_Detail_Antrieb.pdf", d + "Drehscheibe_Detail_Antrieb.png", h0lib.PLATTE,
               "28BYJ-48, Ritzel 12 Z. auf Zahnrad 40 Z., Kugellager 623ZZ, Hall-Sensor A3144 als Nullpunkt")
