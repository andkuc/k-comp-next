---
slug: aht10
driverId: aht10
componentId: aht10
icon: "💧"
locale: de
title: "Temperatur- & Luftfeuchtigkeitssensor (AHT10)"
runningHeader: "K-Comp V2 – Temperatur- & Luftfeuchtigkeitssensor AHT10 und kcomp_aht10.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V oder 5V, I2C-Bus (SDA/SCL), Standardadresse 0x38 (Alt 0x39)"
flowDir: in
flow:
  - "Umgebungsluft"
  - "AHT10-Sensor"
  - "ADC"
  - "I2C-Daten"
  - "MCU"
flowNote: "Interne 20-Bit-Wandlung liefert kalibrierte digitale Messwerte über I2C."
hardwarePitfalls:
  - id: aht10-hw-conversion-wait
    severity: warning
    category: timing
    text: "Der AHT10 benötigt mindestens 75 ms pro interner Messung (der Treiber wartet 80 ms pro Abruf)."
  - id: aht10-hw-self-heating
    severity: warning
    category: physics
    text: "Dauerhaftes Abfragen ohne Pause erwärmt den Chip; nur alle 2 bis 5 Sekunden messen."
  - id: aht10-hw-i2c-address
    severity: tip
    category: wiring
    text: "Standard-I2C-Adresse ist 0x38 (AHT10_ADDR_DEFAULT); Alternativadresse 0x39 über AHT10_ADDR_ALT."
ideas:
  - "Smarter Raumklima-Monitor"
  - "Gewächshaus-Feuchtigkeitsregler"
  - "Atemfeuchte-Tester"
---

## Hardware & Physics

### 💧 Was ist das?

Der **AHT10** ist ein hochpräziser digitaler Sensor, der zwei Umgebungsgrößen misst: __Umgebungstemperatur__ (Wärme) und __Relative Luftfeuchtigkeit__ (Feuchtigkeit in der Luft). Er ist genauer und zuverlässiger als ältere analoge Sensoren, weil er die Messwerte bereits intern verarbeitet, bevor er sie an den Mikrocontroller sendet.

### ⚡ Elektrische Erklärung

Der Sensor nutzt ein spezielles kapazitives Messelement für Feuchtigkeit und einen Halbleiter zur Temperaturmessung.

- __Relative Luftfeuchtigkeit (RH):__ Misst, wie viel Wasserdampf in der Luft enthalten ist im Vergleich zur maximal möglichen Menge bei der aktuellen Temperatur (`0%` bis `100%`).
- __Digitale Präzision:__ Der *AHT10* wandelt Messwerte intern in digitale 20-Bit-Werte um und verpackt sie in einen 6-Byte-I²C-Frame. Dadurch bleiben die Messungen auch bei längeren Leitungen oder in der Nähe anderer Elektronik genau.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x38` (`AHT10_ADDR_DEFAULT`, alternativ `0x39` über `AHT10_ADDR_ALT`).
- **Logikspannung:** `3,3V` oder `5V`
- **Signalfluss:** Umgebungsluft ➔ AHT10-Sensor ➔ ADC ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_aht10.h`

Diese Bibliothek vereinfacht die 20-Bit-Umrechnung und die I²C-Befehle in leicht nutzbare Funktionen.

**Verwendung:** `#include <kcomp_aht10.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initAHT10(uint8_t address = AHT10_ADDR_DEFAULT)` | **Setup:** Startet den I²C-Bus und sendet den Kalibrierbefehl. **Muss** einmal in `setup()` aufgerufen werden.<br />▪ `address`: Optional `0x38` (`AHT10_ADDR_DEFAULT`) oder `0x39` (`AHT10_ADDR_ALT`).<br />▪ Gibt `true` zurück, wenn der Sensor verbunden ist, sonst `false`. |
| `float getAHT10Temperature()` | **Temperatur:** Gibt die aktuelle Temperatur in `°C` als Kommazahl zurück (oder `NAN` bei I²C-Fehler). |
| `float getAHT10Humidity()` | **Luftfeuchtigkeit:** Gibt die aktuelle relative Luftfeuchtigkeit in `%` zurück (oder `NAN` bei I²C-Fehler). |
| `bool resetAHT10()` | **Reset:** Führt einen „Soft Reset“ aus, um den Sensor neu zu starten. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und gibt Temperatur und Luftfeuchtigkeit alle zwei Sekunden im Seriellen Monitor aus.

```c
#include <kcomp_aht10.h>

void setup() {
    Serial.begin(115200);

    // 1. Sensor-Hardware initialisieren
    if (!initAHT10()) {
        Serial.println("Error: AHT10 not found on I2C bus.");
        while (1);
    }

    Serial.println("AHT10 System Online!");
}

void loop() {
    // 2. Temperatur auslesen
    float temp = getAHT10Temperature();

    // 3. Luftfeuchtigkeit auslesen
    float hum = getAHT10Humidity();

    // 4. Ergebnisse ausgeben
    Serial.print("Room Temp: ");
    Serial.print(temp);
    Serial.println(" *C");

    Serial.print("Humidity:  ");
    Serial.print(hum);
    Serial.println(" %");
    Serial.println("--------------------");

    // 2 Sekunden warten, um Eigenerwaermung zu vermeiden
    delay(2000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **AHT10_ReadClimate** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Auf die Messung warten__
  Der AHT10 ist ein Präzisionssensor, der kurz Zeit zum „Nachdenken“ braucht. Bei jeder Messanforderung benötigt der Sensor mindestens `75ms` für seine internen Berechnungen, bevor er Daten liefern kann.
  **Die Lösung:** Die Bibliothek übernimmt das mit einem `delay(80)` pro Abruf (`~160ms` für Temperatur und Luftfeuchtigkeit zusammen) — vermeide diese Aufrufe also in extrem schnellen Schleifen oder ungetaktet neben Taster-Callbacks.
- __Eigenerwärmung__
  Wenn du den Sensor pausenlos ohne Unterbrechung ausliest, erwärmt der fließende Strom den Chip leicht.
  **Die Lösung:** Für möglichst genaue Werte nur alle 2 bis 5 Sekunden eine Messung durchführen.
- __Singleton-Adresszustand__
  Ein zweiter Aufruf von `initAHT10()` überschreibt die gespeicherte statische I²C-Adresse (`0x38` oder `0x39`); pro Programm kann daher nur ein AHT10 aktiv sein.

## Lab Tasks

1. **Live-Klimamonitor:** Starte `AHT10_ReadClimate` mit `115200` Baud und beobachte den Feuchteanstieg beim vorsichtigen Anhauchen.
2. **Nicht-blockierendes Intervall:** Ersetze `delay(2000)` durch einen `millis()`-Timer (alle `3000 ms`), damit weitere Aufgaben flüssig weiterlaufen.
3. **Lüftungswarnung:** Gib `"Ventilate!"` aus, sobald die relative Luftfeuchte über `65%` steigt, und teste `isnan()` beim Abziehen von `SDA`.
