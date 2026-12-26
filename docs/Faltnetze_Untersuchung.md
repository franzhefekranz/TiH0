# Karton-Faltnetze: Untersuchung

Material 1.5 mm, Arbeitsflaeche 400 x 435 mm (AlgoLaser DIY KIT MK2; mit Erweiterung 400 x 880 mm).
Erzeugt mit `werkzeuge/faltnetz_untersuchung.py`.

## Ergebnis in Kuerze

- 84 Modelle, 3850 Laserteile, davon 1585 ebene Platten als Kandidaten.
- Ohne Groessengrenze haengen 1051 Platten in 215 Netzen zusammen (66 % der Kandidaten).
- Auf 400 x 435 mm: 237 Netze mit 1017 Platten (grosse Netze werden an Faltkanten geteilt, dort Klebelaschen).

- Ungeteilt auf 400 x 435 mm: 42 Modelle; groessere Platte noetig: 28 Modelle.
- Groesstes Netz insgesamt: 1477 mm lang (Bogenviadukt).

## Je Modell

| Modell | Teile | Platten | in Netzen | Netze ungeteilt | groesstes Netz (mm) | noetige Platte | Netze auf 400x435 (Platten darin) | Laschen | Einzelteile |
|---|---:|---:|---:|---:|---|---|---:|---:|---:|
| Bogenviadukt | 110 | 86 | 60 | 12 | 1477 x 103 | 1500 x 150 | 20 (56) | 17 | 54 |
| Drehscheibe_Ringlokschuppen | 69 | 45 | 33 | 5 | 1317 x 80 | 1350 x 100 | 7 (31) | 13 | 38 |
| Schloss | 112 | 43 | 43 | 9 | 1073 x 530 | 1100 x 550 | 10 (40) | 24 | 72 |
| Haeuserzeile | 120 | 35 | 34 | 4 | 1049 x 533 | 1050 x 550 | 8 (35) | 25 | 85 |
| Hochhaus | 59 | 11 | 11 | 2 | 877 x 677 | 900 x 700 | 1 (5) | 4 | 54 |
| Kirche | 42 | 23 | 23 | 5 | 820 x 413 | 850 x 450 | 6 (23) | 18 | 19 |
| Lokschuppen | 21 | 6 | 4 | 1 | 820 x 97 | 400 x 880 (Erweiterung) | 2 (4) | 2 | 17 |
| Gueterschuppen | 62 | 32 | 21 | 2 | 744 x 670 | 750 x 700 | 3 (20) | 10 | 42 |
| Kraftwerk | 62 | 24 | 21 | 4 | 708 x 345 | 400 x 880 (Erweiterung) | 5 (21) | 15 | 41 |
| Brauerei | 87 | 27 | 25 | 5 | 682 x 468 | 500 x 700 | 6 (23) | 15 | 64 |
| Standseilbahn | 97 | 61 | 18 | 3 | 591 x 560 | 600 x 600 | 4 (17) | 16 | 80 |
| Rathaus | 55 | 18 | 18 | 5 | 578 x 345 | 400 x 880 (Erweiterung) | 5 (17) | 7 | 38 |
| Schule_Post_Polizei | 96 | 30 | 30 | 8 | 576 x 322 | 400 x 880 (Erweiterung) | 8 (29) | 15 | 67 |
| Feuerwehr | 42 | 16 | 16 | 3 | 574 x 293 | 400 x 880 (Erweiterung) | 4 (16) | 10 | 26 |
| Stahlwerk_Hochofen | 67 | 23 | 18 | 4 | 508 x 322 | 400 x 880 (Erweiterung) | 4 (16) | 7 | 51 |
| Parkhaus | 61 | 29 | 25 | 5 | 491 x 307 | 400 x 880 (Erweiterung) | 5 (24) | 17 | 37 |
| Autowerkstatt_Garagen | 37 | 19 | 15 | 2 | 489 x 230 | 400 x 880 (Erweiterung) | 3 (15) | 11 | 22 |
| Schwarzwaldhof | 46 | 19 | 18 | 4 | 485 x 287 | 400 x 880 (Erweiterung) | 4 (17) | 6 | 29 |
| Lokleitung_Bw | 53 | 14 | 13 | 2 | 477 x 463 | 500 x 700 | 2 (11) | 6 | 42 |
| Werkhalle_Blech | 23 | 7 | 5 | 1 | 474 x 299 | 400 x 880 (Erweiterung) | 1 (4) | 2 | 19 |
| Werkhalle_Klinker | 23 | 7 | 5 | 1 | 474 x 299 | 400 x 880 (Erweiterung) | 1 (4) | 2 | 19 |
| Kesselhaus_Schornstein | 31 | 11 | 9 | 2 | 464 x 368 | 400 x 880 (Erweiterung) | 2 (9) | 5 | 22 |
| Bauernhof_Nebengebaeude | 55 | 35 | 31 | 8 | 460 x 253 | 400 x 880 (Erweiterung) | 8 (31) | 20 | 24 |
| Saegewerk | 59 | 30 | 16 | 2 | 455 x 276 | 400 x 880 (Erweiterung) | 2 (15) | 7 | 44 |
| Bahnhof | 73 | 23 | 19 | 4 | 455 x 401 | 500 x 700 | 5 (19) | 8 | 54 |
| Zeche | 46 | 18 | 14 | 3 | 450 x 333 | 400 x 880 (Erweiterung) | 3 (14) | 9 | 32 |
| Ziegelei | 21 | 18 | 16 | 4 | 449 x 184 | 400 x 880 (Erweiterung) | 4 (15) | 7 | 6 |
| Gasthaus | 56 | 14 | 7 | 2 | 437 x 276 | 400 x 880 (Erweiterung) | 2 (7) | 4 | 49 |
| Silo_Verladebruecke | 40 | 22 | 22 | 4 | 417 x 371 | 400 x 435 | 4 (22) | 22 | 18 |
| Stadthaus | 46 | 7 | 7 | 2 | 414 x 375 | 400 x 435 | 2 (7) | 4 | 39 |
| Wassermuehle | 62 | 10 | 10 | 2 | 391 x 253 | 400 x 435 | 2 (10) | 4 | 52 |
| Fussgaengerueberfuehrung | 95 | 87 | 15 | 1 | 386 x 119 | 400 x 435 | 1 (15) | 6 | 80 |
| Seilbahn | 208 | 45 | 28 | 6 | 375 x 276 | 400 x 435 | 6 (28) | 22 | 180 |
| Fachwerkhaus | 28 | 7 | 7 | 2 | 374 x 230 | 400 x 435 | 2 (7) | 4 | 21 |
| Bootshaus_Steg | 48 | 9 | 9 | 3 | 371 x 69 | 400 x 435 | 3 (9) | 1 | 39 |
| Burgruine | 34 | 20 | 10 | 3 | 371 x 230 | 400 x 435 | 4 (10) | 3 | 24 |
| Tunnelportal_2gleisig | 9 | 4 | 3 | 1 | 352 x 117 | 400 x 435 | 1 (3) | 0 | 6 |
| Laeden | 57 | 24 | 21 | 6 | 345 x 241 | 400 x 435 | 6 (21) | 12 | 36 |
| Einfamilienhaus | 28 | 7 | 7 | 2 | 325 x 225 | 400 x 435 | 2 (7) | 4 | 21 |
| Portalkran | 19 | 18 | 16 | 3 | 322 x 84 | 400 x 435 | 3 (16) | 15 | 3 |
| TiRail_Pi_Gehaeuse | 15 | 6 | 5 | 1 | 314 x 138 | 400 x 435 | 1 (5) | 2 | 10 |
| TiRail_Stellpult | 6 | 4 | 3 | 1 | 300 x 280 | 400 x 435 | 1 (3) | 0 | 3 |
| Wasserturm | 33 | 14 | 10 | 2 | 279 x 236 | 400 x 435 | 2 (10) | 8 | 23 |
| Kapelle_Wegkreuz_Bildstock | 30 | 22 | 16 | 4 | 278 x 172 | 400 x 435 | 4 (16) | 9 | 14 |
| Tunnelportal_1gleisig | 9 | 4 | 3 | 1 | 274 x 112 | 400 x 435 | 1 (3) | 0 | 6 |
| Signalbruecke | 16 | 11 | 11 | 3 | 272 x 42 | 400 x 435 | 3 (11) | 2 | 5 |
| Tankstelle | 42 | 28 | 14 | 3 | 264 x 131 | 400 x 435 | 3 (14) | 8 | 28 |
| Natursteinviadukt | 10 | 5 | 3 | 1 | 253 x 78 | 400 x 435 | 1 (3) | 0 | 7 |
| Stellwerk | 23 | 7 | 7 | 2 | 248 x 246 | 400 x 435 | 2 (7) | 4 | 16 |
| Brueckenstellwerk | 73 | 21 | 16 | 2 | 234 x 120 | 400 x 435 | 2 (16) | 12 | 57 |
| Laderampe | 19 | 15 | 7 | 1 | 232 x 146 | 400 x 435 | 1 (7) | 2 | 12 |
| Fernsehturm | 39 | 14 | 9 | 2 | 230 x 184 | 400 x 435 | 2 (9) | 5 | 30 |
| Achterbahn | 122 | 60 | 21 | 5 | 216 x 40 | 400 x 435 | 5 (21) | 1 | 101 |
| Bahnsteige | 76 | 36 | 20 | 4 | 206 x 63 | 400 x 435 | 4 (20) | 0 | 56 |
| Bruecke_gerade | 19 | 17 | 8 | 2 | 204 x 74 | 400 x 435 | 2 (8) | 2 | 11 |
| Bruecke_Kurve_R2 | 19 | 19 | 8 | 2 | 203 x 74 | 400 x 435 | 2 (8) | 2 | 11 |
| Container | 36 | 36 | 36 | 6 | 203 x 118 | 400 x 435 | 6 (36) | 42 | 0 |
| Wasserkran_Schlackegrube | 15 | 12 | 5 | 1 | 192 x 37 | 400 x 435 | 1 (5) | 4 | 10 |
| Schrankenposten | 27 | 7 | 7 | 2 | 186 x 126 | 400 x 435 | 2 (7) | 4 | 20 |
| Windrad | 18 | 12 | 10 | 2 | 184 x 154 | 400 x 435 | 2 (10) | 8 | 8 |
| Hochsitz_Jagdhuette | 27 | 14 | 14 | 3 | 170 x 116 | 400 x 435 | 3 (14) | 10 | 13 |
| Windmuehle | 33 | 20 | 7 | 2 | 165 x 74 | 400 x 435 | 2 (7) | 0 | 26 |
| Masten_Trafoturm | 28 | 12 | 9 | 2 | 164 x 157 | 400 x 435 | 2 (9) | 5 | 19 |
| Karussell | 66 | 53 | 16 | 2 | 156 x 155 | 400 x 435 | 2 (16) | 1 | 50 |
| Bushaltestelle | 19 | 10 | 6 | 1 | 142 x 63 | 400 x 435 | 1 (6) | 1 | 13 |
| Kiosk | 36 | 20 | 18 | 2 | 134 x 107 | 400 x 435 | 2 (18) | 2 | 18 |
| Tanklager | 40 | 18 | 14 | 4 | 131 x 120 | 400 x 435 | 2 (10) | 7 | 30 |
| Spielplatz_Schrebergarten | 42 | 11 | 7 | 2 | 102 x 79 | 400 x 435 | 2 (7) | 4 | 35 |
| Hafen | 99 | 10 | 7 | 1 | 68 x 65 | 400 x 435 | 1 (7) | 6 | 92 |
| Bekohlung | 23 | 14 | 11 | 2 | 61 x 56 | 400 x 435 | 2 (11) | 5 | 12 |
| Baeume | 18 | 0 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 18 |
| Bahnsteige_Kurve | 16 | 2 | 0 | 0 | 0 x 0 | - | 0 (0) | 0 | 16 |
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
