/*
  Car-System Zentrale - Taxis Instruments (TiH0-Modell CarSystem_Ladestation)
  ESP32 DevKit: WLAN-Access-Point mit Bedienseite, ESP-NOW zu den Fahrzeugen, Servo fuer die Abzweigzunge,
  Relais/MOSFET fuer den Ladestrom (5 V auf die Kupferbaender des Ladeplatzes).

  Ablauf an der Beispielstrecke (Abzweig -> Ladestation -> Einmuendung):
    1. Fahrzeug faehrt ueber die Melde-Marke vor dem Abzweig (Nordpol oben).
       Braucht es Strom (Akku niedrig oder "zum Laden" auf der Bedienseite) und ist der Ladeplatz frei,
       stellt die Zentrale die Zunge auf Abzweig und merkt sich: dieses Fahrzeug faehrt zum Laden.
       Nach ZUNGE_ZURUECK_MS geht die Zunge wieder auf geradeaus.
    2. Halte-Marke (Suedpol oben): Das Fahrzeug haelt und fragt.
       - Fahrzeug unterwegs zum Laden: "halt" -> es steht auf dem Ladeplatz, erkennt die Ladespannung und laedt
       - sonst (z. B. Bushaltestelle): nach HALTEZEIT_MS (Bus) bzw. sofort "weiter"
    3. Meldet das Fahrzeug "voll" (oder Freigabe auf der Bedienseite): "weiter", Ladeplatz wieder frei.
  PKW ohne Funk (Hall-Schalter links, Akku oder Superkondensator):
    Sie halten nur an einer eingeschalteten Stopp-Spule (Elektromagnet links neben dem Draht). Der Fahrzeugmelder
    (Hall-Sensor im Boden vor dem Abzweig) erkennt jeden Lenkmagneten; kommt dazu keine Funkmeldung, war es ein PKW.
    PKW werden zeitgesteuert zum Laden geschickt (PKW_INTERVALL_MS), die Ladeplatz-Spule haelt sie fest,
    bis der Ladestrom (INA219 in der Ladeleitung, optional) unter LADE_ENDE_MA faellt oder PKW_LADEZEIT_MS um ist.
  Bus mit Superkondensator: an der Haltestelle mit Kupferbaendern laedt er waehrend der Haltezeit und faehrt
    weiter, sobald er "voll" meldet.
  Mehrere Ladeplaetze/Abzweige: Tabellen unten erweitern.

  Bedienseite: WLAN "TiH0-CarSystem" -> http://192.168.4.1 (Fahrzeuge, Akku, Zustand, Tempo, Laden, Halt/Weiter)
  TiRail: Mit WLAN_SSID wird die Zentrale zusaetzlich Teil des Heimnetzes (http://carsystem.local), dann bedient
          TiRail sie mit (Zubehoer-Art "esp32", profile "carsystem"). Der Funkkanal richtet sich dann nach dem Router:
          im Router einen festen Kanal einstellen und denselben als CS_KANAL in carsystem_protokoll.h eintragen
          (die Fahrzeuge nutzen CS_KANAL). Die Zentrale meldet im seriellen Monitor, wenn die Kanaele abweichen.
  Arduino IDE: Board "ESP32 Dev Module", ESP32-Core 3.x
*/
#include <WiFi.h>
#include <WebServer.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <ESPmDNS.h>
#include "carsystem_protokoll.h"

const char* AP_SSID = "TiH0-CarSystem";
const char* AP_PASS = "fahrdraht1";
const char* WLAN_SSID = "";                  // Heimnetz fuer TiRail; leer = nur eigenes Netz
const char* WLAN_PASS = "";
const int PIN_ZUNGE = 13;                    // SG90 unter der Abzweigzunge
const int ZUNGE_GERADE_US = 1300, ZUNGE_ABZWEIG_US = 1700;   // einmessen
const unsigned long ZUNGE_ZURUECK_MS = 4000;
const int PIN_LADESTROM = 26;                // Relais/MOSFET: 5 V auf den Ladeplatz
const unsigned long HALTEZEIT_MS = 8000;     // Haltestelle fuer Busse
const int PIN_SPULE_LADEPLATZ = 27;          // MOSFET -> Stopp-Spule am Ladeplatz (PKW)
const int PIN_SPULE_HALTESTELLE = 14;        // MOSFET -> Stopp-Spule an der Haltestelle (von Hand)
const int PIN_MELDER = 33;                   // Hall-Sensor (A3144) im Boden vor dem Abzweig, Low = Fahrzeug
const unsigned long PKW_INTERVALL_MS = 120000;   // alle 2 min einen PKW zum Laden schicken
const unsigned long PKW_LADEZEIT_MS = 30000;     // max. Ladezeit (Superkondensator: 30 s; LiPo-PKW: z. B. 900000)
const int LADE_ENDE_MA = 25;                 // INA219: darunter gilt der PKW als voll
#define MIT_INA219 0                         // 1 = INA219 (Adafruit-Bibliothek) in der Ladeleitung
#if MIT_INA219
#include <Adafruit_INA219.h>
Adafruit_INA219 ina;
#endif
const int MAX_FZ = 20;

