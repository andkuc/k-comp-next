---
slug: mq_sensors
driverId: mq_sensors
componentId: mq2
componentIds:
  - mq2
  - mq3
  - mq7
  - mq135
icon: "💨"
locale: de
title: "Gas- & Luftqualitätssensoren (MQ-2, MQ-3, MQ-135)"
runningHeader: "K-Comp V2 – Gas- & Luftqualitätssensoren MQ-2, MQ-3, MQ-135 und kcomp_mq_sensors.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V (~800 mW Heizung pro Sensor), Analogpin (z. B. A3), bis zu 4 Kanäle"
flowDir: in
flow:
  - "Belastete Luft"
  - "Chemische Schicht"
  - "Widerstandsabfall"
  - "ADC"
  - "MCU"
flowNote: "Beheizte Zinndioxid-Schicht senkt ihren Widerstand bei Kontakt mit Zielgasen."
hardwarePitfalls:
  - id: mq-hw-heater-warmup
    severity: critical
    category: physics
    text: "Die interne 5-V-Heizung erreicht bis zu 200 °C und braucht mindestens 20 Minuten zum Stabilisieren."
  - id: mq-hw-power-draw
    severity: warning
    category: power
    text: "Jeder MQ-Sensor zieht ~800 mW (~160 mA bei 5 V) zum Heizen; mehrere Sensoren ausreichend versorgen."
  - id: mq-hw-fresh-air-zero
    severity: warning
    category: api
    text: "Kalibrierung in verbrauchter Luft macht schlechte Luft zum neuen 0%-Wert — immer an frischer Luft kalibrieren."
ideasByComponent:
  mq2:
    - "Küchen-Gasleck-Demoalarm"
    - "Rauchmelder mit Summer & roter LED"
    - "Gaskonzentrations-Balken am OLED"
  mq3:
    - "Desinfektionsmittel-Dampftester"
    - "Mini-Alkomat-Demo am OLED"
    - "Chemielabor-Lüftungswächter"
  mq7:
    - "Luftgüte-Warndashboard"
    - "Multi-Sensor-Umweltmonitor"
    - "Schwellwert-Alarm mit Summer"
  mq135:
    - "Klassenraum-Lüftungsampel („Fenster auf!“)"
    - "Luftgüte-Balkenanzeige am OLED"
    - "Parfüm- / Deo-Detektor"
---

## Hardware & Physics

### 💨 Was sind sie?

Die **MQ-Serie** umfasst chemische Sensoren zur Erkennung __bestimmter Gasarten__ und Luftbelastungen. Alle nutzen denselben Hardware-Aufbau und sind in einer gemeinsamen Bibliothek zusammengefasst (bis zu 4 gleichzeitige Sensoren, darunter MQ-2, MQ-3, MQ-7 und MQ-135).

- __MQ-2 (Rauch & Brenngase):__ Erkennt Rauch, Butan und Propan. Ideal für einen Alarm.
- __MQ-3 (Alkoholdampf):__ Erkennt Ethanol- und Alkoholdämpfe. Ideal für einen „Alkoholtester“.
- __MQ-135 (Luftqualität):__ Erkennt flüchtige organische Verbindungen (VOCs) und verbrauchte Atemluft. Er beantwortet die einfache Frage: *„Ist die Luft frisch oder müssen wir ein Fenster öffnen?“*

### ⚡ Elektrische Erklärung

Unter der Metallkappe eines MQ-Sensors befinden sich ein kleines Heizelement und eine chemische Beschichtung. Treffen Zielgase auf die heiße Schicht, sinkt der elektrische Widerstand des Sensors.

__Diese Sensoren müssen HEISS werden, um richtig zu funktionieren.__ Nach dem Einschalten driften die Werte, bis die Heizung ihre Betriebstemperatur erreicht hat (bis zu `200°C`).

### Wichtige Hardware-Fakten

