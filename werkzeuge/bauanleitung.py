#!/usr/bin/env python3
"""Erzeugt docs/Bauanleitungen.md (und, wenn pandoc + wkhtmltopdf da sind,
docs/Bauanleitungen.pdf) aus den Modelldaten des Generators.

Die Bauschritte werden aus den Teilenamen abgeleitet (Bodenplatte -> Waende ->
Innenteile -> Dach -> Fenster/Tueren -> Anbauten -> Mechanik -> Zubehoer).
Fuer die Funktionsmodelle kommen eigene Hinweise dazu.

    python3 werkzeuge/bauanleitung.py
"""
import contextlib, io, os, re, shutil, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "generator"))
import h0lib                     # noqa: E402
import h0_modelle as M           # noqa: E402

# ---------------------------------------------------------------- Phasen
PHASEN = [
    ("Grundplatte / Unterbau", "Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: "
     "Waende in die Schlitze stecken, noch nicht leimen.",
     ("Bodenplatte", "Grundplatte", "Fundament", "Sockel", "Ebene", "Fussplatte", "Boden",
      "Kaimauer", "Grube", "Bussteig", "Fundamentplatte", "Fahrbahn", "Pfeiler", "Segment",
      "Lasche", "Schwellenrost", "Bahnsteig")),
    ("Waende", "Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, "
     "dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.",
     ("Traufwand", "Giebel", "Wand", "Seite", "Stirn", "Laengswand", "Querwand", "Mantel",
      "Rueckwand", "Front", "Wandfeld", "Seitenwand", "Stirnwand", "Aussen", "Innen", "Schaft",
      "Leibung", "Pfeilervorlage", "Fluegelmauer", "Relief", "Felswand", "Stuetzmauer")),
    ("Innenteile", "Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende "
     "im Winkel und tragen spaeter das Dach.",
     ("Spant", "Rippe", "Zwischendecke", "Decke", "Trennwand", "Dach-Stuetzgiebel",
      "Roehrenspant", "Kopfkranz", "Fussring", "Kopfring", "Abstandhalter")),
    ("Dach", "Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend "
     "verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.",
     ("Dach", "Dachflaeche", "Kuppel", "Helm", "Spitze", "Abdeckung", "Mauerabdeckung", "Deckel")),
    ("Fenster und Tueren", "Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. "
     "Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.",
     ("Fensterrahmen", "Tuer", "Tor", "Rolltor", "Holztor", "Schaufenster")),
    ("Anbauten", "Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.",
     ("Vordach", "Treppe", "Stufe", "Rampe", "Galerie", "Gelaender", "Bruestung", "Markise",
      "Schornstein", "Kamin", "Podest", "Konsole", "Kopfband", "Laube", "Wehrgang", "Steg")),
    ("Mechanik", "Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen "
     "(siehe Funktionshinweise unten).",
     ("Achse", "Welle", "Rad", "Kugellager", "Antrieb", "Servo", "SG", "Schrittmotor",
      "Hallsensor", "Seil", "Zugseil", "Tragseil", "Rolle", "Lager", "Stellring",
      "Endschalter", "Druckfeder", "Raendelmutter", "Motor", "Zahnrad", "Fluegel", "Rotor",
      "Nabe", "Laufwerk", "Gondel", "Spann", "Fuehrung", "Ablenk", "Bordscheibe", "Scheibe",
      "Umlenk", "Seilhalter")),
]

