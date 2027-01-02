#!/usr/bin/env python3
"""
Verfahrbare Krane - Taxis Instruments (TiH0-Modelle Portaldrehkran, Brueckenkran, Portalkran, Hafenkran, Bekohlung)
Fahren: je Achse ein 28BYJ-48 an ULN2003 mit GT2-Riemenscheibe 20 Z. im Omega-Antrieb (40 mm je Umdrehung).
        Der Riemen ist an beiden Bahnenden fest gespannt, Motor und Rollen fahren mit.
        Referenz: Hall-Sensor A3144 im Sensorblock am Bahnanfang, Magnet unter der Antriebsplatte.
Drehen und Heben: wie drehkran_steuerung.py (SG90 ueber Zahnraeder 24:24, Winde FS90R), PCA9685.

Modell (--modell NAME, Standard "portal"), siehe MODELLE unten:
  portal     Portaldrehkran: Fahren, Drehen, Heben                          ab Adresse 251
  bruecke    Brueckenkran: Fahren, Katze, Drehen, Heben                     ab Adresse 273
  portalkran Portalkran: Fahren, Katze, Heben, Lasthebemagnet               ab Adresse 286
  hafenkran  Hafenkran (Modell Hafen): Fahren, Drehen, Heben, Magnet        ab Adresse 293
  bekohlung  Bekohlungskran: Drehen, Heben, Greifer mit Magnet              ab Adresse 300
Maerklin-Magnetartikel ab der Adresse des Modells (mit --can/--udp):
  +0 rot/gruen  Kran fahren zurueck/vor (SCHRITT_MM)     +1 rot/gruen  Katze zurueck/vor
  +2 rot/gruen  schwenken links/rechts                   +3 rot/gruen  senken/heben
  +4 gruen      Ladespiel                                +5 rot        Referenzfahrt
  +6 rot/gruen  Magnet aus/an
Magnet: Elektro-Haftmagnet 20 x 15 mm, 5 V, ueber einen Kanal des ULN2003 oder einen Logic-Level-MOSFET
(IRLZ44N) mit Freilaufdiode an MAGNET_PIN; die zwei Adern laufen als Hubseil (Kupferlackdraht 0,1 mm, verdrillt).
Aufruf: --can can0 | --udp | --sim | ohne Option: Ladespiel
Pakete: sudo apt install python3-gpiozero python3-lgpio; pip install adafruit-circuitpython-servokit
Die Stromzufuehrung zum fahrenden Kran: flexible Litze in einer Schleppkette oder als Schlaufe.
"""
import os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drehscheibe_steuerung import HALB, _SimPin, lauf_can, lauf_udp
import drehkran_steuerung as DKS

MODELL = "portal"
MODELLE = {   # Achsen, Drehwerk (PCA9685-Kanaele), Magnet, Adresse
    "portal":     dict(achsen=("kran",), dreh=11, winde=12, schwenken=True, magnet=False, adresse=251),
    "bruecke":    dict(achsen=("kran", "katze"), dreh=0, winde=1, schwenken=True, magnet=False, adresse=273, pca=0x41),
    "portalkran": dict(achsen=("kran", "katze"), dreh=None, winde=2, schwenken=False, magnet=True, adresse=286, pca=0x41,
                       weg=dict(kran=250.0, katze=145.0)),
    "hafenkran":  dict(achsen=("kran",), dreh=3, winde=4, schwenken=True, magnet=True, adresse=293, pca=0x41,
                       weg=dict(kran=200.0)),
    "bekohlung":  dict(achsen=(), dreh=5, winde=6, schwenken=True, magnet=True, adresse=300, pca=0x41),
}
MAGNET_PIN = 24
ADRESSE = 251
ACHSEN = {   # BCM-Pins ULN2003 + Hall, Bahnlaenge (Fahrweg) in mm
    "kran":  dict(pins=(5, 6, 13, 19), hall=26, weg=250.0, richtung=1),
    "katze": dict(pins=(12, 16, 20, 21), hall=25, weg=90.0, richtung=1),
}
SCHRITTE_JE_MM = 4076 / 40.0
TAKT, TAKT_START, RAMPE = 0.002, 0.005, 400
SCHRITT_MM = 20.0
SIM = "--sim" in sys.argv

