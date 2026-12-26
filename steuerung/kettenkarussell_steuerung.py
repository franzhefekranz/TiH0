#!/usr/bin/env python3
"""
Kettenkarussell - Taxis Instruments (TiH0-Modell Kettenkarussell)
Raspberry Pi + PCA9685, Antrieb MG996R (360 Grad) unter der Anlage, Zahnraeder 30:30.
Ablauf wie auf der Kirmes: langsam anfahren, Fahrt (Sitze schwingen aus), auslaufen, Einsteigepause.
Die Sitze schwingen sichtbar erst ab etwa 50-60 U/min aus (MG996R 360 bei TEMPO 1.0 ca. 60 U/min).
Pakete: pip install adafruit-circuitpython-servokit     Test ohne Hardware: --sim
"""
import sys, time

KANAL = 10
TEMPO = 0.9             # 0..1 waehrend der Fahrt
NULLPUNKT = 0.0         # Feinabgleich, falls der Servo im Stand kriecht
RICHTUNG = 1
ANFAHREN, FAHRT, AUSLAUF, PAUSE = 8.0, 40.0, 10.0, 15.0     # Sekunden
SIM = "--sim" in sys.argv

if not SIM:
    from adafruit_servokit import ServoKit
    servo = ServoKit(channels=16).continuous_servo[KANAL]
    servo.set_pulse_width_range(1000, 2000)

def setze(v):
    if not SIM: servo.throttle = max(-1.0, min(1.0, RICHTUNG * v + NULLPUNKT))

def rampe(v0, v1, dauer):
    n = max(1, int(dauer / 0.05))
    for i in range(1, n + 1):
        f = i / n; setze(v0 + (v1 - v0) * f * f * (3 - 2 * f)); time.sleep(0.05 if not SIM else 0.0001)

def runde():
    print("Anfahren"); rampe(0, TEMPO, ANFAHREN)
    print("Fahrt"); time.sleep(FAHRT if not SIM else 0.01)
    print("Auslaufen"); rampe(TEMPO, 0, AUSLAUF); setze(0)
    print("Einsteigen"); time.sleep(PAUSE if not SIM else 0.01)

if __name__ == "__main__":
    try:
        if SIM: runde()
        else:
            while True: runde()
    except KeyboardInterrupt:
        pass
    finally:
        setze(0)