FUNKTION = {
    "Containerbruecke": [
        "Kranschienen aussen neben Gleis 1 und der Abstellflaeche (Spurabstand 77,5 mm), Riemenhalter an den Enden; Portalfahrwerk wie beim Portaldrehkran, Laufraeder MF105ZZ auf M5-Schrauben (Bund innen an der Schiene).",
        "Portalstuetzen A und B auf die Fussplatten; Traeger oben auflegen, Endtraeger dazwischen, Laufschienen unten innen, Zahnstangenleiste und Zahnstange an Traeger 1 (Zaehne nach unten). Maschinenhaus mit Boden oben auf die Bruecke.",
        "Katze: Seitenwaende mit je zwei MF105ZZ auf M5-Schrauben, Fahrmotor 28BYJ-48 an Seitenwand 1, Ritzel auf die Welle; Deck einsetzen, Hubwerk (Lagerwangen, Trommel auf 3-mm-Achse, Zahnrad, 28BYJ-48 mit Ritzel) auf das Deck, Kabine darunter. Katze von der Seite auf die Laufschienen setzen, Ritzel greift in die Zahnstange.",
        "Spreader mit Haftmagnet an zwei Hubseilen; in jeden Container eine Stahl-Unterlegscheibe M4 in die Dachmitte kleben.",
    ],
    "CarSystem_Portalhubwagen": [
        "Seitenrahmen: Innen- und Aussenwand auf den Schemelboden, N20-Schneckengetriebemotor hinten innen, Abtriebswelle durch die Aussenwand, Rad (3 Scheiben + O-Ring) aussen aufstecken; Schemeldeckel. Vorn Kugelrollen an den Schemelboden (M2).",
        "Rechter Schemelboden: Tastarm mit Lenkmagnet (M2-Drehpunkt) unter den Boden, Hall-Sensor fuer den Winkel ueber dem Drehpunkt; Sensorklotz mit Marken-Sensor vorn an der Lasche; Ladekontakte aus Phosphorbronze.",
        "Oberdeck auf die Seitenrahmen, Servobock mit SG90, Hubtrommel auf den Servohebel; Spreader mit den Zapfen in die Schlitze der Innenwaende, Hubseil von der Trommel durch das Oberdeck.",
        "Maschinenhaus (Akku 602040, TP4056 mit R_PROG 3 kOhm, ESP32-C3, DRV8833, MOSFET) und Kabine aufsetzen; Sketch portalhubwagen.ino aufspielen, ARM_MITTE_MV und HALL_RUHE_MV einmessen.",
    ],
    "CarSystem_PKW": [
        "Chassis mit Achshaltern und Hinterachse (Draht 1,5 mm), Mikromotor mit Schnecke; Lenkschemel mit Vorderachse und Lenkmagnet.",
        "Elektronik nach PKW_ohne_Funk_Schaltung.txt: Akku (Limousine/Kombi 1S 401230, Transporter 601230) mit TP4056, R_PROG auf 10 kOhm tauschen (ab Werk 1 A, zu viel), oder 2 Superkondensatoren; DRV5032 links unten, MOSFET, Schalter, Ladekontakte.",
        "Seitenteile aufkleben, Huelle (Biegeholz) ueber Heck, Dach und Front biegen und einkleben; Fenster von innen hinterlegen.",
    ],
    "CarSystem_Ladestation": [
        "Rillen in den Unterlagen tief gravieren oder nachschneiden, Fahrdraht einkleben; Markenmagnete 3 x 1 mm mit der richtigen Seite nach oben einkleben (Sueden = Halt, Norden = Melden).",
        "Abzweig: Zunge aus Stahldraht mit Drehstift einsetzen, Stift an der Spitze durch den Bogenschlitz zum SG90 unter der Anlage; Deckschichten aufkleben.",
        "Kupferband 5 mm auf die Markierungen des Ladeplatzes, Zuleitungen durch die Bohrungen; Ladedach, Ladesaeule und Technikhaus aufstellen. Zentrale (ESP32) anschliessen.",
    ],
    "CarSystem_Fahrzeuge": [
        "Chassis mit Achshaltern und Hinterachse, N20 mit Schnecke auf das Schneckenrad; Lenkschemel mit Vorderachse und Lenkmagnet vorn (1 mm ueber der Fahrbahn).",
        "Hall-Sensor in den Ausschnitt (nach unten), Ladekontakte aus Phosphorbronze in die Bohrungen, Elektronik (ESP32-C3, TP4056, LiPo, MOSFET) auf das Chassis. LiPo 1S 502030 (250 mAh) oder 602040 (450 mAh); am TP4056 R_PROG auf 5,1 bzw. 3 kOhm tauschen (ab Werk 1 A, zu viel).",
        "Aufbau aufsetzen; Sketch fahrzeug.ino mit eigener Fahrzeugnummer aufspielen, HALL_RUHE_MV einmessen.",
    ],
    "Schaufelradbagger": [
        "Unterbau: innere Raupenwaende mit Stirnwaenden, Boden, Servoplatte (SG90) und Deck; N20 an die Motorhalter, Raeder (Scheiben verkleben) auf die Wellen bzw. M3-Schrauben, aeussere Raupenwaende davor.",
        "Messingrohr 4 mm mit Drehkranz durch Deck und Servoplatte, Servorad auf den SG90-Hebel; oben Anlaufscheibe und Drehbuehne auf das Rohr kleben.",
        "Oberbau: Maschinenhaus, Ausleger-Boecke, Schaufelradausleger mit Auslegerband und Motorplatte, N20 quer durch die Spitze, Schaufelrad auf die Welle, Mast mit Abspannfaeden, Gegengewicht.",
        "Materialweg wie beim Vorbild: Schurre (Boden, 2 Waende, Rueckwand) neben dem Rad auf den Ausleger kleben, unteres Ende knapp ueber dem Auslegerband. Uebergabe (Rutsche, 2 Waende, Rueckwand) vor den Ausleger-Boecken unter das Auslegerende kleben.",
        "Abwurfband mit den Boecken vorn und hinten auf die verlaengerte Drehbuehne: Umlenktrommel unter dem Ende der Uebergabe-Rutsche, N20 wie bisher an der Kopftrommel hinten.",
        "Elektronik: Akku auf den Boden des Maschinenhauses, ESP32, 2 x DRV8833 und Step-down auf den Elektronikboden; Sketch aufspielen, mit dem WLAN TiH0-Bagger verbinden, http://192.168.4.1.",
        "Dach des Maschinenhauses nur aufsetzen (kleine Magnete), Balancerstecker des Akkus zur hinteren Tuer fuehren. Laden mit einem 2S-Balancer-Ladegeraet, hoechstens 0,8 A, nicht unbeaufsichtigt (siehe Anleitung).",
    ],
    "Portaldrehkran": [
        "Kranschienen parallel aufkleben (Abstand mit dem Fahrwerk pruefen), Riemenhalter und Sensorblock an den Bahnenden stapeln.",
        "Fahrwerk: Laengstraeger mit Laufraedern 623ZZ (M3, Spurscheibe innen), Antriebsplatte mit 28BYJ-48, Riemenscheibe und zwei 623ZZ-Umlenkrollen, Fussplatten oben. Riemen durch die Omega-Schlaufe fuehren und an beiden Enden spannen.",
        "Portalrahmen auf die Fussplatten, Kastenboden, Servoplatte mit SG90 und Deck. Messingrohr mit Drehkranz, oben Drehbuehne, Kranhaus mit Winde (FS90R) und Ausleger.",
    ],
    "Brueckenkran": [
        "Kranbahn: Stuetzen auf die Fuesse, Traeger und Gurt darauf, Kranschienen oben; Riemenhalter auf Gurt 1 (breite Seite).",
        "Bruecke: Fahrwerk wie beim Portaldrehkran, darauf die zwei Blechtraeger mit Katzschienen, Querverbaenden und Endplatten (Riemenhalter der Katze).",
        "Katze: zweites Fahrwerk auf den Katzschienen, Kasten mit SG90-Drehantrieb, darauf Drehwerk mit Kranhaus, Winde und Ausleger. Litze in Schlaufen fuehren.",
    ],
    "Steinbruch": [
        "Felswaende und Sohlen stufenweise mit den Seitenwaenden verkleben; Risse sind graviert, Fels grau-ocker lasieren.",
        "Brecherhaus bauen, Trichter aus 4 Flaechen auf das Dach.",
        "Foerderband: Wangen mit Stuetzen, Umlenktrommel (Scheiben verkleben) auf 2-mm-Draht, Kopftrommel mit D-Loch direkt auf die Welle des N20; Motorplatte aussen an die Wange.",
        "Gleitblech einkleben, Textilband 10 mm um beide Trommeln legen, endlos vernaehen/kleben und leicht spannen. Probelauf mit 3 V, dann foerderband_steuerung.py.",
    ],
    "Lokschuppen_Tore": [
        "Lokschuppen wie ein normales Gebaeude bauen; die Tore bleiben offen. Mit der Bohrschablone (Kante an die Giebelwand) die vier Achsloecher 1,6 mm in die Anlagenplatte bohren.",
        "Je Torfluegel einen 1,5-mm-Messingdraht an die Angelkante kleben, oben durch den Angelbock, unten durch die Anlagenplatte stecken. Die Fluegel muessen frei schwenken.",
        "Unter der Anlage die Kurbel (3 mm) auf den Draht kleben, Stelldraht 0,8 mm zum SG90 im Servohalter. Winkel mit lokschuppentore_steuerung.py einmessen.",
    ],
    "Klappbruecke": [
        "Widerlager 1 mit Seitenwaenden zuerst; Motorplatte (3 mm) aussen auf die rechte Seitenwand, Lagerplatte auf die linke. Drehachse 3 mm erst nach der Klappe einschieben.",
        "Klappe: Haupttraeger unter den Belag, Gegengewicht (3 Lagen) im Schwanz, Hohlraum mit Blei oder Muttern fuellen, bis die Klappe fast im Gleichgewicht steht.",
        "Zahnsegment auf die Achse kleben, Ritzel auf den 28BYJ-48; die Zaehne muessen sauber kaemmen. Magnet unter das freie Klappenende, A3144 ins Auflager von Widerlager 2.",
        "C-Gleis 24188 auf die Klappe, Schienenstoesse an beiden Enden ohne Verbinder. Fahrstrom der Zufahrten ueber das Relais schalten (klappbruecke_steuerung.py).",
    ],
    "Drehkran": [
        "Saeule auf den Sockel, Messingrohr 4 x 0,5 mm durch Sockel, Saeulenkopf und Anlaufscheibe stecken; Drehbuehne oben auf das Rohr kleben.",
        "Ausleger: beide Gurte mit den drei Stegen verbinden, Seilrolle auf 1,5-mm-Draht an der Spitze, dann auf die Drehbuehne kleben.",
        "Unter der Anlage: Lager- und Servoplatte mit den Wangen, Zahnrad auf das Rohr, das zweite auf den Servohebel des SG90. Seilwinde (FS90R) an der Windenplatte, Faden durch das Rohr nach oben zur Seilrolle und zum Haken.",
    ],
    "Kettenkarussell": [
        "Sockel und Anlaufscheibe auf die Anlage, Messingrohr 4 mm durchstecken. Mastfuss, Mastwaende und Schirm auf das Rohr kleben - das alles dreht sich mit.",
        "Dach und Behang auf den Schirm, Sitze (je 2 Lagen) mit duennem Draht oder schwarzem Faden (Ketten ca. 40 mm) in die Loecher am Schirmrand haengen.",
        "Unter der Anlage: MG996R (360 Grad) mit Zahnraedern 30:30; Rad auf dem Rohr festkleben. Rundlauf ohne Sitze pruefen, dann mit kettenkarussell_steuerung.py fahren.",
    ],
    "Leuchtturm": [
        "Turmflaechen (achteckig, nach oben verjuengt) um die drei Spanten kleben; Kanten mit Spachtel schliessen. Rote Baender sind als Flaeche graviert.",
        "Galerie, Gelaender und Laternensockel; den WS2812-Ring (8 LEDs, 32 mm) auf den Laternenboden kleben, Kabel durch die Spanten nach unten fuehren.",
        "Laternenfenster aus 1,5 mm (Fensterfolie innen), Laternendecke und Kuppel aufsetzen. Kennung in leuchtturm_steuerung.py waehlen (Drehfeuer, Blitz, Fl(2)).",
    ],
    "Ampelkreuzung": [
        "Fahrbahnplatten auslegen; die Markierungen (Leitlinie, Fussgaengerfurt, Haltelinie, Pfeile) sind als Flaeche graviert und werden weiss gestrichen.",
        "Gehwege aus Unterlage und Belag (2 Lagen) an die Ecken kleben; die Bordsteinkante liegt so 2 Lagen ueber der Fahrbahn.",
        "SMD-LEDs 0603 rot/gelb/gruen von hinten in die Ampelkoepfe, Rueckplatte darueber, Lackdraht am Mast entlang durch die Steckfuesse nach unten. Steuerung: ampel_steuerung.py.",
    ],
    "Schiebebuehne": [
        "Grubenboden (3 mm) zuerst: er traegt den Antrieb und wird von unten an die Anlagenplatte geschraubt (Ausschnitt so gross wie die Grube innen).",
        "Buehne: Kopftraeger und Haupttraeger unter den Belag leimen, Laufraeder (623ZZ) mit M3-Schrauben und Unterlegscheibe an die Kopftraeger, C-Gleis 24188 aufkleben.",
        "Mitnehmer von oben durch den Bodenschlitz in den Belag leimen; Riemenplatte von unten ankleben. Die Buehne muss ohne Riemen leicht von Gleis 1 bis Gleis 4 rollen.",
        "Motorplatte und Rollenwangen unter den Boden leimen, GT2-Riemen um Riemenscheibe und Umlenkrolle legen, mit der Riemenklemme (2 x M2) am Mitnehmer festklemmen und leicht spannen.",
        "Magnet 3 x 2 mm in die Riemenklemme, A3144 auf die Sensorkonsole unter Gleis 1 (1 mm Abstand). Mit schiebebuehne_steuerung.py --lernen die Gleise einmessen.",
    ],
    "Bahnuebergang": [
        "Strassenrampen bauen; die Oberkante muss genau auf Schienenhoehe liegen (BU['so'] am eigenen Gleis nachmessen, sonst Lagen unterlegen).",
        "Gleisfuellung zwischen und neben die Schienen kleben; die Mitte bleibt frei, damit der Schleifer die Punktkontakte erreicht. Mit einer Lok mit Schleifer probefahren, bevor geklebt wird.",
        "Schrankenbaum auf 1-mm-Messingdraht kleben, Draht im Antriebsgehaeuse frei drehbar. Baeume rot-weiss streifen (die Flaechengravur markiert die roten Felder).",
        "SG90 im Servohalter unter der Anlage; 0,8-mm-Federstahldraht durch ein Langloch in der Anlagenplatte zum Haken am kurzen Baumende fuehren. Servo zieht = Schranke oeffnet.",
        "SMD-LEDs 0603 (oben gelb, unten rot) von hinten in die Lichtzeichen kleben, Lackdraht durch die Kerbe der Rueckplatte am Mast entlang nach unten fuehren.",
    ],
    "Seilbahn": [
        "Stationen und Stuetzen zuerst komplett bauen und auf der Anlage ausrichten; erst dann das Seil spannen.",
        "Antrieb (MG996R 360 Grad) in der Bergstation: Servobruecke und Wangen sind aus 3 mm, Welle in den Kugellagern nicht verleimen.",
        "Seilspanner in der Talstation: Schlitten muss sich leicht verschieben lassen; Druckfeder erst nach dem Einlegen des Seils vorspannen.",
        "Gondeln zuletzt mit den Seilklemmen einhaengen; gleichmaessig verteilen.",
    ],
    "Riesenrad": [
        "A-Boecke (3 mm) senkrecht auf die Grundplatte leimen und 24 h trocknen lassen, bevor das Rad eingesetzt wird.",
        "Radkraenze und Speichen paarweise verleimen, Achse durchstecken, Gondeln pendelnd einhaengen (nicht kleben).",
        "Servo auf der Servoplatte festschrauben, Rad von Hand drehen und auf Unwucht pruefen.",
    ],
    "Drehscheibe_Ringlokschuppen": [
        "Grube und Koenigsstuhl zuerst; den Koenigszapfen (3 mm Achse) im 623ZZ-Lager pruefen, bevor die Buehne aufgesetzt wird.",
        "Buehne mit C-Gleis 24088 + 24071 belegen (siehe Abschnitt Drehscheibe), Feillehre zum Anpassen der Gleisenden nutzen.",
        "Antrieb 28BYJ-48 an der Motorplatte (3 mm) befestigen, Hall-Sensor A3144 so einbauen, dass der Magnet an der Buehne 1-2 mm daran vorbeilaeuft.",
        "Ringlokschuppen staendeweise bauen; Dachflaechen sind je Stand geteilt.",
    ],
    "Standseilbahn": [
        "Fahrbahnsegmente (3 mm) mit den Laschen verbinden, auf die Pfeiler setzen und die Neigung mit der Schablone pruefen.",
        "Messing-Vierkantschienen 2 x 2 mm in die Schwellenroste kleben (Sekundenkleber), Spur 12 mm mit Spurlehre halten.",
        "Abt'sche Ausweiche: Wagen mit Bordscheibe aussen laufen geradeaus, die anderen werden ueber die flachen Raeder umgeleitet. Vor dem Kleben beide Wagen von Hand durchschieben.",
        "Antrieb MG996R in der Bergstation, Spannschlitten in der Talstation; Endschalter erst ganz zum Schluss justieren.",
    ],
    "Bogenviadukt": [
        "Erst das Gelaende: die Fuesse der Pfeiler stehen auf unterschiedlichen Hoehen (Talprofil). Fuesse auf das Gelaende kleben, Abstand mit der Fahrbahnplatte pruefen.",
        "Pfeiler als Kasten: Stirn aussen/innen, beide Seiten (leicht schraeg, Anlauf), Schott in der Mitte.",
        "Je Feld die beiden Stirnwaende auf die Pfeilerkoepfe setzen, Leibung von unten einbiegen (Finnkarton: Rillen nach innen, oder ohne Schnitte vorbiegen).",
        "Fahrbahnplatten (3 mm) auflegen, Hoehe mit Wasserwaage kontrollieren, dann Gesims und Bruestungen.",
        "Gleis: C-Gleis R9 (24912) oder Flexgleis; Bogenzahl und Radius in VG einstellbar.",
        "Bemalen: Beton grau-beige (Vallejo 70.884 Stone Grey + etwas Ocker), Betonierfugen mit stark verduenntem Dunkelgrau, Kalkfahnen unter dem Gesims hell.",
    ],
    "Windmuehle": ["Fluegelwelle nicht verleimen, nur die Fluegel auf der Welle; die Kappe ist drehbar aufgesetzt."],
    "Windrad": ["Rotorwelle und Gondel-Drehzapfen nur stecken, nicht kleben, damit Rotor und Gondel frei drehen."],
    "Wassermuehle": ["Wasserrad auf der Welle verleimen, die Welle in den Lagerboecken frei laufen lassen."],
    "Zeche": ["Seilscheiben auf ihren Achsen frei drehbar lassen; Foerderseil aus Zwirn zum Schluss."],
    "Schrankenposten": ["Schrankenbaeume mit 1-mm-Draht drehbar lagern; Gegengewicht so ankleben, dass der Baum leicht offen steht."],
    "Hafen": [
        "Hafenkran = Portaldrehkran auf der Kaimauer: Kranschienen parallel auf die Kaiabdeckung, Fahrwerk (28BYJ-48, GT2-Riemen in Omega-Schlaufe, Riemen an beiden Bahnenden gespannt), Portalrahmen, Kasten mit SG90-Drehantrieb, Drehbuehne, Kranhaus mit Winde (FS90R) und Ausleger wie beim Portaldrehkran.",
        "Lasthebemagnet: Elektro-Haftmagnet 20 x 15 mm (5 V) in die Ringe kleben, Deckel drauf, die zwei Adern durch die Deckelloecher zum Haken. Als Hubseil zwei verdrillte Kupferlackdraehte 0,1 mm (fuehren zugleich den Strom).",
        "Steuerung: kranfahrt_steuerung.py --modell hafenkran (Fahren, Drehen, Heben, Magnet, Adressen ab 293). Stromzufuehrung zum fahrenden Kran als Litzenschlaufe.",
    ],
    "Bekohlung": [
        "Bekohlungskran: Kransockel (zwei Rahmen, Kastenboden, Deck) neben den Bansen, im Kasten SG90 mit Zahnraedern 24:24 auf das 4-mm-Messingrohr; oben Drehbuehne, Kranhaus mit Winde (FS90R) und Ausleger.",
        "Greifer: Schalen an das Joch, Elektro-Haftmagnet 20 x 15 mm (5 V) in die Ringe zwischen den Schalen; Hubseil aus zwei verdrillten Kupferlackdraehten 0,1 mm (Strom fuer den Magneten).",
        "Kohlenkuebel: Kasten kleben, M4-Unterlegscheibe in die Mitte der Kohle (Markierung) - daran haelt der Greifermagnet. Kohle aus feinem Grus aufkleben, Scheibe frei lassen.",
        "Steuerung: kranfahrt_steuerung.py --modell bekohlung (Drehen, Heben, Magnet, Adressen ab 300).",
    ],
    "Portalkran": [
        "Kranschienen im Abstand 230 mm aussen neben zwei Gleisen (77,5 mm), Riemenhalter und Sensorblock an den Bahnenden stapeln.",
        "Fahrwerk wie beim Portaldrehkran (28BYJ-48, GT2-Omega-Antrieb auf Seite A, Laufraeder 623ZZ), darauf die zwei A-Stuetzen (3 mm) auf die Fussplatten.",
        "Bruecke: zwei Blechtraeger oben auf die Stuetzen, Katzschienen, Endplatten, Querverbaende; Riemenhalter der Katze auf die Endplatten.",
        "Katze: eigenes Fahrwerk auf den Katzschienen, Deck darauf, Windensockel mit FS90R und Seiltrommel, Windenhaus ueberstuelpen. Hubseil (zwei verdrillte Kupferlackdraehte 0,1 mm) durch das Loch im Deck zum Lasthebemagneten (20 x 15 mm, 5 V).",
        "Der Magnet haelt die Container (M4-Scheibe auf dem Dach, wie bei der Containerbruecke). Kranfuehrerhaus unter Traeger 1 neben Stuetze 1.",
        "Steuerung: kranfahrt_steuerung.py --modell portalkran (Fahren, Katze, Heben, Magnet, Adressen ab 286). Litze zur Katze in Schlaufen ueber die Bruecke.",
    ],
    "Karussell": ["Drehteller und Achse nur stecken; Antrieb (falls eingebaut) vor dem Dach testen."],
    "Strassenlampen": [
        "Je Lampe: Rueckwand (mit Kabelkanal) - LED-Lage(n) - Front. SMD-LED (0603 oder 0402, am besten fertig mit Kupferlackdraht) in die Tasche der LED-Lage legen, Draehte durch den Kanal nach unten fuehren.",
        "Lagen mit wenig Weissleim deckungsgleich aufeinanderkleben (Zahnstocher als Ausrichtstift durch die Fuss-Bohrung).",
        "Kandelaber: hinter die Fensteroeffnungen der Front ein Stueck Klarsichtfolie kleben.",
        "Vorwiderstand: an 12 V etwa 1 kOhm, an 5 V etwa 330 Ohm je LED (warmweiss).",
        "Aus 1,5 mm Sperrholz schneiden: die schlanken Masten brechen in Karton leicht.",
    ],
    "Bootshaus_Steg": [
        "Boote: die Rumpflagen von unten nach oben stapeln (Lage 1 ist der volle Boden), Duchten und Heckbank einkleben, Dollen auf den Bordrand.",
        "Riemen bzw. Paddel lose ins Boot legen. Boote innen holzfarben, aussen weiss oder dunkelgruen streichen.",
    ],
    "Weichenantrieb_SG90": ["Servohalter (3 mm) unter die Anlagenplatte schrauben, Stelldraht 0,8 mm Federstahl."],
    "TiRail_Servohalter_SG90": ["Servohalter (3 mm) unter die Anlagenplatte schrauben, Stelldraht 0,8 mm Federstahl."],
}

