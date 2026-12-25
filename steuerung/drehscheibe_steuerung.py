#!/usr/bin/env python3
"""
Drehscheiben-Steuerung fuer TiRail - Taxis Instruments
Raspberry Pi + ULN2003 + Schrittmotor 28BYJ-48, Ritzel 12 Z. -> Zahnrad 40 Z. (1:3,33),
Nullpunkt: Hall-Sensor A3144 unter dem Zahnrad, Magnet 3x2 mm im Zahnrad.

Befehle wie Maerklin-Drehscheibe 7686 (Magnetartikel-Adressen ab 225, Belegung wie in Rocrail;
in drehscheibe.json aenderbar):
  225 rot = End (Halt)          225 gruen = Input (ohne Funktion)
  226 rot = Clear (Nullpunkt)   226 gruen = Turn (180 Grad wenden)
  227 rot = Step links          227 gruen = Step rechts   (naechstes Gleis)
  228 rot = Richtung links      228 gruen = Richtung rechts
  229..240 rot/gruen = Gleis 1/2, 3/4 ... 23/24 direkt

TiRail bekommt die Drehscheibe eingebaut (Pull-Request #1: server/turntable.py, "turntables" in config.json).
Dieses Skript ist fuer den Betrieb ohne TiRail oder zum Testen.

Anbindung:
  1. Aus eigenem Python-Code:     from drehscheibe_steuerung import Drehscheibe
                    ds = Drehscheibe(); ds.start()          # faehrt den Nullpunkt an
                    ds.zubehoer(adresse, stellung)          # adresse 1-basiert, stellung 0=rot, 1=gruen
                    ds.gleis(3); ds.wenden(); ds.schritt(+1)
  2. Eigenstaendig am CAN-Bus der Gleisbox (Zubehoer-Befehle 0x0B von der Maerklin-App ueber can2lan):
                    python3 drehscheibe_steuerung.py --can can0
  3. Eigenstaendig ueber can2lan/UDP (Port 15731, 13-Byte-Rahmen):  --udp
  4. Gleise einmessen:  python3 drehscheibe_steuerung.py --lernen
  5. Ohne Hardware testen:  --sim

Pakete: sudo apt install python3-gpiozero python3-lgpio   (Pi 4 und Pi 5)
        pip install python-can   (nur fuer --can)
"""
import json, math, os, socket, struct, sys, threading, time

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drehscheibe.json")

