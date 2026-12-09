---
slug: as7343
driverId: as7343
componentId: as7343
icon: "🌈"
locale: de
title: "AS7343 Spektralsensor"
runningHeader: "K-Comp V2 – AS7343 Spektralsensor und kcomp_as7343.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V bis 5V, I2C-Bus (SDA/SCL), Feste Adresse 0x39"
flowDir: in
flow:
  - "Licht"
  - "Optische Filter"
  - "Fotodioden"
  - "I2C-Bus"
  - "MCU"
flowNote: "18-Kanal-Auto-SMUX liest 11 sichtbare Bänder (405–745 nm), Clear-Licht und 855-nm-NIR aus."
hardwarePitfalls:
  - id: as7343-hw-glare
    severity: warning
    category: physics
    text: "Glänzende Objekte direkt an der Linse reflektieren die weiße LED direkt zurück und blenden den Sensor; Objekte leicht schräg in 2–3 cm Abstand halten."
  - id: as7343-hw-fixed-addr
    severity: warning
    category: wiring
    text: "Der AS7343 hat die feste I2C-Adresse 0x39; ohne Multiplexer kann nur ein Modul direkt am selben I2C-Bus hängen."
ideas:
  - "Pflanzengesundheits- & Blattanalyse"
  - "Getränke- oder Süßigkeiten-Farbsortierer"
  - "LED-Lampen-Spektrumtester"
---

## Hardware & Physics

### 🌈 Was ist das?

Der **AS7343 Spektralsensor** ist ein Licht- und Farbsensor. Anders als eine Kamera, die nur Rot, Grün und Blau sieht, erkennt er __14 spezifische Lichtwellenlängen__ – vom unsichtbaren Ultraviolett (UV) bis zum Nahen Infrarot (NIR). Damit lässt sich der physikalische „Fingerabdruck“ des von einem Objekt reflektierten Lichts analysieren.

### ⚡ Elektrische Erklärung

Der Sensor enthält ein Raster aus Fotodioden. Über diesen Dioden sitzen optische Filter (wie winzige Glasfenster), die nur ganz bestimmte Lichtfarben durchlassen.

- __Auto-Multiplexing:__ Weil der Chip so viele „Fenster“ hat, schaltet er seine interne Verdrahtung blitzschnell um, um alle Farben nacheinander auszulesen.
- __Die Taschenlampe:__ Auf dem Modul sitzt zusätzlich eine helle weiße LED. Indem reines weißes Licht auf ein Objekt gestrahlt und das zurückgeworfene Licht gemessen wird, lässt sich die Farbe des Objekts bestimmen.

### Wichtige Hardware-Fakten:

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x39` (`AS7343_I2C_ADDR`).
- **Spannung:** Betrieb bei `3,3V` bis `5V`.
- **Signalfluss:** Licht ➔ Optische Filter ➔ Fotodioden ➔ I²C-Bus ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as7343.h`

Da der Sensor über `100 Millisekunden` benötigt, um intern umzuschalten und alle 14 Kanäle auszulesen, wäre das manuelle Auslesen recht kompliziert. Diese Bibliothek übernimmt das gesamte Timing und die I²C-Kommunikation.

**Verwendung:** `#include <kcomp_as7343.h>`

### 📦 Die Datenstruktur

Anders als Sensoren, die nur eine einzelne Zahl (wie `int`) liefern, gibt dir der AS7343 ein `struct` (ein Paket aus Variablen) zurück. Ein Aufruf von `getAS7343Data()` liefert dir dieses Datenpaket:

