// Gemeinsames ESP-NOW-Protokoll fuer das TiH0-Car-System (Fahrzeuge <-> Zentrale)
// Datei in beide Sketch-Ordner kopieren (fahrzeug/ und zentrale/), wenn die Arduino-IDE sie nicht findet.
#pragma once
#include <stdint.h>

#define CS_KANAL 1                 // WLAN-Kanal: Zentrale (Access Point) und Fahrzeuge muessen gleich sein

enum CsTyp : uint8_t { CS_STATUS = 1, CS_MARKE = 2, CS_BEFEHL = 3 };
enum CsMarke : uint8_t { MARKE_MELDEPUNKT = 1, MARKE_HALT = 2 };   // Nordpol oben = Meldepunkt, Suedpol oben = Halt
enum CsZustand : uint8_t { Z_FAHRT = 0, Z_HALT = 1, Z_WARTET = 2, Z_LAEDT = 3, Z_VOLL = 4, Z_AKKU_LEER = 5 };
enum CsBefehl : uint8_t { B_WEITER = 1, B_HALT = 2, B_TEMPO = 3, B_LICHT = 4, B_LADEN = 5 };

struct __attribute__((packed)) CsNachricht {
  uint8_t typ;          // CsTyp
  uint8_t id;           // Fahrzeugnummer 1..20
  uint8_t zustand;      // CsZustand (Status)
  uint8_t marke;        // CsMarke (bei CS_MARKE)
  uint8_t befehl;       // CsBefehl (bei CS_BEFEHL)
  uint8_t wert;         // Tempo 0..100, Licht 0/1, Laden 0/1
  uint16_t akku_mv;     // Akkuspannung
  uint8_t laden_noetig; // 1 = Fahrzeug moechte zur Ladestation
};
