# TiH0 - Bauanleitungen und Bemalhinweise

Automatisch aus den Modelldaten erzeugt (werkzeuge/bauanleitung.py). Die 3D-Ansichten im Ordner jedes Modells zeigen den fertigen Zusammenbau.

## Allgemeine Bauhinweise

- **Erst trocken stecken, dann leimen.** Alle Zinken und Zapfen passen ohne Gewalt. Klemmt etwas, die Kante mit feinem Schleifpapier (240er) nachschleifen.
- **Leim:** Weissleim (Holzleim express) duenn mit Zahnstocher auftragen. Fuer Messing und Metall Sekundenkleber, fuer Klarsichtfolie Bastelkleber, der nicht ausblueht (z. B. UHU Por oder Kontaktkleber fuer Folie).
- **Brandkanten:** bei Sperrholz und Finnkarton mit 400er Schleifpapier leicht abziehen, sonst schlagen sie durch die Farbe.
- **Reihenfolge:** Grundplatte - Waende - Innenteile - Dach - Fenster/Tueren - Anbauten - Mechanik. Bemalen am besten **vor** dem Zusammenbau, solange die Teile flach sind (siehe Bemalhinweise).
- **Gravur:** blau = Liniengravur (Ziegel, Fugen), gruen = Flaechengravur (Fachwerkbalken), rot = Schnitt.
- **Material:** Teile mit Hinweis *3 mm* liegen auf den Platten `_Sperrholz_3mm`. Bei 1,5 mm Finnkarton gehoeren die Teile auf `_Sperrholz_1.5mm` aus Sperrholz geschnitten (duenne Masten, Gelaender, Fachwerk-Gitter, Treppen, Fahrbahnen, Speichen).


## Beleuchtung der Gebaeude

- Jede Gebaeude-Bodenplatte hat Bohrungen fuer **3-mm-LEDs** (Raster etwa 60 mm, 12 mm Abstand zum Rand). Die LED wird von unten durchgesteckt und mit einem Tropfen Heisskleber gesichert; 5-mm-LEDs passen nach Aufbohren.
- Farbe: **warmweiss** fuer Wohnhaeuser und Bahnhof, **kaltweiss** fuer Hallen und Werkstaetten, einzelne gelbe/orange LEDs fuer Gasthaus-Stimmung.
- Versorgung: eigene Gleichspannung (z. B. 12 V Netzteil), **nicht** die Gleisspannung. Je LED ein Vorwiderstand: 12 V -> 470 Ohm (heller) bis 1 kOhm (gedaempft); 5 V -> 150-330 Ohm. Mehrere LEDs parallel, jede mit eigenem Widerstand.
- Damit das Licht nicht durch die Waende scheint: **Innenseiten schwarz**, danach weiss oder hellgrau streichen (reflektiert). Bei Finnkarton ist das Schwarz Pflicht.
- Bodenbeleuchtung erhellt vor allem das Erdgeschoss. Fuer Obergeschosse eine LED an die Zwischendecke kleben oder einen Lichtschacht aus Karton einbauen. Fenster mit Transparentpapier hinterlegen, das streut das Licht und verbirgt die LED.
- Die Ausnahmen ohne Bohrungen: Sockel, Schornsteine, Pfeiler, Tunnel und Fundamente.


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


# Modelle

## Werkhalle Blech

23 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Rolltor, Tuer.

## Werkhalle Klinker

23 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Rolltor, Tuer.

## Lokschuppen

21 Laserteile.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor.

## Kesselhaus Schornstein

31 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Schornstein - Fussplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Schornstein - Seite A, Schornstein - Seite B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Schornstein - Kopfkranz, Schornstein - Fussring, Schornstein - Spant.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor.

## Silo Verladebruecke

40 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Verladebruecke - Bodenplatte, Stuetzturm - Fussplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Siloaufbau - Traufwand A, Siloaufbau - Traufwand B, Siloaufbau - Giebel A, Siloaufbau - Giebel B, Verladebruecke - Traufwand A, Verladebruecke - Traufwand B und 4 weitere.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Siloaufbau - Dach, Verladebruecke - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Siloaufbau - Fensterrahmen, Siloaufbau - Tuer, Verladebruecke - Fensterrahmen.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Stuetzturm - Kopfplatte.

## Laderampe

19 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Laderampe - Treppe Stufe.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Front, Rueckwand, Stirn A, Stirn B.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Rippe.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Abdeckung.
4. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Treppe Stufe.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schraege, Schraege Seite.

## Stellwerk

23 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.

## Einfamilienhaus

28 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.

## Stadthaus

46 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.

## Bahnhof

73 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Bahnhof Fluegel - Bodenplatte, Bahnhof Fluegel - Dach A, Bahnhof Fluegel - Dach B, Bahnhof Fluegel - Dach-Stuetzgiebel, Bahnhof Fluegel - Fensterrahmen, Bahnhof Fluegel - Giebel A, Bahnhof Fluegel - Giebel B, Bahnhof Fluegel - Traufwand A, Bahnhof Fluegel - Traufwand B, Bahnhof Fluegel - Tuer, Bahnsteigdach - Stuetze 1A, Bahnsteigdach - Stuetze 1B ....

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Bahnhof Fluegel - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Bahnhof Fluegel - Traufwand A, Bahnhof Fluegel - Traufwand B, Bahnhof Fluegel - Giebel A, Bahnhof Fluegel - Giebel B, Bahnsteig - Front, Bahnsteig - Rueckwand und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Bahnhof Fluegel - Dach-Stuetzgiebel, Bahnsteig - Rippe.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Bahnhof Fluegel - Dach A, Bahnhof Fluegel - Dach B, Bahnsteigdach - Dach, Bahnsteig - Abdeckung.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Bahnhof Fluegel - Fensterrahmen, Bahnhof Fluegel - Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Bahnsteigdach - Traeger, Bahnsteigdach - Stuetze 1A, Bahnsteigdach - Stuetze 1B, Bahnsteigdach - Stuetze 2A, Bahnsteigdach - Stuetze 2B, Bahnsteigdach - Stuetze 3A, Bahnsteigdach - Stuetze 3B, Bahnsteigdach - Stuetze 4A, Bahnsteigdach - Stuetze 4B, Bahnsteig - Schraege und 1 weitere.

## Saegewerk

59 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Saegewerk Buero - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Saegewerk Buero - Traufwand A, Saegewerk Buero - Traufwand B, Saegewerk Buero - Giebel A, Saegewerk Buero - Giebel B, Saegewerk Schornstein - Seite A, Saegewerk Schornstein - Seite B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Saegewerk Buero - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Saegewerk Buero - Dach A, Saegewerk Buero - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Saegewerk Buero - Fensterrahmen, Saegewerk Buero - Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Saegewerk Schornstein - Fuss, Brettstapel - Lage, Brettstapel - Stapellatte.

## Wassermuehle

62 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Wasserrad Welle - Stellring.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Gerinne - Boden.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Gerinne - Seite.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Wasserrad - Radscheibe, Wasserrad - Lagerbock, Wasserrad Welle - Stellring.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Wasserrad - Schaufel, Gerinne - Stuetzbock.

### Funktionshinweise

- Wasserrad auf der Welle verleimen, die Welle in den Lagerboecken frei laufen lassen.

## Kraftwerk

62 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Kraftwerk Kesselhaus - Bodenplatte, Kraftwerk Schalthaus - Bodenplatte, Kraftwerk Schornstein - Fussplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Kraftwerk Kesselhaus - Traufwand A, Kraftwerk Kesselhaus - Traufwand B, Kraftwerk Kesselhaus - Giebel A, Kraftwerk Kesselhaus - Giebel B, Kraftwerk Schalthaus - Traufwand A, Kraftwerk Schalthaus - Traufwand B und 4 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Kraftwerk Kesselhaus - Dach-Stuetzgiebel, Kraftwerk Schornstein - Kopfkranz, Kraftwerk Schornstein - Fussring, Kraftwerk Schornstein - Spant.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Kraftwerk Kesselhaus - Dach A, Kraftwerk Kesselhaus - Dach B, Kraftwerk Schalthaus - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Kraftwerk Kesselhaus - Fensterrahmen, Kraftwerk Kesselhaus - Rolltor, Kraftwerk Schalthaus - Fensterrahmen, Kraftwerk Schalthaus - Tuer.

## Fachwerkhaus

28 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Fachwerkhaus - Bodenplatte, Fachwerkhaus - Dach A, Fachwerkhaus - Dach B, Fachwerkhaus - Dach-Stuetzgiebel, Fachwerkhaus - Fensterrahmen, Fachwerkhaus - Giebel A, Fachwerkhaus - Giebel B, Fachwerkhaus - Traufwand A, Fachwerkhaus - Traufwand B, Fachwerkhaus - Tuer.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.

## Hochhaus

59 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Dachaufbau - Traufwand A, Dachaufbau - Traufwand B, Dachaufbau - Giebel A, Dachaufbau - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Dachaufbau - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Dachaufbau - Fensterrahmen, Dachaufbau - Tuer.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Geschossdecke.

## Wasserturm

33 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Turmschaft - Fussplatte, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Turmschaft - Seite A, Turmschaft - Seite B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Turmschaft - Spant.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dachflaeche.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Konsole.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Turmschaft - Kopfplatte.

## Brueckenstellwerk

73 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Stuetze - Kopfplatte, Stuetze - Seite A, Stuetze - Seite B, Treppe - Gelaender, Treppe - Podest, Treppe - Podeststuetze, Treppe - Stufe, Treppe - Wange.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Stellwerk - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Stellwerk - Traufwand A, Stellwerk - Traufwand B, Stellwerk - Giebel A, Stellwerk - Giebel B, Stuetze - Seite A, Stuetze - Seite B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Stellwerk - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Stellwerk - Fensterrahmen, Stellwerk - Tuer.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Stufe, Gelaender, Podest, Podeststuetze.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Stuetze - Kopfplatte, Laengstraeger, Wange.

## Seilbahn

208 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): Druckfeder, Endschalter, Kugellager, MG996R, Raendelmutter.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Antrieb - Lagerplatte, Antrieb - Ritzel, Antrieb - Servobruecke, Antrieb - Wange, Antrieb - Zahnrad, Seilspanner - Distanzleiste, Seilspanner - Lagerplatte, Seilspanner - Schlitten, Seilspanner - Wange.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Antrieb - Stellring, Antrieb - oben Lagerdeckel, Antrieb - oben Lagersitz, Antrieb - unten Lagerdeckel, Antrieb - unten Lagersitz, Bergstation - Einfahrt - Pfosten, Bergstation - Einfahrt - Querjoch, Bergstation - Einfahrt - Seilschuh Futter, Bergstation - Einfahrt - Seilschuh Kufe, Bergstation - Einfahrt - Seilschuh Rolle Bord, Bergstation - Einfahrt - Seilschuh Rolle Lauf, Bergstation - Einfahrt - Seilschuh Traeger ....

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Bergstation - Bodenplatte, Talsockel - Bodenplatte, Gondel - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Bergstation - Traufwand A, Bergstation - Traufwand B, Bergstation - Giebel A, Bergstation - Giebel B, Bergsockel - Traufwand A, Bergsockel - Traufwand B und 12 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Bergstation - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Bergstation - Dach A, Bergstation - Dach B, Bergsockel - Dach, Gondel - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Bergstation - Fensterrahmen, Bergstation - Tuer, Bergsockel - Tuer.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antriebsscheibe Lage, Bergstation - Umlenkscheibe Lage, Antrieb - Fuehrungsscheibe, Antrieb - Zahnrad, Antrieb - Stellring, Antrieb - Servobruecke, Antrieb - Lagerplatte, Seilspanner - Lagerplatte, Seilspanner - Stellring, Seilspanner - Spannbock und 27 weitere.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Antrieb - Ritzel, Antrieb - oben Lagersitz, Antrieb - oben Lagerdeckel, Antrieb - unten Lagersitz, Antrieb - unten Lagerdeckel, Antrieb - Wange, Seilspanner - Schlitten, Seilspanner - oben Lagersitz, Seilspanner - oben Lagerdeckel, Seilspanner - unten Lagersitz und 15 weitere.

### Funktionshinweise

- Stationen und Stuetzen zuerst komplett bauen und auf der Anlage ausrichten; erst dann das Seil spannen.
- Antrieb (MG996R 360 Grad) in der Bergstation: Servobruecke und Wangen sind aus 3 mm, Welle in den Kugellagern nicht verleimen.
- Seilspanner in der Talstation: Schlitten muss sich leicht verschieben lassen; Druckfeder erst nach dem Einlegen des Seils vorspannen.
- Gondeln zuletzt mit den Seilklemmen einhaengen; gleichmaessig verteilen.

