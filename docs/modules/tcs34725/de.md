---
slug: tcs34725
driverId: tcs34725
componentId: tcs34725
icon: "🎨"
locale: de
title: "TCS34725 RGB-Farbsensor"
runningHeader: "K-Comp V2 – TCS34725 RGB-Farbsensor und kcomp_tcs34725.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V bis 5V, I2C-Bus (SDA/SCL), Feste Adresse 0x29"
flowDir: in
flow:
  - "Objekt"
  - "Reflektiertes Licht"
  - "RGB-Filter"
  - "ADC"
  - "I2C-Bus"
  - "MCU"
flowNote: "RGBC-Fotodioden mit IR-Sperrfilter messen das von der weißen Onboard-LED reflektierte Licht."
hardwarePitfalls:
  - id: tcs34725-hw-distance
    severity: warning
    category: physics
    text: "Sind Farbwerte zufällig oder nahe Null, ist das Objekt zu weit weg; halte Objekte 5 bis 15 mm über die schwarze Sensorlinse."
  - id: tcs34725-hw-fixed-addr
    severity: warning
    category: wiring
    text: "Der TCS34725 nutzt die feste I2C-Adresse 0x29; achte auf mögliche Konflikte mit ToF-Lasersensoren am selben Bus."
ideas:
  - "M&M- / Smarties-Farbsortierer"
  - "Farben-Quizspiel"
  - "Linien- oder Farbzonen-Roboter"
---

## Hardware & Physics

### 🎨 Was ist das?

Das **TCS34725-Modul** ist ein optischer Sensor, der die Zusammensetzung von Licht misst. Anders als ein einfacher Lichtsensor (der nur hell vs. dunkel unterscheidet) enthält dieser Chip ein Raster aus mikroskopisch kleinen Fotodioden mit physischen **roten, grünen und blauen Glasfiltern**.

### ⚡ Elektrische Erklärung

- __Der „Kameraverschluss“ (Integrationszeit):__ Der Sensor arbeitet wie eine Digitalkamera. Um eine Farbe zu messen, öffnet er einen elektronischen „Verschluss“, sammelt Licht für eine festgelegte Zeitspanne (z. B. `100 Millisekunden`) und schließt ihn wieder.
- __Aktives Messen (Die weiße LED):__ Um die Farbe eines festen Objekts (z. B. eines Lego-Steins) zu erkennen, beleuchtet der Sensor das Objekt mit rein weißem Licht und misst, welche Farben zurück in die Linse reflektiert werden.

### Wichtige Hardware-Fakten:

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x29` (`TCS34725_I2C_ADDR`).
- **Spannung:** Betrieb bei `3,3V` bis `5V`.
- **Signalfluss:** Objekt ➔ Reflektiertes Licht ➔ RGB-Filter ➔ Analog-Digital-Wandler ➔ I²C-Bus ➔ **MCU**.

## Driver & API

### 📚 `kcomp_tcs34725.h`

Diese Bibliothek übernimmt die I²C-Kommunikation sowie einen perzeptiven HSV-Klassifizierungsalgorithmus zur Farberkennung.

Wenn du die Bibliothek eine Farbe schätzen lässt, liefert sie kein Wort, sondern eine Zahl, die einer benannten `ColorCode`-Konstante in der Bibliothek zugeordnet ist. Folgende Konstanten sind definiert:

`COLOR_UNKNOWN`, `COLOR_BLACK`, `COLOR_WHITE`, `COLOR_GREY`, `COLOR_RED`, `COLOR_DARK_RED`, `COLOR_GREEN`, `COLOR_FOREST_GREEN`, `COLOR_LIME_GREEN`, `COLOR_BLUE`, `COLOR_NAVY_BLUE`, `COLOR_LIGHT_BLUE`, `COLOR_YELLOW`, `COLOR_LIGHT_YELLOW`, `COLOR_ORANGE`, `COLOR_PINK`, `COLOR_BROWN`, `COLOR_PURPLE`, `COLOR_CYAN`

**Verwendung:** `#include <kcomp_tcs34725.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initColorSensor(uint8_t address = TCS34725_I2C_ADDR)` | **Setup:** Initialisiert den Sensor (`101 ms`, `4×` Gain). Gibt `true` bei Erfolg zurück, sonst `false`.<br />▪ `address`: Optionale 7-Bit-I²C-Adresse (Standard `0x29`). |
| `void setColorIntegrationTime(uint8_t timeSetting)` | **Setup:** Ändert die Belichtungszeit. Erwartet ein `COLOR_TIME_...`-Makro: `COLOR_TIME_2_4MS`, `COLOR_TIME_24MS`, `COLOR_TIME_50MS`, `COLOR_TIME_101MS` (ideal für allgemeine Scans), `COLOR_TIME_154MS`, `COLOR_TIME_700MS`. |
| `void setColorGain(uint8_t gainSetting)` | **Setup:** Ändert die Sensorverstärkung (`COLOR_GAIN_1X`, `4X`, `16X`, `60X`). |
| `void calibrateColorEngine(uint16_t blackThreshold, uint16_t whiteThreshold)` | **Setup:** Setzt die Rohwert-Grenzen gegen Rauschen und Überstrahlung. `250` und `10000` sind gute Startwerte. |
| `void calibrateWhiteBalance()` | **Setup:** Misst eine weiße Fläche zum Weißabgleich der RGB-Kanäle für das Umgebungslicht. |
| `void calibrateBlackLevel()` | **Setup:** Misst eine schwarze Fläche zur Festlegung des Dunkel-Schwellwerts. |
| `void updateColorSensor()` | **Der Arbeiter:** Muss in `loop()` aufgerufen werden. Prüft die Hardware und aktualisiert den Speicher. |
| `uint16_t getColorRed()` | Gibt den Rot-Rohwert zurück. |
| `uint16_t getColorGreen()` | Gibt den Grün-Rohwert zurück. |
| `uint16_t getColorBlue()` | Gibt den Blau-Rohwert zurück. |
| `uint16_t getColorClear()` | Gibt die ungefilterte Gesamthelligkeit zurück (hilfreich zur Kalibrierung). |
| `uint16_t getColorLux()` | Berechnet die menschlich wahrgenommene Beleuchtungsstärke (`Lux`). |
| `uint16_t getColorTemperature()` | Berechnet die Farbtemperatur in Kelvin (`K`). |
| `uint16_t getColorHue()` | **HSV:** Gibt den Farbtonwinkel in Grad (`0` bis `359`) zurück. |
| `uint8_t getColorSaturation()` | **HSV:** Gibt die Farbsättigung von `0` bis `100%` zurück. |
| `uint8_t getColorBrightness()` | **HSV:** Gibt die wahrgenommene Helligkeit (Value) von `0` bis `100%` zurück. |
| `uint8_t estimateColor()` | Führt den Schätzalgorithmus aus. Gibt eine `ColorCode`-Konstante zurück (z. B. `COLOR_RED = 4`). |
| `const char* getColorName(uint8_t colorCode)` | Übersetzt den `ColorCode` in eine englische Zeichenkette. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und gibt Messdaten im Seriellen Monitor aus.

