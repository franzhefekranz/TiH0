#!/usr/bin/env python3
"""
Foerderband - Taxis Instruments (TiH0-Modell Steinbruch)
N20-Getriebemotor (3-6 V, ca. 30-60 U/min) an der Kopftrommel, Motortreiber DRV8833 oder L9110S.
Langsames Anfahren und Auslaufen; optional Taktbetrieb (Band laeuft, Pause, laeuft ...).
Ohne Pi geht es auch einfacher: N20 direkt an 3 V (2 AA-Zellen) oder ueber ein Poti/PWM-Modul.

Maerklin-Magnetartikel ADRESSE (nur mit --can/--udp): rot = Band aus, gruen = Band ein.
Pakete: sudo apt install python3-gpiozero python3-lgpio     Test ohne Hardware: --sim
"""
import os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PIN_A, PIN_B = 12, 13        # BCM, PWM-faehig (DRV8833 AIN1/AIN2)
TEMPO = 0.6                  # 0..1
RAMPE = 3.0                  # s
TAKT = None                  # z. B. (20, 10): 20 s laufen, 10 s Pause; None = Dauerbetrieb
ADRESSE = 248
SIM = "--sim" in sys.argv

class Band:
    def __init__(self):
        self.v = 0.0; self.lock = threading.Lock()
        if not SIM:
            from gpiozero import Motor
            self.m = Motor(PIN_A, PIN_B, pwm=True)

    def _setze(self, v):
        self.v = v
        if SIM: return
        self.m.forward(v) if v > 0 else self.m.stop()

    def fahre(self, ziel, dauer=RAMPE):
        with self.lock:
            v0 = self.v; n = max(1, int(dauer / 0.05))
            for i in range(1, n + 1):
                self._setze(v0 + (ziel - v0) * i / n); time.sleep(0.05 if not SIM else 0.0001)
        print("Band", f"{ziel:.0%}")

    def zubehoer(self, adresse, stellung):
        if adresse != ADRESSE: return False
        threading.Thread(target=self.fahre, args=(TEMPO if stellung else 0.0,), daemon=True).start(); return True

if __name__ == "__main__":
    a = sys.argv[1:]; b = Band()
    try:
        if "--can" in a or "--udp" in a:
            from drehscheibe_steuerung import lauf_can, lauf_udp
            lauf_can(b, a[a.index("--can") + 1] if "--can" in a and len(a) > a.index("--can") + 1 else "can0") if "--can" in a else lauf_udp(b)
        elif SIM:
            b.fahre(TEMPO); b.fahre(0)
        else:
            while True:
                b.fahre(TEMPO)
                if TAKT is None:
                    while True: time.sleep(1)
                time.sleep(TAKT[0]); b.fahre(0); time.sleep(TAKT[1])
    except KeyboardInterrupt:
        pass
    finally:
        b._setze(0)
