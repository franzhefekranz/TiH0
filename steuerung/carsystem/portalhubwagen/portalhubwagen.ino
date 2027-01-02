/*
  Car-System Portalhubwagen (Straddle Carrier) - Taxis Instruments (TiH0-Modell CarSystem_Portalhubwagen)
  Faehrt ueber einen Container (20 oder 40 ft), hebt ihn mit dem Spreader an und setzt ihn woanders ab.

  Fahrdraht: liegt unter dem RECHTEN Seitenrahmen (in der Mitte steht der Container). Auf der Terminalstrecke den
  Draht also 24 mm rechts neben der Fahrzeugmitte verlegen; Markenmagnete, Stopp-Spulen und Ladekontakte liegen
  wie bei den anderen Fahrzeugen relativ zum Draht (Marken 7 mm rechts, Ladebaender 6 mm links/rechts).
  Lenkung: Der Tastarm mit dem Lenkmagneten folgt dem Draht. Ein analoger Hall-Sensor (DRV5053/SS49E) am
  Drehpunkt misst seinen Winkel (kleiner Magnet auf dem Tastarm), der Sketch regelt damit die Drehzahl der beiden
  Hinterraeder. Vorn zwei Kugelrollen.

  Teile: ESP32-C3 SuperMini, 1S-LiPo 602040 (ca. 450 mAh) mit TP4056 (R_PROG 3 kOhm = ca. 400 mA, ab Werk 1 A ist
  zu viel), DRV8833 (2 Kanaele, nur vorwaerts: AIN2/BIN2 an GND), 2 x N20-Schneckengetriebemotor (Abtrieb quer,
  3-6 V, ca. 60-100 U/min), SG90 fuer das Hubwerk (Trommel 22 mm: 180 Grad = ca. 34 mm Hub),
  Haftmagnet 5 V Ø 20 mm ueber MOSFET AO3400 mit Freilaufdiode (am Akku etwas schwaecher, haelt einen Container
  mit Stahlscheibe sicher), 2 analoge Hall-Sensoren.

  Anschluesse (GPIO des ESP32-C3):
    MOTOR_R  5   DRV8833 AIN1 (rechtes Hinterrad)      MOTOR_L  6   DRV8833 BIN1 (linkes Hinterrad)
    SERVO    7   SG90 Hubwerk                            MAGNET  10   MOSFET Haftmagnet
    HALL     4   Marken-Sensor nach unten (7 mm rechts vom Draht)
    ARM      3   Winkel des Tastarms (Hall-Sensor am Drehpunkt)
    AKKU     0   Akku ueber Teiler 100k/100k             LADEN    1   Ladekontakte ueber Teiler 100k/47k
    VOLL    20   TP4056 STDBY (Low = voll)               LICHT   21   Arbeitsscheinwerfer

  Bedienung ueber die Car-System-Zentrale (Seite "Car-System", Zeile des Fahrzeugs: heben/senken/Magnet) oder
  TiRail (Zubehoer-Art "esp32", profile "carsystem"). Befehle: B_HEBEN (0..100 %), B_MAGNET (0/1), dazu wie bei
  allen Fahrzeugen B_WEITER, B_HALT, B_TEMPO, B_LICHT, B_LADEN. Container aufnehmen: an einer Halte-Marke ueber dem
  Container anhalten, senken, Magnet an, heben, weiter; absetzen: senken, Magnet aus, heben, weiter.
  Arduino IDE: Board "ESP32C3 Dev Module", USB CDC On Boot: Enabled, ESP32-Core 3.x. Nicht kompiliert getestet.
*/
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include "carsystem_protokoll.h"

// ---------- Einstellungen ----------
const uint8_t ID = 15;              // jede Nummer nur einmal vergeben
const uint8_t TEMPO_START = 50;     // %
const int PIN_MOTOR_R = 5, PIN_MOTOR_L = 6, PIN_SERVO = 7, PIN_MAGNET = 10, PIN_HALL = 4, PIN_ARM = 3;
const int PIN_AKKU = 0, PIN_LADEN = 1, PIN_VOLL = 20, PIN_LICHT = 21;
const int HALL_RUHE_MV = 1650, HALL_SCHWELLE_MV = 350; const bool HALL_NORD_HOEHER = true;   // wie beim Fahrzeug
const int ARM_MITTE_MV = 1650;      // Tastarm gerade (einmessen: Fahrzeug auf den Draht stellen, Wert im Monitor)
const int ARM_VOLL_MV = 450;        // Abweichung bei vollem Ausschlag des Tastarms
const float LENK_KP = 0.9;          // Staerke der Lenkung (0,5 .. 1,5)
const bool ARM_UMGEKEHRT = false;   // lenkt das Fahrzeug vom Draht weg: auf true stellen
const int SERVO_UNTEN_US = 2400, SERVO_OBEN_US = 600;   // Spreader ganz unten / ganz oben (einmessen)
const int HUB_SCHRITT_US = 8;       // je 20 ms -> ca. 2 s fuer den ganzen Hub
const int MOTOR_PWM_MIN = 80;       // ab hier laufen die Motoren an (0..255)
const int AKKU_LADEN = 3600, AKKU_LEER = 3300;          // mV
const float AKKU_TEILER_F = 2.0;