STANDARD = {
    "pins": {"in1": 5, "in2": 12, "in3": 13, "in4": 19, "hall": 26},   # BCM-Nummern (wie in TiRail)
    "motor_halbschritte": 4076,     # 28BYJ-48 im Halbschritt je Motorumdrehung (64:1 Getriebe)
    "ritzel": 12, "rad": 40,
    "richtung": 1,                  # -1, falls die Buehne falsch herum dreht
    "takt_ms": 2.5,                 # Zeit je Halbschritt bei voller Fahrt (2,5 ms -> ca. 34 s je Umdrehung)
    "takt_start_ms": 6.0,           # Anfahren/Bremsen
    "rampe_schritte": 300,
    "spiel_grad": 1.5,              # Getriebespiel: Ziel immer von links kommend anfahren
    "null_winkel": 0.0,             # Buehnenwinkel, an dem der Hall-Sensor schaltet (einmessen)
    "kabel_min": -90.0,             # erlaubter Bereich der Buehne: kabel_min .. kabel_min + 360 (Litze verdrillt nicht)
    # Gleiswinkel in Grad (Richtung vom Mittelpunkt), Buehne fluchtet bei winkel oder winkel+180
    "gleise": {"1": 90.0, "2": 75.0, "3": 105.0},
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

HALB = [(1, 0, 0, 0), (1, 1, 0, 0), (0, 1, 0, 0), (0, 1, 1, 0), (0, 0, 1, 0), (0, 0, 1, 1), (0, 0, 0, 1), (1, 0, 0, 1)]

class _SimPin:
    def __init__(self, *a, **k): self.value = 0
    def on(self): self.value = 1
    def off(self): self.value = 0

class Drehscheibe:
    def __init__(self, sim=False):
        self.k = lade(); self.sim = sim
        p = self.k["pins"]
        if sim:
            self.spulen = [_SimPin() for _ in range(4)]; self.hall = None
        else:
            from gpiozero import DigitalOutputDevice, Button
            self.spulen = [DigitalOutputDevice(p[n]) for n in ("in1", "in2", "in3", "in4")]
            self.hall = Button(p["hall"], pull_up=True)        # A3144: offener Kollektor, schaltet nach GND
        self.spr = self.k["motor_halbschritte"] * self.k["rad"] / self.k["ritzel"]   # Schritte je Buehnenumdrehung
        self.pos = None            # Schritte ab Nullpunkt
        self.phase = 0
        self.halt = threading.Event()
        self.sperre = threading.Lock()
        self.dreh_rechts = True    # fuer Step ohne Angabe
        self.aktuelles_gleis = None

    # ---------- Grundfunktionen ----------
    def winkel(self):
        return None if self.pos is None else self.k["null_winkel"] + self.pos * 360.0 / self.spr

    def _spulen(self, muster):
        for s, v in zip(self.spulen, muster): s.on() if v else s.off()

    def aus(self): self._spulen((0, 0, 0, 0))     # Motor stromlos, das Getriebe haelt die Buehne

    def _sensor(self):
        if self.sim: return abs((self.pos or 0) % round(self.spr)) < 3
        return self.hall.is_pressed

    def _fahre(self, schritte, langsam=False, bis_sensor=False):
        """Faehrt relative Halbschritte (+ = links/gegen Uhrzeiger) mit Rampe. Gibt gefahrene Schritte zurueck."""
        n = abs(int(round(schritte))); r = 1 if schritte > 0 else -1
        k = self.k; t1, t0, ra = k["takt_ms"] / 1000, k["takt_start_ms"] / 1000, max(1, k["rampe_schritte"])
        for i in range(n):
            if self.halt.is_set(): break
            if bis_sensor and self._sensor(): break
            self.phase = (self.phase + r * k["richtung"]) % 8
            self._spulen(HALB[self.phase])
            if self.pos is not None: self.pos += r
            f = min(1.0, i / ra, (n - i) / ra)
            dt = t0 if langsam else t0 + (t1 - t0) * f
            time.sleep(dt if not self.sim else dt / 20)
        else:
            i = n
        return r * i

    # ---------- Nullpunkt ----------
    def nullpunkt(self):
        """Clear: langsam suchen, freifahren und immer von derselben Seite erneut anfahren."""
        with self.sperre:
            self.halt.clear()
            print("Nullpunkt suchen ...")
            if self._sensor(): self._fahre(-int(self.spr * 20 / 360), langsam=True)   # erst vom Magneten weg
            self.pos = None
            g = self._fahre(int(self.spr * 1.1), langsam=True, bis_sensor=True)
            if not self._sensor() and not self.sim:
                self.aus(); raise RuntimeError("Hall-Sensor nicht gefunden - Magnet/Verdrahtung pruefen")
            self._fahre(-int(self.spr * 3 / 360), langsam=True)
            self._fahre(int(self.spr * 6 / 360), langsam=True, bis_sensor=True)
            self.pos = 0
            self.aus()
            # Nullpunkt liegt evtl. ausserhalb des Kabelbereichs -> in den Bereich holen
            print(f"Nullpunkt gefunden, Buehne bei {self.winkel():.1f} Grad")

    def start(self):
        self.nullpunkt(); return self

    # ---------- Fahren auf Winkel ----------
    def _ziel_schritte(self, w):
        return round((w - self.k["null_winkel"]) * self.spr / 360.0)

    def _im_bereich(self, w):
        lo = self.k["kabel_min"]
        while w < lo: w += 360
        while w >= lo + 360: w -= 360
        return w

    def fahre_winkel(self, w):
        if self.pos is None: self.nullpunkt()
        w = self._im_bereich(w)
        with self.sperre:
            self.halt.clear()
            ziel = self._ziel_schritte(w)
            spiel = round(self.k["spiel_grad"] * self.spr / 360)
            if ziel < self.pos:                         # rechts herum: ueber das Ziel hinaus, dann von links zurueck
                self._fahre(ziel - spiel - self.pos)
                self._fahre(ziel - self.pos, langsam=True)
            else:
                self._fahre(ziel - self.pos)
            self.aus()
        return self.winkel()

    def _ausrichtungen(self, gleis):
        a = float(self.k["gleise"][str(gleis)])
        return [self._im_bereich(a), self._im_bereich(a + 180)]

    def gleis(self, n):
        """Direktwahl wie 7686: kuerzerer der beiden fluchtenden Winkel."""
        if str(n) not in self.k["gleise"]: print("Gleis", n, "nicht eingemessen"); return
        jetzt = self.winkel() if self.pos is not None else 0
        w = min(self._ausrichtungen(n), key=lambda x: abs(x - jetzt))
        self.fahre_winkel(w); self.aktuelles_gleis = n
        print(f"Gleis {n}: Buehne {self.winkel():.1f} Grad")

    def wenden(self):
        """Turn: 180 Grad, Richtung so, dass der Kabelbereich nicht verlassen wird."""
        w = self.winkel()
        z = w + 180 if w + 180 < self.k["kabel_min"] + 360 else w - 180
        self.fahre_winkel(z)

    def schritt(self, richtung=None):
        """Step: zum naechsten eingemessenen Gleis (beide Buehnenenden zaehlen)."""
        if richtung is None: richtung = 1 if self.dreh_rechts else -1
        w = self.winkel() if self.pos is not None else 0
        ziele = sorted(set(round(x, 2) for n in self.k["gleise"] for x in self._ausrichtungen(n)))
        if richtung > 0: kand = [x for x in ziele if x < w - 0.3]; z = max(kand) if kand else None   # rechts = Uhrzeigersinn
        else: kand = [x for x in ziele if x > w + 0.3]; z = min(kand) if kand else None
        if z is None: print("Ende des Kabelbereichs"); return
        self.fahre_winkel(z)

    def stopp(self): self.halt.set(); self.aus()

    # ---------- Maerklin-Zubehoeradressen ----------
    def zubehoer(self, adresse, stellung):
        """adresse 1-basiert (225 ...), stellung 0 = rot, 1 = gruen. Kehrt sofort zurueck (Fahrt im Hintergrund)."""
        b = self.k["adresse"]; o = adresse - b
        if o < 0 or o > 15: return False
        if o == 0 and stellung == 0: self.stopp(); return True
        if o == 0: return True                                                   # Input: Programmieren nicht noetig
        if o == 1: f = self.nullpunkt if stellung == 0 else self.wenden
        elif o == 2: f = (lambda: self.schritt(-1)) if stellung == 0 else (lambda: self.schritt(+1))
        elif o == 3: self.dreh_rechts = bool(stellung); return True
        else: f = lambda n=(o - 4) * 2 + 1 + stellung: self.gleis(n)
        if self.sperre.locked(): print("Buehne faehrt noch - Befehl verworfen"); return False
        threading.Thread(target=f, daemon=True).start(); return True

# ---------- Maerklin-CAN (CS2-Protokoll) ----------
CMD_ZUBEHOER = 0x0B

def zerlege(can_id, daten):
    """-> (adresse, stellung) fuer Zubehoer-Befehle an MM-Adressen, sonst None."""
    cmd = (can_id >> 17) & 0xFF; antwort = (can_id >> 16) & 1
    if cmd != CMD_ZUBEHOER or antwort or len(daten) < 6: return None
    uid = struct.unpack(">I", bytes(daten[:4]))[0]
    if not (0x3000 <= uid < 0x3800): return None                    # 0x3000 + Adresse-1 = Motorola-Magnetartikel
    if len(daten) >= 6 and daten[5] == 0: return None              # nur "Strom an" auswerten
    return uid - 0x3000 + 1, daten[4]

def lauf_can(ds, kanal):
    import can
    bus = can.interface.Bus(channel=kanal, interface="socketcan")
    print("warte auf Zubehoerbefehle an", kanal)
    for m in bus:
        z = zerlege(m.arbitration_id, m.data)
        if z and ds.zubehoer(*z):
            antw = can.Message(arbitration_id=m.arbitration_id | (1 << 16), data=m.data, is_extended_id=True)
            bus.send(antw)                                          # Quittung, damit die App den Zustand zeigt

def lauf_udp(ds, port=15731):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("", port))
    print("warte auf can2lan-UDP-Rahmen an Port", port)
    while True:
        r, _ = s.recvfrom(64)
        for i in range(0, len(r) - 12, 13):
            can_id = struct.unpack(">I", r[i:i + 4])[0]; dlc = r[i + 4]
            z = zerlege(can_id, r[i + 5:i + 5 + dlc])
            if z: ds.zubehoer(*z)