ALLGEMEIN = """\
## Allgemeine Bauhinweise

- **Erst trocken stecken, dann leimen.** Alle Zinken und Zapfen passen ohne Gewalt. Klemmt etwas, die Kante mit feinem Schleifpapier (240er) nachschleifen.
- **Leim:** Weissleim (Holzleim express) duenn mit Zahnstocher auftragen. Fuer Messing und Metall Sekundenkleber, fuer Klarsichtfolie Bastelkleber, der nicht ausblueht (z. B. UHU Por oder Kontaktkleber fuer Folie).
- **Brandkanten:** bei Sperrholz und Finnkarton mit 400er Schleifpapier leicht abziehen, sonst schlagen sie durch die Farbe.
- **Reihenfolge:** Grundplatte - Waende - Innenteile - Dach - Fenster/Tueren - Anbauten - Mechanik. Bemalen am besten **vor** dem Zusammenbau, solange die Teile flach sind (siehe Bemalhinweise).
- **Gravur:** blau = Liniengravur (Ziegel, Fugen), gruen = Flaechengravur (Fachwerkbalken), rot = Schnitt.
- **Material:** Teile mit Hinweis *3 mm* liegen auf den Platten `_Sperrholz_3mm`. Bei 1,5 mm Finnkarton gehoeren die Teile auf `_Sperrholz_1.5mm` aus Sperrholz geschnitten (duenne Masten, Gelaender, Fachwerk-Gitter, Treppen, Fahrbahnen, Speichen).

"""


