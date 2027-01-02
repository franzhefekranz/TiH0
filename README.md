# TiH0 – Laserschnitt-Modelle für die Modellbahn H0

Parametrischer Python-Generator für Gebäude, Industrieanlagen, Bahnbetrieb und Kirmes im Maßstab **1:87**,
zum Lasern aus **1,5 und 3 mm Material**.

Für jedes Modell entstehen:

- Laserplatten als **SVG und DXF** (Schnitt rot, Liniengravur blau, Flächengravur grün – z. B. Fachwerk), 400 × 380 mm passend zum Wabentisch (einstellbar mit `--platte`); in der SVG ist jedes Teil eine eigene Gruppe und lässt sich einzeln verschieben
- eine **3D-Ansicht** als PDF/PNG
- ein **parametrierbares FreeCAD-Makro** (Parameter in der Tabelle `parameter`)

Steckverbindungen (Fingerzinken, Zapfen/Schlitze) und Achsbohrungen für drehende Teile werden automatisch
ergänzt. Fertige Laserdateien gibt es unter **[Releases](../../releases)** – dafür braucht man kein Python.

© 2026 Taxis Instruments

## Modelle

| Bereich | Modelle |
|---|---|
| Bahnbetrieb | Bahnhof, Bahnsteige (gerade/Kurve), Stellwerk, Brückenstellwerk, Lokschuppen, Drehscheibe mit Ringlokschuppen (mit Schrittmotor-Antrieb), Bekohlung, Wasserkran/Schlackegrube, Güterschuppen, Schrankenposten, Signalbrücke, Prellböcke/Gleissperren, Oberleitung, Lokleitung Bw, Laderampe, Haltepunkt mit Wartehäuschen, Besandungsanlage, Gleiswaage, Bahnmeisterei, Flussbrücke (Parabel-Fachwerk) |
| Kunstbauten | Tunnelportale (1-/2-gleisig), Brücke gerade, Brücke Kurve R2, Bogenviadukt (nach Glenfinnan, im Gleisbogen), Natursteinviadukt, Fußgängerüberführung |
| Industrie | Werkhalle (Blech/Klinker), Kesselhaus mit Schornstein, Silo mit Verladebrücke, Sägewerk, Wassermühle, Kraftwerk, Stahlwerk mit Hochofen, Container, Gasometer, Kühlturm, Zeche, Ziegelei, Brauerei, Hafen, Tanklager, Steinbruch mit Brecher und beweglichem Förderband (N20), Kieswerk, Kläranlage, Umspannwerk |
| Stadt und Dorf | Einfamilienhaus, Stadthaus, Häuserzeile, Fachwerkhaus, Hochhaus, Rathaus, Schule/Post/Polizei, Läden, Kirche, Tankstelle, Feuerwehr, Autowerkstatt/Garagen, Parkhaus, Gasthaus, Kiosk, Bushaltestelle, Gründerzeit-Eckhaus, Plattenbau, Reihenhauszeile, Kino, Hotel, Supermarkt, Bäckerei |
| Land und Landschaft | Schwarzwaldhof, Bauernhof-Nebengebäude, Windmühle, Windrad, Wasserturm, Fernsehturm, Schloss, Burgruine, Kapelle/Wegkreuz/Bildstock, Bootshaus/Steg, Hochsitz/Jagdhütte, Spielplatz/Schrebergarten, Felswände/Stützmauern, Zäune/Geländer, Masten/Trafoturm, Bäume, Bäume/Hecken/Sträucher, Winzerhaus mit Weinberg-Terrassen |
| Funktionsmodelle | Seilbahn (Pendelbahn, MG996R, Endschalter), Standseilbahn (Abt'sche Ausweiche, H0m, MG996R), Riesenrad (MG996R), Karussell, Achterbahn, Schiebebühne (C-Gleis, 28BYJ-48 mit GT2-Zahnriemen), Bahnübergang (Halbschranken mit SG90, Lichtzeichen mit SMD-LEDs), Lokschuppen mit Servo-Toren, Klappbrücke (C-Gleis, 28BYJ-48 mit Zahnsegment), Drehkran (SG90 + Seilwinde FS90R), Portaldrehkran und Brückenkran mit Drehkatze (verfahrbar, 28BYJ-48 mit GT2-Omega-Antrieb), Portalkran über zwei Gleise (Fahren, Katze, Winde, Lasthebemagnet), Hafenkran (fahrbarer Portaldrehkran mit Magnet, im Modell Hafen), Bekohlungskran (Drehen, Heben, Greifer mit Magnet, im Modell Bekohlung), Schaufelradbagger (fahrbar, Akku, WLAN-Steuerung mit ESP32), Containerbrücke (Portalkran über zwei Gleise und eine Abstellfläche, Katze und Kabine unter der Brücke, Räder MF105ZZ, Zahnstange, Spreader mit Haftmagnet, ESP32), Portalhubwagen fürs Car-System (Straddle Carrier mit SG90-Hubwerk und Haftmagnet, Lenkung über Tastarm und zwei Hinterradmotoren, ESP32-C3), Kettenkarussell (MG996R), Leuchtturm (WS2812-Ring, Drehfeuer), Ampelkreuzung (SMD-Ampeln mit Phasensteuerung) |
| Freizeit | Sportplatz mit Tribüne und Flutlicht, Freibad mit Sprunganlage, Campingplatz mit Wohnwagen und Zelten |
| Car-System | Fahrbahnen mit Rille für den Fahrdraht (Gerade, Kurve R150), Abzweig mit Servo-Zunge, Ladestation mit Kupfer-Ladefeld, Fahrzeuge Bus und Lkw (ESP32-C3, ESP-NOW, Zentrale mit WLAN-Bedienseite), PKW Limousine/Kombi ohne Funk (Halt über Stopp-Spulen) und Transporter mit Funk, Portalhubwagen (Straddle Carrier) für Container; Energie wahlweise Akku oder Superkondensator |
| Technik für TiRail | Pi-Gehäuse, Servohalter SG90, Stellpult, Weichenantrieb SG90, Signale für SMD-LEDs |

## Installation

```bash
git clone https://github.com/franzhefekranz/TiH0.git
cd TiH0
pip install -r requirements.txt
```

## Benutzung

```bash
python3 generator/h0_modelle.py --help                 # alle Optionen
python3 generator/h0_modelle.py Kirche Bahnhof --png   # einzelne Modelle, 1,5 mm
python3 generator/h0_modelle.py --t 3 Schloss          # 3 mm Material
python3 alles_erzeugen.py                    # alles in 1,5 und 3 mm + Detailansichten + Makros
python3 alles_erzeugen.py --paket            # zusätzlich Release-Pakete in dist/
```

**Neues Release:** Auf GitHub unter „Releases“ → „Draft a new release“ einen Tag wie `v1.1` anlegen und
veröffentlichen. Der Workflow „Release-Pakete“ erzeugt dann alle Modelle und hängt die ZIP-Pakete und die
3D-Übersicht automatisch an das Release an.

Die Ausgabe landet in `ausgabe_1.5mm/<Modell>/` bzw. `ausgabe_3mm/<Modell>/`. Zahnräder und beanspruchte
Teile (Antriebe, Lager, Servohalter, Fahrbahnen, Pfeiler) sind immer 3 mm stark, Kleinteile wie Fensterrahmen oder
Gondeln immer 1,5 mm. Sie kommen bei Bedarf auf eigene Platten:

| Plattenname | Material |
|---|---|
| `_Sperrholz_3mm` | 3 mm Sperrholz: Zahnräder und tragende Teile (auch im 1,5-mm-Satz) |
| `_Sperrholz_1.5mm` | 1,5 mm Sperrholz: filigrane oder belastete Teile, wenn der Rest aus **Finnkarton** geschnitten wird (Masten, Geländer, Gitter, Treppen, Speichen, Fahrbahnen) |
| `_Fenster_Gondeln_1.5mm` | 1,5 mm: Fenster, Türen, Gondeln im 3-mm-Satz |

Wer alles aus Sperrholz schneidet, schneidet die `_Sperrholz_1.5mm`-Platten einfach mit.

**Bauanleitungen und Bemalhinweise** für alle Modelle: [`docs/Bauanleitungen.md`](docs/Bauanleitungen.md)
(auch als PDF). Dort stehen die Bauschritte je Modell, welche Teile aus Sperrholz sein sollten, die
Gebäudebeleuchtung mit 3-mm-LEDs und Farbempfehlungen (Grundierung für Finnkarton, Acrylfarben, Altern).
**Karton-Faltsatz (dritte Kategorie):** `python3 generator/h0_modelle.py --karton [Modell …]` schreibt nach
`ausgabe_karton_1.5mm/`. Statt Fingerzinken werden Platten, die an einer Kante zusammenstoßen, zu zusammenhängenden
Faltnetzen abgewickelt (Wände rund um die Bodenplatte, Dachflächen am First). Ebenen: rot = Schnitt,
**magenta = FALZ** (Perforation 3 mm Schnitt / 1,2 mm Steg; `--falz ritzen` für eine durchgehende Ritzlinie,
die man in der Lasersoftware mit wenig Leistung nur anritzt; fertig erzeugt in `ausgabe_karton_1.5mm_geritzt/` und im
Release-Paket `TiH0_Karton_Faltsatz_1.5mm_geritzt.zip`),
blau/grün = Gravur. Zu jeder Platte mit Bergfalten gibt es `…_Rueckseite.svg/.dxf` mit Nuten (Breite = Materialstärke,
bei schrägen Kanten angepasst): zuerst die Rückseite gravieren, Platte um die senkrechte Achse wenden, an denselben
Anschlag legen, dann die Vorderseite lasern (`--ohne-nut` für dünnen Karton). Kanten, die im Netz nicht zusammenhängen,
bekommen Klebelaschen. Standard-Plattengröße 400 × 380 mm (Wabentisch des AlgoLaser DIY KIT MK2); größere Netze werden
an Faltkanten geteilt. Wie gut das je Modell geht und welche Platte für ungeteilte Netze nötig wäre:
[`docs/Faltnetze_Untersuchung.md`](docs/Faltnetze_Untersuchung.md).

**Lasersatz ohne Gravuren (zum Bekleben):** `python3 generator/h0_modelle.py --ohne-gravur [--t 3]` schreibt nach
`ausgabe_<t>mm_ohne_gravur/` dieselben Teile und Platten, aber nur mit Schnittlinien – keine Fugen, Ziegel, Bretter
und keine Fachwerkflächen. Das spart viel Laserzeit, wenn die Teile ohnehin mit den farbigen Druckvorlagen beklebt
werden. Im Release als `TiH0_Lasersatz_1.5mm_ohne_Gravur.zip` / `TiH0_Lasersatz_3mm_ohne_Gravur.zip`.
Als einzige Gravur tragen die Wände **Klebemarken** (blaue Ebene ENGRAVE, nur eine Linie, mit wenig Leistung
anritzen): den Umriss, wo Fensterrahmen, Schilder, Plakatkästen, Markisen und Vordächer hinkommen. Dieselben Marken
sind fein grau gestrichelt auch auf den Druckvorlagen, damit man sie nach dem Bekleben noch sieht.

**Farbige Druckvorlagen zum Bekleben (A4):** `python3 werkzeuge/druckvorlagen.py [Modell …]` schreibt je Modell
`ausgabe_druck_1.5mm/<Modell>_Druckvorlage_A4.pdf` (Release-Paket `TiH0_Druckvorlagen_A4.zip`). Jede sichtbare Fläche
(Wände, Giebel, Dächer, Tore, Fensterrahmen …) wird maßgenau im Maßstab 1:1 als farbiger Aufkleber gezeichnet:
Ziegeldach, Backstein, Putz, Naturstein-Sockel, Fachwerk mit Gefach, Wellblech, Beton usw. nach der Gravur des Modells.
Fingerzinken sind weggelassen, gestrichelte Linien markieren die Fensteröffnungen zum Ausschneiden. Teile größer als A4
werden in Streifen mit 5 mm Überlappung geteilt. **Mit 100 % drucken** (nicht „an Seite anpassen“, mit dem 50-mm-Maßstab
nachmessen), am besten auf selbstklebendes Etikettenpapier oder normales Papier mit Sprühkleber/Bastelkleber.
Die Vorlagen sind für 1,5 mm Material bemaßt; für 3 mm: `--t 3`.
Es gibt je Modell zwei Varianten: `…_Druckvorlage_A4.pdf` (Putz hell, wie gebaut) und `…_Druckvorlage_A4_bunt.pdf`
(farbig verputzte Fassaden je Gebäude, weiße Fensterfaschen, dunkler Sockel, farbige Türen, wechselnde Dach-, Klinker-
und Fachwerkfarben, bei Fachwerkhäusern farbiges Erdgeschoss). In beiden sind Schilder und Reklame beschriftet:
Läden (Dorfladen, Bäckerei, Metzgerei, Kolonialwaren) mit gestreiften Markisen, Gasthaus „Zur Linde“ mit Wirtshausschild und
Schriftzug, Supermarkt „Frischmarkt“ mit Pylon und Fassadenschriftzug, Tankstelle mit Vordachblende, Logo, Zapfsäulen,
Shop und Werkstatt, Kino „Lichtspiele“ mit Plakaten, Hotel, Post, Container in Reedereifarben mit Namen, Nummer und Türen.
Alle Namen und Logos sind frei erfunden. Nur eine Variante: `--variante natur` oder `--variante bunt`.

**Kollisionsprüfung:** `python3 werkzeuge/kollision.py [Modell …] [--t 3]` baut alle Teile als Volumenkörper (OpenCascade) und meldet Teile, die sich in der Einbaulage durchdringen. Beim Erzeugen werden Dachüberstände an Anbauten automatisch gekappt und Platten, die sich an Ecken überlappen, stumpf gestoßen (danach setzt der Generator Zinken/Zapfen).

**STEP-Dateien:** `python3 werkzeuge/step_export.py [Modell …] [--t 3]` (braucht `pip install cadquery-ocp`, kein FreeCAD) schreibt je Modell eine `.step` mit allen Teilen als Volumenkörper in Einbaulage, mit Teilenamen und Farben. Im Release als `TiH0_STEP_1.5mm.zip` / `TiH0_STEP_3mm.zip`, erzeugt vom eigenen Workflow `.github/workflows/step.yml` (läuft bei jedem Release mit und lässt sich unter Actions → „STEP-Dateien“ von Hand starten, auch für ein bestehendes Release oder einzelne Modelle).

**STL-Dateien für den 3D-Druck:** `python3 werkzeuge/stl_export.py [Modell …] [--t 3] [--bett 200x200] [--spiel 0.1]`
(braucht `pip install cadquery-ocp rectpack`) schreibt je Modell nach `ausgabe_stl_<t>mm/<Modell>/`:
fertig verteilte Druckplatten `<Modell>_Druckplatte_<n>.stl` für ein Bett von 200 × 200 mm, jedes Teil einzeln unter
`teile/` (gleiche Teile nur einmal, Stückzahl im Dateinamen) und eine `<Modell>_Stueckliste.txt` mit Anzahl, Stärke und
Druckplatte. Die Teile liegen flach, mit allen Zinken, Fenstern und Bohrungen wie beim Lasersatz; Konturen sind um
0,1 mm je Seite kleiner (Passungsspiel, einstellbar). Teile, die auch schräg nicht aufs Bett passen, werden geteilt, mit
einer Lasche je Trennfuge zum Hinterkleben. Gravuren sind nicht enthalten – dafür die farbigen Druckvorlagen aufkleben.
Im Release als `TiH0_STL_1.5mm.zip` / `TiH0_STL_3mm.zip` (Workflow „STEP- und STL-Dateien“).

Für Finnkarton erzeugt `--biegung rillen` die Biegeteile mit Gravurrillen statt Living-Hinge-Schlitzen.
Die Straßenlampen (`Strassenlampen`: Peitsche, Pilz, Kandelaber, Wand- und Doppelleuchte) nehmen SMD-LEDs
0603/0402 auf.

Die Maße stehen als Parameter-Dictionaries in `generator/h0_modelle.py` (z. B. `SB` Seilbahn, `RR` Riesenrad,
`DS` Drehscheibe).

## FreeCAD

```bash
python3 freecad/makros_erzeugen.py
```

Der Ordner `freecad_makros/` enthält danach die Makros **und** alle benötigten Module. Seinen Inhalt in den
FreeCAD-Makroordner kopieren (Bearbeiten → Einstellungen → Allgemein → Makro). Fertig gepackt gibt es ihn
auch als `TiH0_FreeCAD_Makros.zip` im Release.
Beim ersten Start installiert das Makro `shapely` in FreeCADs Benutzerordner. Mit `H0_Neu_aufbauen`
wird ein Modell nach Änderungen in der Tabelle `parameter` neu erzeugt.

## Steckverbindungen und Achsen

- `zinken.py` sucht im aufgestellten 3D-Modell alle rechtwinkligen Stöße und setzt Fingerzinken
  (Stoß an der Kante) oder Zapfen mit Schlitzen (Stoß auf der Fläche). Probelauf: `python3 generator/zinken.py`
- `drehteile.py` bohrt alle Platten, die eine Achse kreuzt (fest = Bohrung d, Lager = d + 0,25),
  und setzt Stellringe. Achsen gibt es u. a. für Windrad, Wassermühle, Windmühle, Drehscheibe, Zeche,
  Schranken, Kräne und Karussell.

## Drehscheibe mit Schrittmotor (für TiRail)

- Antrieb 28BYJ-48 mit ULN2003, Ritzel 12 Z. auf Zahnrad 40 Z., Kugellager 623ZZ, Nullpunkt über Hall-Sensor A3144
- Bühne und Abgänge passen zum **Märklin C-Gleis** (24088 + 24071 auf der Bühne, Teilung 15°)
- Schaltplan, Stückliste und Einbau: [`docs/Drehscheibe_Schaltplan_Stueckliste.pdf`](docs/Drehscheibe_Schaltplan_Stueckliste.pdf)
- Steuerung: in **[TiRail](https://github.com/franzhefekranz/TiRail)** eingebaut (Eintrag `turntables` in `config.json`,
  Bedienung im Browser und über Magnetartikel-Adressen wie die Märklin-Drehscheibe 7686).
  Ohne TiRail: [`steuerung/drehscheibe_steuerung.py`](steuerung/drehscheibe_steuerung.py) mit CAN (`--can can0`) oder can2lan/UDP
- Anschluss: ULN2003 IN1–IN4 an GPIO 5, 12, 13, 19, Hall-Sensor an GPIO 26

Weitere Steuerskripte in `steuerung/`: Seilbahn (Endschalter, Wechselbetrieb) und Riesenrad (Dauer-/Taktbetrieb).

## Steuerung der Funktionsmodelle in TiRail

Alle Funktionsmodelle lassen sich in **[TiRail](https://github.com/franzhefekranz/TiRail)** steuern: Schiebebühne,
Klappbrücke, Lokschuppentore, Bahnübergang, Dreh-, Portal- und Brückenkran, Förderband, Kettenkarussell, Riesenrad,
Standseilbahn, Seilbahn, Ampelkreuzung und Leuchtturm direkt am Pi, Schaufelradbagger, Containerbrücke und
Car-System über WLAN. Bedienung im Browser, im Qt-Programm und über Märklin-Magnetartikel; der Bahnübergang schließt
über die Melder von TiRail. Beispiel mit allen Modellen und einer Belegung ohne Doppelbelegung:
[`examples/tih0_zubehoer.json`](https://github.com/franzhefekranz/TiRail/blob/main/examples/tih0_zubehoer.json),
Beschreibung: [`docs/zubehoer.md`](https://github.com/franzhefekranz/TiRail/blob/main/docs/zubehoer.md).
Für die WLAN-Geräte in den Sketches `WLAN_SSID` und `WLAN_PASS` eintragen.
Die Skripte in `steuerung/` bleiben für den Betrieb ohne TiRail.

## Standseilbahn

Funktionsfähige Standseilbahn mit zwei Wagen und **Abt'scher Ausweiche** (ohne bewegliche Weichenteile),
Spur H0m (12 mm), Schienen aus **Messing-Vierkant 2 × 2 mm** auf einem gelaserten Schwellenrost.

- Höhenunterschied und Steigung einstellbar: `SSB["hoehe"]` (Standard 300 mm) und `SSB["neigung"]` (25° = 47 %).
  Daraus ergeben sich Streckenlänge, Pfeiler und Lage der Ausweiche; ist die Strecke zu kurz, werden die Übergangsbögen verkürzt.
- Räder aus Kugellagern: außen **F623ZZ** (der Bund ist der Spurkranz) mit gelaserter Bordscheibe, innen 2 × 623ZZ als
  8 mm breites Rad, das über die Schienenlücken der Ausweiche rollt.
- Seil in Rinnen des Schwellenrosts, je Wagen seitlich versetzt – so kreuzt es keine Schiene.
  Antrieb MG996R 360° unter der Fahrbahn der Bergstation, Seilspanner mit Feder in der Talstation, Endschalter.
- `detail/standseilbahn_detail.py` erzeugt Detailansichten und `Standseilbahn_Gleisplan_Stueckliste.pdf`
  (Übersicht, Weichenanfang 1:1 als Biegeschablone, Stückliste und Bauschritte).
- Steuerung: [`steuerung/standseilbahn_steuerung.py`](steuerung/standseilbahn_steuerung.py)

## Weichenantrieb für C-Gleis (Thingiverse 2155183)

Das Modell `Weichenantrieb_CGleis` ist eine Sperrholz-Umsetzung des Servo-Weichenantriebs
**[Thingiverse 2155183](https://www.thingiverse.com/thing:2155183)**. Die daraus abgeleiteten Daten sind
**nicht** im Repository enthalten. Wer das Modell nutzen möchte, lädt die STL-Dateien dort herunter
(Lizenz und Urheber auf Thingiverse beachten) und erzeugt die Lagen selbst:

```bash
pip install trimesh numpy
python3 werkzeuge/stl_zu_laser.py generator/weiche_cgleis.json \
    grundplatte_L=ServoL_Schraube_Beilagscheibe.stl \
    grundplatte_R=ServoR_Schraube_Beilagscheibe.stl \
    deckel=Bovendeel.stl \
    arm=arm0.stl \
    arm_varianten=arm_1.0.-1.-2.stl
```

Mit `generator/weiche_cgleis.json` erscheint das Modell automatisch in der Liste. Ohne die Datei fehlt
es, alle anderen Modelle funktionieren normal.

## Aufbau des Repositorys

| Ordner | Inhalt |
|---|---|
| `generator/` | `h0lib.py` (Teile, Texturen, Gebäude, Plattenlayout, SVG/DXF-Export), `h0_modelle.py` (alle Modelle, Parameter, Kommandozeile), `h03d.py` (3D-Ansichten), `zinken.py`, `drehteile.py` |
| `freecad/` | `h0_freecad.py`, Makrovorlagen, `makros_erzeugen.py` |
| `detail/` | Detailansichten Seilbahn, Drehscheibe, Standseilbahn, Schiebebühne und weiterer Funktionsmodelle (`funktion_detail.py`), Schaltplan/Stückliste der Drehscheibe |
| `steuerung/` | Raspberry-Pi-Skripte (Drehscheibe, Schiebebühne, Bahnübergang, Lokschuppentore, Klappbrücke, Drehkran, Kettenkarussell, Leuchtturm, Ampel, Förderband, Kranfahrt, ESP32-Sketche Schaufelradbagger und Containerbrücke, Car-System (Fahrzeug, Portalhubwagen und Zentrale), Seilbahn, Standseilbahn, Riesenrad) |
| `werkzeuge/` | STL-Zerlegung in Laserlagen, Kollisionsprüfung, STEP- und STL-Export (3D-Druck), Bauanleitungen, Druckvorlagen zum Bekleben |
| `docs/` | ausführliche Anleitung, Schaltplan |
| `alles_erzeugen.py` | Gesamtlauf und Release-Pakete |

Erzeugt werden `ausgabe_1.5mm/`, `ausgabe_3mm/`, `freecad_makros/` und `dist/` im Hauptordner
(nicht im Repository, siehe `.gitignore`).

## Lizenz

- **Programmcode:** GNU General Public License v3.0, siehe [LICENSE](LICENSE)
- **Modelle** (Laserdateien, 3D-Ansichten, Modellentwürfe, Anleitungen): Creative Commons
  **CC BY-NC-SA 4.0**, siehe [LICENSE-MODELLE.md](LICENSE-MODELLE.md) – privat frei nutzbar, Verkauf nur mit Erlaubnis

Copyright © 2026 Taxis Instruments