## Tunnelportal 1gleisig

9 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Tunnelportal-gleisig - Fluegelmauer.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Stirnwand, Fluegelmauer.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Roehrenspant.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Mauerabdeckung.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Gesims.

## Tunnelportal 2gleisig

9 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Tunnelportal-gleisig - Fluegelmauer.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Stirnwand, Fluegelmauer.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Roehrenspant.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Mauerabdeckung.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Gesims.

## Bruecke gerade

19 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Bruecke - Fachwerktraeger, Bruecke - Fahrbahn, Pfeiler - Dach, Pfeiler - Giebel A, Pfeiler - Giebel B, Pfeiler - Traufwand A, Pfeiler - Traufwand B.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fahrbahn.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Pfeiler - Traufwand A, Pfeiler - Traufwand B, Pfeiler - Giebel A, Pfeiler - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Pfeiler - Dach.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Fachwerktraeger, Querriegel, Portalrahmen.

## Bruecke Kurve R2

19 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Kurvenbruecke - Fahrbahn, Pfeiler - Dach, Pfeiler - Giebel A, Pfeiler - Giebel B, Pfeiler - Traufwand A, Pfeiler - Traufwand B.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fahrbahn.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Pfeiler - Traufwand A, Pfeiler - Traufwand B, Pfeiler - Giebel A, Pfeiler - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Pfeiler - Dach.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Blechtraeger aussen, Blechtraeger innen.

## Fussgaengerueberfuehrung

95 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Steg - Gelaender, Treppe - Gelaender, Treppe - Stufe, Treppe - Wange.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Steg - Stirngelaender, Turm - Seite A, Turm - Seite B.
2. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Steg - Gelaender, Stufe, Gelaender, Treppe - Stufe, Treppe - Gelaender.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Steg - Gehweg, Turm - Kopfplatte, Wange, Treppe - Wange.

## Kirche

42 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Chor - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Chor - Traufwand A, Chor - Traufwand B, Chor - Giebel A, Chor - Giebel B, Kirchturm - Seite A, Kirchturm - Seite B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Chor - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Chor - Dach A, Chor - Dach B, Kirchturm Helm - Dachflaeche.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Chor - Fensterrahmen.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kirchturm - Kopfplatte, Kirchturm - Kirchtuer.

## Tankstelle

42 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Vordach - Stuetze 1A, Vordach - Stuetze 1B, Vordach - Stuetze 2A, Vordach - Stuetze 2B.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Werkstatt - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Werkstatt - Traufwand A, Werkstatt - Traufwand B, Werkstatt - Giebel A, Werkstatt - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Werkstatt - Dach, Vordach - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Werkstatt - Rolltor, Werkstatt - Fensterrahmen.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Vordach - Blende, Vordach - Stuetze 1A, Vordach - Stuetze 1B, Vordach - Stuetze 2A, Vordach - Stuetze 2B, Zapfinsel, Zapfsaeule - Lage, Schild - A, Schild - B.

## Baeume

18 Laserteile.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: A, B, Baum tanne - A, Baum tanne - B, Baum laub - A, Baum laub - B, Baum pappel - A, Baum pappel - B.

## Windrad

18 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Rotor, Windrad Rotorwelle - Stellring.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fundament, Maschinenhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seite A, Seite B, Maschinenhaus - Traufwand A, Maschinenhaus - Traufwand B, Maschinenhaus - Giebel A, Maschinenhaus - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Maschinenhaus - Dach.
4. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Rotor, Nabe, Windrad Rotorwelle - Stellring.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kopfplatte, Windfahne.

### Funktionshinweise

- Rotorwelle und Gondel-Drehzapfen nur stecken, nicht kleben, damit Rotor und Gondel frei drehen.

## Portalkran

96 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, Schrittmotor, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Fahrwerk - Antriebsplatte, Fahrwerk - Fussplatte A, Fahrwerk - Fussplatte B, Fahrwerk - Laengstraeger A, Fahrwerk - Laengstraeger B, Katze - Deck, Katzfahrwerk - Antriebsplatte, Katzfahrwerk - Fussplatte A, Katzfahrwerk - Fussplatte B, Katzfahrwerk - Laengstraeger A, Katzfahrwerk - Laengstraeger B, Portalstuetze.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Fahrwerk - Riemenhalter, Katzfahrwerk - Riemenhalter, Winde - Seiltrommel Bordscheibe.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fussplatte A, Fussplatte B, Katzfahrwerk - Fussplatte A, Katzfahrwerk - Fussplatte B, Winde - Sockel, Kranfuehrerhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Windenhaus - Traufwand A, Windenhaus - Traufwand B, Windenhaus - Giebel A, Windenhaus - Giebel B, Kranfuehrerhaus - Traufwand A, Kranfuehrerhaus - Traufwand B, Kranfuehrerhaus - Giebel A, Kranfuehrerhaus - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Windenhaus - Dach, Kranfuehrerhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Windenhaus - Tuer.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antriebsplatte, Katzfahrwerk - Antriebsplatte, Winde - Seiltrommel Bordscheibe, Winde - Seiltrommel Trommel.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kranschiene, Laengstraeger A, Laengstraeger B, Riemenhalter, Sensorblock, Spurscheibe, Portalstuetze, Bruecke - Traeger, Bruecke - Katzschiene, Bruecke - Endplatte und 9 weitere.

### Funktionshinweise

- Kranschienen im Abstand 230 mm aussen neben zwei Gleisen (77,5 mm), Riemenhalter und Sensorblock an den Bahnenden stapeln.
- Fahrwerk wie beim Portaldrehkran (28BYJ-48, GT2-Omega-Antrieb auf Seite A, Laufraeder 623ZZ), darauf die zwei A-Stuetzen (3 mm) auf die Fussplatten.
- Bruecke: zwei Blechtraeger oben auf die Stuetzen, Katzschienen, Endplatten, Querverbaende; Riemenhalter der Katze auf die Endplatten.
- Katze: eigenes Fahrwerk auf den Katzschienen, Deck darauf, Windensockel mit FS90R und Seiltrommel, Windenhaus ueberstuelpen. Hubseil (zwei verdrillte Kupferlackdraehte 0,1 mm) durch das Loch im Deck zum Lasthebemagneten (20 x 15 mm, 5 V).
- Der Magnet haelt die Container (M4-Scheibe auf dem Dach, wie bei der Containerbruecke). Kranfuehrerhaus unter Traeger 1 neben Stuetze 1.
- Steuerung: kranfahrt_steuerung.py --modell portalkran (Fahren, Katze, Heben, Magnet, Adressen ab 286). Litze zur Katze in Schlaufen ueber die Bruecke.

## Container

36 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Container - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Container - Traufwand A, Container - Traufwand B, Container - Giebel A, Container - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Container - Dach.

## Schloss

112 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Eckturm - Seite A, Eckturm - Seite B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Eckturm Helm - Dachflaeche.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Eckturm - Kopfplatte.

## Stahlwerk Hochofen

67 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Schraegaufzug - Fahrbahn.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Schraegaufzug - Fahrbahn, Kamin - Fussplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Hochofengeruest - Seite A, Hochofengeruest - Seite B, Gichthaus - Traufwand A, Gichthaus - Traufwand B, Gichthaus - Giebel A, Gichthaus - Giebel B und 3 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Hochofen - Spant Boden, Hochofen - Spant Gestell oben, Hochofen - Spant Schacht mitte, Hochofen - Spant Gicht unten, Hochofen - Spant Gicht oben, Winderhitzer - Spant unten, Winderhitzer - Spant mitte, Winderhitzer - Spant oben.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Gichthaus - Dach, Winderhitzer - Kuppel, Winderhitzer - Kuppeldeckel.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Rolltor, Gichthaus - Fensterrahmen.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Hochofen - Gestell Mantel, Hochofen - Schacht Mantel, Hochofen - Gicht Mantel, Hochofen - Ringleitung, Gichtbuehne, Schraegaufzug - Traeger.

## Burgruine

34 Laserteile.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Bergfried - Seite A, Bergfried - Seite B, Palas - Traufwand A, Palas - Traufwand B, Palas - Giebel A, Palas - Giebel B, Aussen, Innen, Ringmauer - Aussen, Ringmauer - Innen.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Abstandhalter, Ringmauer - Abstandhalter.
3. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Wehrgang, Ringmauer - Wehrgang.

## Fernsehturm

39 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Korb - Boden, Bodenplatte, Fundamentplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Schaft Mantel, Antenne - Seite A, Antenne - Seite B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Schaft - Spant, Schaft - Spant 1b, Schaft - Spant 2b, Schaft - Spant 3b, Schaft - Spant 4b, Korb - Spant unten, Korb - Spant oben.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Korb - Dach, Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Korb Mantel unten, Korb - Zwischenboden, Korb Mantel oben, Korb Kuppel .

## Bogenviadukt

110 Laserteile.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Bogenviadukt - Feld Fahrbahn, Bogenviadukt - Pfeiler Schott, Bogenviadukt - Widerlager Fahrbahn, Bogenviadukt - Widerlager Schott.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Bogenviadukt - Pfeiler Fuss, Bogenviadukt - Pfeiler Seite links, Bogenviadukt - Pfeiler Seite rechts, Bogenviadukt - Pfeiler Stirn aussen, Bogenviadukt - Pfeiler Stirn innen.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Pfeiler Stirn aussen, Pfeiler Stirn innen, Pfeiler Seite links, Pfeiler Seite rechts, Pfeiler Schott, Pfeiler Fuss.
2. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Feld Stirnwand aussen, Feld Gesims aussen, Feld Stirnwand innen, Feld Gesims innen, Feld Fahrbahn, Feld Bruestung aussen, Feld Bruestung innen, Feld Leibung, Widerlager Stirn aussen, Widerlager Stirn innen und 8 weitere.

### Funktionshinweise

- Erst das Gelaende: die Fuesse der Pfeiler stehen auf unterschiedlichen Hoehen (Talprofil). Fuesse auf das Gelaende kleben, Abstand mit der Fahrbahnplatte pruefen.
- Pfeiler als Kasten: Stirn aussen/innen, beide Seiten (leicht schraeg, Anlauf), Schott in der Mitte.
- Je Feld die beiden Stirnwaende auf die Pfeilerkoepfe setzen, Leibung von unten einbiegen (Finnkarton: Rillen nach innen, oder ohne Schnitte vorbiegen).
- Fahrbahnplatten (3 mm) auflegen, Hoehe mit Wasserwaage kontrollieren, dann Gesims und Bruestungen.
- Gleis: C-Gleis R9 (24912) oder Flexgleis; Bogenzahl und Radius in VG einstellbar.
- Bemalen: Beton grau-beige (Vallejo 70.884 Stone Grey + etwas Ocker), Betonierfugen mit stark verduenntem Dunkelgrau, Kalkfahnen unter dem Gesims hell.

## Natursteinviadukt

10 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Natursteinviadukt - Fahrbahn.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fahrbahn.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Stirnwand, Leibung Mantel.
3. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Bruestung.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schott.

## Gasthaus

56 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Vordach, Vordach Konsole.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Wirtshausschild, Biergarten - Tischplatte, Biergarten - Tischbein, Biergarten - Bank, Biergarten - Bank Bein.

## Schwarzwaldhof

46 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Schwarzwaldhof - Laube Gelaender.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Hocheinfahrt - Front, Hocheinfahrt - Rueckwand, Hocheinfahrt - Stirn A, Hocheinfahrt - Stirn B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Hocheinfahrt - Rippe.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dachflaeche vorn, Dachflaeche hinten, Hocheinfahrt - Abdeckung.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen T0, Fensterrahmen T1, Fensterrahmen T2, Holztor T3, Fensterrahmen T4, Holztor T0, Fensterrahmen G0, Fensterrahmen G1, Fensterrahmen G2, Fensterrahmen G3 und 10 weitere.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Laube Boden, Laube Gelaender, Laube Konsole.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Walm links, Walm rechts, Hocheinfahrt - Schraege, Hocheinfahrt - Schraege Seite.

## Bushaltestelle

19 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Bussteig.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Sitzbank, Bankbein, Haltestellenschild, Haltestellenschild Fuss, Fahrplankasten, Bordstein.

## Bahnsteige