def gruppe(name):
    s = name.split(" - ")[-1]
    for nr, (_, _, keys) in enumerate(PHASEN):
        for k in keys:
            if re.match(rf"{k}\b", s) or s.startswith(k):
                return nr
    return len(PHASEN)


def kurz(name):
    s = re.sub(r"\s+\d+(\.\d+)?\b", "", name)
    return s


def anleitung(modell):
    with contextlib.redirect_stdout(io.StringIO()):
        teile = M.aufbauen(modell)
    kauf = [t for t in teile if getattr(t, "nur3d", False)]
    teile = [t for t in teile if not getattr(t, "nur3d", False)]
    z: list = [f"## {modell.replace('_', ' ')}", ""]
    KW = ("Kugellager", "MG996R", "SG90", "Servo", "Schrittmotor", "28BYJ", "ULN2003", "Hallsensor",
          "Endschalter", "Druckfeder", "Raendelmutter", "Magnet")
    kn = sorted({k for t in kauf for k in KW if k in t.name})
    z.append(f"{len(teile)} Laserteile." + (f" Kaufteile (siehe Stueckliste/3D-Ansicht): {', '.join(kn)}." if kn else ""))
    drei = sorted({kurz(t.name) for t in teile if h0lib.ist_3mm(t)})
    sh = sorted({kurz(t.name) for t in teile if h0lib.ist_sperrholz(t) and not h0lib.ist_3mm(t)})
    if drei:
        z.append(f"\n**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): {', '.join(drei[:12])}{' ...' if len(drei) > 12 else ''}.")
    if sh:
        z.append(f"\n**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): {', '.join(sh[:12])}{' ...' if len(sh) > 12 else ''}.")
    if any(t.name.endswith("Bodenplatte") and len(t.holes) and h0lib.LICHT["an"] for t in teile):
        z.append("\n**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).")
    z.append("\n### Bauschritte\n")
    from collections import Counter
    haupt = Counter(t.name.split(" - ")[0] for t in teile if " - " in t.name).most_common(1)
    haupt = haupt[0][0] + " - " if haupt else None
    schritte = {}
    for t in teile:
        schritte.setdefault(gruppe(t.name), []).append(t)
    n = 0
    for nr in sorted(schritte):
        titel, text = (PHASEN[nr][0], PHASEN[nr][1]) if nr < len(PHASEN) else ("Zubehoer", "Restliche Teile anbauen.")
        namen = []
        for t in schritte[nr]:
            k = kurz(t.name[len(haupt):] if haupt and t.name.startswith(haupt) else t.name)
            if k not in namen:
                namen.append(k)
        n += 1
        liste = ", ".join(namen[:10]) + (f" und {len(namen) - 10} weitere" if len(namen) > 10 else "")
        z.append(f"{n}. **{titel}:** {text}  \n   Teile: {liste}.")
    if modell in FUNKTION:
        z.append("\n### Funktionshinweise\n")
        z += [f"- {s}" for s in FUNKTION[modell]]
    z.append("")
    return "\n".join(z)


