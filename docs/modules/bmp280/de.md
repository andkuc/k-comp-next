---
slug: bmp280
driverId: bmp280
componentId: bmp280
locale: de
title: "BMP280 Luftdruck- & Temperatursensor"
subtitle: "Digitale I2C-Messung von absolutem Luftdruck, Temperatur und barometrischer Höhe"
electrical: "3,3 V / 5 V (Modul mit Spannungsregler), I2C-Bus (SDA/SCL), 7-Bit-Adresse 0x76 (SDO LOW) oder 0x77 (SDO HIGH)"
flowDir: in
flow:
  - "Umgebungsluft"
  - "Piezoresistive Membran"
  - "20-Bit-ADC"
  - "I2C-Bus"
  - "MCU"
flowNote: "Werkskalibrierwerte im internen Speicher kompensieren Temperatur- und Druckwerte digital."
hardwarePitfalls:
  - id: bmp280-hw-address-sdo
    severity: warning
    category: wiring
    text: "Der SDO-Pin wählt die I2C-Adresse: LOW setzt 0x76, HIGH setzt 0x77. SDO darf nicht unbeschaltet bleiben."
  - id: bmp280-hw-weather-drift
    severity: tip
    category: physics
    text: "Wetterbedingte Luftdruckänderungen verschieben die berechnete Höhe um rund 8,5 m pro 1 hPa."
  - id: bmp280-hw-chip-id
    severity: critical
    category: wiring
    text: "Der BMP280 meldet die Chip-ID 0x58, während der optisch ähnliche BME280 die ID 0x60 liefert."
---

## Hardware & Physics

Der **BMP280** ist ein präziser digitaler Luftdruck- und Temperatursensor mit einer mikroskopischen **piezoresistiven Siliziummembran**. Ändert sich der atmosphärische Luftdruck, verformt sich die Membran minimal und verändert den elektrischen Widerstand einer integrierten Messbrücke. Ein interner 20-Bit-A/D-Wandler digitalisiert Druck und Chiptemperatur, sodass die Messwerte störsicher über den I2C-Bus an die **MCU** übertragen werden.

Da sowohl Luftdichte als auch Silizium-Kennlinie temperaturabhängig sind, wird jeder Druckwert mithilfe werkseitig gespeicherter Kalibrierkoeffizienten rechnerisch kompensiert.

### Elektrische Kenndaten

| Parameter | Typischer Wert | Hinweis |
| :--- | :--- | :--- |
| Versorgungsspannung | 3,3 V (Chip) / 5 V (Breakout mit Regler) | Pegelwandlung bei 5-V-Bus prüfen |
| Schnittstelle | I2C (`SDA`, `SCL`) | Standard 100 kHz oder Fast 400 kHz |
| I2C-Adressen | `0x76` (SDO = GND) / `0x77` (SDO = VCC) | SDO-Beschaltung am Modul beachten |
| Messbereich | 300–1100 hPa, -40 °C bis +85 °C | Relative Genauigkeit ±0,12 hPa (~±1 m) |
| Höhenempfindlichkeit | ca. 8,5 m pro 1 hPa | Über barometrische Höhenformel berechnet |

## Driver & API

Mit `#include <kcomp_bmp280.h>` wird der heap-freie C-Treiber eingebunden. Bei der Initialisierung liest der Treiber alle Werkskalibrierregister aus und berechnet Temperatur (32-Bit-Integer) sowie Luftdruck (64-Bit-Integer) über vier flache C-Funktionen.

### Öffentliche Konstanten & Funktionen

| Symbol | Phase | Beschreibung |
| :--- | :--- | :--- |
| `BMP280_ADDR_DEFAULT` / `BMP280_ADDR_ALT` | Makro | `0x76` (Standard) und `0x77` (Alternative I2C-Adresse) |
| `bool initBMP280(uint8_t address = BMP280_ADDR_DEFAULT)` | `init` | Startet I2C, prüft Chip-ID `0x58`, lädt Kalibrierdaten, aktiviert Normalmodus (~5 ms) |
| `float getBMP280Temperature()` | `read` | Liefert die kompensierte Temperatur in `°C` (oder `NAN` bei I2C-Fehler) |
| `float getBMP280Pressure()` | `read` | Aktualisiert `tFine` und liefert den absoluten Luftdruck in `Pa` (durch `100.0f` für `hPa`) |
| `float getBMP280Altitude(float seaLevelhPa = 1013.25f)` | `read` | Berechnet die Höhe in Metern aus aktuellem Druck und Referenzdruck `seaLevelhPa` |

### Minimalbeispiel

```c
#include <kcomp_bmp280.h>

void setup() {
  Serial.begin(115200);
  if (!initBMP280(BMP280_ADDR_DEFAULT)) {
    Serial.println("BMP280 nicht gefunden (BMP280_ADDR_ALT testen)");
    while (1) { delay(100); }
  }
}

void loop() {
  float tempC = getBMP280Temperature();
  float pressureHpa = getBMP280Pressure() / 100.0f;
  float altitudeM = getBMP280Altitude(1013.25f);

  Serial.print("T="); Serial.print(tempC);
  Serial.print(" C  P="); Serial.print(pressureHpa);
  Serial.print(" hPa  Hoehe="); Serial.print(altitudeM); Serial.println(" m");
  delay(1000);
}
```

## Pitfalls

- **Standardadresse `0x76` vs. `0x77`:** Manche Module ziehen SDO auf HIGH (`0x77`). Gibt `initBMP280()` `false` zurück, `initBMP280(BMP280_ADDR_ALT)` testen und `SDA`/`SCL` prüfen.
- **BMP280 vs. BME280 Chip-ID:** Der Treiber prüft strikt auf ID `0x58`. Ein BME280 meldet `0x60` und wird von `initBMP280()` abgewiesen.
- **Wetterdrift bei der Höhenmessung:** Ein Druckabfall von 2 hPa verändert die berechnete Höhe um ca. 17 m. Für absolute Höhen den lokalen QNH-Wert an `getBMP280Altitude()` übergeben oder relative Höhendifferenzen messen.
- **Einzelinstanz-Zustand (Singleton):** Aktive I2C-Adresse und Kalibriertabelle liegen in statischen Modulvariablen. Ein zweiter Aufruf von `initBMP280()` überschreibt den ersten Sensor.

## Lab Tasks

1. **Aufgabe 1 — Klima-Monitor (Basis):** Initialisiere den BMP280, gib Temperatur (`°C`) und Luftdruck (`hPa`) sekündlich seriell aus und fange fehlgeschlagene Lesezugriffe mit `isnan()` ab.
2. **Aufgabe 2 — Relativer Höhenmesser (Erweiterung):** Speichere in `setup()` den Startdruck als Referenz (`Pa / 100.0f`) und übergib ihn an `getBMP280Altitude()`, sodass beim Anheben um 1–2 m die relative Höhenänderung ab `0,0 m` angezeigt wird.
3. **Aufgabe 3 — Adress-Fallback & Bus-Diagnose (Fehlersuche):** Implementiere eine automatische Erkennung, die zuerst `BMP280_ADDR_DEFAULT` und bei Fehlschlag `BMP280_ADDR_ALT` prüft, die erkannte Adresse meldet und erklärt, warum die Chip-ID-Prüfung ungültige Messwerte verhindert.
