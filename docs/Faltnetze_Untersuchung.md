# Karton-Faltnetze: Untersuchung

Material 1.5 mm, Arbeitsflaeche 400 x 380 mm (Wabentisch des AlgoLaser DIY KIT MK2; mit Erweiterung 400 x 880 mm).
Erzeugt mit `werkzeuge/faltnetz_untersuchung.py`.

## Ergebnis in Kuerze

- 120 Modelle, 5809 Laserteile, davon 2668 ebene Platten als Kandidaten.
- Ohne Groessengrenze haengen 1673 Platten in 350 Netzen zusammen (63 % der Kandidaten).
- Auf 400 x 380 mm: 368 Netze mit 1584 Platten (grosse Netze werden an Faltkanten geteilt, dort Klebelaschen).

- Ungeteilt auf 400 x 380 mm: 61 Modelle; groessere Platte noetig: 42 Modelle.
- Groesstes Netz insgesamt: 1477 mm lang (Bogenviadukt).

## Je Modell

| Modell | Teile | Platten | in Netzen | Netze ungeteilt | groesstes Netz (mm) | noetige Platte | Netze auf 400x380 (Platten darin) | Laschen | Einzelteile |
|---|---:|---:|---:|---:|---|---|---:|---:|---:|
| Bogenviadukt | 110 | 86 | 60 | 12 | 1477 x 103 | 1500 x 150 | 8 (32) | 8 | 78 |
| Drehscheibe_Ringlokschuppen | 69 | 45 | 33 | 5 | 1317 x 80 | 1350 x 100 | 7 (31) | 13 | 38 |
| Schloss | 112 | 43 | 43 | 9 | 1073 x 530 | 1100 x 550 | 10 (40) | 24 | 72 |
| Haeuserzeile | 120 | 35 | 34 | 4 | 1049 x 533 | 1050 x 550 | 9 (33) | 22 | 87 |
| Schiebebuehne | 30 | 17 | 15 | 3 | 952 x 11 | 1000 x 50 | 2 (10) | 6 | 20 |
| Hochhaus | 59 | 11 | 11 | 2 | 877 x 677 | 900 x 700 | 1 (5) | 4 | 54 |
| Steinbruch | 46 | 26 | 18 | 3 | 874 x 314 | 900 x 350 | 3 (17) | 15 | 29 |
| Kirche | 42 | 23 | 23 | 5 | 820 x 413 | 850 x 450 | 6 (21) | 11 | 21 |
| Lokschuppen | 21 | 6 | 4 | 1 | 820 x 97 | 400 x 880 (Erweiterung) | 0 (0) | 0 | 21 |
| Lokschuppen_Tore | 30 | 6 | 4 | 1 | 820 x 97 | 400 x 880 (Erweiterung) | 0 (0) | 0 | 30 |
| Reihenhauszeile | 64 | 32 | 28 | 1 | 785 x 611 | 800 x 650 | 3 (26) | 23 | 38 |
| Gueterschuppen | 62 | 32 | 21 | 2 | 744 x 670 | 750 x 700 | 3 (20) | 10 | 42 |
| Kraftwerk | 62 | 24 | 21 | 4 | 708 x 345 | 400 x 880 (Erweiterung) | 5 (21) | 14 | 41 |
| Brauerei | 87 | 27 | 25 | 5 | 682 x 468 | 500 x 700 | 7 (24) | 15 | 63 |
| Winzerhaus | 69 | 38 | 32 | 6 | 677 x 474 | 500 x 700 | 7 (31) | 27 | 38 |
| Plattenbau | 119 | 47 | 46 | 21 | 624 x 559 | 650 x 600 | 22 (44) | 2 | 75 |
| Eckhaus_Gruenderzeit | 71 | 14 | 13 | 3 | 601 x 362 | 400 x 880 (Erweiterung) | 4 (13) | 8 | 58 |
| Standseilbahn | 97 | 61 | 18 | 3 | 591 x 560 | 600 x 600 | 4 (17) | 16 | 80 |
| Rathaus | 55 | 18 | 18 | 5 | 578 x 345 | 400 x 880 (Erweiterung) | 5 (16) | 5 | 39 |
| Schule_Post_Polizei | 96 | 30 | 30 | 8 | 576 x 322 | 400 x 880 (Erweiterung) | 8 (28) | 13 | 68 |
| Feuerwehr | 42 | 16 | 16 | 3 | 574 x 293 | 400 x 880 (Erweiterung) | 4 (16) | 10 | 26 |
| Hotel | 77 | 8 | 7 | 2 | 566 x 490 | 500 x 700 | 3 (7) | 5 | 70 |
| Kino | 31 | 17 | 12 | 2 | 557 x 509 | 600 x 550 | 3 (11) | 3 | 20 |
| Stahlwerk_Hochofen | 67 | 23 | 18 | 4 | 508 x 322 | 400 x 880 (Erweiterung) | 4 (15) | 5 | 52 |
| Supermarkt | 28 | 11 | 8 | 2 | 491 x 356 | 400 x 880 (Erweiterung) | 2 (6) | 0 | 22 |
| Parkhaus | 61 | 29 | 25 | 5 | 491 x 307 | 400 x 880 (Erweiterung) | 5 (24) | 17 | 37 |
| Autowerkstatt_Garagen | 37 | 19 | 15 | 2 | 489 x 230 | 400 x 880 (Erweiterung) | 3 (15) | 11 | 22 |
| Schwarzwaldhof | 46 | 19 | 18 | 4 | 485 x 287 | 400 x 880 (Erweiterung) | 4 (17) | 6 | 29 |
| Lokleitung_Bw | 53 | 14 | 13 | 2 | 477 x 463 | 500 x 700 | 3 (12) | 7 | 41 |
| Werkhalle_Blech | 23 | 7 | 5 | 1 | 474 x 299 | 400 x 880 (Erweiterung) | 1 (4) | 2 | 19 |
| Werkhalle_Klinker | 23 | 7 | 5 | 1 | 474 x 299 | 400 x 880 (Erweiterung) | 1 (4) | 2 | 19 |
| Kesselhaus_Schornstein | 31 | 11 | 9 | 2 | 464 x 368 | 400 x 880 (Erweiterung) | 2 (8) | 3 | 23 |
| Bauernhof_Nebengebaeude | 55 | 35 | 31 | 8 | 460 x 253 | 400 x 880 (Erweiterung) | 8 (31) | 20 | 24 |
| Baeckerei | 35 | 19 | 18 | 3 | 455 x 270 | 400 x 880 (Erweiterung) | 4 (17) | 8 | 18 |
| Saegewerk | 59 | 30 | 16 | 2 | 455 x 276 | 400 x 880 (Erweiterung) | 3 (16) | 8 | 43 |
| Bahnhof | 73 | 23 | 19 | 4 | 455 x 401 | 500 x 700 | 5 (19) | 8 | 54 |
| Zeche | 46 | 18 | 14 | 3 | 450 x 333 | 400 x 880 (Erweiterung) | 3 (14) | 7 | 32 |
| Ziegelei | 21 | 18 | 16 | 4 | 449 x 184 | 400 x 880 (Erweiterung) | 4 (14) | 5 | 7 |
| Gasthaus | 56 | 14 | 7 | 2 | 437 x 276 | 400 x 880 (Erweiterung) | 2 (7) | 4 | 49 |
| Silo_Verladebruecke | 40 | 22 | 22 | 4 | 417 x 371 | 400 x 880 (Erweiterung) | 4 (21) | 23 | 19 |
| Stadthaus | 46 | 7 | 7 | 2 | 414 x 375 | 400 x 880 (Erweiterung) | 2 (6) | 2 | 40 |
| Wassermuehle | 62 | 10 | 10 | 2 | 391 x 253 | 400 x 880 (Erweiterung) | 2 (10) | 4 | 52 |
| Fussgaengerueberfuehrung | 95 | 87 | 15 | 1 | 386 x 119 | 400 x 380 | 1 (15) | 6 | 80 |
| Seilbahn | 208 | 45 | 28 | 6 | 375 x 276 | 400 x 380 | 6 (28) | 22 | 180 |
| Fachwerkhaus | 28 | 7 | 7 | 2 | 374 x 230 | 400 x 380 | 2 (7) | 4 | 21 |
| Bootshaus_Steg | 48 | 9 | 9 | 3 | 371 x 69 | 400 x 380 | 3 (9) | 1 | 39 |
| Burgruine | 34 | 20 | 10 | 3 | 371 x 230 | 400 x 380 | 4 (10) | 3 | 24 |
| Tunnelportal_2gleisig | 9 | 4 | 3 | 1 | 352 x 117 | 400 x 380 | 1 (3) | 0 | 6 |
| Laeden | 57 | 24 | 21 | 6 | 345 x 241 | 400 x 380 | 6 (21) | 12 | 36 |
| Haltepunkt | 32 | 15 | 10 | 2 | 339 x 52 | 400 x 380 | 2 (10) | 4 | 22 |
| Umspannwerk | 79 | 52 | 38 | 8 | 332 x 222 | 400 x 380 | 8 (38) | 19 | 41 |
| Klappbruecke | 34 | 25 | 21 | 5 | 329 x 136 | 400 x 380 | 5 (21) | 8 | 13 |
| Einfamilienhaus | 28 | 7 | 7 | 2 | 325 x 225 | 400 x 380 | 2 (7) | 4 | 21 |
| Portalkran | 19 | 18 | 16 | 3 | 322 x 84 | 400 x 380 | 3 (16) | 15 | 3 |
| TiRail_Pi_Gehaeuse | 15 | 6 | 5 | 1 | 314 x 138 | 400 x 380 | 1 (5) | 2 | 10 |
| Freibad | 65 | 43 | 21 | 4 | 310 x 308 | 400 x 380 | 4 (21) | 19 | 44 |
| TiRail_Stellpult | 6 | 4 | 3 | 1 | 300 x 280 | 400 x 380 | 1 (3) | 0 | 3 |
| Bahnmeisterei | 40 | 21 | 17 | 4 | 288 x 170 | 400 x 380 | 4 (17) | 12 | 23 |
| Wasserturm | 33 | 14 | 10 | 2 | 279 x 236 | 400 x 380 | 2 (10) | 8 | 23 |
| Kapelle_Wegkreuz_Bildstock | 30 | 22 | 16 | 4 | 278 x 172 | 400 x 380 | 4 (16) | 9 | 14 |
| Tunnelportal_1gleisig | 9 | 4 | 3 | 1 | 274 x 112 | 400 x 380 | 1 (3) | 0 | 6 |
| Signalbruecke | 16 | 11 | 11 | 3 | 272 x 42 | 400 x 380 | 3 (11) | 2 | 5 |
| Tankstelle | 42 | 28 | 14 | 3 | 264 x 131 | 400 x 380 | 3 (14) | 8 | 28 |
| Natursteinviadukt | 10 | 5 | 3 | 1 | 253 x 78 | 400 x 380 | 1 (3) | 0 | 7 |
| Klaeranlage | 56 | 37 | 24 | 4 | 253 x 184 | 400 x 380 | 4 (24) | 18 | 32 |
| Stellwerk | 23 | 7 | 7 | 2 | 248 x 246 | 400 x 380 | 2 (7) | 4 | 16 |
| Sportplatz | 59 | 36 | 19 | 3 | 246 x 166 | 400 x 380 | 3 (19) | 4 | 40 |
| Besandungsanlage | 28 | 24 | 16 | 3 | 237 x 126 | 400 x 380 | 3 (16) | 12 | 12 |
| Kieswerk | 84 | 37 | 20 | 3 | 237 x 147 | 400 x 380 | 3 (20) | 17 | 64 |
| Brueckenstellwerk | 73 | 21 | 16 | 2 | 234 x 120 | 400 x 380 | 2 (16) | 12 | 57 |
| CarSystem_Fahrzeuge | 44 | 16 | 14 | 2 | 233 x 108 | 400 x 380 | 2 (14) | 9 | 30 |
| Containerbruecke | 106 | 82 | 19 | 4 | 232 x 228 | 400 x 380 | 4 (19) | 11 | 87 |
| Laderampe | 19 | 15 | 7 | 1 | 232 x 146 | 400 x 380 | 1 (7) | 2 | 12 |
| Campingplatz | 66 | 42 | 38 | 12 | 232 x 138 | 400 x 380 | 12 (38) | 11 | 28 |
| Fernsehturm | 39 | 14 | 9 | 2 | 230 x 184 | 400 x 380 | 2 (9) | 5 | 30 |
| Leuchtturm | 60 | 50 | 29 | 5 | 219 x 138 | 400 x 380 | 5 (29) | 5 | 31 |
| Achterbahn | 122 | 60 | 21 | 5 | 216 x 40 | 400 x 380 | 5 (21) | 1 | 101 |
| Bahnsteige | 76 | 36 | 20 | 4 | 206 x 63 | 400 x 380 | 4 (20) | 0 | 56 |
| Bruecke_gerade | 19 | 17 | 8 | 2 | 204 x 74 | 400 x 380 | 2 (8) | 2 | 11 |
| Flussbruecke_Fachwerk | 22 | 20 | 8 | 2 | 204 x 74 | 400 x 380 | 2 (8) | 2 | 14 |
| Bruecke_Kurve_R2 | 19 | 19 | 8 | 2 | 203 x 74 | 400 x 380 | 2 (8) | 2 | 11 |
| Container | 36 | 36 | 36 | 6 | 203 x 118 | 400 x 380 | 6 (36) | 42 | 0 |
| Wasserkran_Schlackegrube | 15 | 12 | 5 | 1 | 192 x 37 | 400 x 380 | 1 (5) | 4 | 10 |
| Schrankenposten | 27 | 7 | 7 | 2 | 186 x 126 | 400 x 380 | 2 (7) | 4 | 20 |
| Windrad | 18 | 12 | 10 | 2 | 184 x 154 | 400 x 380 | 2 (10) | 8 | 8 |
| Hochsitz_Jagdhuette | 27 | 14 | 14 | 3 | 170 x 116 | 400 x 380 | 3 (14) | 10 | 13 |
| Windmuehle | 33 | 20 | 7 | 2 | 165 x 74 | 400 x 380 | 2 (7) | 0 | 26 |
| Masten_Trafoturm | 28 | 12 | 9 | 2 | 164 x 157 | 400 x 380 | 2 (9) | 5 | 19 |
| Karussell | 66 | 53 | 16 | 2 | 156 x 155 | 400 x 380 | 2 (16) | 1 | 50 |
| Schaufelradbagger | 138 | 66 | 28 | 6 | 147 x 111 | 400 x 380 | 6 (28) | 11 | 110 |
| Bushaltestelle | 19 | 10 | 6 | 1 | 142 x 63 | 400 x 380 | 1 (6) | 1 | 13 |
| Kiosk | 36 | 20 | 18 | 2 | 134 x 107 | 400 x 380 | 2 (18) | 2 | 18 |
| Tanklager | 40 | 18 | 14 | 4 | 131 x 120 | 400 x 380 | 2 (10) | 7 | 30 |
| CarSystem_Ladestation | 26 | 21 | 8 | 2 | 123 x 97 | 400 x 380 | 2 (8) | 7 | 18 |
| Gleiswaage | 14 | 9 | 7 | 2 | 122 x 97 | 400 x 380 | 2 (7) | 4 | 7 |
| Kettenkarussell | 73 | 32 | 28 | 5 | 120 x 119 | 400 x 380 | 5 (28) | 6 | 45 |
| Brueckenkran | 110 | 83 | 13 | 4 | 116 x 97 | 400 x 380 | 4 (13) | 5 | 97 |
| Portaldrehkran | 59 | 39 | 6 | 1 | 116 x 97 | 400 x 380 | 1 (6) | 5 | 53 |
| Spielplatz_Schrebergarten | 42 | 11 | 7 | 2 | 102 x 79 | 400 x 380 | 2 (7) | 4 | 35 |
| Drehkran | 33 | 15 | 11 | 2 | 92 x 67 | 400 x 380 | 2 (11) | 8 | 22 |
| Bahnuebergang | 47 | 42 | 26 | 5 | 85 x 76 | 400 x 380 | 5 (26) | 11 | 21 |
| Hafen | 99 | 10 | 7 | 1 | 68 x 65 | 400 x 380 | 1 (7) | 6 | 92 |
| Bekohlung | 23 | 14 | 11 | 2 | 61 x 56 | 400 x 380 | 2 (11) | 5 | 12 |
| Baeume | 18 | 0 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 18 |
| Bahnsteige_Kurve | 16 | 2 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 16 |
| Ampelkreuzung | 25 | 21 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 25 |
| CarSystem_Fahrbahn | 8 | 8 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 8 |
| CarSystem_PKW | 51 | 12 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 51 |
| Prellboecke_Gleissperren | 28 | 12 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 28 |
| Oberleitung | 20 | 3 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 20 |
| Gasometer | 18 | 11 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 18 |
| Kuehlturm | 33 | 1 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 33 |
| Felswaende_Stuetzmauern | 22 | 18 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 22 |
| Zaeune_Gelaender | 13 | 13 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 13 |
| Baeume_Hecken_Straeucher | 32 | 4 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 32 |
| TiRail_Servohalter_SG90 | 33 | 0 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 33 |
| Weichenantrieb_SG90 | 4 | 0 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 4 |
| Signale_SMD | 44 | 0 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 44 |
| Riesenrad | 96 | 5 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 96 |
| Strassenlampen | 54 | 0 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 54 |

## Erlaeuterung

- *Platten*: ebene Teile, die gefaltet werden koennen (ohne Zahnraeder, Achsen, Fensterrahmen, Tueren, Schilder, Biegeteile, 3-mm-Tragteile).
- *Einzelteile*: alles, was weiterhin einzeln geschnitten wird (Rahmen, Kleinteile, Teile ohne gemeinsame Kante).
- Daecher mit Ueberstand haengen nicht an den Waenden (die Kanten treffen sich nicht); sie bilden eigene Netze (beide Dachflaechen am First gefaltet).
- *noetige Platte*: kleinstes uebliches Format, auf das das groesste ungeteilte Netz passt (10 mm Rand).
- Auf der Laserflaeche teilt der Generator zu grosse Netze an Faltkanten; die getrennten Kanten bekommen Klebelaschen.
  Platten, die so in kein Netz mehr passen, werden einzeln geschnitten (stumpf gestossen und verklebt).
