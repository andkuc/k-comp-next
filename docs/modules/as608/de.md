---
slug: as608
driverId: as608
componentId: as608
icon: "👆"
locale: de
title: "Optischer Fingerabdrucksensor (AS608)"
runningHeader: "K-Comp V2 – Optischer Fingerabdrucksensor AS608 und kcomp_as608.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "Strikt 3,3V (bis ~120 mA Spitze), UART 57600 Baud (RX/TX gekreuzt am 3,3V-Erweiterungsport)"
flowDir: in
flow:
  - "LED-Blitz"
  - "Bildaufnahme"
  - "DSP-Analyse"
  - "UART-Pakete"
  - "MCU"
flowNote: "Der integrierte DSP wandelt den Fingerabdruck in ein 512-Byte-Template im Sensor-Flash um."
hardwarePitfalls:
  - id: as608-hw-3v3-only
    severity: critical
    category: power
    text: "Der AS608-Chip arbeitet strikt mit 3,3V; ein Anschluss von VCC oder UART an 5V zerstört den Sensor sofort."
  - id: as608-hw-rx-tx-crossed
    severity: critical
    category: wiring
    text: "Die serielle Leitung muss gekreuzt werden: MCU-RX an Sensor-TX und MCU-TX an Sensor-RX am 3,3V-Erweiterungsport."
  - id: as608-hw-current-draw
    severity: warning
    category: power
    text: "Während LED-Beleuchtung und DSP-Abgleich zieht das Modul bis zu ~120 mA Spitzenstrom."
ideas:
  - "Biometrische Schatzkiste oder Spindschloss"
  - "Geheimer PC-Login-Entsperrer (mit CH9329)"
  - "Mehrbenutzer-Zutrittsalarm"
---

## Hardware & Physics

### 👆 Was ist das?

Der **AS608** ist ein biometrischer optischer Scanner. Er besitzt einen internen Digitalen Signalprozessor (DSP), der einen Fingerabdruck analysiert, dessen Geometrie in ein mathematisches 512-Byte-Modell umwandelt und im eigenen Onboard-Flash-Speicher ablegt.

### ⚡ Elektrische Erklärung

Das Modul kommuniziert über eine serielle Schnittstelle (UART). Auf Befehl beleuchtet eine helle LED das Glasprisma. Der interne Prozessor nimmt das Bild auf, vermisst die Minuzien (Linienenden und Verzweigungen) und vergleicht sie mit seiner internen Datenbank.

- **Stromversorgung:** Der Silizium-Chip arbeitet strikt mit __3,3V__ – wenn du `VCC` an `5V` anschließt, wird der Chip sofort zerstört.
- **Stromaufnahme:** Wenn die LED aufleuchtet und der interne Prozessor rechnet, zieht der Sensor bis zu `~120 mA`.

### Wichtige Hardware-Fakten

- **TX-Pin:** Der K-Comp sendet Befehle an den 3,3V-`RX`-Pin des Sensors über den 3,3V-Erweiterungsport (z. B. `D7`).
- **RX-Pin:** Der K-Comp empfängt Daten vom 3,3V-`TX`-Pin des Sensors über den 3,3V-Erweiterungsport (z. B. `D6`).
- **Baudrate:** Standardmäßig **57600** (einige ältere Module nutzen `9600`).
- **Spannung:** Arbeitet mit **3,3V**. __Ausschließlich die 3,3V-Pins verwenden!__
- **Signalfluss:** LED-Blitz ➔ Bildaufnahme ➔ DSP-Analyse ➔ Serielle Verbindung ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as608.h`

Diese Bibliothek ist ein „Bare-Metal Flat-C“-Parser. Sie berechnet und entpackt die rohen Hexadezimal-Pakete auf der Leitung direkt selbst.

**Verwendung:** `#include <kcomp_as608.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initAS608(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 57600UL)` | **Setup:** Initialisiert den Fingerabdruckleser.<br />▪ `rxPin` / `txPin`: Gekreuzte UART-Pins (z. B. Pin `6` und Pin `7`).<br />▪ `baudRate`: Geschwindigkeit (Standard `57600UL`). Gibt `true` bei Erfolg zurück. |
| `bool isAS608Connected()` | **Prüfung:** Testet, ob der Sensor noch auf seinen Passwort-Handshake antwortet. |
| `int16_t scanAS608Fingerprint()` | **Scan:** Löst einen Scan aus. Gibt die gefundene Benutzer-ID (`0–199`, üblich `0–127`) zurück oder negative `AS608_*`-Fehlercodes bei keinem Treffer. |
| `int8_t enrollAS608Fingerprint(uint8_t targetId)` | **Einlernen:** Blockierende Funktion (bis zu `15 s` je Schritt). Nimmt denselben Finger zweimal auf und speichert das kombinierte Modell unter `targetId`. |
| `int16_t getAS608FingerprintCount()` | Fragt beim Sensor ab, wie viele Fingerabdrücke aktuell im Speicher liegen (oder `-1` bei Fehler). |
| `bool isAS608SlotOccupied(uint16_t id)` | Prüft, ob ein bestimmter ID-Speicherplatz bereits belegt ist, bevor man ihn versehentlich überschreibt. |
| `int8_t deleteAS608Fingerprint(uint16_t id)` | Löscht eine einzelne Fingerabdruck-ID aus dem Speicher. |
| `bool clearAS608Fingerprints()` | Führt einen Werksreset durch und löscht sofort alle gespeicherten Fingerabdrücke. |
| `void setAS608Led(uint8_t mode, uint8_t color, uint8_t speed, uint8_t cycles)` | **Hardware:** Steuert den LED-Ring (bei R503-Varianten). Modi u. a. `AS608_LED_BREATHING`, `AS608_LED_FLASHING`, `AS608_LED_ALWAYS_ON`. Farben: `AS608_LED_RED`, `AS608_LED_BLUE`, `AS608_LED_PURPLE`. |
| `bool getAS608Template(uint16_t id, uint8_t* buffer)` | **Backup:** Lädt das rohe 512-Byte-Fingerabdruck-Template für Slot `id` in `buffer` (mindestens `512` Bytes groß). |

