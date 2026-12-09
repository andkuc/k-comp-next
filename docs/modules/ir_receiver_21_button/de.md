---
slug: ir_receiver_21_button
driverId: ir_receiver_21_button
componentId: ir-rx
icon: "📺"
locale: de
title: "21-Tasten-IR-Fernbedienung & Empfänger"
runningHeader: "K-Comp V2 – 21-Tasten-IR-Fernbedienung & Empfänger und kcomp_ir_receiver_21_button.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V oder 5V Logik, 38-kHz-NEC-32-Bit-IR-Demodulator an externem Hardware-Interrupt-Pin (D2 oder D3 auf ATmega328P)"
flowDir: in
flow:
  - "IR-Licht (38 kHz)"
  - "IR-Empfänger"
  - "Hardware-Interrupt (D2/D3)"
  - "MCU"
flowNote: "Demodulierte 38-kHz-NEC-Pulse lösen Hardware-Interrupts auf fallender Flanke aus, sodass Befehle im Hintergrund dekodiert werden."
hardwarePitfalls:
  - id: ir-rx-hw-d2-d3-only
    severity: critical
    category: wiring
    text: "Externe Hardware-Interrupts gibt es auf dem ATmega328P NUR an Digital-Pin D2 (INT0) und D3 (INT1); andere Pins dekodieren nichts."
  - id: ir-rx-hw-d3-dip-s1-4
    severity: warning
    category: wiring
    text: "Auf K-Comp V2 teilt sich D3 die Leitung mit dem Start-Taster bei DIP S1-4 ON — bevorzuge D2 oder schalte DIP S1-4 auf OFF."
ideas:
  - "Ferngesteuerter Roboter oder Servo"
  - "Drahtlose Menüsteuerung am OLED"
  - "Klassen-Quiz-Buzzer per Fernbedienung"
---

## Hardware & Physics

### 📺 Was ist das?

Die **21-Tasten-Fernbedienung** ist ein klassischer kabelloser Sender, der Befehle über unsichtbares Infrarotlicht (IR) überträgt. Das **IR-Empfängermodul** dient als „Auge“ für die **MCU**, erkennt diese schnellen Lichtblitze und übersetzt sie in nutzbare digitale Befehle.

### ⚡ Elektrische Erklärung

Das System kommuniziert über das weit verbreitete **NEC-Protokoll**.

- __Trägerwelle (`38 kHz`):__ Damit Sonnenlicht oder Raumlampen den Empfänger nicht verwirren, blinkt die IR-LED der Fernbedienung extrem schnell (`38.000`-mal pro Sekunde). Der Empfänger ist exakt auf diese Frequenz abgestimmt.
- __Pulsabstands-Kodierung:__ Die Fernbedienung überträgt Daten über Pausen. Ein kurzer Abstand zwischen Blitzen (`~1,1 ms`) steht für `0`, ein langer Abstand (`~2,2 ms`) für `1`.
- __Hintergrund-Interrupts:__ Der Empfänger liefert diese Pulse an einen speziellen Hardware-Pin des Mikrocontrollers, der einen „Interrupt“ auslösen kann — so werden die Daten im Hintergrund erfasst, ohne die Hauptschleife zu blockieren (und ganz ohne Hardware-Timer).

### Wichtige Hardware-Fakten

- **Anschluss:** Hardware-Interrupt-Pin (Digital-Pin `D2` oder `D3` auf dem ATmega328P).
- **Protokoll:** NEC `32-Bit`.
- **Logikspannung:** `3,3V` oder `5V`
- **Signalfluss:** IR-Licht ➔ IR-Empfänger ➔ Hardware-Interrupt ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ir_receiver_21_button.h`

Diese Bibliothek versteckt die Mikrosekunden-Zeitmessung und verwaltet die Hardware-Interrupts automatisch im Hintergrund. Zudem enthält sie das fertige Wörterbuch für alle 21 Tasten (z. B. `IR_BTN_POWER`, `IR_BTN_MODE`).

**Verwendung:** `#include <kcomp_ir_receiver_21_button.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initIRReceiver(uint8_t interruptPin)` | **Setup:** Startet die Hintergrund-Erkennung. **MUSS** auf dem ATmega328P an Pin `2` oder `3` hängen. Einmal in `setup()` aufrufen. |
| `bool isIRAvailable()` | **Prüfen:** Gibt genau einmal `true` zurück, sobald ein neuer, vollständiger `32-Bit`-Tastencode empfangen wurde. |
| `uint32_t getIRCommand()` | **Lesen:** Liefert den rohen Hexcode der zuletzt gedrückten Taste. |