struct Fz {
  bool aktiv = false; uint8_t zustand = 0; uint16_t akku = 0; bool laden_noetig = false;
  bool zumLaden = false;      // auf der Bedienseite angefordert
  bool unterwegsLaden = false;// nach dem Abzweig auf dem Weg zum Ladeplatz
  bool istBus = false; uint8_t tempo = 60; uint8_t art = 0, kran = 0;
  unsigned long gesehen = 0, haltBis = 0;
};
Fz fz[MAX_FZ + 1];
int ladeplatzBelegt = 0;                     // Fahrzeugnummer, 99 = PKW ohne Funk, 0 = frei
unsigned long letzteFunkmarke = 0, melderZeit = 0, pkwLetzter = 0, pkwLadenSeit = 0, pkwStromNiedrig = 0;
bool pkwUnterwegs = false; bool spuleHalt = false;
unsigned long zungeZurueck = 0;
WebServer server(80);
const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

void zunge(bool abzweig) { ledcWrite(PIN_ZUNGE, (uint32_t)(abzweig ? ZUNGE_ABZWEIG_US : ZUNGE_GERADE_US) * 16384 / 20000); }

void befehl(uint8_t id, CsBefehl b, uint8_t wert = 0) {
  CsNachricht n = {}; n.typ = CS_BEFEHL; n.id = id; n.befehl = b; n.wert = wert;
  esp_now_send(BROADCAST, (uint8_t*)&n, sizeof(n));
}

void empfangen(const esp_now_recv_info_t* info, const uint8_t* data, int len) {
  if (len != sizeof(CsNachricht)) return;
  CsNachricht n; memcpy(&n, data, sizeof(n));
  if (n.id < 1 || n.id > MAX_FZ || n.typ == CS_BEFEHL) return;
  Fz& f = fz[n.id];
  f.aktiv = true; f.gesehen = millis(); f.zustand = n.zustand; f.akku = n.akku_mv; f.laden_noetig = n.laden_noetig;
  f.art = n.art; f.kran = n.kran;

  if (n.typ == CS_MARKE && n.marke == MARKE_MELDEPUNKT) {
    letzteFunkmarke = millis();
    bool laden = (f.laden_noetig || f.zumLaden) && ladeplatzBelegt == 0;
    zunge(laden); zungeZurueck = millis() + ZUNGE_ZURUECK_MS;
    f.unterwegsLaden = laden;
    if (laden) ladeplatzBelegt = n.id;
  }
  if (n.typ == CS_MARKE && n.marke == MARKE_HALT) {
    if (f.unterwegsLaden) befehl(n.id, B_HALT);              // Ladeplatz: stehen bleiben, Fahrzeug laedt selbst
    else if (f.istBus) f.haltBis = millis() + HALTEZEIT_MS;  // Haltestelle
    else befehl(n.id, B_WEITER);
  }
  if (n.typ == CS_STATUS && n.zustand == Z_VOLL && f.unterwegsLaden) {
    f.unterwegsLaden = false; f.zumLaden = false; ladeplatzBelegt = 0; befehl(n.id, B_WEITER);
  }
  if (n.typ == CS_STATUS && n.zustand == Z_VOLL && f.haltBis) { f.haltBis = 0; befehl(n.id, B_WEITER); }   // Bus geladen
}

