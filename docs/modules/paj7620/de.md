---
slug: paj7620
driverId: paj7620
componentId: paj7620u2
icon: "👋"
locale: de
title: "9-Gesten-Erkennungssensor (PAJ7620U2)"
runningHeader: "K-Comp V2 – 9-Gesten-Erkennungssensor PAJ7620U2 und kcomp_paj7620.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung, I2C-Bus (SDA/SCL), Feste Adresse 0x73"
flowDir: in
flow:
  - "Handbewegung"
  - "IR-LED & Optik-Array"
  - "Gesten-DSP"
  - "I2C-Bus"
  - "MCU"
flowNote: "Eine integrierte IR-LED und ein CMOS-Optik-Array erkennen 9 Handgesten mit bis zu 240 fps."
hardwarePitfalls:
  - id: paj7620-hw-range
    severity: tip
    category: physics
    text: "Führe Handgesten 5 bis 15 cm über der Linse im 60°-Sichtfeld aus, um sie zuverlässig zu erkennen."
  - id: paj7620-hw-ir-interference
    severity: warning
    category: physics
    text: "Starkes direktes Sonnenlicht oder externe IR-Lampen können das CMOS-Array übersteuern und Gesten verschlucken."
ideas:
  - "Berührungslose Snake- oder Pong-Steuerung"
  - "Wisch-Steuerung für Musik / Präsentationen"
  - "Magisches Wink-Türschloss"
---

## Hardware & Physics

### 👋 Was ist das?

Der **PAJ7620U2** ist ein optischer Sensor, der __neun 3D-Handgesten__ über den K-Comp-I²C-Bus erkennt. Er erfasst **Hoch**, **Runter**, **Links**, **Rechts**, **Vorwärts**, **Rückwärts**, **Im Uhrzeigersinn**, **Gegen den Uhrzeigersinn** und **Winken** völlig berührungslos.

### ⚡ Elektrische Erklärung

Das Modul kombiniert eine integrierte **Infrarot-LED** mit einem **optischen CMOS-Array**, um Handbewegungen zu verfolgen. Ein interner **Digitaler Signalprozessor (DSP)** wertet das reflektierte Infrarotlicht mit bis zu `240 fps` aus.

### Wichtige Hardware-Fakten:

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x73` (`PAJ7620_I2C_ADDR`).
- **Spannung:** Betrieb bei `5V`.
- **Erkennungsbereich:** `5 cm` bis `15 cm` über der Linse in einem `60°`-Sichtfeld.
- **Signalfluss:** Handbewegung ➔ IR-LED & Optik-Array ➔ Gesten-DSP ➔ I²C-Bus ➔ **MCU**.

## Driver & API

### 📚 `kcomp_paj7620.h`

Diese Bibliothek übernimmt die I²C-Kommunikation und fragt die Gesten-Flags ab.

Wenn du die Bibliothek nach der erkannten Geste fragst, gibt sie dir kein Wort zurück, sondern eine Zahl, die einem `#define` in der Bibliothek zugeordnet ist. Folgende Konstanten sind definiert:

`PAJ7620_GESTURE_NONE`, `PAJ7620_GESTURE_UP`, `PAJ7620_GESTURE_DOWN`, `PAJ7620_GESTURE_LEFT`, `PAJ7620_GESTURE_RIGHT`, `PAJ7620_GESTURE_FORWARD`, `PAJ7620_GESTURE_BACKWARD`, `PAJ7620_GESTURE_CLOCKWISE`, `PAJ7620_GESTURE_COUNTER_CLOCKWISE`, `PAJ7620_GESTURE_WAVE`

