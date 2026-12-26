#!/usr/bin/env python3
"""
Schiebebuehnen-Steuerung - Taxis Instruments (TiH0-Modell Schiebebuehne)
Raspberry Pi + ULN2003 + Schrittmotor 28BYJ-48, GT2-Zahnriemen mit Riemenscheibe 20 Zaehne (40 mm je Umdrehung).
Referenzpunkt: Hall-Sensor A3144 unter dem Grubenboden an Gleis 1, Magnet 3x2 mm in der Riemenklemme.

Befehle wie bei der Drehscheibe (Magnetartikel-Adressen ab 225, in schiebebuehne.json aenderbar):
  225 rot = Halt                226 rot = Referenzfahrt (Gleis 1 suchen)
  227 rot = ein Gleis zurueck   227 gruen = ein Gleis vor
  229 rot/gruen = Gleis 1/2, 230 rot/gruen = Gleis 3/4 ...

Anbindung:
  1. Aus eigenem Python-Code:  from schiebebuehne_steuerung import Schiebebuehne
                               sb = Schiebebuehne(); sb.start(); sb.gleis(3)
  2. Am CAN-Bus der Gleisbox:  python3 schiebebuehne_steuerung.py --can can0
  3. Ueber can2lan/UDP:        --udp
  4. Gleise einmessen:         --lernen
  5. Ohne Hardware testen:     --sim

Pakete: sudo apt install python3-gpiozero python3-lgpio   (pip install python-can nur fuer --can)
Laeuft gleichzeitig mit der Drehscheibe? Dann in schiebebuehne.json andere Pins eintragen.
"""
import json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drehscheibe_steuerung import HALB, _SimPin, lauf_can, lauf_udp

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schiebebuehne.json")

STANDARD = {
    "pins": {"in1": 5, "in2": 12, "in3": 13, "in4": 19, "hall": 26},   # BCM-Nummern
    "motor_halbschritte": 4076,     # 28BYJ-48 im Halbschritt je Umdrehung
    "mm_je_umdrehung": 40.0,        # GT2, 20 Zaehne
    "richtung": 1,                  # -1, falls die Buehne falsch herum faehrt
    "takt_ms": 2.0, "takt_start_ms": 5.0, "rampe_schritte": 400,
    "spiel_mm": 0.5,                # Riemenspiel: Ziel immer von Gleis 1 her anfahren
    "null_mm": 0.0,                 # Lage von Gleis 1 relativ zum Hall-Sensor (einmessen)
    "weg_max_mm": 240.0,            # Software-Endlage (3 x 77,5 mm + Reserve)
    "gleise": {"1": 0.0, "2": 77.5, "3": 155.0, "4": 232.5},
    "adresse": 225,
}

def lade():
    k = json.loads(json.dumps(STANDARD))
    if os.path.exists(DATEI):
        with open(DATEI) as f: k.update(json.load(f))
    return k

def speichere(k):
    with open(DATEI, "w") as f: json.dump(k, f, indent=2)
    print("gespeichert:", DATEI)

