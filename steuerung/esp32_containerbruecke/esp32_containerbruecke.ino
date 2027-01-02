/*
  Containerbruecke - Taxis Instruments (TiH0-Modell Containerbruecke, passend zu den Container-Modellen)
  Portalkran ueber drei Spuren (Gleis 1, Gleis 2, Abstellflaeche); Katze und Kabine laufen unter der Bruecke.
  ESP32 DevKit im Maschinenhaus auf der Bruecke, Netzteil 5 V / 2 A (Zuleitung ueber Schleppkette oder Kabeltrommel),
  Kabel zur Katze als Schleppkabel unter der Bruecke.

  Achsen (je 28BYJ-48 an ULN2003, Referenz mit Hall-Sensor A3144 + 10k Pull-up an 3,3 V):
    PORTAL  - Portalfahrwerk (Raeder MF105ZZ), GT2-Omega-Antrieb (40 mm/Umdrehung), Referenz am Bahnanfang
    KATZE   - Ritzel 12 Z. (Modul 1) auf der Zahnstange an Traeger 1 (37,7 mm/Umdrehung), Raeder MF105ZZ;
              Referenz ueber Gleis 1: Hall-Sensor an der Katze, Magnet am Endtraeger. 0 mm = Gleis 1,
              77,5 mm = Gleis 2, 155 mm = Abstellflaeche (Spurmitten)
    HUB     - Hubwerk auf dem Katzdeck: Ritzel 12 Z. -> Zahnrad 24 Z. -> Seiltrommel 8 mm,
              Referenz = Spreader ganz oben (Hall-Sensor unter dem Katzdeck, Magnet auf der Spreader-Kopfplatte)
  Spreader: Haftmagnet 5 V (Ø 20 mm) ueber MOSFET (mit Freilaufdiode); Container brauchen in der Dachmitte
            eine Stahl-Unterlegscheibe M4 (Markierung im Container-Modell). Zuleitung als duenne Litze mit den Hubseilen.

  Bedienung: WLAN "TiH0-Containerbruecke" -> http://192.168.4.1
    Tasten fuer Portal, Katze, Hub (gedrueckt halten), Magnet an/aus, Referenzfahrt,
    Positionen speichern (P1..P6) und "Umschlag": Container von Position A holen und auf B absetzen.
  Schnittstelle: /fahre?achse=portal|katze|hub&mm=<Ziel>  /magnet?an=0|1  /umschlag?von=1&nach=2  /status
  TiRail: Mit WLAN_SSID wird die Bruecke zusaetzlich Teil des Heimnetzes (http://containerbruecke.local),
          dann bedient TiRail sie mit (Zubehoer-Art "esp32", profile "containerbruecke").
  Arduino IDE: Board "ESP32 Dev Module", ESP32-Core 3.x (Preferences fuer die gespeicherten Positionen)
*/
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>

const char* AP_SSID = "TiH0-Containerbruecke";
const char* AP_PASS = "spreader40";
const char* WLAN_SSID = "";               // Heimnetz fuer TiRail; leer = nur eigenes Netz
const char* WLAN_PASS = "";

struct Achse {
  const char* name; int pins[4]; int hall; float schritte_je_mm; float max_mm; int richtung;
  long pos; bool referenziert; int phase;
};
// Hub: 4076 Halbschritte * 24/12 je Trommelumdrehung, Trommel 8 mm -> 25,1 mm Seil je Umdrehung
Achse achsen[3] = {
  {"portal", {13, 14, 27, 26}, 34, 4076.0 / 40.0, 250.0, 1, 0, false, 0},
  {"katze",  {25, 33, 32, 23}, 35, 4076.0 / 37.70, 155.0, 1, 0, false, 0},    // Zahnstange: Ritzel 12 Z. x Pi
  {"hub",    {22, 21, 19, 18}, 39, 4076.0 * 2.0 / 25.13, 90.0, 1, 0, false, 0},
};
const int PIN_MAGNET = 4;
const int HALB[8][4] = {{1,0,0,0},{1,1,0,0},{0,1,0,0},{0,1,1,0},{0,0,1,0},{0,0,1,1},{0,0,0,1},{1,0,0,1}};
const unsigned TAKT_US = 1500, TAKT_START_US = 4000;
const float SICHER_HUB_MM = 10.0;           // Fahrhoehe des Spreaders (von oben gemessen) beim Umschlag

