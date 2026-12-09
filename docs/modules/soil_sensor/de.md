---
slug: soil_sensor
driverId: soil_sensor
componentId: soil-moisture
icon: "🌱"
locale: de
title: "Kapazitiver Bodenfeuchtesensor (v1.2)"
runningHeader: "K-Comp V2 – Kapazitiver Bodenfeuchtesensor v1.2 und kcomp_soil_sensor.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V-Versorgung, Analogpin (z. B. A0 oder A3), invertierte Analogspannung"
flowDir: in
flow:
  - "Bodenfeuchte"
  - "Leiterbahnen (Kondensator)"
  - "555-Timer-IC"
  - "Analogspannung"
  - "ADC"
  - "MCU"
flowNote: "Mehr Wasser im Boden erhöht die Kapazität und senkt die analoge Ausgangsspannung."
hardwarePitfalls:
  - id: soil-hw-inverted-output
    severity: warning
    category: physics
    text: "Trockene Luft liefert eine HOHE Spannung, Wasser eine NIEDRIGE Spannung (invertierte Kennlinie)."
  - id: soil-hw-tolerance-calibration
    severity: warning
    category: api
    text: "Günstige v1.2-Module streuen stark; eigenen Sensor trocken und im Wasser vermessen und kalibrieren."
  - id: soil-hw-submerge-limit
    severity: critical
    category: wiring
    text: "Nur die untere beschichtete Messfläche bis zur weißen Linie einstecken — obere Elektronik trocken halten."
ideas:
  - "„Gieß mich!“-Pflanzenwächter"
  - "Zwei-Pflanzen-Feuchtevergleich (bis zu 2 Sonden)"
  - "Automatische Servo-Bewässerung"
---

## Hardware & Physics

### 🌱 Was ist das?

Dieser **kapazitive Bodenfeuchtesensor** ist ein robuster, korrosionsbeständiger Sensor zur Messung des Wassergehalts in Erde oder Substrat. Anders als ältere, billigere Sensoren, die Strom direkt durch den Boden leiten (wodurch sie in wenigen Tagen rosten und sich auflösen), arbeitet dieser Sensor wie ein großer Kondensator und ist im normalen Einsatz praktisch unverwüstlich.

### ⚡ Elektrische Erklärung

Der Sensor nutzt eine hochfrequente Messschaltung, um Feuchtigkeit zu erfassen, ohne dass Metallteile direkt mit Wasser in Berührung kommen.

- __Kapazität:__ Die beiden schwarzen Messflächen in der Erde erzeugen ein unsichtbares elektromagnetisches Feld. Wasser besitzt eine sehr hohe Dielektrizitätszahl und beeinflusst dieses Feld stark.
- __Analogwandlung:__ Ein Mikrochip auf der Platine (ein `555`-Timer) misst diese Veränderung und wandelt sie in eine analoge Spannung um. Je mehr Wasser vorhanden ist, desto niedriger ist die Ausgangsspannung!

### Wichtige Hardware-Fakten

- **Anschluss:** Analogpin (z. B. `A0` oder `A3`).
- **Spannung:** `5V`
- **Signalfluss:** Bodenfeuchte ➔ Leiterbahnen (Kondensator) ➔ 555-Timer-IC ➔ Analogspannung ➔ ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_soil_sensor.h`

Diese Bibliothek vereinfacht das analoge Auslesen, glättet elektrisches Rauschen (durch Mittelung von 5 Messungen) und übernimmt die invertierte Umrechnung auf saubere `0-100%`. Außerdem unterstützt sie Software-Kalibrierung.

**Verwendung:** `#include <kcomp_soil_sensor.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initSoilSensor(uint8_t pin)` | **Setup:** Initialisiert den angegebenen Analogpin (z. B. `A0` oder `A3`) als Eingang. **Muss** einmal in `setup()` aufgerufen werden. |
| `void setSoilSensorCalibration(uint16_t dryRaw, uint16_t wetRaw)` | **Kalibrieren:** Ordnet die Rohwerte deines Sensors `0%` und `100%` zu. Übergib den Rohwert trocken (`dryRaw`, Standard `800`) und im Wasser (`wetRaw`, Standard `300`). `setSoilSensorCalibration(560, 220);` liefert bei typischen v1.2-Sonden gute Startwerte. |
| `uint16_t getSoilSensorRaw()` | **Rohwert:** Mittelt 5 Messungen (`~8ms`) und gibt den rohen 10-Bit-Analogwert (`0-1023`) des Analog-Digital-Wandlers (ADC) des Mikrocontrollers zurück. |
| `uint8_t getSoilSensorMoisture()` | **Feuchte:** Berechnet und liefert die kalibrierte Bodenfeuchtigkeit als Prozentwert (`0%` bis `100%`). |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor mit eigenen Kalibrierwerten und gibt jede Sekunde den Rohwert zusammen mit dem lesbaren Prozentwert aus.