const char SEITE[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Car-System</title><style>body{font-family:sans-serif;background:#222;color:#eee;margin:8px}
table{width:100%;border-collapse:collapse}td,th{padding:6px;border-bottom:1px solid #444;text-align:center}
button{padding:8px 10px;border:0;border-radius:8px;background:#d9a441;margin:2px}input{width:70px}</style></head><body>
<h2>TiH0 Car-System</h2><div id="lp"></div><table id="t"></table>
<p><button onclick="g('/zunge?a=1')">Zunge Abzweig</button><button onclick="g('/zunge?a=0')">Zunge gerade</button>
<button onclick="g('/alle?b=2')">Alle halt</button><button onclick="g('/alle?b=1')">Alle weiter</button>
<button onclick="g('/haltestelle?an=1')">Haltestelle Stopp an</button><button onclick="g('/haltestelle?an=0')">aus</button>
<button onclick="g('/pkwladen')">naechsten PKW laden</button></p>
<script>const Z=['Fahrt','Halt','wartet','laedt','voll','Akku leer'];
function g(u){fetch(u).then(lade);}
function lade(){fetch('/status').then(r=>r.json()).then(s=>{document.getElementById('lp').textContent='Ladeplatz: '+(s.ladeplatz==99?'PKW (ohne Funk)':s.ladeplatz?('Fahrzeug '+s.ladeplatz):'frei');
let h='<tr><th>Nr</th><th>Akku</th><th>Zustand</th><th>Tempo</th><th></th></tr>';
s.fz.forEach(f=>{h+=`<tr><td>${f.id}${f.bus?' Bus':''}</td><td>${(f.akku/1000).toFixed(2)} V${f.noetig?' !':''}</td><td>${Z[f.z]||f.z}${f.laden?' (zum Laden)':''}</td>
<td><input type=range min=0 max=100 value=${f.tempo} onchange="g('/cmd?id=${f.id}&tempo='+this.value)"></td>
<td><button onclick="g('/cmd?id=${f.id}&b=1')">weiter</button><button onclick="g('/cmd?id=${f.id}&b=2')">halt</button>
<button onclick="g('/cmd?id=${f.id}&laden=1')">laden</button><button onclick="g('/cmd?id=${f.id}&bus=${f.bus?0:1}')">Bus</button>
${f.art==1?`<br>Spreader ${f.hoehe} %<button onclick="g('/cmd?id=${f.id}&b=6&wert=100')">heben</button><button onclick="g('/cmd?id=${f.id}&b=6&wert=0')">senken</button>
<button onclick="g('/cmd?id=${f.id}&b=7&wert=${f.magnet?0:1}')">Magnet ${f.magnet?'aus':'an'}</button>`:''}</td></tr>`;});
document.getElementById('t').innerHTML=h;});}
setInterval(lade,1500);lade();</script></body></html>)HTML";

void hStatus() {
  String s = "{\"ladeplatz\":" + String(ladeplatzBelegt) + ",\"fz\":[";
  bool erst = true;
  for (int i = 1; i <= MAX_FZ; i++) if (fz[i].aktiv) {
    Fz& f = fz[i];
    s += String(erst ? "" : ",") + "{\"id\":" + i + ",\"akku\":" + f.akku + ",\"z\":" + f.zustand + ",\"noetig\":" + f.laden_noetig +
         ",\"laden\":" + (f.zumLaden || f.unterwegsLaden) + ",\"bus\":" + f.istBus + ",\"tempo\":" + f.tempo +
         ",\"art\":" + f.art + ",\"magnet\":" + (f.kran & 1) + ",\"hoehe\":" + (f.kran >> 1) * 2 + "}";
    erst = false;
  }
  server.send(200, "application/json", s + "]}");
}

void hCmd() {
  int id = server.arg("id").toInt(); if (id < 1 || id > MAX_FZ) { server.send(400, "text/plain", "id"); return; }
  if (server.hasArg("tempo")) { fz[id].tempo = server.arg("tempo").toInt(); befehl(id, B_TEMPO, fz[id].tempo); }
  if (server.hasArg("b")) befehl(id, (CsBefehl)server.arg("b").toInt(), server.arg("wert").toInt());
  if (server.hasArg("laden")) fz[id].zumLaden = server.arg("laden").toInt();
  if (server.hasArg("bus")) fz[id].istBus = server.arg("bus").toInt();
  server.send(200, "text/plain", "ok");
}

void setup() {
  Serial.begin(115200);
  ledcAttach(PIN_ZUNGE, 50, 14); zunge(false);
  pinMode(PIN_LADESTROM, OUTPUT); digitalWrite(PIN_LADESTROM, HIGH);   // Ladeplatz immer versorgt (TP4056 begrenzt)
  pinMode(PIN_SPULE_LADEPLATZ, OUTPUT); pinMode(PIN_SPULE_HALTESTELLE, OUTPUT); pinMode(PIN_MELDER, INPUT_PULLUP);
#if MIT_INA219
  ina.begin();
#endif
  WiFi.mode(strlen(WLAN_SSID) ? WIFI_AP_STA : WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS, CS_KANAL);
  if (strlen(WLAN_SSID)) {                   // im Heimnetz bestimmt der Router den Kanal
    WiFi.begin(WLAN_SSID, WLAN_PASS);
    for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(250);
    if (WiFi.status() == WL_CONNECTED) {
      Serial.printf("Heimnetz: http://%s (Kanal %d)\n", WiFi.localIP().toString().c_str(), WiFi.channel());
      if (WiFi.channel() != CS_KANAL)
        Serial.printf("ACHTUNG: Router auf Kanal %d, Fahrzeuge auf CS_KANAL %d - Router fest auf %d stellen "
                      "oder CS_KANAL aendern und Fahrzeuge neu flashen\n", WiFi.channel(), CS_KANAL, CS_KANAL);
    }
  }
  MDNS.begin("carsystem");
  esp_now_init();
  esp_now_peer_info_t peer = {}; memcpy(peer.peer_addr, BROADCAST, 6); peer.channel = 0; peer.ifidx = WIFI_IF_AP; peer.encrypt = false;
  esp_now_add_peer(&peer);
  esp_now_register_recv_cb(empfangen);
  server.on("/", []() { server.send_P(200, "text/html", SEITE); });
  server.on("/status", hStatus);
  server.on("/cmd", hCmd);
  server.on("/zunge", []() { zunge(server.arg("a").toInt()); zungeZurueck = 0; server.send(200, "text/plain", "ok"); });
  server.on("/haltestelle", []() { spuleHalt = server.arg("an").toInt(); digitalWrite(PIN_SPULE_HALTESTELLE, spuleHalt); server.send(200, "text/plain", "ok"); });
  server.on("/pkwladen", []() { pkwLetzter = 0; server.send(200, "text/plain", "ok"); });
  server.on("/alle", []() { befehl(0, (CsBefehl)server.arg("b").toInt()); server.send(200, "text/plain", "ok"); });
  server.begin();
  Serial.printf("Car-System Zentrale: WLAN %s, http://%s\n", AP_SSID, WiFi.softAPIP().toString().c_str());
}

void loop() {
  server.handleClient();
  unsigned long jetzt = millis();
  if (zungeZurueck && jetzt > zungeZurueck) { zunge(false); zungeZurueck = 0; }

  // Fahrzeugmelder: Lenkmagnet erkannt; nach 300 ms ohne Funkmeldung war es ein PKW ohne Funk
  static bool melderAlt = false; bool melder = digitalRead(PIN_MELDER) == LOW;
  if (melder && !melderAlt) melderZeit = jetzt;
  melderAlt = melder;
  if (melderZeit && jetzt - melderZeit > 300) {
    if (jetzt - letzteFunkmarke > 800 && ladeplatzBelegt == 0 && jetzt - pkwLetzter > PKW_INTERVALL_MS) {
      zunge(true); zungeZurueck = jetzt + ZUNGE_ZURUECK_MS - 300;
      ladeplatzBelegt = 99; pkwUnterwegs = true; pkwLetzter = jetzt; pkwLadenSeit = jetzt;
      digitalWrite(PIN_SPULE_LADEPLATZ, HIGH);                 // PKW haelt am Ladeplatz
    }
    melderZeit = 0;
  }
  if (pkwUnterwegs) {
    bool fertig = jetzt - pkwLadenSeit > PKW_LADEZEIT_MS + 20000;   // inkl. Anfahrt
#if MIT_INA219
    float ma = ina.getCurrent_mA();
    if (jetzt - pkwLadenSeit > 25000) {                      // Anfahrt abwarten, dann Strom auswerten
      if (ma < LADE_ENDE_MA) { if (!pkwStromNiedrig) pkwStromNiedrig = jetzt; } else pkwStromNiedrig = 0;
      if (pkwStromNiedrig && jetzt - pkwStromNiedrig > 5000) fertig = true;
    }
#endif
    if (fertig) { digitalWrite(PIN_SPULE_LADEPLATZ, LOW); pkwUnterwegs = false; ladeplatzBelegt = 0; pkwStromNiedrig = 0; }
  }
  for (int i = 1; i <= MAX_FZ; i++) {
    Fz& f = fz[i];
    if (f.haltBis && jetzt > f.haltBis) { f.haltBis = 0; befehl(i, B_WEITER); }
    if (f.aktiv && jetzt - f.gesehen > 10000) {             // Fahrzeug weg (ausgeschaltet)
      f.aktiv = false; if (ladeplatzBelegt == i) ladeplatzBelegt = 0;
    }
  }
}