WebServer server(80);
Preferences prefs;
float ziele[6][3];                          // gespeicherte Positionen P1..P6 (Portal, Katze, Hub in mm)
volatile int tippAchse = -1, tippRichtung = 0; unsigned long tippZeit = 0;
bool magnet = false;

void spulen(Achse& a, bool an) { for (int i = 0; i < 4; i++) digitalWrite(a.pins[i], an ? HALB[a.phase][i] : 0); }
void schritt(Achse& a, int r) { a.phase = (a.phase + r * a.richtung + 8) % 8; spulen(a, true); a.pos += r; }
bool hall(Achse& a) { return digitalRead(a.hall) == LOW; }
float mmVon(Achse& a) { return a.pos / a.schritte_je_mm; }

void fahre(Achse& a, float ziel_mm) {
  ziel_mm = constrain(ziel_mm, 0.0f, a.max_mm);
  long ziel = lround(ziel_mm * a.schritte_je_mm), n = labs(ziel - a.pos); int r = ziel > a.pos ? 1 : -1;
  for (long i = 0; i < n; i++) {
    if (r < 0 && hall(a)) { a.pos = 0; break; }               // Referenzschalter erreicht
    schritt(a, r);
    long rampe = min(min(i, n - i), 300L);
    delayMicroseconds(TAKT_START_US - (TAKT_START_US - TAKT_US) * rampe / 300);
    if ((i & 255) == 0) server.handleClient();
  }
  spulen(a, false);
}

void referenz(Achse& a) {
  a.pos = (long)(a.max_mm * a.schritte_je_mm) + 2000;
  while (!hall(a)) { schritt(a, -1); delayMicroseconds(TAKT_START_US); if (a.pos < -2000) break; }
  a.pos = 0; a.referenziert = true; spulen(a, false);
}

void umschlag(int von, int nach) {
  Achse &P = achsen[0], &K = achsen[1], &H = achsen[2];
  fahre(H, SICHER_HUB_MM);
  fahre(P, ziele[von][0]); fahre(K, ziele[von][1]);
  fahre(H, ziele[von][2]); digitalWrite(PIN_MAGNET, HIGH); magnet = true; delay(600);
  fahre(H, SICHER_HUB_MM);
  fahre(P, ziele[nach][0]); fahre(K, ziele[nach][1]);
  fahre(H, ziele[nach][2]); digitalWrite(PIN_MAGNET, LOW); magnet = false; delay(600);
  fahre(H, SICHER_HUB_MM);
}