BELEUCHTUNG = """\
## Beleuchtung der Gebaeude

- Jede Gebaeude-Bodenplatte hat Bohrungen fuer **3-mm-LEDs** (Raster etwa 60 mm, 12 mm Abstand zum Rand). Die LED wird von unten durchgesteckt und mit einem Tropfen Heisskleber gesichert; 5-mm-LEDs passen nach Aufbohren.
- Farbe: **warmweiss** fuer Wohnhaeuser und Bahnhof, **kaltweiss** fuer Hallen und Werkstaetten, einzelne gelbe/orange LEDs fuer Gasthaus-Stimmung.
- Versorgung: eigene Gleichspannung (z. B. 12 V Netzteil), **nicht** die Gleisspannung. Je LED ein Vorwiderstand: 12 V -> 470 Ohm (heller) bis 1 kOhm (gedaempft); 5 V -> 150-330 Ohm. Mehrere LEDs parallel, jede mit eigenem Widerstand.
- Damit das Licht nicht durch die Waende scheint: **Innenseiten schwarz**, danach weiss oder hellgrau streichen (reflektiert). Bei Finnkarton ist das Schwarz Pflicht.
- Bodenbeleuchtung erhellt vor allem das Erdgeschoss. Fuer Obergeschosse eine LED an die Zwischendecke kleben oder einen Lichtschacht aus Karton einbauen. Fenster mit Transparentpapier hinterlegen, das streut das Licht und verbirgt die LED.
- Die Ausnahmen ohne Bohrungen: Sockel, Schornsteine, Pfeiler, Tunnel und Fundamente.

"""