uint8_t tempo = TEMPO_START; bool licht = true, magnet = false;
uint8_t hoehe = 100; int servoUs = SERVO_OBEN_US;        // Start: Spreader oben
CsZustand zustand = Z_FAHRT;
unsigned long tStatus = 0, tFrage = 0, tMarke = 0, tHub = 0;
volatile bool antwort = false; volatile uint8_t antwortBefehl = 0, antwortWert = 0;
const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

int mv(int pin, float teiler) { return (int)(analogReadMilliVolts(pin) * teiler); }
int akku() { return mv(PIN_AKKU, AKKU_TEILER_F); }
bool ladespannung() { return mv(PIN_LADEN, (100.0 + 47.0) / 47.0) > 4000; }
bool voll() { return digitalRead(PIN_VOLL) == LOW; }

// Fahren mit Lenkung ueber die Drehzahl der Hinterraeder (Tastarm-Winkel = Abweichung vom Draht)
void fahren(uint8_t prozent) {
  if (prozent == 0) { ledcWrite(PIN_MOTOR_R, 0); ledcWrite(PIN_MOTOR_L, 0); return; }
  float a = (float)(analogReadMilliVolts(PIN_ARM) - ARM_MITTE_MV) / ARM_VOLL_MV;   // -1 .. 1
  a = constrain(a, -1.0f, 1.0f) * (ARM_UMGEKEHRT ? -1 : 1);
  float r = prozent * (1.0f + LENK_KP * a), l = prozent * (1.0f - LENK_KP * a);    // Arm nach links: rechts schneller
  auto pwm = [](float p) { p = constrain(p, 0.0f, 100.0f); return p < 1 ? 0 : (int)map((long)p, 1, 100, MOTOR_PWM_MIN, 255); };
  ledcWrite(PIN_MOTOR_R, pwm(r)); ledcWrite(PIN_MOTOR_L, pwm(l));
}

void servoSchreiben(int us) { ledcWrite(PIN_SERVO, (uint32_t)us * 16384 / 20000); }

void hubwerk(unsigned long jetzt) {                // langsam zur Sollhoehe fahren
  if (jetzt - tHub < 20) return;
  tHub = jetzt;
  int soll = map(hoehe, 0, 100, SERVO_UNTEN_US, SERVO_OBEN_US);
  if (servoUs < soll) servoUs = min(soll, servoUs + HUB_SCHRITT_US);
  else if (servoUs > soll) servoUs = max(soll, servoUs - HUB_SCHRITT_US);
  servoSchreiben(servoUs);
}

uint8_t kranBits() {
  int h = constrain(map(servoUs, SERVO_UNTEN_US, SERVO_OBEN_US, 0, 100), 0, 100);   // tatsaechliche Hoehe
  return (uint8_t)((h / 2) << 1 | (magnet ? 1 : 0));
}

void senden(CsTyp typ, uint8_t marke = 0) {
  CsNachricht n = {};
  n.typ = typ; n.id = ID; n.zustand = zustand; n.marke = marke; n.akku_mv = akku();
  n.laden_noetig = n.akku_mv < AKKU_LADEN; n.art = ART_PORTALHUBWAGEN; n.kran = kranBits();
  esp_now_send(BROADCAST, (uint8_t*)&n, sizeof(n));
}

void empfangen(const esp_now_recv_info_t* info, const uint8_t* data, int len) {
  if (len != sizeof(CsNachricht)) return;
  const CsNachricht* n = (const CsNachricht*)data;
  if (n->typ != CS_BEFEHL || (n->id != ID && n->id != 0)) return;
  if (n->befehl == B_TEMPO) { tempo = n->wert; return; }
  if (n->befehl == B_LICHT) { licht = n->wert; return; }
  if (n->befehl == B_HEBEN) { if (n->id == ID) hoehe = min<uint8_t>(n->wert, 100); return; }
  if (n->befehl == B_MAGNET) { if (n->id == ID) magnet = n->wert; return; }
  antwortBefehl = n->befehl; antwortWert = n->wert; antwort = true;
}

