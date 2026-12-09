---
slug: pn532
driverId: pn532
componentId: pn532
icon: "💳"
locale: de
title: "PN532 NFC-Controller"
runningHeader: "K-Comp V2 – PN532 NFC-Controller und kcomp_pn532.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V bis 5V Versorgung, I2C-Bus (SDA/SCL, Adresse 0x24), DIP-Schalter 1=ON / 2=OFF, 13,56-MHz-NFC"
flowDir: bi
flow:
  - "NFC-Tag (Passiv)"
  - "13,56-MHz-Magnetfeld"
  - "PN532-Antenne & Chip"
  - "I2C-Bus (0x24)"
  - "MCU"
flowNote: "Der PN532 versorgt passive NFC-Tags über ein 13,56-MHz-Feld und tauscht 16-Byte-Slots per I2C aus."
hardwarePitfalls:
  - id: pn532-hw-dip-switches
    severity: critical
    category: wiring
    text: "Die Modus-DIP-Schalter am PN532 MÜSSEN auf I2C stehen (Schalter 1 = ON, Schalter 2 = OFF); sonst erkennt die MCU den PN532 nicht."
  - id: pn532-hw-mifare-trailers
    severity: critical
    category: api
    text: "Niemals MIFARE-Classic-Slot 0 (UID) oder Sektortrailer 3, 7, 11, 15, ... beschreiben — überschriebene Schlüssel sperren den Sektor dauerhaft."
ideas:
  - "Elektronisches Spind- oder Türschloss"
  - "Anwesenheits-Scanner im Labor"
  - "NFC-Jukebox oder Spielfiguren-Erkennung"
---

## Hardware & Physics

### 💳 Was ist das?

Der **PN532-Controller** ist ein **NFC**-Schreib- und Lesegerät (__Near Field Communication__). Damit kannst du Daten — wie Text, Zahlen oder eindeutige Seriennummern (`UID`s) — auf Plastikkarten oder Schlüsselanhänger-Tags speichern und auslesen.

### ⚡ Elektrische Erklärung

Das Modul besitzt einen eigenen Prozessor und eine integrierte Kupferantenne.

- __Magnetfeld:__ Im Betrieb erzeugt es ein `13,56-MHz`-Magnetfeld.
- __Passive Energieversorgung:__ NFC-Tags enthalten keine Batterie. Sobald ein Tag in das Feld gelangt, gewinnt er Energie aus dem Magnetfeld, startet seinen internen Mikrochip und antwortet dem Modul.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x24` (`PN532_I2C_ADDR`).
- **Spannung:** Betrieb an `3,3V` bis `5V`.
- **DIP-Schalter:** Die kleinen Schalter am Modul müssen auf **I²C-Modus** stehen: `Schalter 1 = ON (1)`, `Schalter 2 = OFF (0)`.
- **Signalfluss:** NFC-Tag ⇄ `13,56-MHz`-Magnetfeld ⇄ PN532-Antenne & Chip ⇄ I²C ⇄ **MCU**.

## Driver & API

### 📚 `kcomp_pn532.h`

NFC-Kommunikation umfasst Kryptografie, Hardware-Protokolle und verschiedene Speicherlayouts. Diese Bibliothek erledigt I²C-Polling, Lesen, Schreiben und Formatierung automatisch im Hintergrund.

**Verwendung:** `#include <kcomp_pn532.h>`

### 📦 Tag-Typen & die „Slot“-Architektur

Anders als Sensoren, die eine einzelne Zahl liefern (wie Temperatur), besitzen NFC-Tags einen EEPROM-Speicher. Diese Bibliothek nutzt das Konzept eines **Slots** — ein abstrakter Container mit genau `16` Bytes Daten. Wie ein Slot physisch im Chip liegt, hängt vom Tag-Typ ab:

- __Typ A: MIFARE Classic 1K__ (`PN532_CARD_MIFARE_CLASSIC`): Enthält `1024` Bytes, aufgeteilt in geschützte Blöcke.
  - **Gefahr:** Beschreibe **niemals** Slot `0` (dauerhafte UID) oder die Slots `3, 7, 11, 15, ...` (Sektor-Passwörter — Überschreiben macht den Sektor unbrauchbar!).
  - **Sichere Slots:** `1, 2, 4, 5, 6, 8, 9, 10, ...`