76 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bahnsteiguhr, Bahnsteiguhr Fuss.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Front, Rueckwand, Stirn A, Stirn B, Hausbahnsteig - Front, Hausbahnsteig - Rueckwand, Hausbahnsteig - Stirn A, Hausbahnsteig - Stirn B, Mittelbahnsteig - Front, Mittelbahnsteig - Rueckwand und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Rippe, Hausbahnsteig - Rippe, Mittelbahnsteig - Rippe.
4. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Rampe links, Rampe links Seite, Hausbahnsteig - Rampe rechts, Hausbahnsteig - Rampe rechts Seite, Mittelbahnsteig - Rampe links, Mittelbahnsteig - Rampe links Seite, Mittelbahnsteig - Rampe rechts, Mittelbahnsteig - Rampe rechts Seite.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Belag, Hausbahnsteig - Belag, Mittelbahnsteig - Belag, Lampe, Lampe Fuss, Bank Seite, Bank Sitz, Bank Lehne, Stationsschild.

## Bahnsteige Kurve

16 Laserteile.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Wand innen, Wand aussen, Stirn, Bogen-Mittelbahnsteig R1-R2 - Wand innen, Bogen-Mittelbahnsteig R1-R2 - Wand aussen, Bogen-Mittelbahnsteig R1-R2 - Stirn.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Rippe, Bogen-Mittelbahnsteig R1-R2 - Rippe.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Belag, Bogen-Mittelbahnsteig R1-R2 - Belag.

## Kiosk

36 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Sockelstufe.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Wandfeld.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dachflaeche, Spitze.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Tuer, Fensterrahmen.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Vordach.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Ablage, Kranz.

## Drehscheibe Ringlokschuppen

69 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, Hallsensor, Kugellager, Schrittmotor.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Antrieb - Lagerdeckel, Antrieb - Lagersitz, Antrieb - Motorplatte, Antrieb - Ritzel, Antrieb - Wange, Antrieb - Zahnrad.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Schuppen - Stuetzenreihe.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Grube - Boden, Buehnenhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Grube - Wand, Buehnenhaus - Traufwand A, Buehnenhaus - Traufwand B, Buehnenhaus - Giebel A, Buehnenhaus - Giebel B, Rueckwand, Seitenwand, Rauchabzug - Traufwand A, Rauchabzug - Traufwand B, Rauchabzug - Giebel A und 1 weitere.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Buehnenhaus - Dach, Dach, Rauchabzug - Dach A, Rauchabzug - Dach B.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Torwand, Tor, Fensterrahmen R1.0, Fensterrahmen R1.1, Fensterrahmen R2.0, Fensterrahmen R2.1, Fensterrahmen R3.0, Fensterrahmen R3.1.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antrieb - Lagersitz, Antrieb - Lagerdeckel, Antrieb - Zahnrad, Antrieb - Motorplatte.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Grube - Rand, Koenigsstuhl, Buehne - Belag, Buehne - Haupttraeger, Stuetzenreihe, Antrieb - Ritzel, Antrieb - Anlaufscheibe, Antrieb - Sensorhalter, Antrieb - Wange, Werkzeug - Feillehre Bettung.

### Funktionshinweise

- Grube und Koenigsstuhl zuerst; den Koenigszapfen (3 mm Achse) im 623ZZ-Lager pruefen, bevor die Buehne aufgesetzt wird.
- Buehne mit C-Gleis 24088 + 24071 belegen (siehe Abschnitt Drehscheibe), Feillehre zum Anpassen der Gleisenden nutzen.
- Antrieb 28BYJ-48 an der Motorplatte (3 mm) befestigen, Hall-Sensor A3144 so einbauen, dass der Magnet an der Buehne 1-2 mm daran vorbeilaeuft.
- Ringlokschuppen staendeweise bauen; Dachflaechen sind je Stand geteilt.

## Bekohlung

56 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): SG90, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Kran - Drehkranz, Kran - Servoplatte, Kran - Servorad, Kransockel Portal - Deck.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Kran - Seiltrommel Bordscheibe.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bansen - Bodenplatte, Kohlenkuebel - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Bansen - Rueckwand, Kran Kranhaus - Traufwand A, Kran Kranhaus - Traufwand B, Kran Kranhaus - Giebel A, Kran Kranhaus - Giebel B, Kohlenkuebel - Traufwand A, Kohlenkuebel - Traufwand B, Kohlenkuebel - Giebel A, Kohlenkuebel - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Bansen - Trennwand.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Kran Kranhaus - Dach, Kohlenkuebel - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Kran Kranhaus - Fensterrahmen, Kran Kranhaus - Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Steg.
7. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Seilrolle, Seiltrommel Bordscheibe, Seiltrommel Trommel, Servorad, Servoplatte.
8. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kransockel Portal - Rahmen, Kransockel Portal - Deck, Kransockel Portal - Kastenboden, Anlaufscheibe, Drehbuehne, Gurt, Haken, Windensockel, Drehkranz, Greifer Schale und 2 weitere.

### Funktionshinweise

- Bekohlungskran: Kransockel (zwei Rahmen, Kastenboden, Deck) neben den Bansen, im Kasten SG90 mit Zahnraedern 24:24 auf das 4-mm-Messingrohr; oben Drehbuehne, Kranhaus mit Winde (FS90R) und Ausleger.
- Greifer: Schalen an das Joch, Elektro-Haftmagnet 20 x 15 mm (5 V) in die Ringe zwischen den Schalen; Hubseil aus zwei verdrillten Kupferlackdraehten 0,1 mm (Strom fuer den Magneten).
- Kohlenkuebel: Kasten kleben, M4-Unterlegscheibe in die Mitte der Kohle (Markierung) - daran haelt der Greifermagnet. Kohle aus feinem Grus aufkleben, Scheibe frei lassen.
- Steuerung: kranfahrt_steuerung.py --modell bekohlung (Drehen, Heben, Magnet, Adressen ab 300).

## Wasserkran Schlackegrube

15 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Boden.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Laengswand, Stirnwand.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Wasserkran, Wasserkran Fuss, Schienenstuhl, Schlackewagen.

## Gueterschuppen

62 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Rampe Strasse - Treppe Stufe.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Dienstraum - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Gueterschuppen - Traufwand A, Gueterschuppen - Traufwand B, Gueterschuppen - Giebel A, Gueterschuppen - Giebel B, Dienstraum - Traufwand A, Dienstraum - Traufwand B, Dienstraum - Giebel A, Dienstraum - Giebel B, Rampe Gleis - Front, Rampe Gleis - Rueckwand und 6 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Gueterschuppen - Dach-Stuetzgiebel, Dienstraum - Dach-Stuetzgiebel, Rampe Gleis - Rippe, Rippe.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Gueterschuppen - Dach A, Gueterschuppen - Dach B, Dienstraum - Dach A, Dienstraum - Dach B, Rampe Gleis - Abdeckung, Abdeckung.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Gueterschuppen - Holztor, Gueterschuppen - Fensterrahmen, Dienstraum - Tuer, Dienstraum - Fensterrahmen.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Treppe Stufe, Vordach Gleis, Vordach Gleis Kopfband, Vordach Strasse, Vordach Strasse Kopfband.

## Schrankenposten

27 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schrankenbaum, Schrankenbehang, Schrankenbock, Schrankenbock Fuss, Andreaskreuz, Andreaskreuz Fuss, Schrankenbaum Gegengewicht.

### Funktionshinweise

- Schrankenbaeume mit 1-mm-Draht drehbar lagern; Gegengewicht so ankleben, dass der Baum leicht offen steht.

## Schiebebuehne

30 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, Hallsensor, Schrittmotor.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Antrieb - Mitnehmer, Antrieb - Motorplatte, Antrieb - Riemenklemme, Antrieb - Riemenplatte, Antrieb - Rollenwange, Antrieb - Sensorhalter, Antrieb - Sensorkonsole, Grube - Boden.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Grube - Boden, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Grube - Laengswand, Grube - Stirnwand, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antrieb - Motorplatte, Antrieb - Rollenwange.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Grube - Rand, Buehne - Belag, Buehne - Haupttraeger, Buehne - Kopftraeger, Antrieb - Mitnehmer, Antrieb - Riemenplatte, Antrieb - Riemenklemme, Antrieb - Sensorhalter, Antrieb - Sensorkonsole.

### Funktionshinweise

- Grubenboden (3 mm) zuerst: er traegt den Antrieb und wird von unten an die Anlagenplatte geschraubt (Ausschnitt so gross wie die Grube innen).
- Buehne: Kopftraeger und Haupttraeger unter den Belag leimen, Laufraeder (623ZZ) mit M3-Schrauben und Unterlegscheibe an die Kopftraeger, C-Gleis 24188 aufkleben.
- Mitnehmer von oben durch den Bodenschlitz in den Belag leimen; Riemenplatte von unten ankleben. Die Buehne muss ohne Riemen leicht von Gleis 1 bis Gleis 4 rollen.
- Motorplatte und Rollenwangen unter den Boden leimen, GT2-Riemen um Riemenscheibe und Umlenkrolle legen, mit der Riemenklemme (2 x M2) am Mitnehmer festklemmen und leicht spannen.
- Magnet 3 x 2 mm in die Riemenklemme, A3144 auf die Sensorkonsole unter Gleis 1 (1 mm Abstand). Mit schiebebuehne_steuerung.py --lernen die Gleise einmessen.

## Lokschuppen Tore

30 Laserteile.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Tor Kurbel.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Tor Fluegel.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tor Fluegel, Tor Angelbock, Tor Kurbel.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Werkzeug - Bohrschablone Tore.

### Funktionshinweise

- Lokschuppen wie ein normales Gebaeude bauen; die Tore bleiben offen. Mit der Bohrschablone (Kante an die Giebelwand) die vier Achsloecher 1,6 mm in die Anlagenplatte bohren.
- Je Torfluegel einen 1,5-mm-Messingdraht an die Angelkante kleben, oben durch den Angelbock, unten durch die Anlagenplatte stecken. Die Fluegel muessen frei schwenken.
- Unter der Anlage die Kurbel (3 mm) auf den Draht kleben, Stelldraht 0,8 mm zum SG90 im Servohalter. Winkel mit lokschuppentore_steuerung.py einmessen.

## Klappbruecke

34 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, Hallsensor, Schrittmotor.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Antrieb - Lagerplatte, Antrieb - Motorplatte, Antrieb - Ritzel, Antrieb - Zahnsegment.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Widerlager - Stirnwand, Widerlager - Rueckwand, Widerlager - Seitenwand, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Widerlager - Abdeckung, Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antrieb - Motorplatte, Antrieb - Lagerplatte.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Widerlager - Auflager, Klappe - Belag, Klappe - Haupttraeger, Klappe - Gegengewicht, Antrieb - Zahnsegment, Antrieb - Ritzel, Wasser.

### Funktionshinweise

- Widerlager 1 mit Seitenwaenden zuerst; Motorplatte (3 mm) aussen auf die rechte Seitenwand, Lagerplatte auf die linke. Drehachse 3 mm erst nach der Klappe einschieben.
- Klappe: Haupttraeger unter den Belag, Gegengewicht (3 Lagen) im Schwanz, Hohlraum mit Blei oder Muttern fuellen, bis die Klappe fast im Gleichgewicht steht.
- Zahnsegment auf die Achse kleben, Ritzel auf den 28BYJ-48; die Zaehne muessen sauber kaemmen. Magnet unter das freie Klappenende, A3144 ins Auflager von Widerlager 2.
- C-Gleis 24188 auf die Klappe, Schienenstoesse an beiden Enden ohne Verbinder. Fahrstrom der Zufahrten ueber das Relais schalten (klappbruecke_steuerung.py).

## Drehkran

33 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): SG90, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Antrieb - Drehkranz, Antrieb - Lagerplatte, Antrieb - Servoplatte, Antrieb - Servorad, Antrieb - Wange, Antrieb - Windenplatte.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Antrieb - Seiltrommel Bordscheibe, Ausleger - Gurt, Ausleger - Seilrolle, Ausleger - Steg.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Drehkran - Sockel.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Kranhaus - Traufwand A, Kranhaus - Traufwand B, Kranhaus - Giebel A, Kranhaus - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Kranhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Kranhaus - Fensterrahmen, Kranhaus - Tuer.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Ausleger - Steg.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Ausleger - Seilrolle, Lagerplatte, Servoplatte, Servorad, Seiltrommel Bordscheibe, Seiltrommel Trommel.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Drehkran - Saeule, Drehkran - Saeulenkopf, Drehkran - Anlaufscheibe, Drehkran - Drehbuehne, Ausleger - Gurt, Haken - Flasche, Wange, Drehkranz, Windenplatte.

