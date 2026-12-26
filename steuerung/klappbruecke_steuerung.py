#!/usr/bin/env python3
"""
Klappbruecke - Taxis Instruments (TiH0-Modell Klappbruecke)
Raspberry Pi + ULN2003 + 28BYJ-48, Ritzel 12 Z. auf Zahnsegment 40 Z. (1:3,33).
Endlage "zu": Hall-Sensor A3144 im Auflager von Widerlager 2, Magnet 3x2 mm unter dem freien Klappenende.
Fahrstrom-Relais: schaltet die Gleise vor der Bruecke ab, solange die Klappe nicht ganz unten liegt.

Maerklin-Magnetartikel ADRESSE: rot = Bruecke senken, gruen = Bruecke heben.
Aufruf: --can can0 | --udp | --sim | ohne Option: Demo (heben, 10 s warten, senken)
Pakete: sudo apt install python3-gpiozero python3-lgpio (python-can nur fuer --can)
"""
import os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drehscheibe_steuerung import HALB, _SimPin, lauf_can, lauf_udp

PINS = dict(in1=17, in2=27, in3=22, in4=23, hall=24, relais=25)    # BCM
ADRESSE = 243
SCHRITTE_JE_GRAD = 4076 * 40 / 12 / 360       # 28BYJ-48 Halbschritt, Uebersetzung 40:12
WINKEL = 78.0                                  # Oeffnungswinkel
RICHTUNG = 1                                   # -1, wenn die Klappe falsch herum faehrt
TAKT, TAKT_START, RAMPE = 0.0025, 0.007, 300   # s je Halbschritt, Anfahren, Rampenschritte
RELAIS_AKTIV = True                            # True: Relais an = Fahrstrom an

class Klappbruecke:
    def __init__(self, sim=False):
        self.sim = sim; self.lock = threading.Lock(); self.phase = 0; self.pos = None
        if sim:
            self.sp = [_SimPin() for _ in range(4)]; self.hall = None; self.rel = _SimPin()
        else:
            from gpiozero import DigitalOutputDevice, Button
            self.sp = [DigitalOutputDevice(PINS[n]) for n in ("in1", "in2", "in3", "in4")]
            self.hall = Button(PINS["hall"], pull_up=True)
            self.rel = DigitalOutputDevice(PINS["relais"], active_high=RELAIS_AKTIV)
        self.fahrstrom(False)

    def fahrstrom(self, an):
        self.rel.on() if an else self.rel.off()
        print("Fahrstrom", "an" if an else "aus")

    def _zu(self):
        return (self.pos is not None and self.pos <= 0) if self.sim else self.hall.is_pressed

    def _fahre(self, n, bis_zu=False, langsam=False):
        r = 1 if n > 0 else -1; n = abs(int(n))
        for i in range(n):
            if bis_zu and self._zu(): break
            self.phase = (self.phase + r * RICHTUNG) % 8
            for p, v in zip(self.sp, HALB[self.phase]): p.on() if v else p.off()
            if self.pos is not None: self.pos += r
            f = min(1.0, i / RAMPE, (n - i) / RAMPE)
            dt = TAKT_START if langsam else TAKT_START + (TAKT - TAKT_START) * f
            time.sleep(dt if not self.sim else dt / 50)
        for p in self.sp: p.off()

    def senken(self):
        with self.lock:
            if self.pos is None and self.sim: self.pos = int(10 * SCHRITTE_JE_GRAD)
            if self.pos is not None and self.pos > 3 * SCHRITTE_JE_GRAD:
                self._fahre(-(self.pos - 3 * SCHRITTE_JE_GRAD))           # zuegig bis kurz vor die Endlage
            self._fahre(-8 * SCHRITTE_JE_GRAD, bis_zu=True, langsam=True)  # langsam auf das Auflager
            if not self._zu():
                print("Endlage nicht erreicht - Fahrstrom bleibt aus"); return
            self.pos = 0; self.fahrstrom(True); print("Bruecke unten")

    def heben(self):
        with self.lock:
            if self.pos is None:
                print("erst senken (Endlage suchen)"); return
            self.fahrstrom(False); time.sleep(1.0 if not self.sim else 0)
            self._fahre(WINKEL * SCHRITTE_JE_GRAD - self.pos); print("Bruecke oben")

    def zubehoer(self, adresse, stellung):
        if adresse != ADRESSE: return False
        threading.Thread(target=self.heben if stellung else self.senken, daemon=True).start(); return True

if __name__ == "__main__":
    a = sys.argv[1:]; kb = Klappbruecke(sim="--sim" in a)
    try:
        kb.senken()
        if "--can" in a: lauf_can(kb, a[a.index("--can") + 1] if len(a) > a.index("--can") + 1 else "can0")
        elif "--udp" in a: lauf_udp(kb)
        else:
            kb.heben(); time.sleep(10 if "--sim" not in a else 0.1); kb.senken()
    except KeyboardInterrupt:
        pass
