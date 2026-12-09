---
slug: potentiometer
driverId: potentiometer
componentId: onboard_pot
icon: "🎛️"
locale: de
title: "Potentiometer"
runningHeader: "K-Comp V2 – Potentiometer und kcomp_potentiometer.h"
pitfallsHeading: "⚠️ Typischer Fehler: „Signal-Rauschen“ (Jitter)"
electrical: "Dreh-Spannungsteiler (0–5V) an Analog-Pin A0 (DIP S1-3 ON, 10-Bit-ADC)"
flowDir: in
flow:
  - "Drehung"
  - "Spannungsteiler (0-5V)"
  - "ADC (A0, DIP S1-3)"
  - "MCU"
flowNote: "Der Schleifer auf der Widerstandsbahn bildet einen 0–5-V-Spannungsteiler, den die MCU in 1024 Stufen (0–1023) digitalisiert."
hardwarePitfalls:
  - id: pot-hw-dip-s1-3
    severity: critical
    category: wiring
    text: "Der DIP-Schalter S1-3 muss auf ON stehen, damit der Schleifer mit A0 verbunden ist; bei OFF liefert A0 zufälliges Rauschen."
  - id: pot-hw-jitter
    severity: tip
    category: physics
    text: "Analoge ADC-Messungen schwanken auch ohne Berührung um ±1–2 Schritte."
ideas:
  - "LED-Dimmer"
  - "Servowinkel-Regler"
  - "Schwellwert-Einsteller"
---

## Hardware & Physics

### 🎛️ Was ist das?

Das **Potentiometer** ist ein Drehregler, genau wie ein Lautstärkeknopf. Es ist ein **Analoger Eingang**. Auf dem K-Comp stellst du damit stufenlos Werte ein — etwa die Geschwindigkeit eines Spiels oder die Tonhöhe eines Buzzers.

### ⚡ Elektrische Erklärung

Im Inneren des Gehäuses liegt eine Widerstandsbahn. Der Drehknopf bewegt einen **Schleifer (Wiper)** entlang dieser Bahn.

- Durch Drehen verändert sich die Länge der Widerstandsbahn, durch die der Strom fließen muss.
- So entsteht ein variabler **Spannungsteiler**.
- Die Ausgangsspannung ändert sich je nach Drehwinkel stufenlos von **`0V`** bis **`5V`**.

### Wichtige Hardware-Fakten:

- **Anschluss:** Der Schleifer liegt an **Analog-Pin `A0`** der **MCU** (benötigt **DIP-Schalter `S1-3` = ON**).
- **Funktion:** Wandelt eine mechanische Drehung (Winkel) in elektrische Spannung um.
- **Signalfluss:** **Drehung ➔ Widerstandsänderung ➔ Spannungsänderung (`0-5V`) ➔ ADC ➔ Zahl (MCU)**

| Reglerstellung | Spannung | Digitalwert |
| :--- | :--- | :--- |
| Ganz links | `0V` | `0` |
| Mitte | `2.5V` | `~512` |
| Ganz rechts | `5V` | `1023` |

### 📉 Funktionsweise: Analog zu Digital (ADC)

Die **MCU** versteht keine „Spannung“, sondern nur Zahlen. Der **ADC (Analog-Digital-Wandler)** teilt das `0-5V`-Signal in **`1024` Schritte** (`0` bis `1023`). Auf dem K-Comp V2 richtet die Bibliothek den Wert automatisch so aus, dass **Rechtsdrehen** den Wert erhöht, und skaliert ihn zusätzlich auf praktische `0` bis `100` Prozent.

## Driver & API

### 📚 `kcomp_potentiometer.h`

Um den Drehregler zu nutzen, binde die Bibliothek ganz oben ein: `#include <kcomp_potentiometer.h>`.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initPotentiometer()` | **Setup:** Initialisiert den Hardware-Anschluss auf Pin `A0`. Einmal in **`setup()`** aufrufen. |
| `uint16_t getPotentiometerRaw()` | **Rohwert lesen:** Liefert die präzise Drehposition (im Uhrzeigersinn steigend).<br />▪ **Rückgabe:** Ganzzahl zwischen `0` (Min) und `1023` (Max). |
| `uint8_t getPotentiometerValue()` | **Prozent lesen:** Liefert die Position als einfache Prozentzahl.<br />▪ **Rückgabe:** Ganzzahl zwischen `0` und `100` *(ideal für Helligkeit oder Lautstärke)*. |

### 📝 Beispielprogramm

Dieses Programm liest Rohwert und Prozentwert des Potentiometers aus und gibt sie im Seriellen Monitor aus.

```c
#include <kcomp_potentiometer.h> // 1. Bibliothek einbinden

void setup() {
  Serial.begin(115200);
  initPotentiometer();      // 2. Hardware initialisieren (DIP S1-3 auf ON!)
  Serial.println("Potentiometer Ready!");
}

void loop() {
  // 3. Praezisen Rohwert lesen (0-1023)
  uint16_t raw = getPotentiometerRaw();

  // 4. Einfachen Prozentwert lesen (0-100)
  uint8_t percent = getPotentiometerValue();

  Serial.print("Raw: ");
  Serial.print(raw);
  Serial.print(" | Percent: ");
  Serial.println(percent);

  delay(500); // 0.5s warten, damit die Ausgabe lesbar bleibt
}
```

💡 **Probier es aus:** Das vollständige Beispiel **Potentiometer_ReadPosition** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Analoge Sensoren sind nie völlig ruhig. Selbst wenn du den Regler nicht berührst, wackelt der Wert leicht (z. B. zwischen `500`, `501` und `499`).

- **Die Lösung:** Wenn du eine absolut ruhige Zahl brauchst, ignoriere winzige Änderungen im Code (z. B. „nur aktualisieren, wenn sich der Wert um mehr als `2` ändert“).
- **DIP-Schalter `S1-3`:** Prüfe immer, dass **DIP `S1-3` = ON** steht. Bei OFF hängt Pin `A0` offen und liefert zufälliges Rauschen.

## Lab Tasks

1. **Bereichstest:** Drehe langsam von links nach rechts und prüfe, ob `getPotentiometerRaw()` `0..1023` und `getPotentiometerValue()` `0..100` abdeckt.
2. **Jitter-Filter:** Gib nur dann eine neue Zeile aus, wenn `abs((int)raw - lastRaw) > 3`, damit die Anzeige im Stillstand ruhig bleibt.
3. **OLED-Fortschrittsbalken:** Zeichne mit `fillRect()` einen horizontalen Balken auf dem OLED, dessen Breite live `getPotentiometerValue()` folgt.