```c
#include <kcomp_soil_sensor.h>

void setup() {
    Serial.begin(115200);

    // 1. Sensor an Analogpin 0 initialisieren
    initSoilSensor(A0);

    // 2. Eigene Kalibrierwerte setzen!
    // Beispielwerte: Trockene Luft = 560, Wasserglas = 220
    setSoilSensorCalibration(560, 220);

    Serial.println("K-Comp Soil Monitor Online!");
}

void loop() {
    // 3. Rohen Hardware-Wert auslesen
    uint16_t raw_val = getSoilSensorRaw();

    // 4. Berechnete Prozentzahl auslesen
    uint8_t moisture = getSoilSensorMoisture();

    // 5. Ergebnisse ausgeben
    Serial.print("Raw Analog: ");
    Serial.print(raw_val);
    Serial.print("  |  Moisture: ");
    Serial.print(moisture);
    Serial.println(" %");

    // 1 Sekunde warten bis zur naechsten Messung
    delay(1000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **SoilSensor_ReadMoisture** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Die „Invertierte Logik“-Falle__
  Man nimmt instinktiv an, dass mehr Wasser einer höheren Zahl entspricht. Dieser Sensor verhält sich genau umgekehrt.
  **Die Lösung:** Durch die interne Timer-Schaltung liefert trockene Luft eine hohe Spannung und Wasser eine niedrige Spannung. Die Bibliothek übernimmt diese umgekehrte Rechnung automatisch anhand deiner Kalibrierwerte!
- __Die Kalibrier-Streuung__
  Da es sich um günstige Hardware-Module handelt, schwanken die Fertigungstoleranzen stark. Zwei baugleiche Sensoren können völlig unterschiedliche Grundwerte liefern (die internen Standardwerte sind `800` trocken / `300` nass).
  **Die Lösung:** Verlass dich nicht auf Lehrbuch-Zahlen. Vermiss deinen konkreten Sensor an trockener Luft und in einem Wasserglas (nur bis zur weißen Linie — obere Elektronik trocken halten!) und trage die Werte in `setSoilSensorCalibration()` ein.
- __Singleton-Zustand__
  Dieser Treiber speichert einen statischen Pin und ein Kalibrierpaar; pro Programm kann daher nur eine Bodenfeuchtesonde aktiv sein.

## Lab Tasks

1. **Zweipunkt-Kalibrierung:** Starte `SoilSensor_ReadMoisture`, notiere `getSoilSensorRaw()` an trockener Luft und im Wasserglas (bis zur weißen Linie) und trage sie in `setSoilSensorCalibration(dryRaw, wetRaw)` ein.
2. **Pflanzen-Alarm:** Gib `"Water me!"` aus, sobald `getSoilSensorMoisture()` unter `30%` fällt, und `"Soil OK"` erst wieder über `40%` (Hysterese).
3. **Erde vs. Wasser:** Vergleiche den Rohwert in feuchter Blumenerde mit reinem Leitungswasser und erkläre, warum Lufteinschlüsse die Kapazität verringern.