int marke() {
  int d = analogReadMilliVolts(PIN_HALL) - HALL_RUHE_MV;
  if (abs(d) < HALL_SCHWELLE_MV) return 0;
  bool nord = HALL_NORD_HOEHER ? d > 0 : d < 0;
  return nord ? MARKE_MELDEPUNKT : MARKE_HALT;
}

void setup() {
  Serial.begin(115200);
  ledcAttach(PIN_MOTOR_R, 20000, 8); ledcAttach(PIN_MOTOR_L, 20000, 8); fahren(0);
  ledcAttach(PIN_SERVO, 50, 14); servoSchreiben(servoUs);
  pinMode(PIN_MAGNET, OUTPUT); digitalWrite(PIN_MAGNET, LOW);
  pinMode(PIN_VOLL, INPUT_PULLUP); pinMode(PIN_LICHT, OUTPUT);
  analogSetAttenuation(ADC_11db);
  WiFi.mode(WIFI_STA); WiFi.disconnect();
  esp_wifi_set_channel(CS_KANAL, WIFI_SECOND_CHAN_NONE);
  esp_now_init();
  esp_now_peer_info_t peer = {}; memcpy(peer.peer_addr, BROADCAST, 6); peer.channel = CS_KANAL; peer.encrypt = false;
  esp_now_add_peer(&peer);
  esp_now_register_recv_cb(empfangen);
}

void loop() {
  unsigned long jetzt = millis();
  digitalWrite(PIN_LICHT, licht);
  digitalWrite(PIN_MAGNET, magnet);
  hubwerk(jetzt);
  bool hubFertig = servoUs == map(hoehe, 0, 100, SERVO_UNTEN_US, SERVO_OBEN_US);

  int m = marke();
  if (m && jetzt - tMarke > 600 && zustand == Z_FAHRT) {
    tMarke = jetzt;
    senden(CS_MARKE, m);
    if (m == MARKE_HALT) { zustand = Z_WARTET; fahren(0); antwort = false; tFrage = jetzt; }
  }

  switch (zustand) {
    case Z_FAHRT:
      if (akku() < AKKU_LEER && !ladespannung()) { zustand = Z_AKKU_LEER; fahren(0); break; }
      fahren(hubFertig ? tempo : 0);               // waehrend das Hubwerk faehrt, steht der Wagen
      break;
    case Z_WARTET:
      fahren(0);
      if (ladespannung()) { zustand = Z_LAEDT; senden(CS_STATUS); break; }
      if (antwort) {
        antwort = false;
        if (antwortBefehl == B_WEITER) zustand = Z_FAHRT;
        else if (antwortBefehl == B_HALT) zustand = Z_HALT;
      } else if (jetzt - tFrage > 2000) zustand = Z_FAHRT;
      break;
    case Z_HALT:
      fahren(0);
      if (ladespannung()) zustand = Z_LAEDT;
      if (antwort) { antwort = false; if (antwortBefehl == B_WEITER) { zustand = Z_FAHRT; tMarke = jetzt; } }
      break;
    case Z_LAEDT:
      fahren(0);
      if (!ladespannung()) zustand = Z_HALT;
      else if (voll()) { zustand = Z_VOLL; senden(CS_STATUS); }
      if (antwort && antwortBefehl == B_WEITER) { antwort = false; zustand = Z_FAHRT; tMarke = jetzt; }
      break;
    case Z_VOLL:
      fahren(0);
      if (antwort && antwortBefehl == B_WEITER) { antwort = false; zustand = Z_FAHRT; tMarke = jetzt; }
      break;
    case Z_AKKU_LEER:
      fahren(0); digitalWrite(PIN_LICHT, (jetzt / 500) % 2);   // Magnet bleibt an: Container nicht fallen lassen
      if (ladespannung()) zustand = Z_LAEDT;
      break;
  }
  if (jetzt - tStatus > 1000) {
    tStatus = jetzt; senden(CS_STATUS);
    Serial.printf("Arm %d mV  Hall %d mV  Akku %d mV\n", analogReadMilliVolts(PIN_ARM), analogReadMilliVolts(PIN_HALL), akku());
  }
  delay(2);
}
