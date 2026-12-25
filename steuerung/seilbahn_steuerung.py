#!/usr/bin/env python3
"""
Seilbahn-Steuerung (Pendelbahn, 2 Kabinen im Wechselbetrieb) - Taxis Instruments
Raspberry Pi + PCA9685, Antrieb MG996R (360 Grad) in der Talstation.

Endlagen: mechanische Mikroschalter (z. B. SS-5GL, Schliesser) an der Bodenfuehrung.
  Das Fuehrungsschwert der einfahrenden Kabine drueckt in Fahrtrichtung direkt auf den Schalterhebel.
  TAL_1  = Kabine 1 ist im Tal  (dann steht Kabine 2 am Berg)
  TAL_2  = Kabine 2 ist im Tal  (dann steht Kabine 1 am Berg)
  BERG_1/BERG_2 sind optional (zusaetzliche Sicherheit), sonst None.

Verdrahtung: Schalter COM an GND, NO an den GPIO (interner Pull-up).
Servo: PCA9685 Kanal KANAL, V+ der PCA9685 an eigenes 5-6-V-Netzteil (>= 3 A), GND gemeinsam.
Pakete: pip install adafruit-circuitpython-servokit gpiozero
"""
import time
from adafruit_servokit import ServoKit
from gpiozero import Button

KANAL = 15
TAL_1, TAL_2 = 17, 27          # GPIO (BCM)
BERG_1, BERG_2 = None, None    # z. B. 22, 23
TEMPO = 0.5                    # 0..1 (MG996R 360: 1.0 = ca. 60 U/min -> ca. 60 mm/s Seil)
ANFAHREN = 1.5                 # s sanft an- und abfahren
NULLPUNKT = 0.0                # Feinabgleich, falls der Servo bei 0 kriecht
PAUSE = 8.0                    # s Aufenthalt
ZEITLIMIT = 25.0               # s Sicherheitsabschaltung je Fahrt
RICHTUNG = 1                   # -1, wenn bei positivem Tempo Kabine 1 talwaerts faehrt

kit = ServoKit(channels=16)
servo = kit.continuous_servo[KANAL]
servo.set_pulse_width_range(1000, 2000)   # bei manchen MG996R 360: 500, 2500
def knopf(g): return Button(g, pull_up=True, bounce_time=0.02) if g is not None else None
tal1, tal2, berg1, berg2 = knopf(TAL_1), knopf(TAL_2), knopf(BERG_1), knopf(BERG_2)

def gedrueckt(*ks): return any(k is not None and k.is_pressed for k in ks)

def setze(v): servo.throttle = max(-1.0, min(1.0, v + NULLPUNKT))

def fahre(r):
    """r = +1: Kabine 1 bergwaerts (Ziel: Kabine 2 im Tal); r = -1: Kabine 1 talwaerts."""
    ziel = (tal2, berg1) if r > 0 else (tal1, berg2)
    t0 = time.time()
    while True:
        t = time.time() - t0
        if gedrueckt(*ziel):
            break                                   # Endschalter: sofort stoppen
        if t > ZEITLIMIT:
            print("Warnung: Endschalter nicht erreicht - Zeitlimit"); break
        setze(r * RICHTUNG * TEMPO * min(1.0, 0.15 + t / ANFAHREN))
        time.sleep(0.01)
    setze(0)

def main():
    print("Seilbahn laeuft - Strg+C beendet")
    try:
        if gedrueckt(tal1, berg2): r = 1
        elif gedrueckt(tal2, berg1): r = -1
        else:
            print("Keine Kabine in der Station - fahre Kabine 1 ins Tal"); fahre(-1); r = 1
        while True:
            time.sleep(PAUSE)
            fahre(r)
            r = -r
    except KeyboardInterrupt:
        pass
    finally:
        setze(0)

if __name__ == "__main__":
    main()