class Schiebebuehne:
    def __init__(self, sim=False):
        self.k = lade(); self.sim = sim; p = self.k["pins"]
        if sim:
            self.spulen = [_SimPin() for _ in range(4)]; self.hall = None
        else:
            from gpiozero import DigitalOutputDevice, Button
            self.spulen = [DigitalOutputDevice(p[n]) for n in ("in1", "in2", "in3", "in4")]
            self.hall = Button(p["hall"], pull_up=True)
        self.spm = self.k["motor_halbschritte"] / self.k["mm_je_umdrehung"]    # Schritte je mm
        self.pos = None; self.phase = 0
        self.halt = threading.Event(); self.sperre = threading.Lock()

    def mm(self): return None if self.pos is None else self.pos / self.spm - self.k["null_mm"]
    def _spulen(self, m):
        for s, v in zip(self.spulen, m): s.on() if v else s.off()
    def aus(self): self._spulen((0, 0, 0, 0))      # Riemen haelt die Buehne auch stromlos
    def _sensor(self):
        if self.sim: return self.pos is not None and abs(self.pos) < 3 or self.pos is None and self._sim_weg <= 0
        return self.hall.is_pressed

    def _fahre(self, schritte, langsam=False, bis_sensor=False):
        n = abs(int(round(schritte))); r = 1 if schritte > 0 else -1
        k = self.k; t1, t0, ra = k["takt_ms"] / 1000, k["takt_start_ms"] / 1000, max(1, k["rampe_schritte"])
        for i in range(n):
            if self.halt.is_set() or (bis_sensor and self._sensor()): break
            self.phase = (self.phase + r * k["richtung"]) % 8
            self._spulen(HALB[self.phase])
            if self.pos is not None: self.pos += r
            elif self.sim: self._sim_weg += r
            f = min(1.0, i / ra, (n - i) / ra)
            dt = t0 if langsam else t0 + (t1 - t0) * f
            time.sleep(dt if not self.sim else dt / 50)
        else:
            i = n
        return r * i

    def referenz(self):
        """Langsam Richtung Gleis 1 fahren bis zum Hall-Sensor, freifahren, erneut von derselben Seite anfahren."""
        with self.sperre:
            self.halt.clear(); self.pos = None; self._sim_weg = 120 * self.spm
            print("Referenzfahrt ...")
            if self._sensor(): self._fahre(5 * self.spm, langsam=True)
            self._fahre(-(self.k["weg_max_mm"] + 20) * self.spm, langsam=True, bis_sensor=True)
            if not self._sensor():
                self.aus(); raise RuntimeError("Hall-Sensor nicht gefunden - Magnet/Verdrahtung pruefen")
            self._fahre(-2 * self.spm, langsam=True)        # ueber den Sensor hinaus, dann zurueck
            self._sim_weg = -2 * self.spm
            self._fahre(4 * self.spm, langsam=True, bis_sensor=True)
            self.pos = 0; self.aus()
            print("Referenz gefunden")

    def start(self): self.referenz(); return self

    def fahre_mm(self, ziel):
        if self.pos is None: self.referenz()
        ziel = max(-self.k["null_mm"], min(self.k["weg_max_mm"], ziel))
        with self.sperre:
            self.halt.clear()
            zs = round((ziel + self.k["null_mm"]) * self.spm); sp = round(self.k["spiel_mm"] * self.spm)
            if zs < self.pos:
                self._fahre(zs - sp - self.pos); self._fahre(zs - self.pos, langsam=True)
            else:
                self._fahre(zs - self.pos)
            self.aus()
        return self.mm()

    def gleis(self, n):
        if str(n) not in self.k["gleise"]: print("Gleis", n, "nicht eingemessen"); return
        self.fahre_mm(float(self.k["gleise"][str(n)])); print(f"Gleis {n}: {self.mm():.2f} mm")

    def schritt(self, r):
        jetzt = self.mm() if self.pos is not None else 0
        z = sorted(float(v) for v in self.k["gleise"].values())
        kand = [x for x in z if (x > jetzt + 0.3 if r > 0 else x < jetzt - 0.3)]
        if not kand: print("Endgleis erreicht"); return
        self.fahre_mm(min(kand) if r > 0 else max(kand))

    def stopp(self): self.halt.set(); self.aus()

    def zubehoer(self, adresse, stellung):
        o = adresse - self.k["adresse"]
        if o < 0 or o > 15: return False
        if o == 0:
            if stellung == 0: self.stopp()
            return True
        if o == 1: f = self.referenz if stellung == 0 else None
        elif o == 2: f = (lambda: self.schritt(-1)) if stellung == 0 else (lambda: self.schritt(+1))
        elif o == 3: return True
        else: f = lambda n=(o - 4) * 2 + 1 + stellung: self.gleis(n)
        if f is None: return True
        if self.sperre.locked(): print("Buehne faehrt noch - Befehl verworfen"); return False
        threading.Thread(target=f, daemon=True).start(); return True

def lernen(sb):
    print("Befehle: +N / -N mm fahren | g N = Stellung als Gleis N speichern | f N = Gleis N anfahren\n"
          "         r = Referenzfahrt | s = speichern | q = Ende")
    sb.referenz()
    while True:
        try: e = input(f"[{sb.mm():8.2f} mm] > ").strip()
        except EOFError: break
        if not e: continue
        if e[0] in "+-":
            try: sb.fahre_mm(sb.mm() + float(e))
            except ValueError: print("?")
        elif e.startswith("g "): sb.k["gleise"][e[2:].strip()] = round(sb.mm(), 2); print(sb.k["gleise"])
        elif e.startswith("f "): sb.gleis(e[2:].strip())
        elif e == "r": sb.referenz()
        elif e == "s": speichere(sb.k)
        elif e == "q": break
    sb.aus()

if __name__ == "__main__":
    a = sys.argv[1:]
    sb = Schiebebuehne(sim="--sim" in a)
    try:
        if "--lernen" in a: lernen(sb)
        elif "--can" in a:
            sb.start(); lauf_can(sb, a[a.index("--can") + 1] if len(a) > a.index("--can") + 1 else "can0")
        elif "--udp" in a: sb.start(); lauf_udp(sb)
        else:
            sb.start()
            for n in ("3", "1", "4", "2"): sb.gleis(n); time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        sb.aus()
