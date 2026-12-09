---
slug: bmp280
driverId: bmp280
componentId: bmp280
icon: "☁️"
locale: de
title: "Luftdruck- & Höhensensor (BMP280)"
runningHeader: "K-Comp V2 – Temperatur- & Luftdrucksensor BMP280 und kcomp_bmp280.h"
pitfallsHeading: "⚠️ Typische Fehler – Meine Höhe stimmt nicht! (Das Wetter-Problem)"
electrical: "3,3V oder 5V, I2C-Bus (SDA/SCL), Standardadresse 0x76 (Alt 0x77)"
flowDir: in
flow:
  - "Umgebungsluft"
  - "BMP280-Membran"
  - "ADC"
  - "I2C-Daten"
  - "MCU"
flowNote: "Werkskalibrierdaten kompensieren Temperatur und Luftdruck direkt digital."
hardwarePitfalls:
  - id: bmp280-hw-address-sdo
    severity: warning
    category: wiring
    text: "Standard-I2C-Adresse ist 0x76 (SDO LOW); Module mit SDO HIGH nutzen 0x77."
  - id: bmp280-hw-weather-drift
    severity: tip
    category: physics
    text: "Ändert das Wetter den Luftdruck um 1 hPa, verschiebt sich die berechnete Höhe um ~8,5 m."
  - id: bmp280-hw-chip-id
    severity: critical
    category: wiring
    text: "Der BMP280 meldet Chip-ID 0x58, während der optisch ähnliche BME280 die ID 0x60 liefert."
ideas:
  - "Klassenraum-Wetterstation"
  - "Aufzug-Stockwerk- & Höhenmesser"
  - "Sturm- & Luftdruckabfall-Alarm"
---

## Hardware & Physics

### ☁️ Was ist das?

Der **BMP280** ist ein hochpräziser digitaler Sensor zur Messung von __Luftdruck__ und __Temperatur__. Da sich der Luftdruck mit der Höhe vorhersagbar ändert, wird dieser Sensor häufig genutzt, um die __Höhe__ (über dem Meeresspiegel) zu berechnen.

### ⚡ Elektrische Erklärung

Im Inneren des Chips befindet sich eine winzige „piezoresistive“ Membran, die sich unter dem Gewicht der Atmosphäre leicht durchbiegt.

- __Luftdruck:__ Er misst den **absoluten Luftdruck** der Umgebung in Pascal (`Pa`).
- __Temperatur:__ Ein integrierter Temperatursensor kompensiert die Druckmessung (kalte Luft ist dichter als warme Luft).
- __Digitale Präzision:__ Wie der **AHT10** verarbeitet er die Daten intern und sendet ein digitales Signal, das unempfindlich gegen elektrische Störungen ist.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x76` (`BMP280_ADDR_DEFAULT`, alternativ `0x77` über `BMP280_ADDR_ALT` bei `SDO` = HIGH).
- **Logikspannung:** `3,3V` oder `5V`
- **Signalfluss:** Umgebungsluft ➔ BMP280-Membran ➔ ADC ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_bmp280.h`

Diese Bibliothek übernimmt die mathematischen Kompensationsformeln, um die Rohdaten des Sensors in lesbare Einheiten umzurechnen.

**Verwendung:** `#include <kcomp_bmp280.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initBMP280(uint8_t address = BMP280_ADDR_DEFAULT)` | **Setup:** Startet I²C, prüft Chip-ID (`0x58`) und liest die Kalibrierdaten.<br />▪ `address`: Optional `0x76` (`BMP280_ADDR_DEFAULT`) oder `0x77` (`BMP280_ADDR_ALT`).<br />▪ Gibt `true` zurück, wenn der Sensor verbunden ist, sonst `false`. |
| `float getBMP280Temperature()` | **Temperatur:** Gibt die Temperatur in `°C` zurück. |
| `float getBMP280Pressure()` | **Luftdruck:** Gibt den absoluten Druck in `Pa` zurück. *Durch 100 teilen für `hPa` (Hektopascal).* |
| `float getBMP280Altitude(float seaLevelhPa = 1013.25f)` | **Höhe:** Berechnet die Höhe in `m`.<br />▪ `seaLevelhPa`: Luftdruck auf Meereshöhe (meist `~1013.25 hPa`). |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und gibt Wetterdaten im Seriellen Monitor aus.

```c
#include <kcomp_bmp280.h>

void setup() {
  Serial.begin(115200);

  // 1. Sensor starten (0x76 Standard; BMP280_ADDR_ALT fuer 0x77)
  if (!initBMP280()) {
    Serial.println("Error: BMP280 not found.");
    while(1); // Hier stoppen
  }
  Serial.println("BMP280 System Online!");
}

void loop() {
  // 2. Messwerte lesen
  float temp  = getBMP280Temperature();
  float press = getBMP280Pressure();

  // Fuer genaue Hoehe 1013.25 durch den aktuellen lokalen Druck ersetzen
  float alt   = getBMP280Altitude(1013.25);

  // 3. Ergebnisse ausgeben
  Serial.print("Temp: ");
  Serial.print(temp);
  Serial.println(" *C");

  Serial.print("Pressure: ");
  Serial.print(press / 100.0); // Pa in hPa umrechnen
  Serial.println(" hPa");

  Serial.print("Approx Alt: ");
  Serial.print(alt);
  Serial.println(" m");

  // 2 Sekunden warten
  delay(2000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **BMP280_PressureAndAltitude** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Die angezeigte Höhe kann schwanken, selbst wenn der Sensor ruhig auf deinem Tisch liegt.

- __Der Grund:__ Der Sensor berechnet die Höhe aus dem Luftdruck. Aber auch das Wetter verändert den Luftdruck.
  - Sonniger Tag (Hochdruck): Der Sensor glaubt, er liegt *tiefer* (näher am Meer).
  - Stürmischer Tag (Tiefdruck): Der Sensor glaubt, er liegt *höher* (auf einem Berg).
- __Die Rechnung:__ Die Formel nutzt einen konstanten „Meereshöhendruck“ von ca. `1013.25 hPa`. Ändert sich der Druck um `1 hPa`, ändert sich die Höhe um `~8,5 m`.
- __Die Lösung:__ Für exakte absolute Höhen übergib den aktuellen Luftdruck einer lokalen Wetterstation an `getBMP280Altitude()`.
- __Adresse `0x76` vs. `0x77`, BME280 & Singleton:__ Gibt `initBMP280()` `false` zurück, teste `initBMP280(BMP280_ADDR_ALT)` (`0x77`) und prüfe, dass es ein BMP280 ist (Chip-ID `0x58`, kein BME280 `0x60`). Pro Programm ist nur ein BMP280 aktiv.

## Lab Tasks

1. **Live-Wetterdaten:** Starte `BMP280_PressureAndAltitude` bei `115200` Baud und prüfe Temperatur (`°C`) sowie Luftdruck (`hPa`).
2. **Relativer Höhenmesser:** Speichere den Startdruck (`getBMP280Pressure() / 100.0f`) in `setup()` und übergib ihn an `getBMP280Altitude()` für relative Höhenänderungen ab `0,0 m`.
3. **Adress-Fallback:** Teste zuerst `BMP280_ADDR_DEFAULT` und wechsle automatisch auf `BMP280_ADDR_ALT`, falls kein Sensor antwortet.
