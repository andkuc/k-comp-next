---
slug: distance
driverId: distance
componentId: onboard_distance
icon: "📏"
locale: de
title: "Distanzsensor (HC-SR04)"
runningHeader: "K-Comp V2 – Distanzsensor und kcomp_distance.h"
pitfallsHeading: "⚠️ Typischer Fehler: „Geisterechos“ (Ghost Echoes)"
electrical: "5V Ultraschall-Laufzeitsensor (TRIG D11, ECHO D10, 25 ms Timeout, Messbereich 2–400 cm)"
flowDir: bi
flow:
  - "Zielobjekt"
  - "Ultraschallwelle (40 kHz)"
  - "HC-SR04 (Trig / Echo)"
  - "MCU"
flowNote: "Die MCU sendet einen 10-µs-Triggerpuls an D11 und misst die Dauer des HIGH-Echos an D10 (343 m/s Hin- und Rückweg)."
hardwarePitfalls:
  - id: distance-hw-ghost-echo
    severity: warning
    category: physics
    text: "Schall hallt im Raum nach — zwischen zwei Messungen immer mindestens 50–60 ms warten, damit alte Echos abklingen."
  - id: distance-hw-soft-angled
    severity: tip
    category: physics
    text: "Weiche Stoffe schlucken Ultraschall und schräge Flächen lenken das Echo vom Empfänger weg."
ideas:
  - "Einparkhilfe"
  - "Wassertank-Füllstand"
  - "Hindernis-Ausweichroboter"
---

## Hardware & Physics

### 📏 Was ist das?

Der **Ultraschallsensor** (Modell **HC-SR04**) sendet einen Schallimpuls aus, der für Menschen unhörbar hoch ist (Ultraschall), und lauscht auf das Echo.

### ⚡ Elektrische Erklärung

Der Sensor hat zwei Hauptteile, die wie Augen aussehen:

- **Sender (`Trig`):** Arbeitet wie ein Lautsprecher und sendet einen kurzen Ultraschall-Impuls aus.
- **Empfänger (`Echo`):** Registriert den zurückprallenden Schall.
- **Wie er Distanz misst:** Der K-Comp misst die **Laufzeit (Time of Flight)** — wie lange der Schall zum Objekt und wieder zurück braucht. Da die Schallgeschwindigkeit in Luft bekannt ist (ca. `343 m/s`), gilt: **Distanz = (Zeit × Schallgeschwindigkeit) / 2**.

### Wichtige Hardware-Fakten:

- **Trigger-Pin:** Verbunden mit **Digital-Pin `D11`**.
- **Echo-Pin:** Verbunden mit **Digital-Pin `D10`**.
- **Messbereich:** Arbeitet am zuverlässigsten zwischen **`2 cm`** und **`400 cm`** (`20 mm` bis `4000 mm`).
- **Signalfluss:** **MCU ➔ Sensor sendet Schall ➔ Schall trifft Objekt ➔ Echo kehrt zurück ➔ Sensor meldet an MCU**

## Driver & API

### 📚 `kcomp_distance.h`

Das genaue Mikrosekunden-Timing von Hand zu programmieren ist fehleranfällig — deshalb übernimmt die Bibliothek die Messung und Rechnung für uns.

**Verwendung:** `#include <kcomp_distance.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initDistanceSensor()` | **Setup:** Konfiguriert den Trigger-Pin (`D11`) als Ausgang und den Echo-Pin (`D10`) als Eingang. Einmal in **`setup()`** aufrufen. |
| `int16_t getDistanceMM()` | **Messen:** Sendet einen `10-µs`-Puls, wartet bis zu `25 ms` auf das Echo und berechnet die Distanz.<br />▪ **Rückgabe:** Entfernung zum Objekt in Millimetern (`mm`) als Ganzzahl, oder `-1` bei Timeout. |

### 📝 Beispielprogramm

Dieses Programm misst den Abstand und gibt ihn in Millimetern im Seriellen Monitor aus.

```c
#include <kcomp_distance.h> // 1. Bibliothek einbinden

void setup() {
  Serial.begin(115200);
  initDistanceSensor();   // 2. Sensor-Hardware initialisieren
  Serial.println("Sensor Ready!");
}

void loop() {
  // 3. Distanz in Millimetern messen (-1 ausserhalb der Reichweite)
  int16_t distMM = getDistanceMM();

  // 4. Ergebnis ausgeben
  if (distMM >= 0) {
    Serial.print("Object is ");
    Serial.print(distMM);
    Serial.println(" mm away.");
  } else {
    Serial.println("Out of range (no echo).");
  }

  // 5. Kurz warten (wichtig, damit Schallwellen abklingen!)
  delay(500);
}
```

💡 **Probier es aus:** Das vollständige Beispiel **Distance_MeasureMM** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Ultraschallsensoren sind nicht perfekt.

- **Weiche Objekte:** Stoff oder Fell schlucken den Schall und liefern oft kein Echo (`-1`).
- **Schräge Flächen:** Steht ein Objekt in steilem Winkel, prallt der Schall *weg* vom Sensor statt zurück.
- **Pausen:** Schall ist langsam! Misst du 1000-mal pro Sekunde, stören alte Echos die neue Messung. Immer mindestens `50–60 ms` Pause zwischen zwei Messungen lassen.
- **Timeout (`-1`) & Blockieren:** `getDistanceMM()` wartet bis zu `25 ms` auf ein Echo und gibt bei fehlender Reflexion `-1` zurück — immer auf `distMM >= 0` prüfen!

## Lab Tasks

1. **Lineal-Kalibrierung:** Stelle ein flaches Heft bei `100 mm`, `250 mm` und `500 mm` auf und vergleiche `getDistanceMM()` mit einem echten Lineal.
2. **Einparkhilfe:** Kombiniere `kcomp_distance.h` mit `kcomp_buzzer.h`, sodass die Pieptöne unter `300 mm` immer schneller werden (`-1` ignorieren).
3. **Material-Test:** Vergleiche Messwerte an Karton, einem `45°` schräg gehaltenen Buch und einer Jacke, um Absorption und Ablenkung zu beobachten.