- __Typ B: NTAG / Ultralight__ (`PN532_CARD_NTAG`): Kleinerer Speicher (z. B. `144` Bytes) in `4-Byte`-Pages. Die Bibliothek fasst `4` Pages zu einem `16-Byte`-Slot zusammen.
  - **Gefahr:** Beschreibe **niemals** Slots `0, 1, 2 oder 3` (Systemformatierung).
  - **Sichere Slots:** Starte ab Slot `4` und zähle in `4er`-Schritten (`Slot 4, Slot 8, Slot 12, ...`), damit sich Daten nicht überlappen.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initPN532(uint8_t address = PN532_I2C_ADDR)` | **Setup:** Initialisiert den Controller an I²C-Adresse `0x24`.<br />▪ Gibt bei Erfolg `true` zurück. |
| `int8_t scanPN532Tag()` | **Der Arbeiter:** Sucht im Magnetfeld nach einem Tag.<br />▪ Gibt `PN532_OK` bei Fund oder `PN532_NO_CARD` ohne Tag zurück. |
| `uint8_t getPN532TagType()` | **Lesen:** Gibt die Architektur zurück (`PN532_CARD_MIFARE_CLASSIC`, `PN532_CARD_NTAG` oder `PN532_CARD_UNKNOWN`). |
| `uint8_t getPN532UidLength()` | **Lesen:** Gibt die Byte-Länge der gescannten Tag-UID zurück (typisch `4` oder `7` Bytes). |
| `void getPN532Uid(uint8_t* uidArray, uint8_t maxLen = 7U)` | **Lesen:** Kopiert die Seriennummer des Tags in `uidArray` (mindestens `7` Bytes empfohlen). |
| `int8_t readPN532TagMemory(uint8_t slot, uint8_t* bufferArray)` | **Aktion:** Liest genau `16` Bytes aus `slot` in `bufferArray` (mindestens `16` Bytes groß). |
| `int8_t writePN532TagMemory(uint8_t slot, const uint8_t* dataArray)` | **Aktion:** Schreibt genau `16` Bytes aus `dataArray` dauerhaft in `slot` (mindestens `16` Bytes groß). |
| `void setPN532MifareKey(const uint8_t* keyArray)` | **Konfig:** Setzt einen eigenen `6-Byte`-MIFARE-Classic-Schlüssel (Standard: `0xFF` × 6). |

### 📝 Beispielprogramm

Mit diesem Programm kannst du über ein Menü im Seriellen Monitor Daten von einem Tag lesen oder darauf schreiben.

```c
#include <kcomp_pn532.h>

#define TARGET_SLOT 4 // Sicherer Benutzerspeicher

// Wird ins EEPROM geschrieben. MUSS mindestens 16 Bytes lang sein.
uint8_t globalData[16] = "Hello, K-Comp!!";
// Puffer zum Lesen eines Slots. MUSS mindestens 16 Bytes lang sein.
uint8_t dataBuffer[16];

void setup() {
  Serial.begin(115200);
  while (!Serial);

  if (!initPN532()) {
    Serial.println("PN532 Error: Check wiring or 5V power!");
    while (1);
  }
  Serial.println("\n--- MAIN MENU ---");
  Serial.println("[ r ] Read data from tag");
  Serial.println("[ w ] Write global data to tag");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    while (Serial.available() > 0) { Serial.read(); delay(2); } // Puffer leeren

    if (command == 'r' || command == 'R') {
      Serial.println("\n>> READ MODE: Place tag on sensor...");
      while (scanPN532Tag() != PN532_OK) { delay(100); }
      if (readPN532TagMemory(TARGET_SLOT, dataBuffer) == PN532_OK) {
        Serial.print(">> Data in Slot 4: [ ");
        for (int i = 0; i < 16; i++) Serial.print((char)dataBuffer[i]);
        Serial.println(" ]");
      } else {
        Serial.println(">> [!] Read Failed.");
      }
      delay(2000);
    }
    else if (command == 'w' || command == 'W') {
      Serial.println("\n>> WRITE MODE: Place tag on sensor...");
      while (scanPN532Tag() != PN532_OK) { delay(100); }
      if (writePN532TagMemory(TARGET_SLOT, globalData) == PN532_OK) {
        Serial.println(">> [SUCCESS] Data burned to tag.");
      } else {
        Serial.println(">> [!] Write Failed.");
      }
      delay(2000);
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **PN532_ReadWriteTag** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Der falsche Dialekt (DIP-Schalter):__ Bleibt der Code bei `initPN532()` hängen, sieht die **MCU** den Sensor physisch nicht.
  - __Die Lösung:__ Prüfe die winzigen Schalter auf dem Modul. Sie müssen auf **I²C** stehen (`1: ON`, `2: OFF`).
- __MIFARE-Sektortrailer & NTAG-Überlappung:__ Beschreibe niemals MIFARE-Slots `0, 3, 7, 11, 15, ...` (Passwörter/UID) oder NTAG-Pages `0–3`; bei NTAG immer in `4er`-Schritten (`4, 8, 12, ...`) zählen.
- __Erst scannen & ruhig halten:__ Warte vor dem Lesen/Schreiben stets auf `scanPN532Tag() == PN532_OK` und halte den Tag ruhig auf der Kupferantenne.

## Lab Tasks

1. **Tag-UID-Inspektor:** Scanne einen Tag mit `scanPN532Tag()` und gib Typ (`getPN532TagType()`) sowie Hex-UID (`getPN532UidLength()` / `getPN532Uid()`) aus.
2. **Slot 4 lesen & schreiben:** Starte `PN532_ReadWriteTag`, schreibe einen eigenen 16-Zeichen-Text in Slot `4` und prüfe das Auslesen nach einem Neustart.
3. **UID-Zutrittskontrolle:** Vergleiche die gescannte UID mit einem freigegebenen Byte-Array und gib über LED und Buzzer „Zutritt gewährt“ oder „abgelehnt“ aus.