### 📝 Beispielprogramm

Dieses Programm verwandelt den Seriellen Monitor in eine interaktive Konsole, mit der die Datenbank verwaltet und Finger gescannt werden können.

```c
#include <kcomp_as608.h>

#define RX_PIN 6   // Mit Sensor TX verbinden
#define TX_PIN 7   // Mit Sensor RX verbinden
#define BAUD 57600 // Auf 9600 aendern, falls keine Verbindung!

void setup() {
  Serial.begin(115200);
  while (!Serial);

  Serial.println("Connecting to Sensor...");
  if (initAS608(RX_PIN, TX_PIN, BAUD)) {
    Serial.println("[SUCCESS] Sensor Ready!");
  } else {
    Serial.println("[ERROR] Sensor not found. Check RX/TX crossover.");
    while (1); // Stopp
  }
}

void loop() {
  Serial.println("\n--- MAIN MENU ---");
  Serial.println("1: Scan Finger");
  Serial.println("2: Enroll New User");
  Serial.println("3: Check Capacity");
  Serial.println("Type your choice and press Enter:");

  // Auf Benutzereingabe warten
  while (!Serial.available());
  int choice = Serial.parseInt();

  // Zeilenumbruch ('Enter') aus dem Puffer leeren
  delay(10);
  while (Serial.available()) Serial.read();

  if (choice == 1) {
    Serial.println("\n[SCAN MODE] Place finger on glass...");
    int16_t id = -1;
    while (id == -1) { id = scanAS608Fingerprint(); } // Auf Scan warten
    if (id >= 0) {
      Serial.print("ACCESS GRANTED! ID: ");
      Serial.println(id);
    } else {
      Serial.println("ACCESS DENIED.");
    }
  } else if (choice == 2) {
    Serial.println("\n[ENROLL MODE] Enter a User ID (1-127):");
    while (!Serial.available());
    int target = Serial.parseInt();
    if (enrollAS608Fingerprint(target) == AS608_OK) {
      Serial.println("Successfully Enrolled!");
    } else {
      Serial.println("Enrollment Failed.");
    }
  } else if (choice == 3) {
    Serial.print("\nTotal Users Stored: ");
    Serial.println(getAS608FingerprintCount());
  }

  delay(2000); // Zeit zum Lesen vor der naechsten Menueanzeige
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **AS608_ScanFingerprint** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **„Sensor not found!“**
  Serielle Leitungen sind gekreuzt: `RX` des K-Comp muss an `TX` des Sensors und umgekehrt. Nur an `3,3V` anschließen! Falls `57600` nicht funktioniert, `9600` Baud testen.
- **Kann ich das echte Bild des Fingerabdrucks herunterladen?**
  Ein 8-Bit-Graustufenbild ist `~36 KB` groß. Der K-Comp hat nur `2 KB` RAM – das Programm stürzt sofort ab.
  **Die Lösung:** Normale Variablen reichen dafür nicht aus. Man braucht ein Pass-Through-Programm, das eingehende serielle Bytes ohne Zwischenspeicherung direkt an den PC weiterreicht – und selbst `getAS608Template()` benötigt einen `512`-Byte-Puffer (ein Viertel des AVR-SRAMs).
- **Blockierendes Einlernen & SoftwareSerial**
  `enrollAS608Fingerprint()` wartet bis zu `15 s` je Schritt (erstes Auflegen, Abheben, zweites Auflegen) und hält dabei `loop()` an. Nicht in zeitkritischen Regelschleifen einsetzen.

## Lab Tasks

1. **Einlernen & Prüfen:** Verbinde den AS608 am `3,3V`-Port (`RX=6`, `TX=7`), lerne deinen Daumen auf Slot `1` ein und prüfe, dass `scanAS608Fingerprint()` `1` liefert.
2. **Überschreibschutz:** Prüfe vor `enrollAS608Fingerprint(target)` mit `isAS608SlotOccupied(target)`, ob der Platz noch frei ist.
3. **Datenbank aufräumen:** Gib `getAS608FingerprintCount()` aus, lösche einen Test-Slot mit `deleteAS608Fingerprint()` und prüfe, dass der Zähler um `1` sinkt.
