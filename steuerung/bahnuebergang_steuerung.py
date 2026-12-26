#!/usr/bin/env python3
"""
Bahnuebergang-Steuerung - Taxis Instruments (TiH0-Modell Bahnuebergang)
Halbschranken mit SG90-Servos unter der Anlage (PCA9685), Lichtzeichen gelb/rot mit SMD-LEDs an GPIO,
Gleiskontakte (Reed- oder Hall-Kontakt, Schaltgleis oder Belegtmelder) an GPIO.

Ablauf wie beim Vorbild (vereinfacht):
  Einschaltkontakt -> gelb (3 s) -> rot -> nach der Vorlaufzeit senken sich die Schranken langsam
  Ausschaltkontakt am Bahnuebergang -> nach der Raeumzeit heben sich die Schranken, danach geht rot aus.
  Jede Fahrtrichtung hat ihren eigenen Einschaltkontakt; der Kontakt der Gegenrichtung wird waehrend
  der Vorbeifahrt ignoriert (Sperrzeit), damit der ausfahrende Zug nicht erneut einschaltet.

Kontaktarten (KONTAKT_ART):
  "puls"   - kurze Impulse (Schaltgleis, Reedkontakt): nach dem Ausschaltimpuls laeuft die Raeumzeit
  "belegt" - Belegtmelder am Bahnuebergang (z. B. isolierte Schiene): geoeffnet wird, wenn er RAEUMZEIT s frei ist

Verdrahtung:
  Servos an PCA9685 (I2C) Kanal SERVO_KANAELE, V+ eigenes 5-V-Netzteil, GND gemeinsam
  LEDs: je LED ein Vorwiderstand (0603-LED an 3,3 V: ca. 1 kOhm), beide Lichtzeichen parallel
  Kontakte schalten nach GND (interner Pull-up)
Pakete: sudo apt install python3-gpiozero python3-lgpio ; pip install adafruit-circuitpython-servokit
Test ohne Hardware: python3 bahnuebergang_steuerung.py --sim
"""
import sys, threading, time

# ---------- Einstellungen ----------
SERVO_KANAELE = (0, 1)          # PCA9685-Kanaele der beiden Halbschranken
WINKEL_OFFEN = (20, 160)        # Servowinkel "Schranke oben" je Servo (einmessen)
WINKEL_ZU = (110, 70)           # Servowinkel "Schranke unten"
SENKZEIT = 6.0                  # s fuer das Senken (Vorbild 6-10 s)
HEBEZEIT = 5.0                  # s fuer das Heben
GELBZEIT = 3.0                  # s gelb vor rot
VORLAUF = 4.0                   # s rot, bevor die Schranken sich senken
RAEUMZEIT = 4.0                 # s nach dem Ausschalten, bis die Schranken oeffnen
SPERRZEIT = 8.0                 # s nach dem Oeffnen werden Einschaltkontakte ignoriert
KONTAKT_ART = "puls"
PIN_GELB, PIN_ROT = 20, 21      # BCM
PIN_EIN = (16, 6)               # Einschaltkontakt Richtung A, Richtung B
PIN_AUS = 25                    # Ausschaltkontakt / Belegtmelder am Bahnuebergang
WIPPEN = 0.15                   # leichtes Nachwippen der Baeume am Ende des Senkens (0 = aus)

class Sim:
    def __init__(self, n): self.n = n
    def on(self): print(f"  [{self.n} an]")
    def off(self): print(f"  [{self.n} aus]")

