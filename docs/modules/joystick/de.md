---
slug: joystick
driverId: joystick
componentId: onboard_joystick
icon: "🕹️"
locale: de
title: "2-Achsen-Analog-Joystick (KY-023)"
runningHeader: "K-Comp V2 – Joystick und kcomp_joystick.h"
pitfallsHeading: "⚠️ Typischer Fehler: Die „Totzone“ (Deadzone)"
electrical: "2-Achsen-Analogpotentiometer im 90°-Winkel (X an A2, Y an A1, 0–5V, 10-Bit-ADC zentriert auf 512)"
flowDir: in
flow:
  - "Stick-Bewegung"
  - "2x Potentiometer"
  - "Spannung (0-5V)"
  - "ADC"
  - "MCU"
flowNote: "Zwei um 90° versetzte Potentiometer wandeln die Auslenkung in 0–5 V um, die der 10-Bit-ADC der MCU digitalisiert."
hardwarePitfalls:
  - id: joystick-hw-deadzone
    severity: tip
    category: physics
    text: "Mechanische Rückstellfedern landen selten exakt bei 512; eine ±50-Totzone verhindert ungewolltes Driften."
  - id: joystick-hw-axes-only
    severity: warning
    category: wiring
    text: "Auf dem K-Comp V2 sind nur die Analogachsen X (A2) und Y (A1) angeschlossen; für Klicks START (D3) oder SELECT (D4) nutzen."
ideas:
  - "Roboter-Fernsteuerung"
  - "Schwenk-Neige-Servosteuerung"
  - "OLED-Menünavigation"
---

## Hardware & Physics

### 🕹️ Was ist das?

Der **Joystick** (Modell **KY-023**) ist dein wichtigstes Eingabegerät für Bewegungen. Auf dem K-Comp steuerst du damit Spielfiguren, lenkst Roboter oder navigierst durch Menüs.

### ⚡ Elektrische Erklärung

Im Inneren des Joysticks sitzen **zwei Potentiometer** (veränderbare Widerstände) im `90°`-Winkel zueinander.

- Eines misst die **Links/Rechts**-Bewegung (X-Achse).
- Das andere misst die **Oben/Unten**-Bewegung (Y-Achse).
- Wenn du den Stick bewegst, drehen sich die internen Schleifer und verändern den Widerstand. Dadurch ändert sich die Ausgangsspannung zwischen `0V` und `5V`. Die **MCU** liest diese Spannung und wandelt sie in eine Zahl um.

### Wichtige Hardware-Fakten:

- **Anschluss (Y-Achse):** Verbunden mit **Analog-Pin `A1`**.
- **Anschluss (X-Achse):** Verbunden mit **Analog-Pin `A2`**.
- **Signalfluss:** **Bewegung ➔ Widerstandsänderung ➔ Spannungsänderung (`0-5V`) ➔ ADC ➔ Digitale Zahl (MCU)**

### 📉 Koordinatensystem: Das „zentrierte“ System

Normale Analogeingänge liefern Werte von `0` bis `1023`. Die **K-Comp-Bibliothek** rechnet das automatisch so um, dass die **Mittelstellung `0`** ist.

| Stick-Position | Rohwert | K-Comp-Bibliothekswert |
| :--- | :--- | :--- |
| Links / Unten | `0` | `-512` |
| Mitte | `~512` | `0` |
| Rechts / Oben | `1023` | `+511` |

- **Negative Zahlen:** links oder unten.
- **Positive Zahlen:** rechts oder oben.
- **Null:** Mitte (Ruhestellung).

## Driver & API

### 📚 `kcomp_joystick.h`