**Verwendung:** `#include <kcomp_paj7620.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initPAJ7620(uint8_t address = PAJ7620_I2C_ADDR)` | **Setup:** Initialisiert den Sensor und lädt seine Registertabelle aus dem Flash.<br />▪ `address`: Optionale 7-Bit-I²C-Adresse (Standard `0x73`).<br />▪ Gibt `true` bei Erfolg zurück, `false` falls nicht gefunden. |
| `bool updatePAJ7620()` | **Abfrage:** Liest den Sensor über I²C aus und gibt `true` zurück, wenn eine neue Geste erkannt wurde. |
| `uint8_t getPAJ7620Gesture()` | **Lesen:** Gibt die erkannte Geste zurück (z. B. `PAJ7620_GESTURE_LEFT`). |
| `void setPAJ7620FastMode(bool enable)` | **Konfig:** `true` für schnelle `240fps`-Wischgesten oder `false` für Standard-Tracking mit `120fps`. |
| `void setPAJ7620CooldownMs(uint16_t cooldownMs)` | **Konfig:** Ignoriert neue Auslösungen für `cooldownMs` Millisekunden nach einer gültigen Geste gegen Rückzieh-Fehlauslösungen. Standard: `250ms`. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und sendet die erkannte Geste an den Seriellen Monitor.

```c
#include <kcomp_paj7620.h>

void setup() {
  Serial.begin(115200);

  if (!initPAJ7620()) {
    Serial.println("Error: PAJ7620U2 not found! Check I2C wiring.");
    while (1);
  }
  Serial.println("PAJ7620U2 Online! Swipe your hand over the sensor...");
}

void loop() {
  if (updatePAJ7620()) { // Sensor nach neuer Geste abfragen
    uint8_t gesture = getPAJ7620Gesture();

    switch (gesture) {
      case PAJ7620_GESTURE_UP: Serial.println("Gesture: UP");
        break;
      case PAJ7620_GESTURE_DOWN: Serial.println("Gesture: DOWN");
        break;
      case PAJ7620_GESTURE_LEFT: Serial.println("Gesture: LEFT");
        break;
      case PAJ7620_GESTURE_RIGHT: Serial.println("Gesture: RIGHT");
        break;
      case PAJ7620_GESTURE_FORWARD: Serial.println("Gesture: FORWARD");
        break;
      case PAJ7620_GESTURE_BACKWARD: Serial.println("Gesture: BACKWARD");
        break;
      case PAJ7620_GESTURE_CLOCKWISE: Serial.println("Gesture: C-WISE");
        break;
      case PAJ7620_GESTURE_COUNTER_CLOCKWISE:
        Serial.println("Gesture: COUNTER-CLOCKWISE");
        break;
      case PAJ7620_GESTURE_WAVE: Serial.println("Gesture: WAVE");
        break;
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **PAJ7620_GestureDetection** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Blockierende Delays:**
  Ein `delay(...)` friert `loop()` ein und verzögert die Gestenabfrage.
  **Die Lösung:** Nutze nicht-blockierende `millis()`-Timer und rufe `updatePAJ7620()` in jedem Durchlauf auf, damit das System sofort reagiert.
- **Rückzieh-Gesten & Cache-Reset:**
  Beim Zurückziehen der Hand kann die Gegenrichtung auslösen – erhöhe bei Bedarf `setPAJ7620CooldownMs()` (Standard `250ms`). Lies `getPAJ7620Gesture()` immer direkt innerhalb von `if (updatePAJ7620())`, da jeder Poll den Cache leert.

## Lab Tasks

1. **Alle 9 Gesten prüfen:** Starte `PAJ7620_GestureDetection` bei `115200` Baud und teste alle neun Gesten in `5–15 cm` Abstand.
2. **Berührungsloser Zähler:** Erhöhe einen Zähler bei `PAJ7620_GESTURE_RIGHT`, verringere ihn bei `PAJ7620_GESTURE_LEFT` und setze ihn bei `PAJ7620_GESTURE_WAVE` auf `0`.
3. **Cooldown & Tempo testen:** Aktiviere `setPAJ7620FastMode(true)` und vergleiche `setPAJ7620CooldownMs(0)` mit `setPAJ7620CooldownMs(400)` gegen Doppelauslösungen.
