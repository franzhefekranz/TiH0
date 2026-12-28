/*
  Car-System Fahrzeug - Taxis Instruments (TiH0-Modelle CarSystem_Fahrzeuge)
  ESP32-C3 SuperMini, Energiespeicher wahlweise (ENERGIE):
    AKKU:        1S-LiPo (z. B. 502030, 250 mAh) mit Lademodul TP4056 (mit Schutzschaltung)
                 Bus/Lkw: 502030 (250 mAh) oder 602040 (450 mAh); Transporter: 601230 (150 mAh)
                 Ladestrom am TP4056 mit R_PROG (ab Werk 1,2 kOhm = 1 A, zu viel!) auf hoechstens 1C stellen:
                 150 mAh -> 10 kOhm, 250 mAh -> 5,1 kOhm, 450 mAh -> 3 kOhm
    KONDENSATOR: 2 Superkondensatoren 10 F / 2,7 V in Reihe (mit Ausgleichswiderstaenden 2 x 1 kOhm) = 5 F / 5,4 V,
                 Laden ueber 10 Ohm + Schottkydiode direkt von den 5-V-Kupferbaendern (in Sekunden voll),
                 dahinter Buck-Boost-Wandler auf 3,3 V fuer ESP32 und Motor (gleiche Geschwindigkeit bis ca. 2 V).
                 Reicht fuer einige Minuten Fahrt - Busse laden an jeder Haltestelle nach.
  N20-Getriebemotor ueber Schnecke auf die Hinterachse, Lenkung mechanisch ueber den Lenkmagneten am Fahrdraht.

  Sensoren und Anschluesse (GPIO des ESP32-C3):
    MOTOR    3   N-MOSFET (AO3400) mit Freilaufdiode -> Motor (nur vorwaerts, PWM)
    HALL     4   Analoger Hall-Sensor (DRV5053 / SS49E) nach unten, 1-2 mm ueber der Fahrbahn, 7 mm rechts vom Draht:
                 erkennt die Markenmagnete im Boden - Nordpol oben = Meldepunkt, Suedpol oben = Halt
    AKKU     0   Akku ueber Teiler 100k/100k (ADC)
    LADEN    1   Ladekontakte (5 V von der Ladestation) ueber Teiler 100k/47k: Spannung da = steht auf dem Ladeplatz
    VOLL    10   TP4056 STDBY (offen = laedt, Low = voll) - mit Pull-up (nicht GPIO 2: Strapping-Pin)
    LICHT    5   Scheinwerfer/Ruecklicht (LED mit Vorwiderstand)
    BLINK_L  6   Blinker links,  BLINK_R 7   Blinker rechts (optional)

  Verhalten:
    - faehrt mit eingestelltem Tempo, meldet sich jede Sekunde bei der Zentrale (ESP-NOW)
    - an jeder Halte-Marke (Suedpol) bleibt es kurz stehen und fragt die Zentrale; diese antwortet
      "weiter" (z. B. nach der Haltezeit an der Bushaltestelle) oder "halt"/"laden"
    - an einer Melde-Marke (Nordpol) meldet es sich nur - die Zentrale stellt dann den Abzweig
    - auf dem Ladeplatz: Ladespannung erkannt -> laedt bis "voll", meldet sich und faehrt nach Freigabe weiter
    - Akku unter AKKU_LADEN: Fahrzeug meldet laden_noetig = 1; unter AKKU_LEER bleibt es stehen
    - ohne Zentrale (keine Antwort in 2 s) faehrt es nach jeder Halte-Marke selbst weiter
  Arduino IDE: Board "ESP32C3 Dev Module", USB CDC On Boot: Enabled, ESP32-Core 3.x
*/
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include "carsystem_protokoll.h"

// ---------- Einstellungen je Fahrzeug ----------
const uint8_t ID = 1;               // jede Nummer nur einmal vergeben
const uint8_t TEMPO_START = 60;     // %
const int PIN_MOTOR = 3, PIN_HALL = 4, PIN_AKKU = 0, PIN_LADEN = 1, PIN_VOLL = 10, PIN_LICHT = 5, PIN_BL = 6, PIN_BR = 7;
const int HALL_RUHE_MV = 1650;      // Ausgang ohne Magnet (DRV5053/SS49E: ca. halbe Versorgung) - einmessen
const int HALL_SCHWELLE_MV = 350;   // Abstand von der Ruhespannung fuer eine Marke
const bool HALL_NORD_HOEHER = true; // je nach Sensor: Nordpol hebt oder senkt die Spannung
#define AKKU 1
#define KONDENSATOR 2
#define ENERGIE AKKU                // AKKU oder KONDENSATOR
#if ENERGIE == AKKU
const int AKKU_LADEN = 3600, AKKU_LEER = 3300, AKKU_VOLL = 4150;   // mV
const float AKKU_TEILER_F = 2.0;    // Teiler 100k/100k
#else
const int AKKU_LADEN = 3800, AKKU_LEER = 2300, AKKU_VOLL = 4800;   // mV, Kondensator 5,4 V
const float AKKU_TEILER_F = 2.0;
#endif
const int MOTOR_PWM_MIN = 90;       // ab hier laeuft der Motor an (0..255)

