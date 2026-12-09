---
slug: ds18b20
driverId: ds18b20
componentId: ds18b20
icon: "🌡️"
locale: de
title: "Wasserdichter Temperatursensor (DS18B20)"
runningHeader: "K-Comp V2 – DS18B20 Wasserdichter Temperatursensor und kcomp_ds18b20.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung, 1-Wire Digital-Pin (z. B. D12) + zwingender 4,7kΩ Pull-up-Widerstand zu 5V"
flowDir: in
flow:
  - "Umgebungswärme"
  - "Wasserdichte Hülse"
  - "Silizium-Temperatursensor"
  - "ADC & 1-Wire-Daten"
  - "MCU"
flowNote: "Der bidirektionale 1-Wire-Bus benötigt zwingend einen externen 4,7-kΩ-Pull-up zu 5 V."
hardwarePitfalls:
  - id: ds18b20-hw-pullup
    severity: critical
    category: wiring
    text: "Du MUSST einen 4,7-kΩ-Widerstand zwischen Datenleitung und 5V einbauen, sonst kommuniziert der Sensor nie."
  - id: ds18b20-hw-heat-shrink
    severity: warning
    category: physics
    text: "Nur die silberne Metallspitze ist wasserdicht; der schwarze Schrumpfschlauch schmilzt in kochendem Wasser und zerstört den Sensor."
ideas:
  - "Smarter Tee- / Kakao-Temperaturalarm"
  - "Aquarium-Thermometer mit Warnung"
  - "Innen-/Außen-Dual-Temperaturlogger"
---

## Hardware & Physics

### 🌡️ Was ist das?

Der **DS18B20** ist ein sehr genauer Temperatursensor in einer wasserdichten Sonde. Er eignet sich zum Messen der Temperatur von Flüssigkeiten, Erde oder rauen Umgebungen von `-55°C` bis `+125°C`.

### ⚡ Elektrische Erklärung

Dieser Sensor verwendet das Kommunikationsprotokoll *1-Wire*. Anders als I²C (zwei Datenleitungen) erlaubt 1-Wire die Kommunikation über *einen einzigen digitalen Pin*.

- __Leitungen:__ Der Sensor hat 3 Adern: [Schwarz (GND/0V)]{.wire-black}, [Rot (Strom/5V)]{.wire-red} und [Gelb (Datenleitung, z. B. D12)]{.wire-yellow} + `4,7kΩ`-Widerstand zu `5V`.

⚠️ **Der Pull-up-Widerstand** Da die einzelne Datenleitung in beide Richtungen sendet, braucht sie „Hilfe“, um wieder auf „High“ zu kommen. __Du MUSST einen `4,7kΩ`-Widerstand zwischen Datenleitung und `5V` anschließen.__ Vergisst du diesen Widerstand, kommuniziert der Sensor niemals!

### Wichtige Hardware-Fakten:

- **Anschluss:** Verbunden mit einem Digital-Pin (z. B. `D12`).
- **Spannung:** Arbeitet mit `5V`.
- **Signalfluss:** Umgebungswärme ➔ Wasserdichte Hülse ➔ Silizium-Temperatursensor ➔ ADC ➔ 1-Wire-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ds18b20.h`

Diese Bibliothek versteckt das Timing des *1-Wire*-Busses und erlaubt einfaches Anfordern und Auslesen von Temperaturen.

**Verwendung:** `#include <kcomp_ds18b20.h>`

### 📦 Die Datenstruktur

Anders als andere Sensoren, die nur eine einzelne Zahl (wie `int`) liefern, gibt der DS18B20 ein `struct` (ein Paket aus Variablen) zurück. Bei `getDS18B20Data()` erhältst du folgendes Paket:

| Feld | Typ | Beschreibung |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true`, wenn die Temperatur erfolgreich gelesen und geprüft wurde. |
| `temperatureC` | `float` | Die Temperatur der Sonde in `°C`. |

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initDS18B20(uint8_t pin)` | **Setup:** Startet den *1-Wire*-Bus auf dem angegebenen Digital-Pin.<br />▪ Gibt `true` zurück bei Verbindung, `false` wenn der Sensor fehlt. |
| `void requestDS18B20()` | **Starten:** Weckt den Sensor auf und startet die Temperaturmessung. |
| `DS18B20Data getDS18B20Data()` | **Daten lesen:** Holt das Ergebnis nach `750ms` ab. Ist `isValid` `false`, rechnet der Sensor noch. |

### 📝 Beispielprogramm

Der Sensor braucht rund `750ms`, um die Temperatur zu berechnen. Ein `delay()` würde dein Programm blockieren. Wir können es besser: Dieser Code zeigt eine **nicht-blockierende** Schleife!

```c
#include <kcomp_ds18b20.h>

// Wir verbinden die gelbe Datenleitung mit Digital-Pin 12
#define TEMP_PIN 12

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("K-Comp Thermometer Online");

  if (!initDS18B20(TEMP_PIN)) {
    Serial.println("DS18B20 not found! 4.7k resistor betw. 5V and DQ?");
    while(1);
  }

  requestDS18B20(); // Messung starten
}

void loop() {
  // Pruefen, ob der Sensor die 750ms-Berechnung abgeschlossen hat
  DS18B20Data temp_sensor = getDS18B20Data();

  if (temp_sensor.isValid) {
    Serial.print("Temperature: ");
    Serial.print(temp_sensor.temperatureC); Serial.println(" *C");
    // Sofort die NAECHSTE Messung anfordern
    requestDS18B20();
  }
  // Dein K-Comp kann waehrenddessen frei anderen Code ausfuehren!
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **DS18B20_ReadTemperature** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Der fehlende Widerstand**
  Wenn du den `4,7kΩ`-Widerstand vergisst, funktioniert der Sensor nicht.
  **Die Lösung:** Den `4,7kΩ`-Widerstand einfach nicht vergessen!
- **Die „Highlander“-Regel (Es kann nur einen geben!)**
  Um die Bibliothek schlank zu halten, ist sie als „Singleton“ für genau einen Sensor gebaut.
  **Das Problem:** Die Bibliothek sendet `SKIP_ROM (0xCC)`. Das sagt allen Sensoren: *„Egal welche ID ihr habt, messt alle gleichzeitig!“* Mehrere Sensoren stören sich deshalb gegenseitig.
  **Die Lösung:** Bleibe bei einem DS18B20-Thermometer pro Projekt!
- **Wasserdicht vs. Tauchfähig**
  Die Metallspitze ist wasserdicht, der schwarze Schrumpfschlauch aber nur *spritzwassergeschützt*. Tauchst du Kabel und Schrumpfschlauch in kochendes Wasser, schmilzt der Kleber, Wasser dringt ein und der Sensor wird zerstört.
  **Die Lösung:** In heißem Wasser nur den silbernen Metallteil eintauchen!

## Lab Tasks

1. **Nicht-blockierender Nachweis:** Starte `DS18B20_ReadTemperature` an `D12` und blinke parallel per `millis()` eine LED alle `100 ms`.
2. **Min-/Max-Logger:** Speichere die niedrigste und höchste gültige Temperatur seit Programmstart.
3. **Pull-up-Test:** Ziehe den `4,7-kΩ`-Widerstand kurz ab und prüfe, dass `initDS18B20()` `false` meldet.