BEMALEN = """\
## Bemalhinweise

### Vorbereitung

- **Finnkarton:** saugt stark und quillt. Zuerst **grundieren**: Acryl-Sprühgrundierung (grau oder weiss, z. B. Vallejo Surface Primer, Revell Spray Primer) duenn aus 25 cm Abstand, oder Schellack bzw. 1:1 mit Wasser verduennter Weissleim mit dem Pinsel. Kanten besonders gruendlich, dort zieht der Karton am meisten.
- **Sperrholz:** leicht anschleifen, Brandkanten abziehen. Fuer Holzoptik reicht Beize oder verduennte Acrylfarbe als Lasur; fuer deckende Farbe grundieren.
- Moeglichst **vor dem Zusammenbau** und flach liegend malen; Leimflaechen (Zinken, Zapfen, Klebeflaechen) farbfrei halten.
- Gegen Verziehen: duenne Teile beidseitig grundieren und unter einem Buch trocknen lassen.

### Farben

Wasserbasierte Acrylfarben: Vallejo Model Color / Model Air, Revell Aqua Color, Tamiya Acryl, AK Interactive. Matt verwenden, glaenzende Stellen ganz zum Schluss mit Mattlack abdecken.

| Oberflaeche | Grundfarbe | Akzent / Trick |
|---|---|---|
| Klinker, Ziegel | Rotbraun (Vallejo 70.982 Cavalry Brown, Revell 36137) | duennes Hellgrau ueber die Flaeche wischen, sofort abziehen: Fugen bleiben hell |
| Putz | Sandbeige, Hellgrau, Ocker, Altweiss | mit verduenntem Dunkelgrau von oben nach unten "Regenspuren" ziehen |
| Naturstein | Mittelgrau, Graubraun | einzelne Steine in leicht anderen Toenen, trocken mit Hellgrau buersten |
| Fachwerk-Balken | Dunkelbraun bis Schwarzbraun, Ochsenblutrot | Gefache hell (Altweiss, Ocker), Balken zuletzt mit feinem Pinsel nachziehen |
| Dachziegel | Ziegelrot, Braunrot; Biberschwanz auch dunkelbraun | einzelne Ziegel dunkler, Moos mit gruenem Pigment an der Traufe |
| Schiefer | Anthrazit, Blaugrau | trocken mit Grau buersten |
| Holz (Bretter, Bohlen) | Holzbraun, verwittert Silbergrau | Lasur statt deckender Farbe, Maserung bleibt sichtbar |
| Blech, Trapezblech | Grau, Silber, Wellblech auch Rostbraun | Rost mit Orange/Braun-Pigment an Kanten und Schrauben |
| Beton | Hellgrau mit etwas Ocker | Schalungsfugen mit verduenntem Dunkelgrau betonen |
| Fensterrahmen | Weiss, Dunkelgruen, Dunkelbraun | Glas: Klarsichtfolie, fuer Industriefenster leicht milchig |
| Tueren, Tore | Holzbraun, Dunkelgruen, Bahn-Rotbraun (RAL 8012) | Beschlaege mit Silber tupfen |

### Altern (Weathering)

- **Washing:** stark verduennte braun-schwarze Farbe in Fugen und Ecken laufen lassen, Ueberschuss abtupfen.
- **Trockenmalen (Drybrush):** fast trockener Pinsel mit heller Farbe ueber Kanten und Gravuren, das hebt Ziegel und Bretter hervor.
- **Pigmente:** Rost, Russ (Schornsteine, Lokschuppen, Bekohlung), Staub an der Wandunterkante.
- Weniger ist mehr: in H0 wirken kraeftige Farben schnell spielzeughaft, Farbtoene lieber etwas heller und grauer mischen ("Massstabsfarbe").

### Innenseiten

Bei beleuchteten Gebaeuden alle Innenseiten erst schwarz, dann weiss oder hellgrau streichen, damit kein Licht durch Karton oder Sperrholz scheint.

"""