### Funktionshinweise

- Saeule auf den Sockel, Messingrohr 4 x 0,5 mm durch Sockel, Saeulenkopf und Anlaufscheibe stecken; Drehbuehne oben auf das Rohr kleben.
- Ausleger: beide Gurte mit den drei Stegen verbinden, Seilrolle auf 1,5-mm-Draht an der Spitze, dann auf die Drehbuehne kleben.
- Unter der Anlage: Lager- und Servoplatte mit den Wangen, Zahnrad auf das Rohr, das zweite auf den Servohebel des SG90. Seilwinde (FS90R) an der Windenplatte, Faden durch das Rohr nach oben zur Seilrolle und zum Haken.

## Kettenkarussell

73 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): MG996R, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Antrieb - Lagerplatte, Antrieb - Servoplatte, Antrieb - Wange, Antrieb - Zahnrad Achse, Antrieb - Zahnrad Servo.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Kettenkarussell - Mast, Kettenkarussell - Mastfuss.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Sockel, Kassenhaeuschen - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Kassenhaeuschen - Traufwand A, Kassenhaeuschen - Traufwand B, Kassenhaeuschen - Giebel A, Kassenhaeuschen - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Spitze, Kassenhaeuschen - Dach A, Kassenhaeuschen - Dach B.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Kassenhaeuschen - Fensterrahmen, Kassenhaeuschen - Tuer.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antrieb - Lagerplatte, Antrieb - Servoplatte, Antrieb - Zahnrad Achse, Antrieb - Zahnrad Servo.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Anlaufscheibe, Mastfuss, Mast, Schirm, Behang, Sitz A, Sitz B, Antrieb - Wange.

### Funktionshinweise

- Sockel und Anlaufscheibe auf die Anlage, Messingrohr 4 mm durchstecken. Mastfuss, Mastwaende und Schirm auf das Rohr kleben - das alles dreht sich mit.
- Dach und Behang auf den Schirm, Sitze (je 2 Lagen) mit duennem Draht oder schwarzem Faden (Ketten ca. 40 mm) in die Loecher am Schirmrand haengen.
- Unter der Anlage: MG996R (360 Grad) mit Zahnraedern 30:30; Rad auf dem Rohr festkleben. Rundlauf ohne Sitze pruefen, dann mit kettenkarussell_steuerung.py fahren.

## Leuchtturm

60 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Leuchtturm - Gelaender.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Sockel, Waerterhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Waerterhaus - Traufwand A, Waerterhaus - Traufwand B, Waerterhaus - Giebel A, Waerterhaus - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Spant, Waerterhaus - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Kuppel, Spitze, Waerterhaus - Dach A, Waerterhaus - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Waerterhaus - Fensterrahmen, Waerterhaus - Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Galerie, Gelaender.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Turm, Laternensockel, Laterne, Laternenboden, Laternendecke.

### Funktionshinweise

- Turmflaechen (achteckig, nach oben verjuengt) um die drei Spanten kleben; Kanten mit Spachtel schliessen. Rote Baender sind als Flaeche graviert.
- Galerie, Gelaender und Laternensockel; den WS2812-Ring (8 LEDs, 32 mm) auf den Laternenboden kleben, Kabel durch die Spanten nach unten fuehren.
- Laternenfenster aus 1,5 mm (Fensterfolie innen), Laternendecke und Kuppel aufsetzen. Kennung in leuchtturm_steuerung.py waehlen (Drehfeuer, Blitz, Fl(2)).

## Ampelkreuzung

25 Laserteile.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Mitte, Arm, Gehweg Unterlage, Gehweg, Ampel, Ampel Rueckplatte, Ampel Fuss.

### Funktionshinweise

- Fahrbahnplatten auslegen; die Markierungen (Leitlinie, Fussgaengerfurt, Haltelinie, Pfeile) sind als Flaeche graviert und werden weiss gestrichen.
- Gehwege aus Unterlage und Belag (2 Lagen) an die Ecken kleben; die Bordsteinkante liegt so 2 Lagen ueber der Fahrbahn.
- SMD-LEDs 0603 rot/gelb/gruen von hinten in die Ampelkoepfe, Rueckplatte darueber, Lackdraht am Mast entlang durch die Steckfuesse nach unten. Steuerung: ampel_steuerung.py.

## Steinbruch

46 Laserteile.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Foerderband - Motorplatte.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Foerderband - Stuetze 1a, Foerderband - Stuetze 1b, Foerderband - Stuetze 2a, Foerderband - Stuetze 2b.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Brecherhaus - Bodenplatte, Halde - Boden.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Felswand, Seitenwand, Brecherhaus - Traufwand A, Brecherhaus - Traufwand B, Brecherhaus - Giebel A, Brecherhaus - Giebel B, Trichter - Wand.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Brecherhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Brecherhaus - Fensterrahmen.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Umlenktrommel, Motorplatte.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Sohle, Trichter - Rahmen, Wange, Kopftrommel, Gleitblech, Stuetze 1a, Stuetze 1b, Stuetze 2a, Stuetze 2b, Schotterhalde.

### Funktionshinweise

- Felswaende und Sohlen stufenweise mit den Seitenwaenden verkleben; Risse sind graviert, Fels grau-ocker lasieren.
- Brecherhaus bauen, Trichter aus 4 Flaechen auf das Dach.
- Foerderband: Wangen mit Stuetzen, Umlenktrommel (Scheiben verkleben) auf 2-mm-Draht, Kopftrommel mit D-Loch direkt auf die Welle des N20; Motorplatte aussen an die Wange.
- Gleitblech einkleben, Textilband 10 mm um beide Trommeln legen, endlos vernaehen/kleben und leicht spannen. Probelauf mit 3 V, dann foerderband_steuerung.py.

## Kieswerk

84 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Silotisch - Stuetze, Zufuehrband - Stuetze 1a, Zufuehrband - Stuetze 1b, Zufuehrband - Stuetze 2a, Zufuehrband - Stuetze 2b.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Waage - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Siebgeruest - Seite A, Siebgeruest - Seite B, Siebhaus - Traufwand A, Siebhaus - Traufwand B, Siebhaus - Giebel A, Siebhaus - Giebel B, Waage - Traufwand A, Waage - Traufwand B, Waage - Giebel A, Waage - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Silo - Deckel, Silo - Spant.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Siebhaus - Dach, Waage - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Siebhaus - Fensterrahmen, Waage - Fensterrahmen, Waage - Tuer.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Umlenktrommel, Silo-Band - Umlenktrommel.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Siebgeruest - Kopfplatte, Silo Mantel, Silo Trichter, Silotisch - Platte, Silotisch - Stuetze, Wange, Kopftrommel, Gleitblech, Stuetze 1a, Stuetze 1b und 6 weitere.

## Klaeranlage

56 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Belebungsbecken - Gelaender, Faulturm - Treppenturm, Raeumerbruecke - Laufsteg.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Nachklaerbecken - Boden, Belebungsbecken - Boden, Bodenplatte, Rechenhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Belebungsbecken - Wand vorn, Belebungsbecken - Wand hinten, Belebungsbecken - Wand links, Belebungsbecken - Wand rechts, Belebungsbecken - Wand Mitte, Traufwand A, Traufwand B, Giebel A, Giebel B, Rechenhaus - Traufwand A und 3 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Faulturm - Spant unten, Faulturm - Spant Mitte, Faulturm - Spant oben, Rechenhaus - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Rechenhaus - Dach A, Rechenhaus - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Rechenhaus - Fensterrahmen, Rechenhaus - Holztor.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Belebungsbecken - Steg, Belebungsbecken - Gelaender, Faulturm - Treppenturm.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Nachklaerbecken Mantel, Nachklaerbecken - Ring unten, Nachklaerbecken - Ring oben, Nachklaerbecken - Wasser, Mittelbauwerk, Raeumerbruecke - Traeger, Raeumerbruecke - Laufsteg, Raeumerbruecke - Fahrwerk, Belebungsbecken - Wasser, Faulturm Mantel und 1 weitere.

## Umspannwerk

79 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Grundplatte, Zaun hinten, Zaun links, Zaun rechts, Zaun vorn.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Grundplatte, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Trafo - Traufwand A, Trafo - Traufwand B, Trafo - Giebel A, Trafo - Giebel B, Portalmast - Seite A, Portalmast - Seite B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Trafo - Dach, Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Tuer.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Trafo - Kuehler, Trafo - Ausdehnungsgefaess, Trafo - Durchfuehrung, Portalmast - Fuss, Portal Traverse, Portal Isolatorkette, Zaun vorn, Zaun hinten, Zaun links, Zaun rechts.

## Winzerhaus

69 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Kelterhaus - Bodenplatte, Weinbergshaeuschen - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Weinberg - Rueckwand, Weinberg - Seitenwand, Traufwand A, Traufwand B, Giebel A, Giebel B, Kelterhaus - Traufwand A, Kelterhaus - Traufwand B, Kelterhaus - Giebel A, Kelterhaus - Giebel B und 4 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Kelterhaus - Dach-Stuetzgiebel, Weinbergshaeuschen - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Kelterhaus - Dach A, Kelterhaus - Dach B, Weinbergshaeuschen - Dach A, Weinbergshaeuschen - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Kelterhaus - Holztor, Kelterhaus - Fensterrahmen, Weinbergshaeuschen - Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Weinberg - Mauer, Weinberg - Terrasse, Weinberg - Rebzeile, Weinfass A, Weinfass B.

## Sportplatz

59 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Tribuene - Stuetze.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Vereinsheim - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Tor - Seite, Rueckwand, Vereinsheim - Traufwand A, Vereinsheim - Traufwand B, Vereinsheim - Giebel A, Vereinsheim - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Vereinsheim - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Vereinsheim - Fensterrahmen, Vereinsheim - Tuer.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Spielfeld, Tor - Rahmen, Tor - Netz, Wange, Sitzstufe, Setzstufe, Stuetze, Flutlicht, Flutlicht Rueckplatte, Flutlicht Fuss und 1 weitere.

## Freibad

65 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Sprungturm - Leiter, Sprungturm - Stuetze.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Becken - Boden, Umgang - Sockel vorn, Umgang - Sockel hinten, Umgang - Sockel links, Umgang - Sockel rechts, Sprungbrett 1m - Sockel, Bodenplatte, Kiosk - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Becken - Wand vorn, Becken - Wand hinten, Becken - Wand links, Becken - Wand rechts, Traufwand A, Traufwand B, Giebel A, Giebel B, Kiosk - Traufwand A, Kiosk - Traufwand B und 2 weitere.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Kiosk - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Kiosk - Tuer.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Becken - Wasser, Beckenumgang, Startblock, Sprungturm - Plattform, Sprungturm - Stuetze, Sprungturm - Leiter, Sprungbrett 3m, Sprungbrett 1m, Liegewiese, Sonnenschirm A und 1 weitere.

## Campingplatz

66 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Wohnwagen - Boden, Rezeption - Bodenplatte, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Wohnwagen - Seite A, Wohnwagen - Seite B, Zelt - Giebel vorn, Zelt - Giebel hinten, Rezeption - Traufwand A, Rezeption - Traufwand B, Rezeption - Giebel A, Rezeption - Giebel B, Traufwand A, Traufwand B und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Rezeption - Dach-Stuetzgiebel, Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Rezeption - Dach A, Rezeption - Dach B, Dach A, Dach B, Zelt - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Rezeption - Fensterrahmen, Rezeption - Tuer, Fensterrahmen, Tuer.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Wohnwagen - Rad.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Wohnwagen - Huelle, Wohnwagen - Deichsel, Hecke, Hecke Fuss.

## Portaldrehkran

