---
slug: led
driverId: led
componentId: onboard_led
icon: "💡"
locale: de
title: "Rote Status-LED"
runningHeader: "K-Comp V2 – LED und kcomp_led.h"
pitfallsHeading: "⚠️ Typischer Fehler: „Blockierender“ Code"
electrical: "Rote LED mit Vorwiderstand an PWM-Pin D5 (DIP S1-2 ON, AVR Timer0)"
flowDir: out
flow:
  - "MCU"
  - "DIP S1-2"
  - "Widerstand"
  - "Rote LED"
  - "0V (GND)"
flowNote: "Hardware-PWM auf D5 (Timer0) schaltet die LED blitzschnell zwischen 0 V und 5 V um, sodass das Auge eine stufenlose Helligkeit wahrnimmt."
hardwarePitfalls:
  - id: led-hw-dip-s1-2
    severity: critical
    category: wiring
    text: "Der DIP-Schalter S1-2 muss auf ON stehen, damit die rote Onboard-LED mit D5 verbunden ist."
  - id: led-hw-polarity
    severity: tip
    category: physics
    text: "Eine LED ist eine Einbahnstraße für Strom — er fließt von der Anode (+) über den Vorwiderstand zur Kathode (GND)."
ideas:
  - "Ampelsteuerung"
  - "Statusanzeige"
  - "PWM-Atemlicht"
---

## Hardware & Physics

### 💡 Was ist das?

Die **Rote LED** (Light Emitting Diode) ist ein einfaches Ausgabeelement für visuelles Feedback. Auf deinem K-Comp-Board kann sie Fehler anzeigen oder stimmungsvoll in einem Spiel pulsieren.

### ⚡ Elektrische Erklärung

Eine LED ist eine spezielle **Diode**, die wie eine Einbahnstraße für Strom wirkt. Der Strom fließt von der **Anode (`+`)** zur **Kathode (`-`)** und erzeugt dabei Licht.

### Wichtige Hardware-Fakten:

- **Anschluss:** Verbunden mit **Digital-Pin `D5`** der **MCU** (benötigt **DIP-Schalter `S1-2` = ON**).
- **PWM-Steuerung:** Da Pin `D5` **Pulsweitenmodulation** (Timer0) unterstützt, können wir die LED nicht nur **EIN**- oder **AUS**schalten, sondern ihre Helligkeit per Software dimmen.
- **Signalfluss:** **MCU (`Pin D5`) ➔ DIP `S1-2` ➔ Widerstand ➔ LED ➔ 0V**

### 📉 Wie Dimmen funktioniert: PWM (Pulsweitenmodulation)

Digitale Pins kennen eigentlich nur zwei Zustände: **`HIGH` (`5V`)** oder **`LOW` (`0V`)**. Wie dimmen wir die LED trotzdem auf `50%`? Wir tricksen, indem wir sie sehr, sehr schnell EIN- und AUSschalten! Diese Technik heißt **Pulsweitenmodulation (PWM)**.

- Der **„Duty Cycle“ (Tastgrad)** gibt an, wie viel Prozent der Zeit das Signal **EIN** ist.
- Deine Augen sind zu träge für das Flackern und sehen stattdessen die *durchschnittliche* Helligkeit.

| Helligkeit | Tastgrad | Grafische Darstellung |
| :--- | :--- | :--- |
| `0%` (AUS) | `0%` | `____________________` (Immer Low) |
| `25%` (Dunkel) | `25%` | `_█____█____█____█___` (Meist Low, kurze Pulse) |
| `50%` (Mittel) | `50%` | `_██___██___██___██__` (Halb EIN, halb AUS) |
| `100%` (Hell) | `100%` | `████████████████████` (Immer High) |

## Driver & API

### 📚 `kcomp_led.h`

Um die Steuerung so einfach wie möglich zu machen, nutzen wir eine eigene Bibliothek. **Verwendung:** Ganz oben im Programm `#include <kcomp_led.h>` einfügen.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initLed()` | **Setup:** Bereitet Pin `D5` als Ausgang vor. Einmal in **`setup()`** aufrufen. |
| `void setLed(uint8_t brightness)` | **Einschalten:** Stellt die Helligkeit ein.<br />▪ `brightness`: Zahl von `0` (AUS) bis `100` (volle Helligkeit). *(Wird automatisch auf `0–255` PWM umgerechnet.)* |
| `void setLedOff()` | **Ausschalten:** Schaltet die LED aus — identisch zu `setLed(0)`. |
| `void fadeLedInBlocking(uint8_t brightness, uint16_t durationMs)` | **Animation:** Blendet die LED weich ein (quadratische Kurve).<br />▪ `brightness`: Zielhelligkeit (`0–100`).<br />▪ `durationMs`: Dauer in Millisekunden (z. B. `1000` = `1s`). |
| `void fadeLedOutBlocking(uint8_t brightness, uint16_t durationMs)` | **Animation:** Blendet die LED weich bis auf `0` aus (quadratische Kurve).<br />▪ `brightness`: Starthelligkeit (`0–100`).<br />▪ `durationMs`: Dauer in `ms`. |

### 📝 Beispielprogramm

Hier ist ein einfaches Programm zum Testen deiner LED.

```c
#include <kcomp_led.h> // 1. Bibliothek einbinden

void setup() {
  Serial.begin(115200);
  initLed();         // 2. LED-Pin initialisieren (DIP S1-2 auf ON!)
  Serial.println("LED Ready!");
}

void loop() {
  // LED mit 50% Helligkeit einschalten
  setLed(50);
  delay(1000);       // 1 Sekunde warten

  // Ueber 1 Sekunde weich auf 0 ausblenden (Blockierend!)
  fadeLedOutBlocking(50, 1000);
  delay(1000);       // Vor dem Neustart kurz warten
}
```

💡 **Probier es aus:** Das vollständige Beispiel **LED_BrightnessAndFade** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Die Animationsfunktionen (`fadeLedInBlocking` und `fadeLedOutBlocking`) sind **blockierend**.

- **Was das bedeutet:** Wenn du `fadeLedInBlocking(100, 2000)` aufrufst, bleibt die **MCU** volle `2` Sekunden in dieser Funktion gefangen, um die Lichtkurve zu berechnen.
- **Die Folge:** Während dieser `2` Sekunden kann die **MCU** **keine** Taster abfragen, kein Display aktualisieren und keine Sensoren lesen.
- **DIP-Schalter `S1-2`:** Achte darauf, dass **DIP `S1-2` = ON** steht — sonst bleibt die LED komplett dunkel.

## Lab Tasks

1. **Atmender Herzschlag:** Lasse die LED mit `fadeLedInBlocking(100, 800)` und `fadeLedOutBlocking(100, 800)` weich pulsieren.
2. **Potentiometer-Dimmer:** Übergib `getPotentiometerValue()` (`0..100`) direkt an `setLed()` für stufenloses manuelles Dimmen.
3. **Nicht-blockierendes Blinken:** Ersetze `delay()` durch `millis()`, um die LED mit `2 Hz` blinken zu lassen, während START-Klicks weiter reagieren.
