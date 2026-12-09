---
slug: sps30
driverId: sps30
componentId: sps30
icon: "🌫️"
locale: de
title: "Feinstaub- & Luftqualitätssensor (SPS-30)"
runningHeader: "K-Comp V2 – Feinstaub- & Luftqualitätssensor SPS-30 und kcomp_sps30.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V-Versorgung (~60 mA Lüfter + Laser), I2C-Bus (SDA/SCL), feste Adresse 0x69 (SEL an GND)"
flowDir: in
flow:
  - "Luft"
  - "Interner Lüfter"
  - "Laserstrahl"
  - "Fotodiode"
  - "I2C-Daten"
  - "MCU"
flowNote: "Laser-Streulicht zählt und klassifiziert luftgetragene Partikel mit ~1 Hz über I2C."
hardwarePitfalls:
  - id: sps30-hw-sel-gnd
    severity: critical
    category: wiring
    text: "Pin 4 (SEL) am SPS30-Stecker MUSS für den I2C-Modus auf GND liegen; offen wählt der Sensor UART."
  - id: sps30-hw-5v-power
    severity: warning
    category: power
    text: "Benötigt stabile 5V (~60 mA dauerhaft, ~80 mA Anlaufspitze für den Lüfter); 3,3V reichen nicht aus."
  - id: sps30-hw-16bit-cap
    severity: tip
    category: api
    text: "Im 16-Bit-Integer-Modus sättigen extrem hohe Partikeldichten (z. B. Kerzenrauch) bei 65535."
ideas:
  - "Klassenraum-Luftgüte-Ampel"
  - "3D-Drucker- & Lötrauch-Detektor"
  - "Mobiler Feinstaub-Logger"
---

## Hardware & Physics

### 🌫️ Was ist das?

Der **SPS-30** ist ein optischer Partikelzähler auf Laborniveau. Er arbeitet als *Luftqualitätsmonitor*, saugt Umgebungsluft an und misst __mikroskopisch kleine Staubpartikel__, __Rauch__ und __Pollen__ in der Luft.

### ⚡ Elektrische Erklärung

Ein Lüfter im Inneren des Sensors saugt Luft durch eine Messkammer. Während die Luft vorbeiströmt, beleuchtet ein __Laserstrahl__ die Partikel.

- **Laser-Streuung:** Wenn ein Partikel durch den Laser fliegt, fängt eine Fotodiode das Streulicht auf. Anhand dieses Lichtblitzes erkennt der Sensor, wie groß das Partikel war!
- **Kategorisierung:** Er sortiert die Partikel nach ihrer Größe: `PM1.0` (feinster Rauch), `PM2.5` (Feinstaub/Abgase), `PM4.0` und `PM10.0` (Pollen/Grobstaub).

### Wichtige Hardware-Fakten:

- **Anschluss:** I²C-Bus (`SDA`/`SCL`) mit Schnittstellen-Pin `SEL` auf `GND`.
- **Standardadresse:** `0x69` (`SPS30_I2C_ADDR`).
- **Spannung:** Arbeitet mit **5V**.
- **Signalfluss:** Luft ➔ Interner Lüfter ➔ Laserstrahl ➔ Fotodiode ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_sps30.h`

Das Auswerten der Rohdaten des Sensors ist komplex. Diese Bibliothek übernimmt das Auslesen, Parsen und die Berechnung.

**Verwendung:** `#include <kcomp_sps30.h>`

### 📦 Die Datenstruktur

Anders als Sensoren, die nur eine einzelne Zahl (wie `int`) liefern, gibt dir diese Bibliothek ein `struct` (ein Paket aus Variablen) zurück. Ein Aufruf von `getSPS30Data()` liefert folgendes Paket:

