---
slug: max30102
driverId: max30102
componentId: max30102
icon: "❤️"
locale: de
title: "Herzfrequenz- & Sauerstoffsensor (MAX30102)"
runningHeader: "K-Comp V2 – Herzfrequenz- & Sauerstoffsensor MAX30102 und kcomp_max30102.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V oder 5V Breakout (I2C-Bus SDA/SCL), feste Adresse 0x57, Rot- + IR-LED & 18-Bit-ADC"
flowDir: in
flow:
  - "Rot- & IR-LEDs"
  - "Fingergewebe"
  - "Fotodiode & ADC"
  - "I2C-FIFO"
  - "MCU"
flowNote: "18-Bit-Rot- und IR-Messwerte fließen mit 100 Hz über den 32-Sample-Hardware-FIFO zur MCU."
hardwarePitfalls:
  - id: max30102-hw-motion-pressure
    severity: warning
    category: physics
    text: "Bewegung erzeugt optisches Rauschen, und zu starkes Drücken schnürt die Durchblutung ab und stoppt die Messung."
  - id: max30102-hw-fixed-address
    severity: tip
    category: wiring
    text: "Der MAX30102 hat die feste I2C-Adresse 0x57 (Part-ID 0x15); ohne Multiplexer passt nur ein Modul an den I2C-Bus."
ideas:
  - "Fitness-Pulsmesser am OLED"
  - "Stress- & Reaktions-Pulsspiel"
  - "Lügendetektor-Demo"
---

## Hardware & Physics

### ❤️ Was ist das?

Der **MAX30102** ist ein hochempfindlicher optischer Sensor, der __Herzfrequenz (BPM)__ und __Blutsauerstoffsättigung (SpO2)__ misst. Er kommt in Smartwatches und medizinischen Pulsoximetern zum Einsatz.

### ⚡ Elektrische Erklärung

Der Sensor nutzt zwei LEDs und einen empfindlichen Lichtdetektor (Fotodiode), um durch die Haut zu „blicken“:

- __Rote LED__: Dient vor allem zur Berechnung der __Sauerstoffsättigung__.
- __Infrarot-(IR)-LED__: Dient für die __Herzfrequenz__ und zur Erkennung, ob ein Finger aufliegt.

#### 📉 Wie die Mathematik funktioniert

Die Bibliothek betreibt im Hintergrund eine „Math Engine“, um die Rohdaten auszuwerten.

- __Herzfrequenz__: Bei jedem Herzschlag strömt eine „Welle“ Blut in deinen Finger. Dieses Blut absorbiert mehr Infrarotlicht, wodurch das zurückgeworfene Licht kurz abfällt. Die Bibliothek misst die Zeit zwischen diesen Wellen (über den `100-Hz`-Abtasttakt des Sensors) und berechnet daraus die Schläge pro Minute.
- __Sauerstoffsättigung (SpO2)__: Hämoglobin absorbiert rotes und infrarotes Licht je nach Sauerstoffgehalt unterschiedlich stark. Die Bibliothek berechnet das Verhältnis beider Signale und ermittelt daraus einen Prozentwert – bei gesunden Personen typischerweise `95 % – 100 %`.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x57` (`MAX30102_I2C_ADDR`).
- **Logikspannung:** `3,3V` oder `5V`
- **Signalfluss:** LEDs leuchten in die Haut ➔ Licht wird reflektiert ➔ Fotodiode misst Intensität ➔ ADC wandelt in Digitalwerte ➔ I²C ➔ **MCU** berechnet Vitalwerte.

## Driver & API

### 📚 `kcomp_max30102.h`

Für genaue Ergebnisse muss der Sensor sehr schnell und ohne Unterbrechung ausgelesen werden.

**Verwendung:** `#include <kcomp_max30102.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initMAX30102(uint8_t address = MAX30102_I2C_ADDR)` | **Setup:** Initialisiert den Sensor (`0x57`), prüft Part-ID (`0x15`) und startet die LEDs mit `100 Hz`. Muss in `setup()` aufgerufen werden. |
| `void updateMAX30102()` | **Der Arbeiter:** KRITISCH! In `loop()` so oft wie möglich aufrufen (mindestens alle `50 ms`), um den 32-Sample-FIFO zu leeren. Ohne Aufruf stoppt die Berechnung. |
| `uint16_t getMAX30102HeartRate()` | **BPM lesen:** Gibt deine Herzfrequenz zurück. Liefert `0`, wenn kein Finger erkannt wird. |
| `uint8_t getMAX30102SpO2()` | **Sauerstoff lesen:** Gibt die Sauerstoffsättigung im Blut in Prozent zurück (schwingt über die ersten 5 Herzschläge ein). |
| `void resetMAX30102()` | **Reset:** Löst einen Chip-Soft-Reset aus und leert alle internen Signalpuffer. Danach erneut `initMAX30102()` aufrufen, um LEDs und Messung neu zu starten. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und gibt deine Vitalwerte jede Sekunde aus.