const char SEITE[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Containerbruecke</title><style>body{font-family:sans-serif;background:#1f2a33;color:#eee;text-align:center;margin:6px}
.r{display:flex;justify-content:center;gap:8px;margin:6px}button{min-width:70px;height:56px;font-size:18px;border:0;border-radius:10px;background:#e07b24;color:#111}
button.k{height:40px;font-size:14px;background:#7aa6c2}#st{font-size:13px;color:#bbb}</style></head><body>
<h2>TiH0 Containerbruecke</h2>
<div class="r"><span style="width:90px">Portal</span><button data-a="0" data-r="-1">&#9664;</button><button data-a="0" data-r="1">&#9654;</button></div>
<div class="r"><span style="width:90px">Katze</span><button data-a="1" data-r="-1">Wasser</button><button data-a="1" data-r="1">Land</button></div>
<div class="r"><span style="width:90px">Spreader</span><button data-a="2" data-r="-1">&#9650;</button><button data-a="2" data-r="1">&#9660;</button></div>
<div class="r"><button onclick="g('/magnet?an=1')">Greifen</button><button onclick="g('/magnet?an=0')">Loesen</button><button class="k" onclick="g('/referenz')">Referenz</button></div>
<div class="r" id="p"></div>
<div class="r">von <select id="von"></select> nach <select id="nach"></select><button class="k" onclick="g('/umschlag?von='+von.value+'&nach='+nach.value)">Umschlag</button></div>
<div id="st"></div>
<script>let t=null;const g=u=>fetch(u).catch(()=>{});
let h='';for(let i=1;i<=6;i++)h+=`<button class="k" onclick="g('/geh?p=${i}')">P${i}</button><button class="k" onclick="g('/merk?p=${i}')">&#8595;${i}</button>`;
p.innerHTML=h;for(let i=1;i<=6;i++){von.add(new Option('P'+i,i));nach.add(new Option('P'+i,i));}nach.value=2;
document.querySelectorAll('button[data-a]').forEach(b=>{const an=e=>{e.preventDefault();const f=()=>g(`/tipp?a=${b.dataset.a}&r=${b.dataset.r}`);f();t=setInterval(f,200);};
const aus=e=>{e.preventDefault();clearInterval(t);g('/tipp?a=-1&r=0');};b.addEventListener('pointerdown',an);b.addEventListener('pointerup',aus);b.addEventListener('pointerleave',aus);});
setInterval(()=>fetch('/status').then(r=>r.json()).then(s=>{st.textContent=`Portal ${s.portal} mm  Katze ${s.katze} mm  Hub ${s.hub} mm  Magnet ${s.magnet?'an':'aus'}`;}).catch(()=>{}),1000);
</script></body></html>)HTML";

void setup() {
  Serial.begin(115200);
  for (auto& a : achsen) { for (int p : a.pins) pinMode(p, OUTPUT); pinMode(a.hall, INPUT); }
  pinMode(PIN_MAGNET, OUTPUT);
  prefs.begin("cbruecke", false);
  for (int i = 0; i < 6; i++) for (int k = 0; k < 3; k++) ziele[i][k] = prefs.getFloat((String("p") + i + k).c_str(), 20.0 * (i + 1) * (k < 2));
  WiFi.mode(strlen(WLAN_SSID) ? WIFI_AP_STA : WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS);
  if (strlen(WLAN_SSID)) {
    WiFi.begin(WLAN_SSID, WLAN_PASS);
    for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(250);
    if (WiFi.status() == WL_CONNECTED) Serial.printf("Heimnetz: http://%s\n", WiFi.localIP().toString().c_str());
  }
  MDNS.begin("containerbruecke");
  server.on("/", []() { server.send_P(200, "text/html", SEITE); });
  server.on("/tipp", []() { tippAchse = server.arg("a").toInt(); tippRichtung = server.arg("r").toInt(); tippZeit = millis(); server.send(200, "text/plain", "ok"); });
  server.on("/magnet", []() { magnet = server.arg("an").toInt(); digitalWrite(PIN_MAGNET, magnet); server.send(200, "text/plain", "ok"); });
  server.on("/referenz", []() { server.send(200, "text/plain", "ok"); referenz(achsen[2]); referenz(achsen[1]); referenz(achsen[0]); });
  server.on("/fahre", []() {
    String n = server.arg("achse"); float z = server.arg("mm").toFloat(); server.send(200, "text/plain", "ok");
    for (auto& a : achsen) if (n == a.name) fahre(a, z);
  });
  server.on("/merk", []() {
    int p = constrain(server.arg("p").toInt(), 1, 6) - 1;
    for (int k = 0; k < 3; k++) { ziele[p][k] = mmVon(achsen[k]); prefs.putFloat((String("p") + p + k).c_str(), ziele[p][k]); }
    server.send(200, "text/plain", "gespeichert");
  });
  server.on("/geh", []() {
    int p = constrain(server.arg("p").toInt(), 1, 6) - 1; server.send(200, "text/plain", "ok");
    fahre(achsen[2], SICHER_HUB_MM); fahre(achsen[0], ziele[p][0]); fahre(achsen[1], ziele[p][1]); fahre(achsen[2], ziele[p][2]);
  });
  server.on("/umschlag", []() {
    int v = constrain(server.arg("von").toInt(), 1, 6) - 1, n = constrain(server.arg("nach").toInt(), 1, 6) - 1;
    server.send(200, "text/plain", "ok"); umschlag(v, n);
  });
  server.on("/status", []() {
    server.send(200, "application/json", String("{\"portal\":") + int(mmVon(achsen[0])) + ",\"katze\":" + int(mmVon(achsen[1])) +
                ",\"hub\":" + int(mmVon(achsen[2])) + ",\"magnet\":" + magnet + "}");
  });
  server.begin();
  referenz(achsen[2]); referenz(achsen[1]); referenz(achsen[0]);   // Spreader zuerst nach oben
}

void loop() {
  server.handleClient();
  if (tippAchse >= 0 && millis() - tippZeit < 400) {               // Tippbetrieb, solange die Taste gedrueckt ist
    Achse& a = achsen[tippAchse];
    long grenze = lround(a.max_mm * a.schritte_je_mm);
    for (int i = 0; i < 40; i++) {
      if (tippRichtung < 0 && hall(a)) { a.pos = 0; break; }
      if (tippRichtung > 0 && a.pos >= grenze) break;
      schritt(a, tippRichtung); delayMicroseconds(TAKT_START_US);
    }
  } else for (auto& a : achsen) spulen(a, false);
}
