---
slug: ina219
driverId: ina219
componentId: ina219
icon: "⚡"
locale: de
title: "DC-Strom- & Leistungssensor (INA219)"
runningHeader: "K-Comp V2 – Strom- und Leistungssensor INA219 und kcomp_ina219.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Logik, I2C-Bus (SDA/SCL), Standardadresse 0x40 (Alt 0x41/0x44/0x45), High-Side bis 32V / 3200mA"
flowDir: in
flow:
  - "Stromquelle"
  - "0,1-Ω-Shunt"
  - "INA219"
  - "I2C-Daten"
  - "MCU"
flowNote: "High-Side-Spannungsabfall am 0,1-Ω-Shunt und Busspannung an VIN- werden mit 128-facher Mittelung digitalisiert."
hardwarePitfalls:
  - id: ina219-hw-high-side
    severity: critical
    category: wiring
    text: "INA219 immer High-Side verdrahten ([Versorgung +] -> [VIN+ | INA219 | VIN-] -> [Last] -> [GND]); Low-Side ergibt 0,00 V Busspannung und 0,0 mW Leistung."
  - id: ina219-hw-common-gnd
    severity: critical
    category: wiring
    text: "Die Stromversorgung der gemessenen Last muss eine gemeinsame Masse (GND) mit MCU und INA219 teilen."
ideas:
  - "Solarpanel-Leistungsmesser"
  - "USB- & Akku-Kapazitätstester"
  - "Motorlast- & Blockierüberwachung"
---

## Hardware & Physics

### ⚡ Was ist das?

Der **INA219** arbeitet wie ein digitales Multimeter direkt in deiner Schaltung. Er misst __Spannung__, __Strom__ und den Energieverbrauch (__Leistung__) gleichzeitig über den I²C-Bus.

### ⚡ Elektrische Erklärung

Ein Mikrocontroller kann nur Spannung messen, keinen Strom. Der INA219 löst dieses Problem mit zwei Hauptbestandteilen:

- __Shunt-Widerstand:__ Ein `0,1-Ω`-Widerstand (Aufdruck `R100`) sitzt zwischen den Klemmen `VIN+` und `VIN-`. Der gesamte Strom zu deinem Verbraucher fließt durch diesen Widerstand.
- __Der Voltmeter-Chip (INA219):__ Der Chip misst die Spannung vor und nach dem Widerstand, um festzustellen, wie viel elektrischer Druck an ihm abfällt.

**So misst er Spannung, Strom und Leistung:**

- __Busspannung (V):__ Der Sensor misst die Versorgungsspannung zwischen `VIN-` und `GND`, um zu prüfen, wie viel Volt am Verbraucher ankommen.
- __Strom (mA):__ Fließt Strom durch den `0,1-Ω`-Widerstand, entsteht ein winziger Spannungsabfall (Shunt-Spannung). Da der Widerstand fest bei `0,1 Ω` liegt, berechnet der Chip den Strom nach dem Ohmschen Gesetz: `Strom = Shunt-Spannung / 0,1 Ω`.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x40` (`INA219_ADDR_DEFAULT`; Lötbrücken für `0x41`, `0x44`, `0x45`).
- **Spannung:** Betrieb mit **5V** (Logik/VCC).
- **Messbereich:** Bis `32 V` und `3200 mA` im *Standard-Modus*, oder bis `16 V` und `400 mA` im *Hochpräzisions-Modus*.
- **Signalfluss:** Stromquelle ➔ Strom durch `0,1-Ω`-Shunt ➔ INA219 ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ina219.h`

Die Registerkalibrierung, 16-Bit-Zweierkomplement-Rechnung und I²C-Kommunikation sind komplex – diese Bibliothek übernimmt die Umrechnung und `128-fache` Signalglättung automatisch.

