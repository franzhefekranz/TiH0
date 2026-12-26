#!/usr/bin/env python3
"""
Ampelkreuzung - Taxis Instruments (TiH0-Modell Ampelkreuzung)
Vier Ampeln mit SMD-LEDs 0603 (rot, gelb, gruen). Gegenueberliegende Ampeln laufen gleich und werden
parallel angeschlossen (je LED ein eigener Vorwiderstand, ca. 1 kOhm an 3,3 V) -> 6 GPIO-Ausgaenge.
Phasen wie in Deutschland: Gruen -> Gelb (3 s) -> Rot, Raeumzeit (alle rot), Rot-Gelb (1 s) -> Gruen.
Nachtbetrieb: gelbes Blinklicht (NACHT_VON .. NACHT_BIS oder --nacht).
Pakete: sudo apt install python3-gpiozero python3-lgpio     Test ohne Hardware: --sim
"""
import sys, time, datetime

PINS = {"A": dict(rot=5, gelb=6, gruen=13),       # Richtung A (Ampel 1 und 3, Nord-Sued)
        "B": dict(rot=19, gelb=26, gruen=21)}     # Richtung B (Ampel 2 und 4, Ost-West)
GRUEN = {"A": 20.0, "B": 15.0}                    # s
GELB, ROTGELB, RAEUMEN = 3.0, 1.0, 2.0
NACHT_VON, NACHT_BIS = 23, 5                      # Uhrzeit Nachtbetrieb (None = aus)
SIM = "--sim" in sys.argv

class Sim:
    def __init__(self, n): self.n, self.v = n, 0
    def on(self): self.v = 1
    def off(self): self.v = 0

if SIM:
    LED = {r: {f: Sim(f"{r}-{f}") for f in p} for r, p in PINS.items()}
else:
    from gpiozero import LED as _L
    LED = {r: {f: _L(pin) for f, pin in p.items()} for r, p in PINS.items()}

def bild(r, *an):
    for f, l in LED[r].items(): l.on() if f in an else l.off()

def zeige():
    if SIM: print("  ".join(f"{r}: " + "".join("RGY"[["rot", "gruen", "gelb"].index(f)] if l.v else "." for f, l in LED[r].items()) for r in LED))

def warte(s):
    zeige(); time.sleep(s if not SIM else 0.05)

def nacht():
    if "--nacht" in sys.argv: return True
    if NACHT_VON is None: return False
    h = datetime.datetime.now().hour
    return h >= NACHT_VON or h < NACHT_BIS

def zyklus():
    for r, g in (("A", "B"), ("B", "A")):
        bild(g, "rot"); bild(r, "rot", "gelb"); warte(ROTGELB)
        bild(r, "gruen"); warte(GRUEN[r])
        bild(r, "gelb"); warte(GELB)
        bild(r, "rot"); warte(RAEUMEN)

def blinken():
    for _ in range(4):
        for r in LED: bild(r, "gelb")
        warte(0.5)
        for r in LED: bild(r)
        warte(0.5)

if __name__ == "__main__":
    for r in LED: bild(r, "rot")
    try:
        if SIM:
            zyklus(); blinken()
        else:
            while True: blinken() if nacht() else zyklus()
    except KeyboardInterrupt:
        pass
    finally:
        for r in LED: bild(r)
