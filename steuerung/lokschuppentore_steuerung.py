#!/usr/bin/env python3
"""
Lokschuppentore - Taxis Instruments (TiH0-Modell Lokschuppen_Tore)
Je Torfluegel ein SG90 unter der Anlage (PCA9685), Stelldraht zur Kurbel an der Torachse.
Maerklin-Magnetartikel: je Tor eine Adresse (rot = zu, gruen = auf), ab ADRESSE.

Aufruf:  python3 lokschuppentore_steuerung.py            Demo: Tore nacheinander auf und zu
         python3 lokschuppentore_steuerung.py --can can0  Befehle von der Maerklin-App (Gleisbox)
         python3 lokschuppentore_steuerung.py --udp       ueber can2lan
         python3 lokschuppentore_steuerung.py --sim       ohne Hardware
Pakete: pip install adafruit-circuitpython-servokit (python-can nur fuer --can)
"""
import os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drehscheibe_steuerung import lauf_can, lauf_udp

ADRESSE = 241
# je Tor: (Kanal Fluegel 1, Kanal Fluegel 2), Winkel zu/auf je Fluegel (einmessen)
TORE = {1: dict(kanaele=(4, 5), zu=(30, 150), auf=(120, 60)),
        2: dict(kanaele=(6, 7), zu=(30, 150), auf=(120, 60))}
DAUER = 4.0          # s je Bewegung
VERSATZ = 0.8        # s, um die der zweite Fluegel spaeter startet (oeffnen) bzw. frueher schliesst

class Tore:
    def __init__(self, sim=False):
        self.sim = sim; self.lock = threading.Lock()
        self.stand = {k: list(v["zu"]) for k, v in TORE.items()}
        if not sim:
            from adafruit_servokit import ServoKit
            self.kit = ServoKit(channels=16)
        for k in TORE: self._setze(k, self.stand[k])

    def _setze(self, k, w):
        self.stand[k] = list(w)
        if not self.sim:
            for kanal, x in zip(TORE[k]["kanaele"], w): self.kit.servo[kanal].angle = x

    def bewege(self, k, auf):
        ziel = TORE[k]["auf" if auf else "zu"]; start = list(self.stand[k])
        n = int(DAUER / 0.02); vs = int(VERSATZ / 0.02)
        for i in range(n + vs + 1):
            w = []
            for j in (0, 1):
                d = vs if (j == 1) == auf else 0               # Reihenfolge: auf = 1 vor 2, zu = 2 vor 1
                f = min(1.0, max(0.0, (i - d) / n)); f = f * f * (3 - 2 * f)
                w.append(start[j] + (ziel[j] - start[j]) * f)
            self._setze(k, w); time.sleep(0.02 if not self.sim else 0.0005)
        print(f"Tor {k} {'offen' if auf else 'zu'}")

    def zubehoer(self, adresse, stellung):
        k = adresse - ADRESSE + 1
        if k not in TORE: return False
        threading.Thread(target=self.bewege, args=(k, bool(stellung)), daemon=True).start(); return True

if __name__ == "__main__":
    a = sys.argv[1:]; tore = Tore(sim="--sim" in a)
    try:
        if "--can" in a: lauf_can(tore, a[a.index("--can") + 1] if len(a) > a.index("--can") + 1 else "can0")
        elif "--udp" in a: lauf_udp(tore)
        else:
            for k in TORE: tore.bewege(k, True); time.sleep(1); tore.bewege(k, False)
    except KeyboardInterrupt:
        pass