```c
#include <kcomp_max30102.h>

// Merkt sich den Zeitpunkt der letzten Ausgabe im Seriellen Monitor
unsigned long last_print = 0;

void setup() {
  // Serielle Kommunikation mit 115200 Baud starten
  Serial.begin(115200);

  // MAX30102 initialisieren; bei Fehler anhalten
  if (!initMAX30102()) {
    Serial.println("Sensor Error!");
    while (1);
  }
  Serial.println("Place finger on sensor...");
}

void loop() {
  // Vitalwerte kontinuierlich aus dem Sensor-FIFO aktualisieren
  updateMAX30102();

  // Messwerte einmal pro Sekunde im Seriellen Monitor ausgeben
  if (millis() - last_print > 1000) {
    // Zeitstempel aktualisieren
    last_print = millis();

    // Aktuelle Herzfrequenz und SpO2 abfragen
    int bpm = getMAX30102HeartRate();
    int spo2 = getMAX30102SpO2();

    // Bei gueltiger Herzfrequenz BPM und SpO2 ausgeben
    if (bpm > 0) {
      Serial.print("BPM: "); Serial.print(bpm);
      Serial.print(" | SpO2: "); Serial.print(spo2);
      Serial.println("%");
    } else {
      // Noch kein gueltiger Puls erkannt
      Serial.println("Reading... (Keep Still)");
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **MAX30102_HeartRateAndSpO2** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Bewegung und Rauschen__
  Der Sensor misst winzigste Lichtänderungen. Wackeln mit dem Finger erzeugt „Rauschen“.
  **Die Lösung:** Halte deinen Finger ganz ruhig und übe nur sanften, gleichmäßigen Druck aus. Zu starkes Drücken unterbricht die Durchblutung und stoppt die Messung.
- __Blockierender Code__
  Bei `delay(1000)` oder langen `ledFade`-Funktionen kann `updateMAX30102()` nicht laufen, und der 32-Sample-FIFO läuft nach `320 ms` über. Die Vitalwerte frieren dann ein oder werden falsch.
  **Die Lösung:** __Nicht-blockierende__ Timer verwenden (wie die gezeigte `millis()`-Methode).
- __Neustart nach `resetMAX30102()` & SpO2-Einschwingzeit__
  `resetMAX30102()` führt einen Chip-Soft-Reset aus und schaltet die LEDs ab – danach immer erneut `initMAX30102()` aufrufen. Warte außerdem 5 Herzschläge nach dem Auflegen, bis der 5-Schlag-Mittelwert für SpO2 eingeschwungen ist.

## Lab Tasks

1. **Live-Vitalmonitor:** Starte `MAX30102_HeartRateAndSpO2` bei `115200` Baud, lege den Finger sanft auf das Sensorfenster und warte 5 Schläge, bis `BPM` und `SpO2` stabil sind.
2. **Finger-Erkennung prüfen:** Hebe den Finger kurz ab und überprüfe, dass `getMAX30102HeartRate()` und `getMAX30102SpO2()` automatisch auf `0` zurückfallen.
3. **Reset & Re-Init testen:** Löse über einen seriellen Befehl (z. B. `'r'`) `resetMAX30102()` gefolgt von `initMAX30102()` aus, um den Filter ohne Neustart sauber zurückzusetzen.
