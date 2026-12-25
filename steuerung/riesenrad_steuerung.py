#!/usr/bin/env python3
"""
Riesenrad-Steuerung - Taxis Instruments
Raspberry Pi + PCA9685, Antrieb MG996R (360 Grad), Ritzel 12 Z. -> Zahnkranz 90 Z. (1:7,5).
MG996R 360 bei TEMPO 1.0 ca. 60 U/min -> Rad ca. 8 U/min; Vorbild: ca. 1 Umdrehung pro Minute.

Betriebsarten:
  "dauer"  - Rad dreht gleichmaessig
  "takt"   - Einsteigebetrieb: Rad dreht jeweils eine Gondel weiter (1/12 Umdrehung), haelt PAUSE s
             (nach Zeit; TAKTZEIT einmal einmessen)
Verdrahtung: Servo an PCA9685 Kanal KANAL, V+ an eigenes 5-6-V-Netzteil (>= 3 A), GND gemeinsam.
Pakete: pip install adafruit-circuitpython-servokit
"""
import time
from adafruit_servokit import ServoKit

KANAL = 14
BETRIEB = "takt"        # "dauer" oder "takt"
TEMPO = 0.15            # 0..1 (0.15 -> ca. 1,2 U/min am Rad)
NULLPUNKT = 0.0         # Feinabgleich, falls der Servo bei 0 kriecht
RICHTUNG = 1            # -1 dreht andersherum
ANFAHREN = 2.0          # s sanft anfahren/anhalten
TAKTZEIT = 4.2          # s Fahrzeit fuer eine Gondel weiter (bei TEMPO, einmessen)
PAUSE = 6.0             # s Halt zum Ein-/Aussteigen
RUNDFAHRT = 60.0        # s Dauerfahrt zwischen den Einsteigephasen

kit = ServoKit(channels=16)
servo = kit.continuous_servo[KANAL]
servo.set_pulse_width_range(1000, 2000)   # bei manchen MG996R 360: 500, 2500

def setze(v): servo.throttle = max(-1.0, min(1.0, RICHTUNG * v + NULLPUNKT))

def rampe(v0, v1, dauer):
    n = max(1, int(dauer / 0.05))
    for i in range(1, n + 1):
        setze(v0 + (v1 - v0) * i / n); time.sleep(0.05)

def fahre(sekunden):
    rampe(0, TEMPO, ANFAHREN)
    time.sleep(max(0.0, sekunden - 2 * ANFAHREN))
    rampe(TEMPO, 0, ANFAHREN)
    setze(0)

def main():
    print("Riesenrad laeuft - Strg+C beendet")
    try:
        if BETRIEB == "dauer":
            rampe(0, TEMPO, ANFAHREN)
            while True: time.sleep(1)
        while True:
            for _ in range(12):                 # alle 12 Gondeln nacheinander an den Einstieg
                fahre(TAKTZEIT); time.sleep(PAUSE)
            fahre(RUNDFAHRT)                    # Rundfahrt
    except KeyboardInterrupt:
        pass
    finally:
        rampe(TEMPO if BETRIEB == "dauer" else 0, 0, 1.0); setze(0)

if __name__ == "__main__":
    main()