```c
#include <kcomp_tcs34725.h>

void setup() {
  Serial.begin(115200);
  if (!initColorSensor()) {
    Serial.println("Hardware Error: Sensor not found. Check wiring!");
    while(1); // Prozessor anhalten
  }
  setColorIntegrationTime(COLOR_TIME_101MS);
  // STANDARD-KALIBRIERUNG: Schwarz-Schwelle: 250 | Weiss-Schwelle: 10000
  calibrateColorEngine(250, 10000);
  Serial.println("--- Sensor Initialized & Calibrated ---");
}

void loop() {
  // 1. Interne Zustandsmaschine laufend aktuell halten
  updateColorSensor();

  // 2. Alle 2000 Millisekunden (2 Sekunden) ausgeben
  static unsigned long lastScan = 0;
  if (millis() - lastScan >= 2000) {
    lastScan = millis();
    // Alle Telemetriewerte in einer Zeile ausgeben
    Serial.print("RGB: ");
    Serial.print(getColorRed()); Serial.print(", ");
    Serial.print(getColorGreen()); Serial.print(", ");
    Serial.print(getColorBlue());
    Serial.print(" | Clear: "); Serial.print(getColorClear());
    Serial.print(" | Lux: "); Serial.print(getColorLux());
    Serial.print(" | Temp [K]: "); Serial.print(getColorTemperature());
    Serial.print(" Est.: "); Serial.println(getColorName(estimateColor()));
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **TCS34725_ColorRecognition** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Der „blinde“ Sensor (Abstand)**
  Wenn deine Farbwerte zufällig schwanken oder nahe Null liegen, ist das Objekt zu weit weg.
  **Die Lösung:** Das Objekt muss etwa `5` bis `15 mm` über der schwarzen Sensorlinse gehalten werden.
- **Umgebungslicht & Erstes Lesen**
  Raumlicht verschiebt Farbschätzungen – führe `calibrateBlackLevel()` und `calibrateWhiteBalance()` unter deinem echten Licht aus. Der allererste Aufruf von `updateColorSensor()` nach Init oder Einstellungswechsel wartet bis zu `160 ms`; bei `COLOR_TIME_700MS` den ersten Wert verwerfen.

## Lab Tasks

1. **Farbstein-Sortierer:** Starte `TCS34725_ColorRecognition` bei `115200` Baud und teste rote, grüne, blaue, gelbe, schwarze und weiße Objekte in `5–15 mm` Abstand über der Linse.
2. **Zwei-Punkt-Kalibrierung:** Rufe `calibrateBlackLevel()` über mattschwarzem Papier und `calibrateWhiteBalance()` über weißem Papier in `setup()` auf und vergleiche die Genauigkeit von `estimateColor()`.
3. **HSV-Telemetrie:** Gib `getColorHue()`, `getColorSaturation()` und `getColorBrightness()` zusammen mit `getColorName(estimateColor())` aus, um die Farbtonbereiche zu beobachten.
