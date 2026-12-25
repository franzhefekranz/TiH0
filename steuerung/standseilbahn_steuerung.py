#!/usr/bin/env python3
"""
Standseilbahn-Steuerung (2 Wagen, Abt'sche Ausweiche) - Taxis Instruments
Raspberry Pi + PCA9685, Antrieb MG996R (360 Grad) unter der Fahrbahn der Bergstation.

Die Wagen haengen am selben Seil: Kommt einer oben an, steht der andere unten. Deshalb reicht
ein Endschalter; mit zweien (oben und unten) ist es sicherer:
  BERG = Mikroschalter am Gleisende der Bergstation (wird vom ankommenden Wagen gedrueckt)
  TAL  = Mikroschalter in der Talstation (optional, sonst None)
Nach der Ankunft wartet die Bahn PAUSE Sekunden und faehrt in die andere Richtung.

Verdrahtung: Schalter COM an GND, NO an den GPIO (interner Pull-up).
Servo: PCA9685 Kanal KANAL, V+ der PCA9685 an eigenes 5-6-V-Netzteil (>= 3 A), GND gemeinsam.
Pakete: pip install adafruit-circuitpython-servokit gpiozero
"""
import time
from adafruit_servokit import ServoKit
from gpiozero import Button

KANAL = 13
BERG, TAL = 20, 21             # GPIO (BCM); TAL = None, wenn nur ein Schalter
TEMPO = 0.45                   # 0..1 (MG996R 360: 1.0 = ca. 60 U/min -> Scheibe 36 mm: ca. 110 mm/s)
ANFAHREN = 2.0                 # s sanft an- und abfahren
NULLPUNKT = 0.0                # Feinabgleich, falls der Servo bei 0 kriecht
PAUSE = 10.0                   # s Aufenthalt in den Stationen
FREIFAHREN = 1.5               # s nach dem Start werden die Schalter nicht beachtet
ZEITLIMIT = 30.0               # s Sicherheitsabschaltung je Fahrt

kit = ServoKit(channels=16)
servo = kit.continuous_servo[KANAL]
servo.set_pulse_width_range(1000, 2000)   # bei manchen MG996R 360: 500, 2500
def knopf(g): return Button(g, pull_up=True, bounce_time=0.02) if g is not None else None
berg, tal = knopf(BERG), knopf(TAL)

def angekommen(): return any(k is not None and k.is_pressed for k in (berg, tal))

def setze(v): servo.throttle = max(-1.0, min(1.0, v + NULLPUNKT))

def fahre(r):
    """Eine Fahrt in Richtung r (+1 / -1) bis zum Endschalter."""
    t0 = time.time()
    while True:
        t = time.time() - t0
        if t > FREIFAHREN and angekommen():
            break
        if t > ZEITLIMIT:
            print("Warnung: Endschalter nicht erreicht - Zeitlimit"); break
        setze(r * TEMPO * min(1.0, 0.15 + t / ANFAHREN))
        time.sleep(0.01)
    setze(0)

def main():
    print("Standseilbahn laeuft - Strg+C beendet")
    r = 1
    try:
        if not angekommen():
            print("Kein Wagen in der Station - fahre bis zum Endschalter"); fahre(r); r = -r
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
