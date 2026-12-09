---
slug: ky039
driverId: ky039
componentId: ky039
icon: "💓"
locale: de
title: "Optischer Pulssensor (KY-039)"
runningHeader: "K-Comp V2 – Optischer Pulssensor KY-039 und kcomp_ky039.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V-Versorgung, 1 analoger ADC-Pin (S, z. B. A0 oder A3), IR-LED + Fototransistor (PPG)"
flowDir: in
flow:
  - "IR-LED & Finger"
  - "Fototransistor"
  - "Analogspannung"
  - "ADC"
  - "MCU"
flowNote: "20-ms-Blockmittelung (50-Hz-Entstörung) und 5-Fenster-Gleitmittel laufen per Software auf der MCU."
hardwarePitfalls:
  - id: ky039-hw-death-grip
    severity: warning
    category: physics
    text: "Zu starkes Drücken presst das Blut aus den Fingerkapillaren und lässt das Pulssignal verschwinden."
  - id: ky039-hw-ambient-light
    severity: warning
    category: physics
    text: "Der offene Fototransistor nimmt Raumlicht und 50-Hz-Lampenflimmern auf; Sensor vor direktem Deckenlicht abschirmen."
ideas:
  - "Live-Pulskurve im Seriellen Plotter"
  - "Puls-Blinker mit roter LED"
  - "Atem-Biofeedback-Spiel"
---

## Hardware & Physics

### 💓 Was ist das?

Der **KY-039** ist ein sehr einfacher optischer Sensor zur Messung der Herzfrequenz. Er nutzt ein Verfahren namens *Photoplethysmografie* (PPG): Er leuchtet in deine Haut und misst, wie viel Licht zurückgeworfen wird oder hindurchgeht.

### ⚡ Elektrische Erklärung

Die Hardware besteht aus genau zwei Bauteilen:

- __Infrarot-LED__: Strahlt helles, unsichtbares Licht in deinen Finger.
- __Fototransistor__: Ein lichtempfindlicher Empfänger.

Bei jedem Herzschlag strömt Blut in die Kapillaren deiner Fingerspitze. Da Blut lichtundurchlässig ist, blockiert es kurzzeitig einen Teil des Infrarotlichts. Der Fototransistor erkennt diesen winzigen Lichteinbruch und verändert seine analoge Ausgangsspannung.

### Wichtige Hardware-Fakten

- **Anschluss:** Analoger Pin (z. B. `A0` oder `A3`).
- **Spannung:** `5V`
- **Signalfluss:** IR-LED ➔ Fingerkapillaren ➔ Fototransistor ➔ Analogspannung ➔ ADC ➔ **MCU** ➔ *Digitalfilter (Software)*.

## Driver & API

### 📚 `kcomp_ky039.h`

Da die Hardware extrem simpel ist, steckt das Rohsignal voller elektrischer Störungen und Lichteinflüsse. Diese Bibliothek arbeitet wie ein kleiner Digitaler Signalprozessor (DSP): Sie mittelt Messwerte in `20-ms`-Blöcken (unterdrückt `50-Hz`-Lampenflimmern), glättet mit einem 5-Fenster-Filter und berechnet Größen wie die Herzfrequenzvariabilität (HRV).

**Verwendung:** `#include <kcomp_ky039.h>`

### 📦 Die Datenstruktur

Wenn du `updateKY039()` aufrufst, erhältst du ein `KY039Data`-Struct mit folgenden Feldern:

| Feld | Typ | Beschreibung |
| :--- | :--- | :--- |
| `beatDetected` | `bool` | `true` für genau einen `updateKY039()`-Zyklus in dem Moment, in dem ein Puls erkannt wird. |
| `bpm` | `uint8_t` | Die geschätzte Herzfrequenz in Schlägen pro Minute (gewichteter Durchschnitt, nach 4 Schlägen aktiv). |
| `intervalDiffMs` | `uint16_t` | Herzfrequenzvariabilität (HRV). Der zeitliche Unterschied in Millisekunden zwischen deinen letzten beiden Herzschlägen. *(Höhere HRV deutet meist auf Entspannung hin!)* |
| `filteredSignal` | `uint16_t` | Die geglättete, mathematisch gefilterte Pulswelle. |

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initKY039(uint8_t pin)` | **Setup:** Initialisiert den Sensor. Muss in `setup()` aufgerufen werden.<br />▪ `pin`: Analoger Pin (z. B. `A0` oder `A3`). |
| `KY039Data updateKY039()` | **Der Arbeiter:** KRITISCH! In `loop()` so oft wie möglich aufrufen (schneller als alle `5 ms`). Ohne diesen Aufruf funktioniert die Auswertung nicht. |

### 📝 Beispielprogramm

Dieses Programm überwacht den Sensor mit maximaler Geschwindigkeit und gibt Daten nur genau in dem Moment aus, in dem ein Herzschlag erkannt wird!

```c
#include <kcomp_ky039.h>

#define PULSE_PIN A0 // KY-039 'S'-Pin an Analog 0 anschliessen

void setup() {
  Serial.begin(115200);
  initKY039(PULSE_PIN);
  Serial.println("K-Comp EKG System Online");
  Serial.println("Please place finger LIGHTLY on the sensor...");
}

void loop() {
  // 1. DSP-Filter mit maximaler Geschwindigkeit ausfuehren
  KY039Data heart = updateKY039();

  // 2. Nur ausgeben, wenn ein Herzschlag erkannt wurde!
  if (heart.beatDetected) {
    Serial.print("❤️ BEAT! | BPM: ");
    Serial.print(heart.bpm);
    Serial.print(" | HRV: ");
    Serial.print(heart.intervalDiffMs);
    Serial.println(" ms");
  } // Wichtig: Absolut KEIN delay() in dieser loop()!
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **KY039_PulseDetector** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Die `delay()`-Todesfalle__
  Dieser Sensor misst Vorgänge im Millisekundenbereich. Wenn irgendwo in `loop()` ein `delay(100)` steht, „schläft“ der Prozessor während des Herzschlags, die `20-ms`-Filterfenster bleiben zurück und der Puls wird komplett verpasst.
  **Die Lösung:** Nicht-blockierenden Code mit `millis()` schreiben.
- __Der Schraubstock-Griff__
  Drückst du deinen Finger zu fest auf den Sensor, presst du das Blut aus den Kapillaren der Fingerspitze.
  **Die Lösung:** Den Finger *federleicht* über LED und Empfänger legen – nicht drücken.
- __Umgebungslicht & Einschwingzeit__
  Deckenlampen können den offenen Fototransistor mit `50-Hz`-Flimmern überlagern, und `bpm` bleibt `0`, bis die ersten 4 Schläge den gewichteten Durchschnitt füllen. Sensor leicht abschatten und einige Sekunden ruhig halten.

## Lab Tasks

1. **Puls-Monitor ohne Delay:** Starte `KY039_PulseDetector` bei `115200` Baud, lege den Finger locker auf den Sensor und beobachte `BPM` und `HRV` nach 4 Schlägen.
2. **Pulskurve plotten:** Gib `heart.filteredSignal` alle `20 ms` per `millis()` (ohne `delay()`) aus, um die PPG-Welle im Seriellen Plotter sichtbar zu machen.
3. **Druck-Experiment:** Vergleiche die Signalamplitude bei federleichter Auflage und festem Druck, um das Abdrücken der Kapillaren direkt zu sehen.