59 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, SG90, Schrittmotor, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Drehwerk - Drehkranz, Drehwerk - Servoplatte, Drehwerk - Servorad, Fahrwerk - Antriebsplatte, Fahrwerk - Fussplatte A, Fahrwerk - Fussplatte B, Fahrwerk - Laengstraeger A, Fahrwerk - Laengstraeger B, Portal - Deck.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Drehwerk - Seiltrommel Bordscheibe, Fahrwerk - Riemenhalter.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fussplatte A, Fussplatte B.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Drehwerk Kranhaus - Traufwand A, Drehwerk Kranhaus - Traufwand B, Drehwerk Kranhaus - Giebel A, Drehwerk Kranhaus - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Drehwerk Kranhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Drehwerk Kranhaus - Fensterrahmen, Drehwerk Kranhaus - Tuer.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Drehwerk - Steg.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antriebsplatte, Drehwerk - Seilrolle, Drehwerk - Seiltrommel Bordscheibe, Drehwerk - Seiltrommel Trommel, Drehwerk - Servorad, Drehwerk - Servoplatte.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kranschiene, Laengstraeger A, Laengstraeger B, Riemenhalter, Sensorblock, Spurscheibe, Portal - Rahmen, Portal - Deck, Portal - Kastenboden, Drehwerk - Anlaufscheibe und 5 weitere.

### Funktionshinweise

- Kranschienen parallel aufkleben (Abstand mit dem Fahrwerk pruefen), Riemenhalter und Sensorblock an den Bahnenden stapeln.
- Fahrwerk: Laengstraeger mit Laufraedern 623ZZ (M3, Spurscheibe innen), Antriebsplatte mit 28BYJ-48, Riemenscheibe und zwei 623ZZ-Umlenkrollen, Fussplatten oben. Riemen durch die Omega-Schlaufe fuehren und an beiden Enden spannen.
- Portalrahmen auf die Fussplatten, Kastenboden, Servoplatte mit SG90 und Deck. Messingrohr mit Drehkranz, oben Drehbuehne, Kranhaus mit Winde (FS90R) und Ausleger.

## Brueckenkran

110 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, SG90, Schrittmotor, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Brueckenfahrwerk - Antriebsplatte, Brueckenfahrwerk - Fussplatte A, Brueckenfahrwerk - Fussplatte B, Brueckenfahrwerk - Laengstraeger A, Brueckenfahrwerk - Laengstraeger B, Katzdrehwerk - Drehkranz, Katzdrehwerk - Servoplatte, Katzdrehwerk - Servorad, Katze - Deck, Katzfahrwerk - Antriebsplatte, Katzfahrwerk - Fussplatte A, Katzfahrwerk - Fussplatte B ....

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Brueckenfahrwerk - Riemenhalter, Katzdrehwerk - Seiltrommel Bordscheibe, Katzfahrwerk - Riemenhalter, Kranbahn - Stuetze.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fussplatte A, Fussplatte B, Katzfahrwerk - Fussplatte A, Katzfahrwerk - Fussplatte B.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Katzdrehwerk Kranhaus - Traufwand A, Katzdrehwerk Kranhaus - Traufwand B, Katzdrehwerk Kranhaus - Giebel A, Katzdrehwerk Kranhaus - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Katzdrehwerk Kranhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Katzdrehwerk Kranhaus - Fensterrahmen, Katzdrehwerk Kranhaus - Tuer.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Katzdrehwerk - Steg.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antriebsplatte, Katzfahrwerk - Antriebsplatte, Katzdrehwerk - Seilrolle, Katzdrehwerk - Seiltrommel Bordscheibe, Katzdrehwerk - Seiltrommel Trommel, Katzdrehwerk - Servorad, Katzdrehwerk - Servoplatte.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kranbahn - Traeger, Kranbahn - Gurt, Kranbahn - Schiene, Kranbahn - Stuetze, Kranbahn - Fuss, Laengstraeger A, Laengstraeger B, Riemenhalter, Sensorblock, Spurscheibe und 18 weitere.

### Funktionshinweise

- Kranbahn: Stuetzen auf die Fuesse, Traeger und Gurt darauf, Kranschienen oben; Riemenhalter auf Gurt 1 (breite Seite).
- Bruecke: Fahrwerk wie beim Portaldrehkran, darauf die zwei Blechtraeger mit Katzschienen, Querverbaenden und Endplatten (Riemenhalter der Katze).
- Katze: zweites Fahrwerk auf den Katzschienen, Kasten mit SG90-Drehantrieb, darauf Drehwerk mit Kranhaus, Winde und Ausleger. Litze in Schlaufen fuehren.

## Schaufelradbagger

138 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): SG90, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Abwurfband - Bock hinten, Abwurfband - Bock vorn, Abwurfband - Motorplatte, Ausleger - Bock, Ausleger - Motorplatte, Drehwerk - Drehkranz, Drehwerk - Servorad, Oberbau - Drehbuehne, Raupe links - Motorhalter, Raupe rechts - Motorhalter, Unterbau - Deck, Unterbau - Servoplatte.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Ausleger - Auslegerband, Ausleger - Gurt, Ausleger - Steg, Gegengewicht - Ausleger, Mast - Kopf, Mast - Stab.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Unterbau - Boden, Schurre - Boden, Fuehrerhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Unterbau - Stirnwand vorn, Unterbau - Stirnwand hinten, Maschinenhaus - Traufwand A, Maschinenhaus - Traufwand B, Maschinenhaus - Giebel A, Maschinenhaus - Giebel B, Schurre - Wand, Schurre - Rueckwand, Uebergabe - Wand, Uebergabe - Rueckwand und 4 weitere.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Maschinenhaus - Dach, Fuehrerhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Maschinenhaus - Fensterrahmen, Maschinenhaus - Tuer, Fuehrerhaus - Fensterrahmen.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Ausleger - Steg.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Raupe links - Rad Antrieb, Raupe links - Rad Lauf, Raupe links - Motorhalter, Raupe rechts - Rad Antrieb, Raupe rechts - Rad Lauf, Raupe rechts - Motorhalter, Unterbau - Servoplatte, Drehwerk - Servorad, Ausleger - Motorplatte, Schaufelrad - Scheibe und 3 weitere.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Raupe links - aussen, Raupe links - innen, Raupe rechts - aussen, Raupe rechts - innen, Unterbau - Deck, Drehwerk - Drehkranz, Oberbau - Anlaufscheibe, Oberbau - Drehbuehne, Oberbau - Elektronikboden, Ausleger - Bock und 14 weitere.

### Funktionshinweise

- Unterbau: innere Raupenwaende mit Stirnwaenden, Boden, Servoplatte (SG90) und Deck; N20 an die Motorhalter, Raeder (Scheiben verkleben) auf die Wellen bzw. M3-Schrauben, aeussere Raupenwaende davor.
- Messingrohr 4 mm mit Drehkranz durch Deck und Servoplatte, Servorad auf den SG90-Hebel; oben Anlaufscheibe und Drehbuehne auf das Rohr kleben.
- Oberbau: Maschinenhaus, Ausleger-Boecke, Schaufelradausleger mit Auslegerband und Motorplatte, N20 quer durch die Spitze, Schaufelrad auf die Welle, Mast mit Abspannfaeden, Gegengewicht.
- Materialweg wie beim Vorbild: Schurre (Boden, 2 Waende, Rueckwand) neben dem Rad auf den Ausleger kleben, unteres Ende knapp ueber dem Auslegerband. Uebergabe (Rutsche, 2 Waende, Rueckwand) vor den Ausleger-Boecken unter das Auslegerende kleben.
- Abwurfband mit den Boecken vorn und hinten auf die verlaengerte Drehbuehne: Umlenktrommel unter dem Ende der Uebergabe-Rutsche, N20 wie bisher an der Kopftrommel hinten.
- Elektronik: Akku auf den Boden des Maschinenhauses, ESP32, 2 x DRV8833 und Step-down auf den Elektronikboden; Sketch aufspielen, mit dem WLAN TiH0-Bagger verbinden, http://192.168.4.1.
- Dach des Maschinenhauses nur aufsetzen (kleine Magnete), Balancerstecker des Akkus zur hinteren Tuer fuehren. Laden mit einem 2S-Balancer-Ladegeraet, hoechstens 0,8 A, nicht unbeaufsichtigt (siehe Anleitung).

## CarSystem Fahrbahn

8 Laserteile.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Unterlage, Deckschicht, Gerade - Unterlage, Gerade - Deckschicht, Kurve - Unterlage, Kurve - Deckschicht.

## CarSystem Ladestation

26 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Ladedach - Stuetze.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Technikhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Technikhaus - Traufwand A, Technikhaus - Traufwand B, Technikhaus - Giebel A, Technikhaus - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Technikhaus - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Technikhaus - Tuer.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Abzweig - Unterlage, Abzweig - Deckschicht, Ladestation - Unterlage, Ladestation - Deckschicht, Einmuendung - Unterlage, Einmuendung - Deckschicht, Stuetze, Fuss, Blende, Ladesaeule.

### Funktionshinweise

- Rillen in den Unterlagen tief gravieren oder nachschneiden, Fahrdraht einkleben; Markenmagnete 3 x 1 mm mit der richtigen Seite nach oben einkleben (Sueden = Halt, Norden = Melden).
- Abzweig: Zunge aus Stahldraht mit Drehstift einsetzen, Stift an der Spitze durch den Bogenschlitz zum SG90 unter der Anlage; Deckschichten aufkleben.
- Kupferband 5 mm auf die Markierungen des Ladeplatzes, Zuleitungen durch die Bohrungen; Ladedach, Ladesaeule und Technikhaus aufstellen. Zentrale (ESP32) anschliessen.

## CarSystem Fahrzeuge

44 Laserteile.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Bus - Achshalter A, Bus - Achshalter B, Bus - Chassis, Bus - Motorbock, Lkw - Achshalter A, Lkw - Achshalter B, Lkw - Chassis, Lkw - Motorbock.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Bus - Seite rechts, Bus - Seite links, Bus - Front.
2. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Bus - Dach.
3. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Bus - Motorbock, Bus - Rad, Motorbock, Rad.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Bus - Chassis, Bus - Lenkschemel, Bus - Achshalter A, Bus - Lenkachse A, Bus - Achshalter B, Bus - Lenkachse B, Bus - Heck, Chassis, Lenkschemel, Achshalter A und 12 weitere.

### Funktionshinweise

- Chassis mit Achshaltern und Hinterachse, N20 mit Schnecke auf das Schneckenrad; Lenkschemel mit Vorderachse und Lenkmagnet vorn (1 mm ueber der Fahrbahn).
- Hall-Sensor in den Ausschnitt (nach unten), Ladekontakte aus Phosphorbronze in die Bohrungen, Elektronik (ESP32-C3, TP4056, LiPo, MOSFET) auf das Chassis. LiPo 1S 502030 (250 mAh) oder 602040 (450 mAh); am TP4056 R_PROG auf 5,1 bzw. 3 kOhm tauschen (ab Werk 1 A, zu viel).
- Aufbau aufsetzen; Sketch fahrzeug.ino mit eigener Fahrzeugnummer aufspielen, HALL_RUHE_MV einmessen.

## CarSystem PKW

51 Laserteile.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seite rechts, Seite links, Kombi - Seite rechts, Kombi - Seite links, Transporter - Seite rechts, Transporter - Seite links.
2. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Rad, Kombi - Rad, Transporter - Rad.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Huelle, Chassis, Lenkschemel, Achshalter A, Lenkachse A, Achshalter B, Lenkachse B, Kombi - Huelle, Kombi - Chassis, Kombi - Lenkschemel und 11 weitere.

### Funktionshinweise

- Chassis mit Achshaltern und Hinterachse (Draht 1,5 mm), Mikromotor mit Schnecke; Lenkschemel mit Vorderachse und Lenkmagnet.
- Elektronik nach PKW_ohne_Funk_Schaltung.txt: Akku (Limousine/Kombi 1S 401230, Transporter 601230) mit TP4056, R_PROG auf 10 kOhm tauschen (ab Werk 1 A, zu viel), oder 2 Superkondensatoren; DRV5032 links unten, MOSFET, Schalter, Ladekontakte.
- Seitenteile aufkleben, Huelle (Biegeholz) ueber Heck, Dach und Front biegen und einkleben; Fenster von innen hinterlegen.

## CarSystem Portalhubwagen

47 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): SG90, Servo.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Portalhubwagen Kabine - Bodenplatte, Portalhubwagen Container - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seite aussen rechts, Seite innen rechts, Seite aussen links, Seite innen links, Portalhubwagen Kabine - Traufwand A, Portalhubwagen Kabine - Traufwand B, Portalhubwagen Kabine - Giebel A, Portalhubwagen Kabine - Giebel B, Portalhubwagen Maschinenhaus - Traufwand A, Portalhubwagen Maschinenhaus - Traufwand B und 6 weitere.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Portalhubwagen Kabine - Dach, Portalhubwagen Maschinenhaus - Dach, Portalhubwagen Container - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Portalhubwagen Kabine - Fensterrahmen, Portalhubwagen Maschinenhaus - Fensterrahmen, Portalhubwagen Maschinenhaus - Tuer.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Rad rechts, Rad links, Servobock.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Sensorklotz, Schemelboden rechts, Schemeldeckel rechts, Schemelboden links, Schemeldeckel links, Tastarm, Oberdeck, Hubtrommel Bord, Hubtrommel Kern, Spreader und 1 weitere.

