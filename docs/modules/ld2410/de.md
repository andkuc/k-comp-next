---
slug: ld2410
driverId: ld2410
componentId: ld2410c
icon: "📡"
locale: de
title: "Präsenzradar (LD2410C)"
runningHeader: "K-Comp V2 – Präsenzradar LD2410C und kcomp_ld2410.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung (~80 mA), UART Serial RX/TX (z. B. D6 & D7, gekreuzt), 9600 Baud für AVR SoftwareSerial"
flowDir: in
flow:
  - "Radarwellen"
  - "Reflexion"
  - "LD2410C-Chip"
  - "UART-Seriell"
  - "MCU"
flowNote: "24-GHz-FMCW-Reflexionen werden direkt am Modul ausgewertet und laufend als binäre UART-Frames gesendet."
hardwarePitfalls:
  - id: ld2410-hw-baud-rate
    severity: critical
    category: wiring
    text: "Werkseinstellung ist 256000 Baud (zu schnell für AVR SoftwareSerial); für AVR auf 9600 Baud umstellen bzw. für die Bluetooth-App zurück auf 256000 Baud."
  - id: ld2410-hw-metal-and-power
    severity: warning
    category: physics
    text: "24-GHz-Radar durchdringt Kunststoff und dünnes Holz, wird aber von Metall blockiert; stabile 5V-Versorgung (~80 mA) bereitstellen."
ideas:
  - "Schreibtischlampe, die beim stillen Sitzen an bleibt"
  - "Raumbelegungs-Zähler"
  - "Berührungsloses Display-Aufwecken"
---

## Hardware & Physics

### 📡 Was ist das?

Der **LD2410C** ist ein „mmWave-Radar“-Sensor. Anders als einfache Bewegungsmelder (PIR), die nur *Bewegung* sehen, sendet dieses Radar hochfrequente Funkwellen aus, um __Anwesenheit__ zu erkennen.

- Es enthält einen __24-GHz__-Funksender und -empfänger.
- Es erkennt sogar __ruhende__ Personen anhand der winzigen Atembewegungen.

### ⚡ Elektrische Erklärung

- **Technologie:** Es nutzt „FMCW“-Radartechnik (Frequency Modulated Continuous Wave), ähnlich wie in modernen Autos.
- **Erfassungswinkel:** Es sieht einen Kegel von etwa `60°`. Durch Metall kann es nicht blicken, aber es __sieht durch Kunststoff und dünnes Holz__ (du kannst es also unsichtbar in einem 3D-gedruckten Gehäuse verstecken!).
- **Stromversorgung:** Es benötigt `5V` und verbraucht etwa `80 mA`.

### Wichtige Hardware-Fakten

- **Anschluss:** UART-Seriell (`RX` / `TX`), z. B. Pin `6` und Pin `7` (gekreuzt: Sensor `TX` ➔ MCU `RX`, Sensor `RX` ➔ MCU `TX`).
- **Standard-Baudrate:** `256000` (zu schnell für SoftwareSerial auf AVR; auf `9600` umstellen).
- **Schüler-Baudrate:** `9600` (erforderlich für SoftwareSerial).
- **Versorgungsspannung:** `5V` (`~80 mA`).
- **Signalfluss:** Radarwellen ➔ Reflexion ➔ LD2410C-Chip ➔ UART-Seriell ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ld2410.h`

Diese Bibliothek verarbeitet den laufenden binären Datenstrom und macht die Radarauswertung ganz einfach.

**Verwendung:** `#include <kcomp_ld2410.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initLD2410(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 9600UL)` | **Setup:** Startet die Radarverbindung und wartet bis `1,5 s` auf einen gültigen Frame.<br />▪ `rxPin` / `txPin`: MCU-Pins (z. B. `6` und `7`).<br />▪ `baudRate`: Geschwindigkeit (`9600` für SoftwareSerial).<br />▪ Gibt `true` zurück, wenn der Sensor online ist. |
| `bool updateLD2410()` | **Verarbeiten:** MUSS ständig in `loop()` aufgerufen werden. Liest eingehende Daten.<br />▪ Gibt `true` zurück, wenn ein neuer Frame angekommen ist. |
| `bool isLD2410PresenceDetected()` | **Prüfen:** Gibt `true` zurück, wenn jemand im Bereich ist (Bewegung ODER Sitzen). |
| `bool isLD2410Moving()` | **Prüfen:** Gibt `true` zurück, wenn Gehen/Laufen erkannt wird. |
| `bool isLD2410Stationary()` | **Prüfen:** Gibt `true` zurück, wenn Sitzen/Atmen erkannt wird. |
| `int16_t getLD2410DistanceCM()` | **Distanz:** Gibt die Entfernung zum Ziel in `cm` zurück. |
| `uint8_t getLD2410MovingEnergy()` | **Energie:** Gibt die Radarenergie bewegter Ziele zurück (`0–100`). |
| `uint8_t getLD2410StationaryEnergy()` | **Energie:** Gibt die Radarenergie stationärer Ziele zurück (`0–100`). |
| `void setLD2410BaudRate(uint32_t newBaud)` | **Konfiguration:** Sendet einen Konfigurationsbefehl, um die Sensor-Baudrate dauerhaft zu ändern (z. B. `9600` oder `256000`), und startet das Modul neu. |