class Fahrachse:
    def __init__(self, name, k):
        self.name, self.k = name, k; self.pos = None; self.phase = 0; self.lock = threading.Lock()
        if SIM:
            self.sp = [_SimPin() for _ in range(4)]; self.hall = None; self._sim = 30 * SCHRITTE_JE_MM
        else:
            from gpiozero import DigitalOutputDevice, Button
            self.sp = [DigitalOutputDevice(p) for p in k["pins"]]; self.hall = Button(k["hall"], pull_up=True)

    def _sensor(self):
        if SIM: return (self._sim if self.pos is None else self.pos) <= 0
        return self.hall.is_pressed

    def _fahre(self, n, langsam=False, bis_sensor=False):
        r = 1 if n > 0 else -1; n = abs(int(n))
        for i in range(n):
            if bis_sensor and self._sensor(): break
            self.phase = (self.phase + r * self.k["richtung"]) % 8
            for p, v in zip(self.sp, HALB[self.phase]): p.on() if v else p.off()
            if self.pos is not None: self.pos += r
            elif SIM: self._sim += r
            f = min(1.0, i / RAMPE, (n - i) / RAMPE)
            dt = TAKT_START if langsam else TAKT_START + (TAKT - TAKT_START) * f
            time.sleep(dt if not SIM else dt / 100)
        for p in self.sp: p.off()

    def referenz(self):
        with self.lock:
            self.pos = None
            self._fahre(-(self.k["weg"] + 20) * SCHRITTE_JE_MM, langsam=True, bis_sensor=True)
            if not self._sensor(): raise RuntimeError(f"{self.name}: Hall-Sensor nicht gefunden")
            self.pos = 0; print(f"{self.name}: Referenz")

    def nach(self, mm):
        if self.pos is None: self.referenz()
        mm = max(0.0, min(self.k["weg"], mm))
        with self.lock: self._fahre(round(mm * SCHRITTE_JE_MM) - self.pos)
        print(f"{self.name}: {self.mm():.1f} mm")

    def mm(self): return (self.pos or 0) / SCHRITTE_JE_MM

class Magnet:
    def __init__(self, aktiv):
        self.an = False; self.out = None
        if aktiv and not SIM:
            from gpiozero import DigitalOutputDevice
            self.out = DigitalOutputDevice(MAGNET_PIN)

    def setze(self, an):
        self.an = bool(an)
        if self.out: self.out.on() if an else self.out.off()
        print("Magnet", "an" if an else "aus")

class Kran:
    def __init__(self):
        global ADRESSE
        m = MODELLE[MODELL]; ADRESSE = m["adresse"]
        k = {n: dict(ACHSEN[n], weg=m.get("weg", {}).get(n, ACHSEN[n]["weg"])) for n in ACHSEN}
        self.kran = Fahrachse("Kran", k["kran"]) if "kran" in m["achsen"] else None
        self.katze = Fahrachse("Katze", k["katze"]) if "katze" in m["achsen"] else None
        self.dreh = DKS.Drehkran(sim=SIM, dreh=m["dreh"] if m["dreh"] is not None else 15, winde=m["winde"],
                                 schwenken=m["schwenken"], adresse=m.get("pca", 0x40))
        self.magnet = Magnet(m["magnet"]) if m["magnet"] else None

    def referenz(self):
        if self.kran: self.kran.referenz()
        if self.katze: self.katze.referenz()

    def _spiel(self, kran, katze, winkel, greifen):
        if self.kran: self.kran.nach(kran)
        if self.katze: self.katze.nach(katze)
        self.dreh.schwenke(winkel)
        self.dreh.winde_lauf(3, False)
        if self.magnet: self.magnet.setze(greifen)
        time.sleep(1 if not SIM else 0); self.dreh.winde_lauf(3, True)

    def ladespiel(self):
        self._spiel(40, 20, 30, True)                    # aufnehmen
        self._spiel(200, 70, 150, False)                 # absetzen
        self.dreh.schwenke(DKS.START)

    def zubehoer(self, adresse, stellung):
        o = adresse - ADRESSE; d = SCHRITT_MM if stellung else -SCHRITT_MM
        if o == 0 and self.kran: f = lambda: self.kran.nach(self.kran.mm() + d)
        elif o == 1 and self.katze: f = lambda: self.katze.nach(self.katze.mm() + d)
        elif o == 2: f = lambda: self.dreh.schwenke(self.dreh.w + (DKS.SCHRITT if stellung else -DKS.SCHRITT))
        elif o == 3: f = lambda: self.dreh.winde_lauf(DKS.HUB, bool(stellung))
        elif o == 4 and stellung: f = self.ladespiel
        elif o == 5 and not stellung: f = self.referenz
        elif o == 6 and self.magnet: f = lambda: self.magnet.setze(stellung)
        else: return False
        threading.Thread(target=f, daemon=True).start(); return True

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--bruecke" in a: MODELL = "bruecke"
    if "--modell" in a: MODELL = a[a.index("--modell") + 1]
    if MODELL not in MODELLE: sys.exit(f"Modell {MODELL}? Moeglich: {', '.join(MODELLE)}")
    k = Kran()
    try:
        k.referenz()
        if "--can" in a: lauf_can(k, a[a.index("--can") + 1] if len(a) > a.index("--can") + 1 else "can0")
        elif "--udp" in a: lauf_udp(k)
        else: k.ladespiel()
    except KeyboardInterrupt:
        pass