### Funktionshinweise

- Seitenrahmen: Innen- und Aussenwand auf den Schemelboden, N20-Schneckengetriebemotor hinten innen, Abtriebswelle durch die Aussenwand, Rad (3 Scheiben + O-Ring) aussen aufstecken; Schemeldeckel. Vorn Kugelrollen an den Schemelboden (M2).
- Rechter Schemelboden: Tastarm mit Lenkmagnet (M2-Drehpunkt) unter den Boden, Hall-Sensor fuer den Winkel ueber dem Drehpunkt; Sensorklotz mit Marken-Sensor vorn an der Lasche; Ladekontakte aus Phosphorbronze.
- Oberdeck auf die Seitenrahmen, Servobock mit SG90, Hubtrommel auf den Servohebel; Spreader mit den Zapfen in die Schlitze der Innenwaende, Hubseil von der Trommel durch das Oberdeck.
- Maschinenhaus (Akku 602040, TP4056 mit R_PROG 3 kOhm, ESP32-C3, DRV8833, MOSFET) und Kabine aufsetzen; Sketch portalhubwagen.ino aufspielen, ARM_MITTE_MV und HALL_RUHE_MV einmessen.

## Containerbruecke

89 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, Schrittmotor.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Bruecke - Endtraeger, Hubwerk - Lagerwange, Hubwerk - Motorplatte, Hubwerk - Ritzel, Hubwerk - Zahnrad, Katze - Deck, Katze - Seitenwand, Portal - Stuetze A, Portal - Stuetze B, Portalfahrwerk - Antriebsplatte, Portalfahrwerk - Fussplatte A, Portalfahrwerk - Fussplatte B ....

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Portalfahrwerk - Riemenhalter.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fussplatte A, Fussplatte B, Kabine - Bodenplatte, Beispielcontainer - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Maschinenhaus - Traufwand A, Maschinenhaus - Traufwand B, Maschinenhaus - Giebel A, Maschinenhaus - Giebel B, Katze - Seitenwand, Kabine - Traufwand A, Kabine - Traufwand B, Kabine - Giebel A, Kabine - Giebel B, Beispielcontainer - Traufwand A und 3 weitere.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Maschinenhaus - Dach, Kabine - Dach, Beispielcontainer - Dach.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Maschinenhaus - Fensterrahmen, Maschinenhaus - Tuer, Kabine - Fensterrahmen.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Antriebsplatte, Hubwerk - Lagerwange, Hubwerk - Zahnrad, Hubwerk - Motorplatte, Spreader - Fuehrung.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kranschiene, Laengstraeger A, Laengstraeger B, Riemenhalter, Sensorblock, Portal - Stuetze A, Portal - Stuetze B, Bruecke - Traeger, Bruecke - Endtraeger, Bruecke - Laufschiene und 13 weitere.

### Funktionshinweise

- Kranschienen aussen neben Gleis 1 und der Abstellflaeche (Spurabstand 77,5 mm), Riemenhalter an den Enden; Portalfahrwerk wie beim Portaldrehkran, Laufraeder MF105ZZ auf M5-Schrauben (Bund innen an der Schiene).
- Portalstuetzen A und B auf die Fussplatten; Traeger oben auflegen, Endtraeger dazwischen, Laufschienen unten innen, Zahnstangenleiste und Zahnstange an Traeger 1 (Zaehne nach unten). Maschinenhaus mit Boden oben auf die Bruecke.
- Katze: Seitenwaende mit je zwei MF105ZZ auf M5-Schrauben, Fahrmotor 28BYJ-48 an Seitenwand 1, Ritzel auf die Welle; Deck einsetzen, Hubwerk (Lagerwangen, Trommel auf 3-mm-Achse, Zahnrad, 28BYJ-48 mit Ritzel) auf das Deck, Kabine darunter. Katze von der Seite auf die Laufschienen setzen, Ritzel greift in die Zahnstange.
- Spreader mit Haftmagnet an zwei Hubseilen; in jeden Container eine Stahl-Unterlegscheibe M4 in die Dachmitte kleben.

## Bahnuebergang

47 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Schalthaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Front, Rueckwand, Stirn A, Stirn B, Strasse - Front, Strasse - Rueckwand, Strasse - Stirn A, Strasse - Stirn B, Schrankenantrieb - Traufwand A, Schrankenantrieb - Traufwand B und 6 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Rippe, Strasse - Rippe.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Abdeckung, Strasse - Abdeckung, Schrankenantrieb - Dach, Schalthaus - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Schalthaus - Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schraege, Schraege Seite, Strasse - Schraege, Strasse - Schraege Seite, Gleisfuellung innen A, Gleisfuellung innen B, Gleisfuellung aussen A, Gleisfuellung aussen B, Schrankenbaum, Lichtzeichen und 2 weitere.

### Funktionshinweise

- Strassenrampen bauen; die Oberkante muss genau auf Schienenhoehe liegen (BU['so'] am eigenen Gleis nachmessen, sonst Lagen unterlegen).
- Gleisfuellung zwischen und neben die Schienen kleben; die Mitte bleibt frei, damit der Schleifer die Punktkontakte erreicht. Mit einer Lok mit Schleifer probefahren, bevor geklebt wird.
- Schrankenbaum auf 1-mm-Messingdraht kleben, Draht im Antriebsgehaeuse frei drehbar. Baeume rot-weiss streifen (die Flaechengravur markiert die roten Felder).
- SG90 im Servohalter unter der Anlage; 0,8-mm-Federstahldraht durch ein Langloch in der Anlagenplatte zum Haken am kurzen Baumende fuehren. Servo zieht = Schranke oeffnet.
- SMD-LEDs 0603 (oben gelb, unten rot) von hinten in die Lichtzeichen kleben, Lackdraht durch die Kerbe der Rueckplatte am Mast entlang nach unten fuehren.

## Signalbruecke

16 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Lichtsignal, Signalbruecke - Laufsteg, Stuetze - Fussplatte, Stuetze - Seite A, Stuetze - Seite B.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fussplatte, Stuetze - Fussplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seite A, Seite B, Stuetze - Seite A, Stuetze - Seite B.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Signalbruecke - Traeger, Signalbruecke - Laufsteg, Lichtsignal.

## Prellboecke Gleissperren

28 Laserteile.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Holzprellbock Wange, Holzprellbock Prellbalken, Holzprellbock Schwelle, Stahlprellbock Schiene, Stahlprellbock Querhaupt, Stahlprellbock Puffer, Gleissperre Sperrschuh, Gleissperre Signal, Gleissperre Signal Fuss.

## Oberleitung

20 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Mast, Mast Fuss, Quertragwerk Mast, Quertragwerk Mast Fuss.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Mast, Mast Fuss, Quertragwerk Mast, Quertragwerk Mast Fuss, Quertragwerk Joch, Quertragwerk Haenger.

## Lokleitung Bw

53 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Werkstatt Bw - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Werkstatt Bw - Traufwand A, Werkstatt Bw - Traufwand B, Werkstatt Bw - Giebel A, Werkstatt Bw - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Werkstatt Bw - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Werkstatt Bw - Dach A, Werkstatt Bw - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Werkstatt Bw - Holztor, Werkstatt Bw - Fensterrahmen.

## Gasometer

18 Laserteile.

### Bauschritte

1. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Gasbehaelter - Spant unten, Gasbehaelter - Spant mitte, Gasbehaelter - Spant oben, Gasbehaelter - Deckel.
2. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Gasbehaelter Mantel, Gasbehaelter Kuppel , Grundring, Laufring, Saeule.

## Kuehlturm

33 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Kuehlturm - V-Stuetze.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fundamentring.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Spant Fuss, Spant Mitte, Spant Taille, Spant Kopf.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kuehlturm unten Mantel, Kuehlturm oben Mantel, V-Stuetze.

## Zeche

46 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Foerdergeruest - Seilscheibenbuehne, Seilscheibe, Seilscheibe Achse - Stellring, Seilscheibe Lagerbock, Strebe.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Foerdermaschinenhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Foerdergeruest - Seite A, Foerdergeruest - Seite B, Traufwand A, Traufwand B, Giebel A, Giebel B, Foerdermaschinenhaus - Traufwand A, Foerdermaschinenhaus - Traufwand B, Foerdermaschinenhaus - Giebel A, Foerdermaschinenhaus - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Foerdermaschinenhaus - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Foerdermaschinenhaus - Dach A, Foerdermaschinenhaus - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Foerdermaschinenhaus - Fensterrahmen, Foerdermaschinenhaus - Tuer.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Foerdergeruest - Seilscheibenbuehne, Seilscheibe, Seilscheibe Lagerbock, Seilscheibe Achse - Stellring.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Strebe.

### Funktionshinweise

- Seilscheiben auf ihren Achsen frei drehbar lassen; Foerderseil aus Zwirn zum Schluss.

## Ziegelei

21 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Ziegelei Schornstein - Fussplatte, Trockenschuppen - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Ziegelei Schornstein - Seite A, Ziegelei Schornstein - Seite B, Trockenschuppen - Traufwand A, Trockenschuppen - Traufwand B, Trockenschuppen - Giebel A, Trockenschuppen - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Trockenschuppen - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Trockenschuppen - Dach A, Trockenschuppen - Dach B.

## Brauerei

87 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Gaerkeller - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Darrturm - Seite A, Darrturm - Seite B, Gaerkeller - Traufwand A, Gaerkeller - Traufwand B, Gaerkeller - Giebel A, Gaerkeller - Giebel B und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Gaerkeller - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Darrhaube - Dachflaeche, Gaerkeller - Dach A, Gaerkeller - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Gaerkeller - Fensterrahmen, Gaerkeller - Holztor.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Darrturm - Kopfplatte, Bierfass Boden.

## Hafen

155 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): 28BYJ, SG90, Schrittmotor, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Hafenkran Drehwerk - Drehkranz, Hafenkran Drehwerk - Servoplatte, Hafenkran Drehwerk - Servorad, Hafenkran Fahrwerk - Antriebsplatte, Hafenkran Fahrwerk - Fussplatte A, Hafenkran Fahrwerk - Fussplatte B, Hafenkran Fahrwerk - Laengstraeger A, Hafenkran Fahrwerk - Laengstraeger B, Hafenkran Portal - Deck.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Hafenkran Drehwerk - Seiltrommel Bordscheibe, Hafenkran Fahrwerk - Riemenhalter, Speicher - Bodenplatte, Speicher - Dach A, Speicher - Dach B, Speicher - Dach-Stuetzgiebel, Speicher - Fensterrahmen, Speicher - Giebel A, Speicher - Giebel B, Speicher - Holztor, Speicher - Traufwand A, Speicher - Traufwand B ....

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Hafenkran Fahrwerk - Fussplatte A, Hafenkran Fahrwerk - Fussplatte B.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Kaimauer - Front, Traufwand A, Traufwand B, Giebel A, Giebel B, Hafenkran Drehwerk Kranhaus - Traufwand A, Hafenkran Drehwerk Kranhaus - Traufwand B, Hafenkran Drehwerk Kranhaus - Giebel A, Hafenkran Drehwerk Kranhaus - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Kaimauer - Rippe, Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Kaimauer - Abdeckung, Dach A, Dach B, Hafenkran Drehwerk Kranhaus - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Hafenkran Drehwerk Kranhaus - Fensterrahmen, Hafenkran Drehwerk Kranhaus - Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Hafenkran Drehwerk - Steg.
7. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Hafenkran Fahrwerk - Antriebsplatte, Hafenkran Drehwerk - Seilrolle, Hafenkran Drehwerk - Seiltrommel Bordscheibe, Hafenkran Drehwerk - Seiltrommel Trommel, Hafenkran Drehwerk - Servorad, Hafenkran Drehwerk - Servoplatte.
8. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Poller Scheibe, Windenausleger, Hafenkran Kranschiene, Hafenkran Fahrwerk - Laengstraeger A, Hafenkran Fahrwerk - Laengstraeger B, Hafenkran Fahrwerk - Riemenhalter, Hafenkran Fahrwerk - Sensorblock, Hafenkran Fahrwerk - Spurscheibe, Hafenkran Portal - Rahmen, Hafenkran Portal - Deck und 9 weitere.