uint8_t tempo = TEMPO_START; bool licht = true;
CsZustand zustand = Z_FAHRT;
unsigned long tStatus = 0, tFrage = 0, tMarke = 0;
volatile bool antwort = false; volatile uint8_t antwortBefehl = 0, antwortWert = 0;
const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

int mv(int pin, float teiler) { return (int)(analogReadMilliVolts(pin) * teiler); }
int akku() { return mv(PIN_AKKU, AKKU_TEILER_F); }
bool ladespannung() { return mv(PIN_LADEN, (100.0 + 47.0) / 47.0) > 4000; }
#if ENERGIE == AKKU
bool voll() { return digitalRead(PIN_VOLL) == LOW; }          // TP4056 STDBY
#else
bool voll() { return akku() >= AKKU_VOLL; }                    // Kondensator: Spannung erreicht
#endif

void motor(uint8_t prozent) {
  int d = prozent == 0 ? 0 : map(prozent, 1, 100, MOTOR_PWM_MIN, 255);
  ledcWrite(PIN_MOTOR, d);
}

void senden(CsTyp typ, uint8_t marke = 0) {
  CsNachricht n = {};
  n.typ = typ; n.id = ID; n.zustand = zustand; n.marke = marke; n.akku_mv = akku();
  n.laden_noetig = n.akku_mv < AKKU_LADEN;
  esp_now_send(BROADCAST, (uint8_t*)&n, sizeof(n));
}

void empfangen(const esp_now_recv_info_t* info, const uint8_t* data, int len) {
  if (len != sizeof(CsNachricht)) return;
  const CsNachricht* n = (const CsNachricht*)data;
  if (n->typ != CS_BEFEHL || (n->id != ID && n->id != 0)) return;
  if (n->befehl == B_TEMPO) { tempo = n->wert; return; }
  if (n->befehl == B_LICHT) { licht = n->wert; return; }
  antwortBefehl = n->befehl; antwortWert = n->wert; antwort = true;
}

int marke() {                                     // 0 = keine, sonst CsMarke
  int d = analogReadMilliVolts(PIN_HALL) - HALL_RUHE_MV;
  if (abs(d) < HALL_SCHWELLE_MV) return 0;
  bool nord = HALL_NORD_HOEHER ? d > 0 : d < 0;
  return nord ? MARKE_MELDEPUNKT : MARKE_HALT;
}

void setup() {
  Serial.begin(115200);
  ledcAttach(PIN_MOTOR, 20000, 8); motor(0);
  pinMode(PIN_VOLL, INPUT_PULLUP); pinMode(PIN_LICHT, OUTPUT); pinMode(PIN_BL, OUTPUT); pinMode(PIN_BR, OUTPUT);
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

  // Marken nur einmal je Durchfahrt auswerten (Sperre 600 ms)
  int m = marke();
  if (m && jetzt - tMarke > 600 && zustand == Z_FAHRT) {
    tMarke = jetzt;
    senden(CS_MARKE, m);
    if (m == MARKE_HALT) { zustand = Z_WARTET; motor(0); antwort = false; tFrage = jetzt; }
  }

  switch (zustand) {
    case Z_FAHRT:
      if (akku() < AKKU_LEER && !ladespannung()) { zustand = Z_AKKU_LEER; motor(0); break; }
      motor(tempo);
      break;
    case Z_WARTET:                                 // an einer Halte-Marke: Antwort der Zentrale abwarten
      if (ladespannung()) { zustand = Z_LAEDT; senden(CS_STATUS); break; }
      if (antwort) {
        antwort = false;
        if (antwortBefehl == B_WEITER) zustand = Z_FAHRT;
        else if (antwortBefehl == B_HALT) zustand = Z_HALT;
      } else if (jetzt - tFrage > 2000) zustand = Z_FAHRT;   // keine Zentrale: weiter
      break;
    case Z_HALT:
      motor(0);
      if (ladespannung()) zustand = Z_LAEDT;
      if (antwort) { antwort = false; if (antwortBefehl == B_WEITER) { zustand = Z_FAHRT; tMarke = jetzt; } }
      break;
    case Z_LAEDT:
      motor(0);
      if (!ladespannung()) zustand = Z_HALT;
      else if (voll()) { zustand = Z_VOLL; senden(CS_STATUS); }
      if (antwort && antwortBefehl == B_WEITER) { antwort = false; zustand = Z_FAHRT; tMarke = jetzt; }
      break;
    case Z_VOLL:
      motor(0);
      if (antwort && antwortBefehl == B_WEITER) { antwort = false; zustand = Z_FAHRT; tMarke = jetzt; }
      break;
    case Z_AKKU_LEER:
      motor(0); digitalWrite(PIN_BL, (jetzt / 500) % 2); digitalWrite(PIN_BR, (jetzt / 500) % 2);   // Warnblinker
      if (ladespannung()) zustand = Z_LAEDT;
      break;
  }
  if (zustand != Z_AKKU_LEER) { digitalWrite(PIN_BL, LOW); digitalWrite(PIN_BR, LOW); }
  if (jetzt - tStatus > 1000) { tStatus = jetzt; senden(CS_STATUS); }
  delay(2);
}
