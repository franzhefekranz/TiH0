/*
  Schaufelradbagger - Taxis Instruments (TiH0-Modell Schaufelradbagger)
  ESP32 (DevKit) mit WLAN-Bedienseite im Browser (Handy/Tablet), Akku 2S LiPo.

  Antriebe:
    - Raupen links/rechts: je ein N20-Getriebemotor (6 V, ca. 100 U/min) an DRV8833 Nr. 1 (Kanal A/B)
    - Schaufelrad: N20 (6 V, ca. 30 U/min) an DRV8833 Nr. 2 Kanal A
    - Abwurfband:  N20 (6 V, ca. 60 U/min) an DRV8833 Nr. 2 Kanal B
    - Drehen des Oberbaus: SG90 im Unterbau, Zahnraeder 24:24 (+-90 Grad)
    - Scheinwerfer: 2 LEDs (weiss) mit Vorwiderstand
  Strom: 2S LiPo 7,4 V (ca. 800 mAh, 55 x 30 x 13 mm) -> Schalter -> DRV8833 (VM) direkt,
         Step-down 5 V (Mini-360 o. ae.) -> ESP32 VIN und SG90. Akkuspannung ueber Teiler 100k/47k an GPIO 34.
         MAX_PWM begrenzt die N20 auf ca. 6 V.
  Laden: Schalter aus, Balancerstecker (JST-XH 3-polig) an ein 2S-Balancer-Ladegeraet, hoechstens 0,8 A (1C).
         Nicht unbeaufsichtigt laden; Akku am besten herausnehmen (Dach des Maschinenhauses nur aufsetzen).
         Unter 6,6 V (3,3 V je Zelle) schaltet der Sketch die Antriebe ab. Details: docs/Anleitung.txt

  WLAN: Der ESP32 macht ein eigenes Netz auf (AP_SSID/AP_PASS) - Bedienseite unter http://192.168.4.1
        Mit WLAN_SSID wird er zusaetzlich Teil des Heimnetzes (Adresse im seriellen Monitor, http://bagger.local).
  Schnittstelle fuer eigene Programme (z. B. TiRail): http://<ip>/cmd?fahr=<-100..100>&lenk=<-100..100>
        &rad=<0..100>&band=<0..100>&dreh=<-90..90>&licht=<0|1>   und  /status (JSON)
  Sicherheit: Fahren stoppt, wenn 1 s lang kein Befehl kommt (Bedienseite sendet laufend, solange gedrueckt).

  Arduino IDE: Board "ESP32 Dev Module", ESP32-Core 3.x (ledcAttach/ledcWrite).
*/
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>

// ---------- Einstellungen ----------
const char* AP_SSID   = "TiH0-Bagger";
const char* AP_PASS   = "tagebau123";     // mindestens 8 Zeichen
const char* WLAN_SSID = "";               // leer = nur eigenes Netz
const char* WLAN_PASS = "";

const int PIN_L1 = 25, PIN_L2 = 26;       // Raupe links
const int PIN_R1 = 27, PIN_R2 = 14;       // Raupe rechts
const int PIN_RAD1 = 32, PIN_RAD2 = 33;   // Schaufelrad
const int PIN_BAND1 = 18, PIN_BAND2 = 19; // Abwurfband
const int PIN_SERVO = 13;                 // SG90 Drehwerk
const int PIN_LICHT = 23;
const int PIN_AKKU = 34;                  // ADC, Teiler 100k / 47k

const float MAX_PWM = 0.80;               // 7,4 V * 0,8 = ca. 6 V an den N20
const int SERVO_MITTE_US = 1450, SERVO_US_JE_GRAD = 10;   // einmessen
const bool RAD_RICHTUNG = true, BAND_RICHTUNG = true;
const float AKKU_TEILER = (100.0 + 47.0) / 47.0;
const float AKKU_LEER = 6.6;              // V: darunter Antriebe aus

WebServer server(80);
unsigned long letzterBefehl = 0;
int fahr = 0, lenk = 0, rad = 0, band = 0, dreh = 0, drehIst = 0; bool licht = false;

void motor(int p1, int p2, int wert) {          // wert -100..100
  int d = (int)(constrain(abs(wert), 0, 100) * 255 * MAX_PWM / 100);
  if (wert > 0) { ledcWrite(p1, d); ledcWrite(p2, 0); }
  else if (wert < 0) { ledcWrite(p1, 0); ledcWrite(p2, d); }
  else { ledcWrite(p1, 0); ledcWrite(p2, 0); }
}

void servoGrad(int g) {
  int us = SERVO_MITTE_US + constrain(g, -90, 90) * SERVO_US_JE_GRAD;
  ledcWrite(PIN_SERVO, (uint32_t)us * 16384 / 20000);      // 50 Hz, 14 Bit
}

float akku() { return analogReadMilliVolts(PIN_AKKU) / 1000.0 * AKKU_TEILER; }

void antriebe() {
  bool leer = akku() < AKKU_LEER && akku() > 2.0;          // > 2 V: Teiler angeschlossen
  int l = constrain(fahr + lenk, -100, 100), r = constrain(fahr - lenk, -100, 100);
  if (leer) { l = r = 0; rad = band = 0; }
  motor(PIN_L1, PIN_L2, l);
  motor(PIN_R1, PIN_R2, r);
  motor(PIN_RAD1, PIN_RAD2, RAD_RICHTUNG ? rad : -rad);
  motor(PIN_BAND1, PIN_BAND2, BAND_RICHTUNG ? band : -band);
  digitalWrite(PIN_LICHT, licht);
}