- **Anschluss:** Analogpin (z. B. `A3`; bis zu 4 unabhängige Analogkanäle).
- **Spannung:** `5V` (benötigt viel Leistung `~800mW` für die Heizung)
- **Signalfluss:** Belastete Luft ➔ Chemische Schicht ➔ Widerstandsabfall ➔ ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_mq_sensors.h`

Diese Bibliothek übernimmt die nötige Mathematik zum Auslesen der Sensoren und rechnet die Daten in einen einfachen, universellen __0 bis 100% Intensitätswert__ um.

**Verwendung:** `#include <kcomp_mq_sensors.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initMQSensor(uint8_t pin, uint8_t sensorType)` | **Setup:** Bereitet den Pin vor und lädt die Kennlinie für den Sensor (bis zu 4 Slots).<br />▪ `pin`: Analogpin des Sensors (z. B. `A3`).<br />▪ `sensorType`: `MQ_SENSOR_MQ2`, `MQ_SENSOR_MQ3`, `MQ_SENSOR_MQ7` oder `MQ_SENSOR_MQ135`. |
| `void setMQSensorRatio(uint8_t pin, float customRatio)` | **Optionales Tuning:** Ändert, wie schnell der Sensor anschlägt (vor der Kalibrierung aufrufen).<br />▪ `pin`: Analogpin des Sensors (z. B. `A3`).<br />▪ `customRatio`: Ein kleiner Wert (z. B. `2.0`) bedeutet hohe Empfindlichkeit; ein großer Wert (z. B. `10.0`) geringe Empfindlichkeit (mindestens `1.01`). |
| `void calibrateMQSensor(uint8_t pin)` | **Kalibrierung:** Mittelt 50 Messungen (`~500ms`) für die `0%`-Basislinie.<br />⚠️ *Muss an sauberer, frischer Luft ausgeführt werden!*<br />▪ `pin`: Analogpin des Sensors (z. B. `A3`). |
| `uint8_t getMQSensorScore(uint8_t pin)` | **Messwert:** Gibt einen Prozentwert von `0%` (völlig sauber) bis `100%` (stark gesättigt) zurück. |
| `uint8_t getMQSensorStatus(uint8_t pin)` | **Status:** Gibt eine einfache Stufe für Warn-LEDs zurück:<br />▪ `MQ_STATUS_CLEAN` (`0–32%`)<br />▪ `MQ_STATUS_MODERATE` (`33–65%`)<br />▪ `MQ_STATUS_HIGH` (`66–100%`) |

### 📝 Beispielprogramm

Dieses universelle Programm initialisiert den Sensor, wartet auf einen Tastendruck zur Kalibrierung an frischer Luft und gibt den 0-100%-Wert im Seriellen Monitor aus.

```c
#include <kcomp_mq_sensors.h>
#include <kcomp_button_start.h>

// Sensortyp waehlen: MQ_SENSOR_MQ2, MQ_SENSOR_MQ3 oder MQ_SENSOR_MQ135
const uint8_t ACTIVE_SENSOR = MQ_SENSOR_MQ135;
#define MQ_PIN A3

void onStartClicked() {
    Serial.println("\n[!] CALIBRATION STARTED...");
    calibrateMQSensor(MQ_PIN);
    Serial.println("    Baseline Reset to 0% (Fresh Air).");
}

void setup() {
    Serial.begin(115200);
    initMQSensor(MQ_PIN, ACTIVE_SENSOR);
    initButtonStart();

    // Optional: Sensor empfindlicher machen
    // setMQSensorRatio(MQ_PIN, 2.5);

    // Kalibrierung beim Klick auf den START-Taster ausloesen
    attachButtonStartClick(onStartClicked);
    Serial.println("Press the START button in FRESH AIR to calibrate!");
}

void loop() {
    updateButtonStart();

    // Jede Sekunde ausgeben
    static unsigned long lastPrint = 0;
    if (millis() - lastPrint > 1000) {
        lastPrint = millis();

        uint8_t score = getMQSensorScore(MQ_PIN);
        uint8_t status = getMQSensorStatus(MQ_PIN);

        Serial.print("Intensity Score: ");
        Serial.print(score);
        Serial.print("%  |  Status: ");

        if (status == MQ_STATUS_CLEAN) Serial.println("CLEAN");
        if (status == MQ_STATUS_MODERATE) Serial.println("MODERATE");
        if (status == MQ_STATUS_HIGH) Serial.println("HIGH WARNING");
    }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **MQSensor_GasLevelMonitor** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **„Die Zahlen springen wild umher!“**
  - **Die Ursache:** Die Heizung braucht Zeit zum Stabilisieren.
  - **Die Lösung:** Lass den Sensor mindestens **20 Minuten** eingeschaltet, bevor du den Messwerten vertraust.
- **„Der Sensor meldet perfekte Luft (0%), obwohl die Luft eindeutig schlecht ist!“**
  - **Die Ursache:** Möglicherweise wurde in schlechter Luft kalibriert — dadurch wurde „schlechte Luft“ zur neuen „Null“.
  - **Die Lösung:** Geh mit dem Board nach draußen und kalibriere an frischer Luft (beachte, dass `calibrateMQSensor()` ca. `500ms` für 50 Messwerte pausiert).
- **Heizleistung & 10-Bit-ADC-Bereich**
  - Jede MQ-Heizung benötigt `~800mW` bei `5V` — betreibe nicht mehrere MQ-Module an einem schwachen USB-Port. Zudem erwartet die interne Berechnung einen 10-Bit-ADC (`0..1023`).

## Lab Tasks

1. **Frischluft-Basislinie:** Lass den MQ-Sensor vorwärmen, starte per START-Taster an frischer Luft `calibrateMQSensor(MQ_PIN)` und prüfe, ob `score` nahe `0%` bleibt.
2. **Ampel-Anzeige:** Ordne `MQ_STATUS_CLEAN`, `MQ_STATUS_MODERATE` und `MQ_STATUS_HIGH` grünen, gelben und roten Statusausgaben zu.
3. **Empfindlichkeits-Tuning:** Rufe vor dem Kalibrieren `setMQSensorRatio(MQ_PIN, 2.5f)` auf und vergleiche die Reaktion nahe einer sicheren Duftquelle (z. B. Desinfektionsmittel-Dampf).