Diese Bibliothek verarbeitet die Rohdaten für dich und berechnet automatisch **Richtung** (z. B. `JOYSTICK_UP_LEFT`) und **Intensität** (`0–100%`). **Verwendung:** `#include <kcomp_joystick.h>`.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initJoystick()` | **Setup:** Initialisiert den Joystick (Pins `A1` und `A2` als Eingänge). Einmal in **`setup()`** aufrufen. |
| `uint16_t getJoystickXRaw()` | **Roh-ADC:** Gibt den rohen 10-Bit-X-Wert zurück (`0` bis `1023`). |
| `int16_t getJoystickXValue()` | **X-Achse:** Zentrierte horizontale Position (`-512` links bis `+511` rechts). |
| `uint16_t getJoystickYRaw()` | **Roh-ADC:** Gibt den rohen 10-Bit-Y-Wert zurück (`0` bis `1023`). |
| `int16_t getJoystickYValue()` | **Y-Achse:** Zentrierte vertikale Position (`-512` unten bis `+511` oben). |
| `JoystickDirection getJoystickDirection()` | **Richtung:** Gibt nur den aktuellen `JoystickDirection`-Enum-Wert zurück (inkl. `±50`-Totzone). |
| `JoystickState getJoystickState()` | **Alles-in-einem:** Tastet X und Y einmal ab und gibt eine `JoystickState`-Struktur mit `.direction` und `.intensity` (`0..100%`) zurück. |

### 🧭 Joystick-Richtungen (Zustände)

`state.direction` besitzt immer genau **einen** dieser 9 Werte:

`JOYSTICK_CENTER`, `JOYSTICK_UP`, `JOYSTICK_DOWN`, `JOYSTICK_LEFT`, `JOYSTICK_RIGHT`, `JOYSTICK_UP_LEFT`, `JOYSTICK_UP_RIGHT`, `JOYSTICK_DOWN_LEFT`, `JOYSTICK_DOWN_RIGHT`.

```c
if (state.direction == JOYSTICK_UP_RIGHT) {
  // Figur diagonal bewegen
}
```

### 📝 Beispielprogramm

Dieses Programm gibt Richtung und Intensität im Seriellen Monitor aus.

```c
#include <kcomp_joystick.h>

void setup() {
  Serial.begin(115200);
  initJoystick(); // Hardware initialisieren
  Serial.println("Joystick Ready!");
}

void loop() {
  // Berechneten Zustand holen (Richtung + Intensitaet)
  JoystickState state = getJoystickState();

  // Intensitaet ausgeben (0% bis 100%)
  Serial.print("Speed: ");
  Serial.print(state.intensity);
  Serial.print("%");

  // Bestimmte Richtungen pruefen
  if (state.direction == JOYSTICK_UP) {
    Serial.println(" -> Moving UP");
  } else if (state.direction == JOYSTICK_CENTER) {
    Serial.println(" -> Stopped");
  } else {
    Serial.println();
  }

  delay(200);
}
```

💡 **Probier es aus:** Das vollständige Beispiel **Joystick_DirectionAndIntensity** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Mechanische Joysticks sind nie perfekt; beim Loslassen bleiben sie selten exakt auf `0` stehen (oft `2` oder `-5`).

- **Eingebaute Totzone (`±50`):** `getJoystickDirection()` und `getJoystickState()` ignorieren automatisch Bewegungen kleiner als `50`, während `getJoystickXValue()` / `getJoystickYValue()` den ungefilterten Wert liefern.
- **Konsistente Messung via `getJoystickState()`:** Nutze `getJoystickState()`, wenn du Richtung und Intensität gemeinsam brauchst — beide stammen dann aus derselben ADC-Messung.
- **Taktung für Menüs:** Direktes Auslesen in einer schnellen `loop()` bewegt Cursor hunderte Male pro Sekunde — für schrittweise Navigation eine kurze `millis()`-Wartezeit einbauen.

## Lab Tasks

1. **8-Wege-Kompass:** Gib alle 9 `JoystickDirection`-Namen zusammen mit `.intensity` sauber über Serial (`115200` Baud) aus.
2. **Proportionaler Dimmer:** Steuere die Helligkeit der roten Onboard-LED (`setLed()`) proportional zu `getJoystickState().intensity`.
3. **OLED-Fadenkreuz:** Bilde `getJoystickXValue()` und `getJoystickYValue()` auf `(0..127, 0..63)` ab und steuere einen Punkt über das OLED-Display.