| Feld | Typ | Beschreibung |
| :--- | :--- | :--- |
| `valid` | `bool` | `true`, wenn der Sensor erfolgreich Daten gelesen hat. |
| `updated` | `bool` | `true`, wenn der letzte Aufruf von `updateAS7343()` einen neuen Scan erfasst hat. |
| `clear` | `uint16_t` | Die gesamte ungefilterte Helligkeit des Lichts. |
| `f1_405nm`, `f2_425nm`, `fz_450nm` | `uint16_t` | Tiefviolett- und Blau-Lichtbänder. |
| `f3_475nm`, `f4_515nm`, `f5_550nm` | `uint16_t` | Cyan- und Grün-Lichtbänder. |
| `fy_555nm`, `fxl_600nm`, `f6_640nm` | `uint16_t` | Gelb-, Orange- und Rot-Lichtbänder. |
| `f7_690nm`, `f8_745nm` | `uint16_t` | Tiefrot- und Grenzbereich zum Infrarot. |
| `nir` | `uint16_t` | Nahes Infrarot (`855 nm`, unsichtbares Licht/Wärmestrahlung). |

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initAS7343(uint8_t address = AS7343_I2C_ADDR)` | **Setup:** Weckt den Sensor auf und konfiguriert ihn.<br />▪ `address`: Optionale 7-Bit-I²C-Adresse (Standard `0x39`).<br />▪ Gibt `true` bei Erfolg zurück. |
| `bool updateAS7343()` | **Der Arbeiter:** Startet einen Licht-Scan des Sensors. Dauert ca. `~150ms` (max. `800ms` Timeout). Gibt `true` zurück, sobald Daten bereitstehen. |
| `AS7343Data getAS7343Data()` | Gibt das oben beschriebene Paket mit den Spektraldaten zurück. |
| `void setAS7343LED(bool enable, uint8_t current_mA = 10U)` | **Konfig:** Schaltet die weiße Onboard-LED ein oder aus.<br />▪ `enable`: `true` oder `false`.<br />▪ `current_mA`: LED-Strom in mA (`4..255`, Standard `10`; `4..12 mA` sind für Nahmessungen sicher). |
| `void setAS7343Gain(uint8_t gain_level)` | **Konfig:** Ändert die Lichtempfindlichkeit des Sensors.<br />▪ `gain_level`: `0` bis `12` (`6` = 32× ist ein guter Standardwert). |

### 📝 Beispielprogramm

Dieses Programm schaltet die LED ein und gibt einige Spektraldaten aus.

```c
#include <kcomp_as7343.h>

void setup() {
  Serial.begin(115200);
  if (!initAS7343()) {
    Serial.println("❌ ERROR: Sensor not found. Are the wires plugged in?");
    while (1) { delay(100); }
  }
  setAS7343Gain(6);
  setAS7343LED(true, 12);
}

void loop() {
  if (updateAS7343()) {
    AS7343Data lightData = getAS7343Data();

    // Gesamthelligkeit ausgeben
    Serial.print("☀️ Total Brightness: "); Serial.println(lightData.clear);
    Serial.println("\n🔬 Raw Spectral Data (Yellow, Orange, & Red)");

    // Gelb, Orange & Rot
    Serial.print("555nm: "); Serial.print(lightData.fy_555nm); Serial.print("\t");
    Serial.print("600nm: "); Serial.print(lightData.fxl_600nm); Serial.print("\t");
    Serial.print("640nm: "); Serial.print(lightData.f6_640nm); Serial.println();
  } else {
    Serial.println("⚠️ Oops! Couldn't read the sensor. Is a wire loose?");
  }
  delay(1000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **AS7343_SpectralChannels** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Die „Blendungs“-Blindheit**
  Wenn du ein glänzendes Kunststoffobjekt direkt auf den Sensor drückst, wird das Licht der weißen LED direkt zurück in die Linse gespiegelt. Das blendet den Sensor und wäscht die Farben aus.
  **Die Lösung:** Halte Objekte leicht schräg, etwa `2` bis `3 Zentimeter` über dem Sensor!
- **Blockierende Scanzeit & LED-Strom**
  Jeder Aufruf von `updateAS7343()` wartet ca. `150 ms` (max. `800 ms` Timeout) auf den 18-Kanal-Auto-SMUX-Zyklus – vermeide häufiges Polling parallel zu zeitkritischen Tastern oder Gestensensoren. Halte `current_mA` niedrig (`4–20 mA`), um Übersteuerung und LED-Erwärmung zu vermeiden.

## Lab Tasks

1. **Lichtquellen-Fingerabdruck:** Starte `AS7343_SpectralChannels` bei `115200` Baud mit ausgeschalteter LED und vergleiche Tageslicht, weiße LED und Bildschirm über `405–855 nm`.
2. **Wellenlängen-Maximum:** Durchsuche alle 11 sichtbaren Kanäle in `AS7343Data` und gib aus, welches Band bei farbigem Papier den höchsten Wert liefert.
3. **Glanz- vs. Abstandstest:** Miss eine glänzende farbige Karte direkt auf der Linse und leicht gekippt in `2–3 cm` Abstand mit `setAS7343LED(true, 10)`.