# ---------- Einmessen ----------
def lernen(ds):
    print(__doc__.split("Anbindung")[0])
    print("Befehle: +N / -N Grad fahren (z. B. +10, -0.5)  |  g N = aktuelle Stellung als Gleis N speichern\n"
          "         n = Nullpunkt setzen (Buehne steht am Hall-Sensor bei Winkel 0 eintragen)  |  h = Nullpunkt suchen\n"
          "         f N = Gleis N anfahren  |  t = wenden  |  w = Winkel anzeigen  |  s = speichern  |  q = Ende")
    ds.nullpunkt()
    while True:
        try: e = input(f"[{ds.winkel():7.2f} Grad] > ").strip()
        except EOFError: break
        if not e: continue
        if e[0] in "+-":
            try: ds.fahre_winkel(ds.winkel() + float(e))
            except ValueError: print("?")
        elif e.startswith("g "): ds.k["gleise"][e[2:].strip()] = round(ds.winkel() % 360, 2); print("ok", ds.k["gleise"])
        elif e.startswith("f "): ds.gleis(e[2:].strip())
        elif e == "n": ds.k["null_winkel"] = round(ds.k["null_winkel"] - ds.winkel(), 3); print("Null-Winkel:", ds.k["null_winkel"])
        elif e == "h": ds.nullpunkt()
        elif e == "t": ds.wenden()
        elif e == "w": print(ds.winkel())
        elif e == "s": speichere(ds.k)
        elif e == "q": break
    ds.aus()

if __name__ == "__main__":
    a = sys.argv[1:]
    ds = Drehscheibe(sim="--sim" in a)
    try:
        if "--lernen" in a: lernen(ds)
        elif "--can" in a:
            ds.start(); lauf_can(ds, a[a.index("--can") + 1] if len(a) > a.index("--can") + 1 else "can0")
        elif "--udp" in a: ds.start(); lauf_udp(ds)
        else:
            ds.start()
            for n in list(ds.k["gleise"])[:3]: ds.gleis(n); time.sleep(1)
            ds.wenden()
    except KeyboardInterrupt:
        pass
    finally:
        ds.aus()