**Verwendung:** `#include <kcomp_ina219.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initINA219(uint8_t address = INA219_ADDR_DEFAULT)` | **Setup:** Startet den INA219 im Standard-Modus (`32V / 3200mA`). Gibt `true` zurück, wenn er verbunden ist. |
| `float getINA219BusVoltage_V()` | **Versorgungsspannung:** Misst die Spannung zwischen `VIN-` und `GND` in Volt (`V`). |
| `float getINA219ShuntVoltage_mV()` | **Shunt-Spannung:** Misst den Spannungsabfall am `0,1-Ω`-Widerstand in Millivolt (`mV`). |
| `float getINA219Current_mA()` | **Strom messen:** Berechnet den Strom von `VIN+` nach `VIN-` in Milliampere (`mA`). |
| `float getINA219Power_mW()` | **Leistung messen:** Gibt die aufgenommene Leistung in Milliwatt (`mW`) zurück. |
| `void setINA219HighPrecision(bool enable)` | **Empfindlichkeit umschalten:** `true` für Hochpräzisions-Modus (`16V / 400 mA`) oder `false` für Standard-Modus (`32V / 3200 mA`). |
| `bool isINA219Overflow()` | **Bereichsgrenze prüfen:** Gibt `true` zurück, wenn Strom oder Leistung den aktiven Messbereich überschreiten. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und gibt Busspannung, Shunt-Spannung, Strom und Leistung im Seriellen Monitor aus.

```c
#include <kcomp_ina219.h>

void setup() {
  Serial.begin(115200);
  if (!initINA219()) {
    Serial.println("Error: INA219 not found! Check I2C wiring.");
    while (1);
  }
  Serial.println("INA219 Power Monitor Online!");
}

void loop() {
  float busVoltage_V = getINA219BusVoltage_V();
  float shuntVolt_mV = getINA219ShuntVoltage_mV();
  float current_mA   = getINA219Current_mA();
  float power_mW     = getINA219Power_mW();

  Serial.print("Bus: "); Serial.print(busVoltage_V, 2);
  Serial.print(" V | Shunt: "); Serial.print(shuntVolt_mV, 2);
  Serial.print(" mV | Current: "); Serial.print(current_mA, 1);
  Serial.print(" mA | Power: "); Serial.print(power_mW, 1);
  Serial.println(" mW");
  delay(500);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **INA219_PowerMonitor** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Die Low-Side-Verdrahtungsfalle (`0,00 V` Bus & `0,0 mW` Leistung):**
  Der INA219 muss auf der High-Side verdrahtet werden (zwischen `5V` und deinem Verbraucher). Da der Chip die Busspannung zwischen `VIN-` und `GND` misst, fällt beim Einbau *nach* dem Verbraucher die gesamte Spannung schon an der Last ab. Das führt zu `0,00 V` Busspannung und `0,0 mW` Leistung.
  **Die Lösung:** Verdrahte den INA219 auf der High-Side und achte auf ein gemeinsames `GND` mit der MCU:
  ```text
  [5V] --> [VIN+ | INA219 | VIN-] --> [Last] --> [GND]
  ```
- **Überlauf im Hochpräzisions-Modus:** `setINA219HighPrecision(true)` senkt das Limit auf `16 V` und `±400 mA` (und wartet `70 ms` auf eine frische `128x`-Mittelung).
  **Die Lösung:** Prüfe `isINA219Overflow()` und schalte bei Lastspitzen über `400 mA` zurück in den Standard-Modus (`false`).

## Lab Tasks

1. **Lastprofil messen:** Starte `INA219_PowerMonitor` mit einer LED oder einem DC-Motor und vergleiche Leerlauf- und Laststrom (`mA`) sowie Leistung (`mW`).
2. **Auto-Ranging-Monitor:** Starte im Hochpräzisions-Modus (`true`) und schalte automatisch auf Standard-Modus (`false`), sobald `isINA219Overflow()` `true` liefert.
3. **Energiezähler (mWh):** Integriere `getINA219Power_mW()` über die vergangene Zeit per `millis()`, um den Gesamtverbrauch in `mWh` anzuzeigen.
