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
  Mehrere Ladeplaetze/Abzweige: Tabellen unten erweitern.

  Bedienseite: WLAN "TiH0-CarSystem" -> http://192.168.4.1 (Fahrzeuge, Akku, Zustand, Tempo, Laden, Halt/Weiter)
  Arduino IDE: Board "ESP32 Dev Module", ESP32-Core 3.x
*/
#include <WiFi.h>
#include <WebServer.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include "carsystem_protokoll.h"

const char* AP_SSID = "TiH0-CarSystem";
const char* AP_PASS = "fahrdraht1";
const int PIN_ZUNGE = 13;                    // SG90 unter der Abzweigzunge
const int ZUNGE_GERADE_US = 1300, ZUNGE_ABZWEIG_US = 1700;   // einmessen
const unsigned long ZUNGE_ZURUECK_MS = 4000;
const int PIN_LADESTROM = 26;                // Relais/MOSFET: 5 V auf den Ladeplatz
const unsigned long HALTEZEIT_MS = 8000;     // Haltestelle fuer Busse
const int MAX_FZ = 20;

struct Fz {
  bool aktiv = false; uint8_t zustand = 0; uint16_t akku = 0; bool laden_noetig = false;
  bool zumLaden = false;      // auf der Bedienseite angefordert
  bool unterwegsLaden = false;// nach dem Abzweig auf dem Weg zum Ladeplatz
  bool istBus = false; uint8_t tempo = 60;
  unsigned long gesehen = 0, haltBis = 0;
};
Fz fz[MAX_FZ + 1];
int ladeplatzBelegt = 0;                     // Fahrzeugnummer oder 0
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

  if (n.typ == CS_MARKE && n.marke == MARKE_MELDEPUNKT) {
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
}

const char SEITE[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Car-System</title><style>body{font-family:sans-serif;background:#222;color:#eee;margin:8px}
table{width:100%;border-collapse:collapse}td,th{padding:6px;border-bottom:1px solid #444;text-align:center}
button{padding:8px 10px;border:0;border-radius:8px;background:#d9a441;margin:2px}input{width:70px}</style></head><body>
<h2>TiH0 Car-System</h2><div id="lp"></div><table id="t"></table>
<p><button onclick="g('/zunge?a=1')">Zunge Abzweig</button><button onclick="g('/zunge?a=0')">Zunge gerade</button>
<button onclick="g('/alle?b=2')">Alle halt</button><button onclick="g('/alle?b=1')">Alle weiter</button></p>
<script>const Z=['Fahrt','Halt','wartet','laedt','voll','Akku leer'];
function g(u){fetch(u).then(lade);}
function lade(){fetch('/status').then(r=>r.json()).then(s=>{document.getElementById('lp').textContent='Ladeplatz: '+(s.ladeplatz?('Fahrzeug '+s.ladeplatz):'frei');
let h='<tr><th>Nr</th><th>Akku</th><th>Zustand</th><th>Tempo</th><th></th></tr>';
s.fz.forEach(f=>{h+=`<tr><td>${f.id}${f.bus?' Bus':''}</td><td>${(f.akku/1000).toFixed(2)} V${f.noetig?' !':''}</td><td>${Z[f.z]||f.z}${f.laden?' (zum Laden)':''}</td>
<td><input type=range min=0 max=100 value=${f.tempo} onchange="g('/cmd?id=${f.id}&tempo='+this.value)"></td>
<td><button onclick="g('/cmd?id=${f.id}&b=1')">weiter</button><button onclick="g('/cmd?id=${f.id}&b=2')">halt</button>
<button onclick="g('/cmd?id=${f.id}&laden=1')">laden</button><button onclick="g('/cmd?id=${f.id}&bus=${f.bus?0:1}')">Bus</button></td></tr>`;});
document.getElementById('t').innerHTML=h;});}
setInterval(lade,1500);lade();</script></body></html>)HTML";

void hStatus() {
  String s = "{\"ladeplatz\":" + String(ladeplatzBelegt) + ",\"fz\":[";
  bool erst = true;
  for (int i = 1; i <= MAX_FZ; i++) if (fz[i].aktiv) {
    Fz& f = fz[i];
    s += String(erst ? "" : ",") + "{\"id\":" + i + ",\"akku\":" + f.akku + ",\"z\":" + f.zustand + ",\"noetig\":" + f.laden_noetig +
         ",\"laden\":" + (f.zumLaden || f.unterwegsLaden) + ",\"bus\":" + f.istBus + ",\"tempo\":" + f.tempo + "}";
    erst = false;
  }
  server.send(200, "application/json", s + "]}");
}

void hCmd() {
  int id = server.arg("id").toInt(); if (id < 1 || id > MAX_FZ) { server.send(400, "text/plain", "id"); return; }
  if (server.hasArg("tempo")) { fz[id].tempo = server.arg("tempo").toInt(); befehl(id, B_TEMPO, fz[id].tempo); }
  if (server.hasArg("b")) befehl(id, (CsBefehl)server.arg("b").toInt());
  if (server.hasArg("laden")) fz[id].zumLaden = server.arg("laden").toInt();
  if (server.hasArg("bus")) fz[id].istBus = server.arg("bus").toInt();
  server.send(200, "text/plain", "ok");
}

void setup() {
  Serial.begin(115200);
  ledcAttach(PIN_ZUNGE, 50, 14); zunge(false);
  pinMode(PIN_LADESTROM, OUTPUT); digitalWrite(PIN_LADESTROM, HIGH);   // Ladeplatz immer versorgt (TP4056 begrenzt)
  WiFi.mode(WIFI_AP); WiFi.softAP(AP_SSID, AP_PASS, CS_KANAL);
  esp_now_init();
  esp_now_peer_info_t peer = {}; memcpy(peer.peer_addr, BROADCAST, 6); peer.channel = CS_KANAL; peer.ifidx = WIFI_IF_AP; peer.encrypt = false;
  esp_now_add_peer(&peer);
  esp_now_register_recv_cb(empfangen);
  server.on("/", []() { server.send_P(200, "text/html", SEITE); });
  server.on("/status", hStatus);
  server.on("/cmd", hCmd);
  server.on("/zunge", []() { zunge(server.arg("a").toInt()); zungeZurueck = 0; server.send(200, "text/plain", "ok"); });
  server.on("/alle", []() { befehl(0, (CsBefehl)server.arg("b").toInt()); server.send(200, "text/plain", "ok"); });
  server.begin();
  Serial.printf("Car-System Zentrale: WLAN %s, http://%s\n", AP_SSID, WiFi.softAPIP().toString().c_str());
}

void loop() {
  server.handleClient();
  unsigned long jetzt = millis();
  if (zungeZurueck && jetzt > zungeZurueck) { zunge(false); zungeZurueck = 0; }
  for (int i = 1; i <= MAX_FZ; i++) {
    Fz& f = fz[i];
    if (f.haltBis && jetzt > f.haltBis) { f.haltBis = 0; befehl(i, B_WEITER); }
    if (f.aktiv && jetzt - f.gesehen > 10000) {             // Fahrzeug weg (ausgeschaltet)
      f.aktiv = false; if (ladeplatzBelegt == i) ladeplatzBelegt = 0;
    }
  }
}