### 📝 Beispielprogramm

Dieses Programm zeigt an, ob sich jemand im Raum befindet, und gibt im Seriellen Monitor Zustand und Entfernung aus (Sitzen, Bewegung, Distanz).

```c
#include <kcomp_ld2410.h>

#define RX_PIN 6 // Merke: TX wird mit RX verbunden,
#define TX_PIN 7 //        RX wird mit TX verbunden!

void setup() {
  Serial.begin(115200);
  if (!initLD2410(RX_PIN, TX_PIN, 9600)) { // Mit 9600 Baud starten
    Serial.println("CRITICAL ERROR: Sensor not found!");
    while(1); // Stopp
  }
  Serial.println("Radar System Online.");
}

void loop() {
  // 1. Daten einlesen (muss schnell aufgerufen werden!)
  if (updateLD2410()) {
    // 2. Logik - Distanz und Zustand ausgeben
    if (isLD2410PresenceDetected()) {
      Serial.print("Target at: ");
      Serial.print(getLD2410DistanceCM());
      Serial.print(" cm");
      if (isLD2410Stationary()) Serial.println(" [Sitting]");
      else Serial.println(" [Moving]");
    } else {
      // 3. Raum-leer-Meldung ausgeben
      Serial.println("Room Empty.");
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **LD2410_PresenceRadar** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __„Meine App verbindet sich nicht mehr!“__
  - **Die Ursache:** Du hast die Baudrate für den K-Comp auf `9600` umgestellt. Die *HLKRadarTool*-Bluetooth-App erwartet jedoch `256.000`.
  - **Die Lösung:** Beide Modi gehen nicht gleichzeitig. Wenn du die App brauchst, setze den Sensor mit dem Wiederherstellungs-Sketch zurück auf `256.000` Baud.
- __Verlorene Frames & `delay()` in `loop()`:__
  - **Die Ursache:** Auf ATmega328P hat SoftwareSerial nur einen `64`-Byte-Empfangspuffer. Blockierendes `delay()` führt zum Pufferüberlauf und verwirft Radar-Frames.
  - **Die Lösung:** `loop()` niemals blockieren – `updateLD2410()` in jedem Durchlauf aufrufen und gekreuzte `TX`/`RX`-Leitungen prüfen.

## Lab Tasks

1. **Smarte Schreibtischlampe:** Starte `LD2410_PresenceRadar` an `D6`/`D7` (`9600` Baud) und schalte eine LED ein, solange `isLD2410PresenceDetected()` beim ruhigen Sitzen `true` bleibt.
2. **Energie-Schwellwert:** Gib `getLD2410MovingEnergy()` und `getLD2410StationaryEnergy()` (`0–100`) aus und löse erst ab stationärer Energie über `40` aus.
3. **Gehäuse-Test:** Halte eine Kunststoffbox oder ein dünnes Holzbrett vor das Radar, um die Durchdringung der `24-GHz`-Wellen zu prüfen, und teste danach die Abschirmung mit einem Metalldeckel.
