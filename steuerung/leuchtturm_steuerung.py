#!/usr/bin/env python3
"""
Leuchtturm - Taxis Instruments (TiH0-Modell Leuchtturm)
WS2812B-Ring mit 8 LEDs (ca. 32 mm) in der Laterne: der Lichtstrahl "dreht" elektronisch, keine Mechanik.
Kennungen (KENNUNG):
  "dreh"  - Drehfeuer: heller Lichtkegel laeuft um (UMLAUF s je Umdrehung), Rest schwach gluehend
  "blz"   - Blitz: alle LEDs kurz an, Pause
  "fl2"   - Gruppenblitz Fl(2): zwei Blitze, Pause
Verdrahtung: DIN an GPIO 18 ueber 330 Ohm, 5 V und GND (Ring zieht bis 0,5 A)
Pakete: sudo pip install rpi_ws281x adafruit-circuitpython-neopixel --break-system-packages (als root starten)
Test ohne Hardware: --sim
"""
import math, sys, time

KENNUNG = "dreh"
LEDS = 8
UMLAUF = 6.0            # s je Umdrehung
FARBE = (255, 190, 90)  # warmweiss (Gluehlampe/Gasglühlicht)
BREITE = 0.9            # Breite des Lichtkegels in LEDs
GRUND = 0.03            # Restleuchten der abgewandten Seite
HELL = 0.8              # Gesamthelligkeit
SIM = "--sim" in sys.argv

if not SIM:
    import board, neopixel
    ring = neopixel.NeoPixel(board.D18, LEDS, brightness=HELL, auto_write=False)

def zeige(werte):
    if SIM:
        print("".join(" .:-=+*#%@"[min(9, int(v * 9.99))] for v in werte)); return
    for i, v in enumerate(werte): ring[i] = tuple(int(c * v) for c in FARBE)
    ring.show()

def dreh(t):
    a = (t / UMLAUF) % 1.0 * LEDS
    w = []
    for i in range(LEDS):
        d = min(abs(i - a), LEDS - abs(i - a))
        w.append(max(GRUND, math.exp(-(d / BREITE) ** 2)))
    return w

def blitze(n, t, periode=10.0, blitz=0.3, abstand=1.2):
    s = t % periode
    for k in range(n):
        if k * abstand <= s < k * abstand + blitz: return [1.0] * LEDS
    return [0.0] * LEDS

if __name__ == "__main__":
    t0 = time.time()
    try:
        while True:
            t = time.time() - t0
            zeige(dreh(t) if KENNUNG == "dreh" else blitze(1 if KENNUNG == "blz" else 2, t))
            time.sleep(0.02 if not SIM else 0.3)
            if SIM and t > 2: break
    except KeyboardInterrupt:
        pass
    finally:
        zeige([0.0] * LEDS)