const char SEITE[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Schaufelradbagger</title><style>
body{font-family:sans-serif;background:#2b2b2b;color:#eee;text-align:center;margin:0;padding:10px;user-select:none}
h1{font-size:20px;margin:6px}.g{display:grid;grid-template-columns:repeat(3,80px);gap:8px;justify-content:center;margin:10px}
button{height:70px;font-size:26px;border:0;border-radius:12px;background:#d9a441;color:#222}
button:active{background:#f3c96b}.s{width:90%;max-width:360px}label{display:block;margin-top:14px}
#st{font-size:13px;color:#aaa;margin-top:12px}</style></head><body>
<h1>TiH0 Schaufelradbagger</h1>
<div class="g"><span></span><button data-f="1" data-l="0">&#9650;</button><span></span>
<button data-f="0" data-l="-1">&#9664;</button><button onclick="stopp()">&#9632;</button><button data-f="0" data-l="1">&#9654;</button>
<span></span><button data-f="-1" data-l="0">&#9660;</button><span></span></div>
<label>Fahrtempo <input id="v" class="s" type="range" min="20" max="100" value="60"></label>
<label>Drehen <input id="dreh" class="s" type="range" min="-90" max="90" value="0" oninput="senden()"></label>
<label>Schaufelrad <input id="rad" class="s" type="range" min="0" max="100" value="0" oninput="senden()"></label>
<label>Abwurfband <input id="band" class="s" type="range" min="0" max="100" value="0" oninput="senden()"></label>
<label><input id="licht" type="checkbox" onchange="senden()"> Scheinwerfer</label>
<div id="st"></div>
<script>
let f=0,l=0,t=null;const $=i=>document.getElementById(i);
function senden(){const v=$('v').value;fetch(`/cmd?fahr=${f*v}&lenk=${l*v}&rad=${$('rad').value}&band=${$('band').value}&dreh=${$('dreh').value}&licht=${$('licht').checked?1:0}`).catch(()=>{});}
function stopp(){f=0;l=0;$('rad').value=0;$('band').value=0;senden();}
document.querySelectorAll('button[data-f]').forEach(b=>{
 const an=e=>{e.preventDefault();f=+b.dataset.f;l=+b.dataset.l;senden();clearInterval(t);t=setInterval(senden,300);};
 const aus=e=>{e.preventDefault();f=0;l=0;clearInterval(t);senden();};
 b.addEventListener('pointerdown',an);b.addEventListener('pointerup',aus);b.addEventListener('pointerleave',aus);});
setInterval(()=>fetch('/status').then(r=>r.json()).then(s=>{$('st').textContent=`Akku ${s.akku.toFixed(2)} V  -  ${s.ip}`;}).catch(()=>{}),2000);
</script></body></html>)HTML";

void hCmd() {
  if (server.hasArg("fahr")) fahr = constrain(server.arg("fahr").toInt(), -100, 100);
  if (server.hasArg("lenk")) lenk = constrain(server.arg("lenk").toInt(), -100, 100);
  if (server.hasArg("rad")) rad = constrain(server.arg("rad").toInt(), 0, 100);
  if (server.hasArg("band")) band = constrain(server.arg("band").toInt(), 0, 100);
  if (server.hasArg("dreh")) dreh = constrain(server.arg("dreh").toInt(), -90, 90);
  if (server.hasArg("licht")) licht = server.arg("licht").toInt() != 0;
  letzterBefehl = millis();
  antriebe();
  server.send(200, "text/plain", "ok");
}

void hStatus() {
  String ip = WiFi.status() == WL_CONNECTED ? WiFi.localIP().toString() : WiFi.softAPIP().toString();
  server.send(200, "application/json", String("{\"akku\":") + akku() + ",\"fahr\":" + fahr + ",\"lenk\":" + lenk +
              ",\"rad\":" + rad + ",\"band\":" + band + ",\"dreh\":" + drehIst + ",\"ip\":\"" + ip + "\"}");
}

void setup() {
  Serial.begin(115200);
  for (int p : {PIN_L1, PIN_L2, PIN_R1, PIN_R2, PIN_RAD1, PIN_RAD2, PIN_BAND1, PIN_BAND2}) ledcAttach(p, 20000, 8);
  ledcAttach(PIN_SERVO, 50, 14);
  pinMode(PIN_LICHT, OUTPUT);
  analogSetPinAttenuation(PIN_AKKU, ADC_11db);
  servoGrad(0); antriebe();

  WiFi.mode(strlen(WLAN_SSID) ? WIFI_AP_STA : WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS);
  if (strlen(WLAN_SSID)) {
    WiFi.begin(WLAN_SSID, WLAN_PASS);
    for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(250);
    if (WiFi.status() == WL_CONNECTED) Serial.printf("Heimnetz: http://%s\n", WiFi.localIP().toString().c_str());
  }
  MDNS.begin("bagger");
  Serial.printf("Eigenes Netz %s: http://%s\n", AP_SSID, WiFi.softAPIP().toString().c_str());

  server.on("/", []() { server.send_P(200, "text/html", SEITE); });
  server.on("/cmd", hCmd);
  server.on("/status", hStatus);
  server.begin();
}

void loop() {
  server.handleClient();
  if ((fahr || lenk) && millis() - letzterBefehl > 1000) { fahr = lenk = 0; antriebe(); }   // Totmann
  static unsigned long tDreh = 0;                         // Oberbau langsam nachfuehren (ca. 30 Grad/s)
  if (millis() - tDreh > 33 && drehIst != dreh) { tDreh = millis(); drehIst += (dreh > drehIst) ? 1 : -1; servoGrad(drehIst); }
  static unsigned long tAkku = 0;
  if (millis() - tAkku > 2000) { tAkku = millis(); antriebe(); }
}