### Funktionshinweise

- Hafenkran = Portaldrehkran auf der Kaimauer: Kranschienen parallel auf die Kaiabdeckung, Fahrwerk (28BYJ-48, GT2-Riemen in Omega-Schlaufe, Riemen an beiden Bahnenden gespannt), Portalrahmen, Kasten mit SG90-Drehantrieb, Drehbuehne, Kranhaus mit Winde (FS90R) und Ausleger wie beim Portaldrehkran.
- Lasthebemagnet: Elektro-Haftmagnet 20 x 15 mm (5 V) in die Ringe kleben, Deckel drauf, die zwei Adern durch die Deckelloecher zum Haken. Als Hubseil zwei verdrillte Kupferlackdraehte 0,1 mm (fuehren zugleich den Strom).
- Steuerung: kranfahrt_steuerung.py --modell hafenkran (Fahren, Drehen, Heben, Magnet, Adressen ab 293). Stromzufuehrung zum fahrenden Kran als Litzenschlaufe.

## Tanklager

40 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Fuellbruecke Laufsteg, Tank - Leiter.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Fuellbruecke Turm - Seite A, Fuellbruecke Turm - Seite B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Tank - Spant unten, Tank - Spant oben, Tank - Deckel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Tuer, Fensterrahmen.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Tank Mantel, Tank Kuppel , Tank - Leiter, Auffangwanne vorn, Auffangwanne hinten, Auffangwanne links, Auffangwanne rechts, Fuellbruecke Traeger, Fuellbruecke Laufsteg, Fuellarm.

## Feuerwehr

42 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Schlauchturm - Seite A, Schlauchturm - Seite B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Schlauchturm Helm - Dachflaeche.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Holztor, Fensterrahmen, Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schlauchturm - Kopfplatte, Sirene A, Sirene B.

## Haeuserzeile

120 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Haus - Bodenplatte, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Haus - Traufwand A, Haus - Traufwand B, Haus - Giebel A, Haus - Giebel B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Haus - Dach-Stuetzgiebel, Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Haus - Dach A, Haus - Dach B, Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Haus - Fensterrahmen, Haus - Tuer, Fensterrahmen, Tuer.

## Bauernhof Nebengebaeude

55 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Scheune - Bodenplatte, Bodenplatte, Holzschuppen - Bodenplatte, Huehnerstall - Bodenplatte, Misthaufen - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Scheune - Traufwand A, Scheune - Traufwand B, Scheune - Giebel A, Scheune - Giebel B, Traufwand A, Traufwand B, Giebel A, Giebel B, Holzschuppen - Traufwand A, Holzschuppen - Traufwand B und 10 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Scheune - Dach-Stuetzgiebel, Dach-Stuetzgiebel, Huehnerstall - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Scheune - Dach A, Scheune - Dach B, Dach A, Dach B, Holzschuppen - Dach, Huehnerstall - Dach A, Huehnerstall - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Scheune - Holztor, Fensterrahmen, Holztor, Huehnerstall - Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Holzstapel, Huehnerleiter.

## Rathaus

55 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Dachreiter - Querwand, Dachreiter - Laengswand.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Dachreiter - Deckel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Dachreiter Helm - Dachflaeche, Dachreiter - Spitze.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Balkon, Balkongelaender, Balkonkonsole.

## Schule Post Polizei

96 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Post - Bodenplatte, Polizei - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Schulglocke - Querwand, Schulglocke - Laengswand, Post - Traufwand A, Post - Traufwand B, Post - Giebel A, Post - Giebel B und 4 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Schulglocke - Deckel, Post - Dach-Stuetzgiebel, Polizei - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Schulglocke Helm - Dachflaeche, Schulglocke - Spitze, Post - Dach A, Post - Dach B, Polizei - Dach A, Polizei - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor, Post - Fensterrahmen, Post - Tuer, Polizei - Fensterrahmen, Polizei - Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Post - Schild, Post - Briefkasten, Polizei - Lampe.

## Laeden

57 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Baeckerei - Bodenplatte, Metzgerei - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Baeckerei - Traufwand A, Baeckerei - Traufwand B, Baeckerei - Giebel A, Baeckerei - Giebel B, Metzgerei - Traufwand A, Metzgerei - Traufwand B und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Baeckerei - Dach-Stuetzgiebel, Metzgerei - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Baeckerei - Dach A, Baeckerei - Dach B, Metzgerei - Dach A, Metzgerei - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Baeckerei - Fensterrahmen, Baeckerei - Tuer, Metzgerei - Fensterrahmen, Metzgerei - Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Markise, Markise Seite, Baeckerei - Markise, Baeckerei - Markise Seite, Metzgerei - Markise, Metzgerei - Markise Seite.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schild, Baeckerei - Schild, Metzgerei - Schild.

## Autowerkstatt Garagen

37 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Werkstattbuero - Bodenplatte, Garagenzeile - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Werkstattbuero - Traufwand A, Werkstattbuero - Traufwand B, Werkstattbuero - Giebel A, Werkstattbuero - Giebel B, Garagenzeile - Traufwand A, Garagenzeile - Traufwand B und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Werkstattbuero - Dach, Garagenzeile - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Rolltor, Fensterrahmen, Werkstattbuero - Fensterrahmen, Werkstattbuero - Tuer, Garagenzeile - Rolltor.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Werkstatt - Schild.

## Parkhaus

61 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Stuetze, Treppenhaus - Seite A, Treppenhaus - Seite B.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Ebene.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seite A, Seite B.
3. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Bruestung vorn, Bruestung hinten, Bruestung links, Bruestung rechts, Rampe.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Stuetze.

## Kapelle Wegkreuz Bildstock

30 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Wegkreuz - Sockel.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Glockentuerm - Querwand, Glockentuerm - Laengswand.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Glockentuerm - Deckel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Glockentuerm Helm - Dachflaeche, Glockentuerm - Spitze.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Holztor.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Wegkreuz, Bildstock Lage.

## Windmuehle

33 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Fluegel, Galerie Gelaender Mantel, Windmuehle Fluegelwelle - Stellring.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Mantel-Feld, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Kopfring, Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Galerie, Galerie Gelaender Mantel, Galerie Kopfband.
6. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Fluegel, Wellenkopf, Windmuehle Fluegelwelle - Stellring.

### Funktionshinweise

- Fluegelwelle nicht verleimen, nur die Fluegel auf der Welle; die Kappe ist drehbar aufgesetzt.

## Felswaende Stuetzmauern

22 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Felswand - Grundplatte, Stuetzmauer - Pfeilervorlage, Stuetzmauer - Stuetze.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Felswand - Grundplatte, Pfeilervorlage, Stuetzmauer - Pfeilervorlage.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Felswand - Relief, Wand, Stuetzmauer - Wand.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Abdeckung, Stuetzmauer - Abdeckung.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Stuetze, Stuetzmauer - Stuetze.

## Zaeune Gelaender

13 Laserteile.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Jaegerzaun, Lattenzaun, Bahnzaun, Stahlgelaender, Gartentor.

## Masten Trafoturm

28 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Trafoturm - Ausleger.

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seite A, Seite B.
2. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Trafoturm Dach - Dachflaeche.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Telegrafenmast, Telegrafenmast Fuss, Strommast, Strommast Fuss, Kopfplatte, Ausleger.

## Bootshaus Steg

48 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Boot - Dolle L, Boot - Dolle R, Boot - Ducht, Boot - Heckbank, Boot - Lage, Boot - Paddel, Boot - Riemen, Boot - Sitz, Bootshaus - Dach A, Bootshaus - Dach B, Bootshaus - Dach-Stuetzgiebel, Bootshaus - Fensterrahmen ....

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Bootshaus - Traufwand A, Bootshaus - Traufwand B, Bootshaus - Giebel A, Bootshaus - Giebel B.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Bootshaus - Dach-Stuetzgiebel.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Bootshaus - Dach A, Bootshaus - Dach B.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Bootshaus - Fensterrahmen, Bootshaus - Tuer.
5. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Gelaender.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Belag, Pfahl, Boot - Lage, Boot - Ducht, Boot - Heckbank, Boot - Riemen, Boot - Dolle L, Boot - Dolle R, Boot - Sitz, Boot - Paddel.

### Funktionshinweise

- Boote: die Rumpflagen von unten nach oben stapeln (Lage 1 ist der volle Boden), Duchten und Heckbank einkleben, Dollen auf den Bordrand.
- Riemen bzw. Paddel lose ins Boot legen. Boote innen holzfarben, aussen weiss oder dunkelgruen streichen.

## Hochsitz Jagdhuette

27 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Hochsitz Bock, Hochsitz Leiter.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Kanzel - Traufwand A, Kanzel - Traufwand B, Kanzel - Giebel A, Kanzel - Giebel B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Kanzel - Dach A, Kanzel - Dach B, Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Hochsitz Bock, Hochsitz Boden, Hochsitz Leiter, Holzpolter Stirn A, Holzpolter Stirn B, Holzpolter Kern.

## Spielplatz Schrebergarten

42 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Rutsche Leiter, Schaukel Bock, Wippe Bock.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schaukel Bock, Schaukel Balken, Schaukel Sitz, Rutsche Leiter, Rutsche Bahn, Rutsche Podest, Wippe, Wippe Bock, Sandkasten, Hochbeet Brett und 3 weitere.

## Baeume Hecken Straeucher

32 Laserteile.

### Bauschritte

1. **Zubehoer:** Restliche Teile anbauen.  
   Teile: A, B, Baum obst - A, Baum obst - B, Baum birke - A, Baum birke - B, Baum weide - A, Baum weide - B, Baum kiefer - A, Baum kiefer - B und 7 weitere.

## TiRail Pi Gehaeuse

15 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach.
4. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Fuehrungsrahmen.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Attika, Abstandsring.

## TiRail Servohalter SG90

33 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): SG90.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Servohalter - Grundplatte, Servohalter - Knotenblech, Servohalter - Servoplatte.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Grundplatte, Servohalter - Grundplatte.
2. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Servoplatte, Servohalter - Servoplatte.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Knotenblech, Servohalter - Knotenblech, Bohrschablone.

### Funktionshinweise

- Servohalter (3 mm) unter die Anlagenplatte schrauben, Stelldraht 0,8 mm Federstahl.

## TiRail Stellpult

6 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Boden.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seitenwange, Rueckwand, Frontleiste.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Pultplatte.

## Weichenantrieb SG90

4 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): SG90, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Servohalter - Grundplatte, Servohalter - Knotenblech, Servohalter - Servoplatte.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Grundplatte.
2. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Servoplatte.
3. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Knotenblech.

### Funktionshinweise

- Servohalter (3 mm) unter die Anlagenplatte schrauben, Stelldraht 0,8 mm Federstahl.

## Signale SMD

44 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Blocksignal - Front, Blocksignal - LED-Lage, Blocksignal - Rueckwand, Blocksignal - Schute, Ks-Hauptsignal - Front, Ks-Hauptsignal - LED-Lage, Ks-Hauptsignal - Rueckwand, Ks-Hauptsignal - Schute, Ks-Vorsignal - Front, Ks-Vorsignal - LED-Lage, Ks-Vorsignal - Rueckwand, Ks-Vorsignal - Schute ....

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Rueckwand, Front, Ks-Hauptsignal - Rueckwand, Ks-Hauptsignal - Front, Ks-Vorsignal - Rueckwand, Ks-Vorsignal - Front, Blocksignal - Rueckwand, Blocksignal - Front, Zwergsignal - Rueckwand, Zwergsignal - Front.
2. **Zubehoer:** Restliche Teile anbauen.  
   Teile: LED-Lage, Schute, Ks-Hauptsignal - LED-Lage, Ks-Hauptsignal - Schute, Ks-Vorsignal - LED-Lage, Ks-Vorsignal - Schute, Blocksignal - LED-Lage, Blocksignal - Schute, Zwergsignal - LED-Lage, Zwergsignal - Schute.

## Riesenrad

96 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): Kugellager, MG996R.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Riesenrad - A-Bock, Riesenrad - Antrieb Ritzel, Riesenrad - Antrieb Zahnkranz, Riesenrad - Servoplatte.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Riesenrad - Grundplatte oben, Riesenrad - Grundplatte unten, Riesenrad - Radkranz.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Grundplatte oben, Grundplatte unten, Gondel - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seitenstrebe, Gondel - Traufwand A, Gondel - Traufwand B, Gondel - Giebel A, Gondel - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Gondel - Dach.
4. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Podest, Podest Lage.
5. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Radkranz, Nabe, Antrieb Zahnkranz, Antrieb Distanzscheibe, Antrieb Ritzel, Antrieb Fuehrungsscheibe, Servoplatte.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: A-Bock, Distanzstueck, Kassenhaus Schild.