### 📝 Beispielprogramm

Dieses Programm startet den IR-Empfänger und ordnet Tastendrücke per `switch`-Anweisung direkt K-Comp-Hardware-Reaktionen zu.

```c
#include <kcomp_ir_receiver_21_button.h>
#include <kcomp_buzzer.h>
#include <kcomp_led.h>

#define IR_PIN 2 // Der IR-Empfaenger MUSS an Pin 2 oder 3 liegen

void setup() {
  Serial.begin(115200);
  initBuzzer();
  initLed();              // 1. K-Comp-Hardware initialisieren
  initIRReceiver(IR_PIN); // 2. Hintergrund-IR-Engine starten
  Serial.println("IR System Online! Press a button...");
}

void loop() {
  updateBuzzer(); // Audio-Engine im Hintergrund weiterlaufen lassen

  // 3. Pruefen, ob eine neue Taste gedrueckt wurde
  if (isIRAvailable()) {
    // 4. Tastencode abrufen
    uint32_t irCommand = getIRCommand();

    // 5. Befehl ueber das eingebaute Woerterbuch auswerten
    switch (irCommand) {
      case IR_BTN_POWER:
        Serial.println("POWER Pressed!");
        setLedOff();
        playBuzzerBeep(200, 500); // Tiefer, langer Ton
        break;
      case IR_BTN_VOL_UP:
        Serial.println("VOLUME UP Pressed!");
        setLed(100);
        playBuzzerBeep(1200, 100); // Hoher, kurzer Ton
        break;
      case IR_BTN_VOL_DOWN:
        Serial.println("VOLUME DOWN Pressed!");
        setLed(10);
        playBuzzerBeep(400, 100); // Mittlerer, kurzer Ton
        break;
      default: // Unbekannte oder gehaltene Tasten ignorieren
        setLedOff();
        break;
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **IRReceiver_DecodeRemote** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Das Interrupt-Limit:__ Die Bibliothek nutzt eine spezielle Hardware-Funktion des ATmega328P, um die Pulse im Hintergrund zu messen.
  - __Die Lösung:__ Hardware-Interrupts existieren nur an Digital-Pin `2` und `3`. Schließt du den Empfänger an Pin `4` an, blinkt zwar die rote LED am Modul, aber der Code bleibt komplett blind!
- __`loop()` reaktionsschnell halten:__ Gehaltene Tasten senden NEC-Repeat-Frames, die den Bitsammler zurücksetzen — vermeide lange `delay()`-Pausen und frage `isIRAvailable()` regelmäßig ab.
- __Kein Timer-Konflikt:__ Da die Zeitmessung per `micros()` im Pin-Interrupt läuft, kollidiert der Treiber nie mit PWM- oder Buzzer-Timern.

## Lab Tasks

1. **Hexcode-Inspektor:** Starte `IRReceiver_DecodeRemote` an `D2` und notiere die Hexcodes von `IR_BTN_0` bis `IR_BTN_9`.
2. **LED-Dimmer per Fernbedienung:** Steuere die LED-Helligkeit mit `IR_BTN_VOL_UP` und `IR_BTN_VOL_DOWN` schrittweise zwischen `0%` und `100%`.
3. **Interrupt-Pin-Test:** Stecke die Signalleitung kurz auf `D4`, beobachte die blinkende Modul-LED ohne serielle Ausgabe und stecke sie wieder auf `D2` zurück.