def main():
    teile = ["# TiH0 - Bauanleitungen und Bemalhinweise", "",
             "Automatisch aus den Modelldaten erzeugt (werkzeuge/bauanleitung.py). "
             "Die 3D-Ansichten im Ordner jedes Modells zeigen den fertigen Zusammenbau.", "",
             ALLGEMEIN, BELEUCHTUNG, BEMALEN, "# Modelle", ""]
    for m in M.MODELLE:
        teile.append(anleitung(m))
    ziel = os.path.join(REPO, "docs", "Bauanleitungen.md")
    open(ziel, "w").write("\n".join(teile))
    print("geschrieben:", ziel)
    if shutil.which("pandoc") and shutil.which("wkhtmltopdf"):
        html = ziel[:-3] + ".html"
        css = ("<style>body{font-family:DejaVu Sans,sans-serif;font-size:10.5pt;max-width:180mm;margin:auto}"
               "table{border-collapse:collapse}td,th{border:1px solid #999;padding:3px 6px;font-size:9.5pt}"
               "h2{border-bottom:1px solid #888;margin-top:1.4em;page-break-after:avoid}code{font-size:9pt}</style>")
        subprocess.run(["pandoc", ziel, "-s", "--metadata", "title=TiH0 Bauanleitungen", "-o", html], check=True)
        s = open(html).read().replace("</head>", css + "</head>")
        open(html, "w").write(s)
        subprocess.run(["wkhtmltopdf", "-q", html, ziel[:-3] + ".pdf"], check=False)
        os.remove(html)
        print("geschrieben:", ziel[:-3] + ".pdf")


if __name__ == "__main__":
    main()