class Bahnuebergang:
    def __init__(self, sim=False):
        self.sim = sim; self.ereignis = threading.Event(); self.lock = threading.Lock()
        self.zustand = "offen"; self.letzter_aus = 0.0; self.gesperrt_bis = 0.0; self.belegt = False
        self.winkel = list(WINKEL_OFFEN)
        if sim:
            self.gelb, self.rot = Sim("gelb"), Sim("rot"); self.servos = None
        else:
            from gpiozero import LED, Button
            from adafruit_servokit import ServoKit
            self.gelb, self.rot = LED(PIN_GELB), LED(PIN_ROT)
            kit = ServoKit(channels=16)
            self.servos = [kit.servo[k] for k in SERVO_KANAELE]
            for s in self.servos: s.set_pulse_width_range(500, 2400)
            self.ein = [Button(p, pull_up=True, bounce_time=0.05) for p in PIN_EIN]
            self.aus_k = Button(PIN_AUS, pull_up=True, bounce_time=0.05)
            for b in self.ein: b.when_pressed = self.einschalten
            self.aus_k.when_pressed = self._aus_an
            self.aus_k.when_released = self._aus_frei
        self._stelle(WINKEL_OFFEN)

    # ---------- Servos ----------
    def _stelle(self, w):
        self.winkel = list(w)
        if self.servos:
            for s, x in zip(self.servos, w): s.angle = x

    def _bewege(self, ziel, dauer, wippen=0.0):
        start = list(self.winkel); n = max(1, int(dauer / 0.02))
        for i in range(1, n + 1):
            f = i / n; f = f * f * (3 - 2 * f)              # sanft an- und auslaufen
            self._stelle([a + (b - a) * f for a, b in zip(start, ziel)])
            time.sleep(0.02 if not self.sim else 0.001)
        if wippen:
            for d in (wippen, -wippen * 0.5, 0):
                self._stelle([b + d * (b - a) for a, b in zip(start, ziel)]); time.sleep(0.12 if not self.sim else 0.001)

    # ---------- Kontakte ----------
    def einschalten(self):
        if time.time() < self.gesperrt_bis: return
        if self.zustand == "offen":
            self.zustand = "schliesst"; self.t_ein = time.time(); threading.Thread(target=self._schliessen, daemon=True).start()

    def _aus_an(self):
        self.belegt = True; self.letzter_aus = time.time()
        if self.zustand == "offen": self.einschalten()          # Zug kommt ohne Einschaltimpuls an

    def _aus_frei(self):
        self.belegt = False; self.letzter_aus = time.time()

    # ---------- Ablauf ----------
    def _warte(self, s):
        time.sleep(s if not self.sim else s / 20)

    def _schliessen(self):
        print("Bahnuebergang schliesst")
        self.gelb.on(); self._warte(GELBZEIT); self.gelb.off(); self.rot.on()
        self._warte(VORLAUF)
        self._bewege(WINKEL_ZU, SENKZEIT if not self.sim else 0.2, WIPPEN)
        t0 = self.t_ein
        self.zustand = "zu"; print("Schranken geschlossen")
        self._ueberwachen(t0)

    def _ueberwachen(self, t0):
        # warten auf Ausschalten: Puls -> Raeumzeit ab dem letzten Impuls, Belegt -> Raeumzeit ab "frei"
        while True:
            self._warte(0.1)
            if KONTAKT_ART == "belegt":
                if not self.belegt and self.letzter_aus > t0 and time.time() - self.letzter_aus > RAEUMZEIT: break
            elif self.letzter_aus > t0 and time.time() - self.letzter_aus > (RAEUMZEIT if not self.sim else 0.2): break
        self.oeffnen()

    def oeffnen(self):
        print("Bahnuebergang oeffnet")
        self.zustand = "oeffnet"
        self._bewege(WINKEL_OFFEN, HEBEZEIT if not self.sim else 0.2)
        self.rot.off(); self.zustand = "offen"; self.gesperrt_bis = time.time() + SPERRZEIT
        print("frei")

def simulation():
    bu = Bahnuebergang(sim=True)
    print("Zug Richtung A erreicht den Einschaltkontakt")
    bu.einschalten()
    while bu.zustand != "zu": time.sleep(0.05)
    print("Lok ueberfaehrt den Ausschaltkontakt")
    bu._aus_an(); bu._aus_frei()
    while bu.zustand != "offen": time.sleep(0.05)
    print("Zug erreicht den Einschaltkontakt der Gegenrichtung (wird ignoriert)")
    bu.einschalten(); print("Zustand:", bu.zustand)

if __name__ == "__main__":
    if "--sim" in sys.argv:
        simulation()
    else:
        bu = Bahnuebergang()
        print("Bahnuebergang bereit - Strg+C beendet")
        try:
            while True: time.sleep(1)
        except KeyboardInterrupt:
            bu.gelb.off(); bu.rot.off()
