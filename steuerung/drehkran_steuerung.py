#!/usr/bin/env python3
"""
Drehkran - Taxis Instruments (TiH0-Modell Drehkran)
Drehen: SG90 (Kanal DREH) ueber 2 Zahnraeder 24 Z. -> 180 Grad Schwenkbereich.
Heben/Senken: FS90R (360-Grad-Servo, Kanal WINDE) mit Seiltrommel; Seil durch das Messingrohr.
Maerklin-Magnetartikel ab ADRESSE: +0 rot/gruen = links/rechts schwenken (SCHRITT Grad),
                                   +1 rot/gruen = senken/heben (HUB s), +2 gruen = Ladespiel
Aufruf: --can can0 | --udp | --sim | ohne Option: Ladespiel einmal
Pakete: pip install adafruit-circuitpython-servokit
"""
import os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drehscheibe_steuerung import lauf_can, lauf_udp

DREH, WINDE = 8, 9
ADRESSE = 245
WINKEL_MIN, WINKEL_MAX, START = 0, 180, 90
SCHRITT = 15.0            # Grad je Tastendruck
TEMPO_DREH = 12.0         # Grad je Sekunde
HUB = 1.0                 # s Windenlauf je Tastendruck
WINDE_TEMPO = 0.35        # 0..1
WINDE_NULL = 0.0          # Feinabgleich, falls das FS90R im Stand kriecht

class Drehkran:
    def __init__(self, sim=False, dreh=DREH, winde=WINDE, schwenken=True, adresse=0x40):
        """dreh/winde = PCA9685-Kanaele; schwenken=False: nur Winde (z. B. Katze des Portalkrans)."""
        self.sim = sim; self.w = START; self.lock = threading.Lock(); self.kann_schwenken = schwenken
        if not sim:
            from adafruit_servokit import ServoKit
            kit = ServoKit(channels=16, address=adresse); self.winde = kit.continuous_servo[winde]
            self.dreh = kit.servo[dreh] if schwenken else None
            if self.dreh: self.dreh.set_pulse_width_range(500, 2400); self.dreh.angle = START
            self.winde.throttle = WINDE_NULL

    def schwenke(self, ziel):
        if not self.kann_schwenken: return
        ziel = max(WINKEL_MIN, min(WINKEL_MAX, ziel))
        n = max(1, int(abs(ziel - self.w) / TEMPO_DREH / 0.02)); w0 = self.w
        for i in range(1, n + 1):
            f = i / n; f = f * f * (3 - 2 * f); self.w = w0 + (ziel - w0) * f
            if not self.sim: self.dreh.angle = self.w
            time.sleep(0.02 if not self.sim else 0.0002)
        print(f"Ausleger {self.w:.0f} Grad")

    def winde_lauf(self, s, heben):
        v = WINDE_TEMPO * (1 if heben else -1)
        if not self.sim: self.winde.throttle = v + WINDE_NULL
        time.sleep(s if not self.sim else 0.001)
        if not self.sim: self.winde.throttle = WINDE_NULL
        print("heben" if heben else "senken", f"{s:.1f} s")

    def ladespiel(self):
        with self.lock:
            self.schwenke(30); self.winde_lauf(3, False); time.sleep(1); self.winde_lauf(3, True)
            self.schwenke(150); self.winde_lauf(3, False); time.sleep(1); self.winde_lauf(3, True)
            self.schwenke(START)

    def zubehoer(self, adresse, stellung):
        o = adresse - ADRESSE
        if o == 0: f = lambda: self.schwenke(self.w + (SCHRITT if stellung else -SCHRITT))
        elif o == 1: f = lambda: self.winde_lauf(HUB, bool(stellung))
        elif o == 2 and stellung: f = self.ladespiel
        else: return False
        threading.Thread(target=f, daemon=True).start(); return True

if __name__ == "__main__":
    a = sys.argv[1:]; dk = Drehkran(sim="--sim" in a)
    try:
        if "--can" in a: lauf_can(dk, a[a.index("--can") + 1] if len(a) > a.index("--can") + 1 else "can0")
        elif "--udp" in a: lauf_udp(dk)
        else: dk.ladespiel()
    except KeyboardInterrupt:
        pass