| Feld(er) | Typ | Beschreibung |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true`, wenn neue Daten erfolgreich übertragen wurden. |
| `pm1_0`, `pm2_5`, `pm4_0`, `pm10_0` | `uint16_t` | **Massenkonzentration:** Partikelgewicht in `µg/m³`. |
| `nc0_5`, `nc1_0`, `nc2_5`, `nc4_0`, `nc10_0` | `uint16_t` | **Anzahlkonzentration:** Partikelanzahl pro `cm³`. |
| `typicalParticleSizeUm` | `float` | Durchschnittliche Partikelgröße in der Luft in `µm`. |

### 🔠 Die Enums (Smarte Kategorien)

Bevor du die Daten liest, schau dir die Kategorien (`enum`) an, mit denen die Bibliothek die Luft beschreibt:

- **SPS30AirQuality:** Entspricht dem offiziellen *US EPA Air Quality Index*. Mögliche Werte: `SPS30_AQI_GOOD`, `SPS30_AQI_MODERATE`, `SPS30_AQI_UNHEALTHY_SENSITIVE`, `SPS30_AQI_UNHEALTHY`, `SPS30_AQI_VERY_UNHEALTHY`, `SPS30_AQI_HAZARDOUS`.
- **SPS30PollutionSource:** Schätzt die Verschmutzungsquelle anhand der Partikelgrößen. Werte: `SPS30_SOURCE_CLEAN`, `SPS30_SOURCE_COMBUSTION`, `SPS30_SOURCE_DUST`, `SPS30_SOURCE_MIXED`.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initSPS30(uint8_t address = SPS30_I2C_ADDR)` | **Setup:** Startet I²C und lässt den internen Lüfter anlaufen.<br />▪ `address`: Optionale 7-Bit-I²C-Adresse (Standard `SPS30_I2C_ADDR` = `0x69`).<br />▪ Gibt `true` zurück, wenn der Sensor verbunden ist, sonst `false`. |
| `SPS30Data getSPS30Data()` | **Daten lesen:** Fragt neue Daten ab und gibt die oben beschriebene `SPS30Data`-Struktur zurück. |
| `uint8_t getSPS30AirQualityLevel()` | **Smarter AQI:** Gibt ein Enum für den offiziellen *US EPA Air Quality Index* (z. B. `SPS30_AQI_GOOD`) aus dem letzten gültigen Messwert zurück. |
| `uint8_t getSPS30PollutionSource()` | **Smarter Detektiv:** Gibt ein Enum zurück, das die vermutete Quelle angibt (z. B. `SPS30_SOURCE_COMBUSTION`). |
| `uint8_t getSPS30AirQualityScore()` | **Sauberkeits-Score:** Liefert eine einfache Ganzzahl von `0` (stark belastet) bis `100` (völlig sauber). |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor, holt die Messwerte ab und gibt die Luftqualität im Seriellen Monitor aus.

```c
#include <kcomp_sps30.h>

void setup() {
  Serial.begin(115200); delay(1000);
  Serial.println("K-Comp Smart Air Quality Monitor");
  if (!initSPS30()) { // 1. Sensor-Hardware initialisieren
    Serial.println("Error: SPS30 not found. Check wiring!");
    while(1); // Hier stoppen
  }
}

void loop() {
  // 2. Messwerte abrufen
  SPS30Data air = getSPS30Data();
  // Nur verarbeiten, wenn die Daten frisch und gueltig sind
  if (air.isValid) {
    Serial.print("\nPM2.5 Level: "); // 3. PM2.5-Rohwert ausgeben
    Serial.print(air.pm2_5); Serial.println(" ug/m3");
    Serial.print("Quality Score: "); // 4. Sauberkeits-Score (0-100) ausgeben
    Serial.print(getSPS30AirQualityScore()); Serial.println(" / 100");
    // 5. Smarten Detektiv fuer Warnungen nutzen!
    uint8_t source = getSPS30PollutionSource();
    if (source == SPS30_SOURCE_COMBUSTION) {
      Serial.println("Warning: Smoke or Exhaust detected!");
    } // ... weitere Kategorien verfuegbar
  }
  delay(500); // Halbe Sekunde warten vor der naechsten Abfrage
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **SPS30_ParticulateMonitor** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Die „Kerzen-Flatline“ (Hardware-Grenzen)**
  Bei stark belasteter Luft schießen die Partikelwerte hoch und frieren dann bei `65535` ein. Der Sensor ist nicht kaputt! Eine Kerze erzeugt beispielsweise gewaltige Mengen an Partikeln.
  **Grund:** Um Speicher zu sparen (und sauber in den 32-Byte-I²C-Empfangspuffer zu passen), betreibt diese Bibliothek den SPS-30 im „16-Bit-Integer-Modus“. Die absolut größte Zahl, die ein 16-Bit-Integer speichern kann, ist `65535`.
- **I²C-Modus-Pin (`SEL` an `GND`) & 5V-Lüfterversorgung**
  Der SPS-30 startet standardmäßig im UART-Modus, solange Pin 4 (`SEL`) nicht auf `GND` liegt. Zudem benötigt er stabile `5V` für Lüfter und Laser; die AQI-/Quellen-Hilfsfunktionen erst auswerten, nachdem `getSPS30Data()` `air.isValid == true` geliefert hat.

## Lab Tasks

1. **Partikelspektrum:** Starte `SPS30_ParticulateMonitor` bei `115200` Baud und vergleiche `pm1_0`, `pm2_5`, `pm10_0` sowie `typicalParticleSizeUm` in normaler Raumluft.
2. **AQI-Klassifikation:** Werte `getSPS30AirQualityLevel()` per `switch` aus und gib alle sechs US-EPA-Stufen von `GOOD` bis `HAZARDOUS` aus.
3. **Quellen-Detektiv:** Vergleiche Grobstaub (trockenes Tuch ausschütteln) mit sicherem Rauch (ausgeblasenes Streichholz) und beobachte den Wechsel zwischen `SPS30_SOURCE_DUST` und `SPS30_SOURCE_COMBUSTION`.
