---
slug: ds18b20
driverId: ds18b20
componentId: ds18b20
locale: de
title: "DS18B20 Wasserdichter 1-Wire-Temperatursensor"
subtitle: "Digitale Ein-Draht-Temperatursonde mit 12-Bit-Auflösung und CRC-8-Prüfsumme"
electrical: "3,0 V–5,5 V Versorgung, einzelner Open-Drain-1-Wire-Datenpin (DQ) mit zwingendem externem 4,7-kΩ-Pull-up zu VCC"
flowDir: in
flow:
  - "Messmedium"
  - "Edelstahl-Sensorhülse"
  - "Siliziumsensor & 12-Bit-ADC"
  - "1-Wire-Bus (4,7 kΩ Pull-up)"
  - "MCU"
flowNote: "Der bidirektionale Open-Drain-Bus benötigt zwingend einen externen 4,7-kΩ-Pull-up-Widerstand."
hardwarePitfalls:
  - id: ds18b20-hw-pullup
    severity: critical
    category: wiring
    text: "Ein 4,7-kΩ-Pull-up-Widerstand zwischen DQ und VCC ist zwingend nötig; ohne ihn schwebt die Leitung und jede Kommunikation scheitert."
  - id: ds18b20-hw-heat-shrink
    severity: warning
    category: physics
    text: "Nur die Edelstahlhülse ist dauerhaft für heiße Flüssigkeiten geeignet; der schwarze Schrumpfschlauch wird in heißem Wasser undicht."
---

## Hardware & Physics

Der **DS18B20** ist ein präziser digitaler Temperatursensor in einer Edelstahlhülse für Flüssigkeiten, Erde oder Außenluft im Bereich **-55 °C bis +125 °C** (±0,5 °C Genauigkeit von -10 °C bis +85 °C). Direkt im Sensorkopf wandelt ein integrierter 12-Bit-A/D-Wandler die Temperatur in ein digitales Signal (0,0625 °C/Schritt), wodurch lange Leitungen keine analogen Messfehler verursachen.

Die Kommunikation erfolgt über das **1-Wire-Protokoll** auf einer einzelnen bidirektionalen Open-Drain-Datenleitung (`DQ`). Sowohl **MCU** als auch Sensor ziehen die Leitung für Bits auf LOW, während ein **externer 4,7-kΩ-Pull-up-Widerstand** den Pegel zwischen den Pulsen auf HIGH zurückführt.

### Anschluss & Elektrische Fakten

| Aderfarbe | Signal | Anschluss |
| :--- | :--- | :--- |
| Schwarz | `GND` | Masse (0 V) |
| Rot | `VCC` | 5 V (bzw. 3,3 V bei 3,3-V-MCUs) |
| Gelb | `DQ` (Daten) | Beliebiger digitaler GPIO-Pin (z. B. `D12`) + **4,7-kΩ-Widerstand zu VCC** |

- **Wandlungszeit (12 Bit):** ca. 750 ms pro Messung.
- **Datensicherheit:** Jedes 9-Byte-Scratchpad-Paket enthält ein Hardware-**CRC-8**-Prüfbyte.

## Driver & API

Mit `#include <kcomp_ds18b20.h>` wird der eigenständige C-Treiber ohne externe 1-Wire-Bibliothek eingebunden. Reset, Mikrosekunden-Bit-Slots und CRC-8 laufen intern. Die 750-ms-Messung erfolgt **nicht-blockierend** über Starten und Abfragen.

### Öffentliche Struktur & Funktionen

| Symbol | Phase | Beschreibung |
| :--- | :--- | :--- |
| `struct DS18B20Data` | Typ | Felder: `bool isValid` (`true` nach 750 ms und gültiger CRC-8) sowie `float temperatureC` (`°C`) |
| `bool initDS18B20(uint8_t pin)` | `init` | Konfiguriert `pin` und prüft den 1-Wire-Presence-Puls (~1 ms); liefert `false` bei fehlendem Sensor |
| `void requestDS18B20()` | `act` | Sendet `SKIP_ROM (0xCC)` + `CONVERT_T (0x44)` zum Start der 750-ms-Messung (~2,1 ms Buszeit) |
| `DS18B20Data getDS18B20Data()` | `read` | Kehrt vor Ablauf von 750 ms sofort mit `isValid = false` zurück; liest danach 9 Bytes + CRC-8 (~6,9 ms) |

### Nicht-blockierendes Minimalbeispiel

```c
#include <kcomp_ds18b20.h>

#define DS18B20_PIN 12

void setup() {
  Serial.begin(115200);
  if (!initDS18B20(DS18B20_PIN)) {
    Serial.println("DS18B20 nicht gefunden! 4,7k Pull-up pruefen.");
    while (1) { delay(100); }
  }
  requestDS18B20();
}

void loop() {
  DS18B20Data reading = getDS18B20Data();
  if (reading.isValid) {
    Serial.print("Temperatur: ");
    Serial.print(reading.temperatureC);
    Serial.println(" C");
    requestDS18B20();
  }
}
```

## Pitfalls

- **Fehlender 4,7-kΩ-Pull-up-Widerstand:** Ohne externen Pull-up zwischen `DQ` und `VCC` schlägt `initDS18B20()` immer fehl. Interne MCU-Pull-ups (~30–50 kΩ) sind für 1-Wire zu hochohmig.
- **Nur ein Sensor pro Bus (`SKIP_ROM`):** Der Treiber nutzt einen statischen Pin und sendet `0xCC (SKIP_ROM)`. Zwei DS18B20 an derselben Leitung zerstören sich gegenseitig die Daten.
- **Einmaliges `isValid`-Flag:** Nach 750 ms liefert `getDS18B20Data()` genau einmal `isValid = true` und setzt den Messstatus zurück. Danach muss `requestDS18B20()` erneut aufgerufen werden.
- **Kurze Interrupt-Sperren:** Einzelne 1-Wire-Bit-Slots sperren Interrupts für bis zu 70 µs (~6,9 ms gesamt beim Auslesen), was bei parallelen Timer1-Servos minimalen Jitter erzeugen kann.

## Lab Tasks

1. **Aufgabe 1 — Nicht-blockierendes Thermometer (Basis):** Schließe den DS18B20 an `D12` mit 4,7-kΩ-Pull-up an, lies die Temperatur zyklisch aus und lasse parallel eine LED per `millis()` im 100-ms-Takt blinken, um den nicht-blockierenden Ablauf nachzuweisen.
2. **Aufgabe 2 — Min-/Max-Temperaturlogger (Erweiterung):** Speichere die kleinste und größte gültige Temperatur seit Programmstart und gib bei jedem `reading.isValid` die Werte `Aktuell / Min / Max` aus.
3. **Aufgabe 3 — Pull-up- & Ausfalldiagnose (Fehlersuche):** Entferne testweise den 4,7-kΩ-Pull-up und beobachte `initDS18B20() == false`. Ergänze eine Laufzeit-Überwachung, die eine Störung meldet, wenn innerhalb von 1500 ms kein gültiger CRC-8-Messwert eintrifft.