### Funktionshinweise

- A-Boecke (3 mm) senkrecht auf die Grundplatte leimen und 24 h trocknen lassen, bevor das Rad eingesetzt wird.
- Radkraenze und Speichen paarweise verleimen, Achse durchstecken, Gondeln pendelnd einhaengen (nicht kleben).
- Servo auf der Servoplatte festschrauben, Rad von Hand drehen und auf Unwucht pruefen.

## Standseilbahn

97 Laserteile. Kaufteile (siehe Stueckliste/3D-Ansicht): Druckfeder, MG996R, Servo.

**Aus 3 mm Sperrholz** (Platten `_Sperrholz_3mm`): Bergstation - Servobruecke, Bergstation - Servohalter, Fahrbahn - Lasche, Fahrbahn - Segment, Pfeiler, Talstation - Fuehrungsleiste, Talstation - Spannbock, Talstation - Spannschlitten.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Bergstation - Ablenkrolle Bordscheibe, Bergstation - Antriebsscheibe Lage, Schwellenrost, Talstation - Ablenkrolle Bordscheibe, Talstation - Spannscheibe Lage, Wagen - Bordscheibe, Wagen - Rahmenwange, Wagen - Seilhalter, Wagen - Stellring.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fahrbahn - Segment, Schwellenrost, Fahrbahn - Lasche, Pfeiler, Bergsockel - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Seitenwand, Stirnwand, Wagen - Seitenwand, Wagen - Stirnwand, Talstation - Seitenwand, Talstation - Stirnwand, Bergstation - Seitenwand, Bergstation - Stirnwand, Bergsockel - Traufwand A, Bergsockel - Traufwand B und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Bergsockel - Decke.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Wagen - Dach, Talstation - Dach, Bergstation - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Bergsockel - Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Stufe, Wagen - Stufe.
7. **Mechanik:** Bewegliche Teile zuletzt und ohne Leim an den Lagerstellen einbauen (siehe Funktionshinweise unten).  
   Teile: Bergstation - Antriebsscheibe Lage, Talstation - Spannscheibe Lage, Bergstation - Ablenkrolle Bordscheibe, Talstation - Ablenkrolle Bordscheibe, Talstation - Spannschlitten, Talstation - Fuehrungsleiste, Talstation - Spannbock, Bergstation - Servohalter, Bergstation - Servobruecke, Seilhalter und 5 weitere.
8. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Bergstation - Schalterhalter, Talstation - Schalterhalter, Rahmenwange, Untergestell, Wagen - Rahmenwange, Wagen - Untergestell, Werkzeug - Spurlehre.

### Funktionshinweise

- Fahrbahnsegmente (3 mm) mit den Laschen verbinden, auf die Pfeiler setzen und die Neigung mit der Schablone pruefen.
- Messing-Vierkantschienen 2 x 2 mm in die Schwellenroste kleben (Sekundenkleber), Spur 12 mm mit Spurlehre halten.
- Abt'sche Ausweiche: Wagen mit Bordscheibe aussen laufen geradeaus, die anderen werden ueber die flachen Raeder umgeleitet. Vor dem Kleben beide Wagen von Hand durchschieben.
- Antrieb MG996R in der Bergstation, Spannschlitten in der Talstation; Endschalter erst ganz zum Schluss justieren.

## Strassenlampen

54 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Leuchte Doppel - Front, Leuchte Doppel - LED-Lage, Leuchte Doppel - Rueckwand, Leuchte Kandelaber - Front, Leuchte Kandelaber - LED-Lage, Leuchte Kandelaber - Rueckwand, Leuchte Peitsche - Front, Leuchte Peitsche - LED-Lage, Leuchte Peitsche - Rueckwand, Leuchte Pilz - Front, Leuchte Pilz - LED-Lage, Leuchte Pilz - Rueckwand ....

### Bauschritte

1. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Rueckwand, Front, Leuchte Peitsche - Rueckwand, Leuchte Peitsche - Front, Leuchte Pilz - Rueckwand, Leuchte Pilz - Front, Leuchte Kandelaber - Rueckwand, Leuchte Kandelaber - Front, Leuchte Wand - Rueckwand, Leuchte Wand - Front und 2 weitere.
2. **Zubehoer:** Restliche Teile anbauen.  
   Teile: LED-Lage, Leuchte Peitsche - LED-Lage, Leuchte Pilz - LED-Lage, Leuchte Kandelaber - LED-Lage, Leuchte Wand - LED-Lage, Leuchte Doppel - LED-Lage.

### Funktionshinweise

- Je Lampe: Rueckwand (mit Kabelkanal) - LED-Lage(n) - Front. SMD-LED (0603 oder 0402, am besten fertig mit Kupferlackdraht) in die Tasche der LED-Lage legen, Draehte durch den Kanal nach unten fuehren.
- Lagen mit wenig Weissleim deckungsgleich aufeinanderkleben (Zahnstocher als Ausrichtstift durch die Fuss-Bohrung).
- Kandelaber: hinter die Fensteroeffnungen der Front ein Stueck Klarsichtfolie kleben.
- Vorwiderstand: an 12 V etwa 1 kOhm, an 5 V etwa 330 Ohm je LED (warmweiss).
- Aus 1,5 mm Sperrholz schneiden: die schlanken Masten brechen in Karton leicht.

## Karussell

66 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Sockel.
2. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Decke.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Spitze.
4. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Stufe.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Drehscheibe, Saeule, Behang, Pferd aussen, Pferd Mitte.

### Funktionshinweise

- Drehteller und Achse nur stecken; Antrieb (falls eingebaut) vor dem Dach testen.

## Achterbahn

122 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Achterbahn - Bock, Achterbahn - Fahrbahn, Achterbahn - Grundplatte.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fahrbahn, Grundplatte, Wagen - Boden.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Bahnhof - Traufwand A, Bahnhof - Traufwand B, Bahnhof - Giebel A, Bahnhof - Giebel B, Wagen - Seite, Wagen - Stirn.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Bahnhof - Dach A, Bahnhof - Dach B.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Bock.

## Eckhaus Gruenderzeit

71 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Eckhaus Erker - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Eckhaus Erker - Traufwand A, Eckhaus Erker - Traufwand B, Eckhaus Erker - Giebel A, Eckhaus Erker - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Eckhaus Erker - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Eckhaus Erker - Fensterrahmen.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Markise, Markise Seite.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schild Laden.

## Plattenbau

119 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach, Dachrand.
4. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
5. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Loggia Platte, Loggia Bruestung.

## Reihenhauszeile

64 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Reihenhaus - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Reihenhaus - Traufwand A, Reihenhaus - Traufwand B, Reihenhaus - Giebel A, Reihenhaus - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Reihenhaus - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Reihenhaus - Dach A, Reihenhaus - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Tuer, Fensterrahmen, Reihenhaus - Tuer, Reihenhaus - Fensterrahmen.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Vordach, Reihenhaus - Vordach.

## Kino

31 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Kinosaal - Bodenplatte, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Kinosaal - Traufwand A, Kinosaal - Traufwand B, Kinosaal - Giebel A, Kinosaal - Giebel B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Kinosaal - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Kinosaal - Dach A, Kinosaal - Dach B, Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Kinosaal - Tuer, Fensterrahmen, Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Kino - Vordach.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Kino - Leuchtschild, Kino - Plakatkasten.

## Hotel

77 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Vordach, Vordachstuetze.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schild.

## Supermarkt

28 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Supermarkt - Pylon Mast.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Rolltor.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Vordach, Vordachstuetze.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Pylon Mast, Pylon Schild, Wagenbox Dach, Wagenbox Seite.

## Baeckerei

35 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Backstube - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Backstube - Traufwand A, Backstube - Traufwand B, Backstube - Giebel A, Backstube - Giebel B, Backofen Schornstein - Seite A, Backofen Schornstein - Seite B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Backstube - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Backstube - Dach A, Backstube - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Backstube - Fensterrahmen, Backstube - Tuer.
6. **Anbauten:** Vordaecher, Treppen, Rampen, Gelaender und Schornsteine anbauen.  
   Teile: Markise, Markise Seite.
7. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schild.

## Flussbruecke Fachwerk

22 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Flussbruecke - Fahrbahn.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Fahrbahn.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Widerlager - Traufwand A, Widerlager - Traufwand B, Widerlager - Giebel A, Widerlager - Giebel B.
3. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Widerlager - Dach.
4. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Haupttraeger, Querriegel, Portal.

## Haltepunkt

32 Laserteile.

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Wartehaeuschen - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Front, Rueckwand, Stirn A, Stirn B, Wartehaeuschen - Traufwand A, Wartehaeuschen - Traufwand B, Wartehaeuschen - Giebel A, Wartehaeuschen - Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Rippe.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Abdeckung, Wartehaeuschen - Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Wartehaeuschen - Fensterrahmen.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schraege, Schraege Seite, Lampe, Lampe Fuss, Bank Seite, Bank Sitz, Bank Lehne, Stationsschild, Fahrkartenautomat.

## Besandungsanlage

28 Laserteile.

**Bei 1,5 mm Finnkarton besser aus Sperrholz** (Platten `_Sperrholz_1.5mm`): Sandbunker - Stuetze.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Sandtrockenhaus - Bodenplatte, Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Sandtrockenhaus - Traufwand A, Sandtrockenhaus - Traufwand B, Sandtrockenhaus - Giebel A, Sandtrockenhaus - Giebel B, Sandofen Schornstein - Seite A, Sandofen Schornstein - Seite B, Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Sandtrockenhaus - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Sandtrockenhaus - Dach A, Sandtrockenhaus - Dach B, Dach.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Sandtrockenhaus - Tuer, Sandtrockenhaus - Fensterrahmen.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Stuetze, Verband, Fallrohr.

## Gleiswaage

14 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Waagbruecke - Rahmen, Waagbruecke - Platte, Schild.

## Bahnmeisterei

40 Laserteile.

**Beleuchtung:** Die Bodenplatte hat Bohrungen fuer 3-mm-LEDs (siehe Abschnitt Beleuchtung).

### Bauschritte

1. **Grundplatte / Unterbau:** Boden- bzw. Grundplatte oder Unterbau (Pfeiler, Fahrbahn) aufbauen. Sie ist die Lehre fuer alles andere: Waende in die Schlitze stecken, noch nicht leimen.  
   Teile: Bodenplatte, Geraeteschuppen - Bodenplatte, Draisinenschuppen - Bodenplatte.
2. **Waende:** Waende trocken zusammenstecken (Fingerzinken an den Ecken), Winkel pruefen, dann Ecke fuer Ecke mit wenig Weissleim von innen verleimen.  
   Teile: Traufwand A, Traufwand B, Giebel A, Giebel B, Geraeteschuppen - Traufwand A, Geraeteschuppen - Traufwand B, Geraeteschuppen - Giebel A, Geraeteschuppen - Giebel B, Draisinenschuppen - Traufwand A, Draisinenschuppen - Traufwand B und 2 weitere.
3. **Innenteile:** Zwischendecken, Spanten und Stuetzgiebel einsetzen. Sie halten die Waende im Winkel und tragen spaeter das Dach.  
   Teile: Dach-Stuetzgiebel, Geraeteschuppen - Dach-Stuetzgiebel, Draisinenschuppen - Dach-Stuetzgiebel.
4. **Dach:** Dachflaechen auflegen: zuerst trocken anpassen, dann am First beginnend verleimen. Firstkante bei Bedarf mit Schleifpapier anfasen.  
   Teile: Dach A, Dach B, Geraeteschuppen - Dach A, Geraeteschuppen - Dach B, Draisinenschuppen - Dach A, Draisinenschuppen - Dach B.
5. **Fenster und Tueren:** Fensterrahmen und Tueren von aussen in die Oeffnungen kleben. Vorher die Rueckseite mit Klarsichtfolie (Fensterglas) bekleben, wenn gewuenscht.  
   Teile: Fensterrahmen, Tuer, Geraeteschuppen - Holztor, Geraeteschuppen - Tuer, Draisinenschuppen - Fensterrahmen, Draisinenschuppen - Holztor.
6. **Zubehoer:** Restliche Teile anbauen.  
   Teile: Schild.
