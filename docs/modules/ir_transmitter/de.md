---
slug: ir_transmitter
driverId: ir_transmitter
componentId: ir-tx
icon: "🔦"
locale: de
title: "Infrarotsender (IR-LED)"
runningHeader: "K-Comp V2 – Infrarotsender und kcomp_ir_transmitter.h"
pitfallsHeading: "⚠️ Typische Fehler – Blinkt meine IR-LED überhaupt?"
electrical: "5V/3,3V Digitalausgang für 940-nm-IR-LED (mit Vorwiderstand oder Transistorstufe), Bit-Banging 38/40-kHz-Träger"
flowDir: out
flow:
  - "MCU"
  - "Bit-Banging 38/40-kHz-Signal"
  - "IR-LED (940 nm)"
  - "Zielgerät (TV / Empfänger)"
flowNote: "Bit-Banging per micros()/delayMicroseconds() moduliert einen 38- oder 40-kHz-Träger ganz ohne Hardware-Timer-Konflikte."
hardwarePitfalls:
  - id: ir-tx-hw-invisible-light
    severity: tip
    category: physics
    text: "940-nm-Infrarotlicht ist für Menschen unsichtbar; per Smartphone-Kamera lässt sich das violette Blinken der IR-LED prüfen."
  - id: ir-tx-hw-resistor-range
    severity: warning
    category: wiring
    text: "Immer einen Vorwiderstand (z. B. 100 Ω) oder ein IR-Modul mit Transistorstufe verwenden; direkter GPIO-Betrieb begrenzt die Reichweite auf ~1–2 m."
ideas:
  - "Universal-Beamer-Fernbedienung"
  - "Infrarot-Lasertag-Sender (mit IR-Empfänger)"
  - "Geheime IR-Nachrichten zwischen zwei Boards"
---

## Hardware & Physics

### 🔦 Was ist das?

Der **Infrarotsender** ist eine spezielle **IR-LED** (`940 nm` Wellenlänge), die deinen Mikrocontroller in eine programmierbare Universalfernbedienung verwandelt. Statt sichtbarem Licht sendet sie schnelle, unsichtbare Lichtimpulse an Fernseher, Beamer oder eine zweite **MCU** mit IR-Empfänger.

### ⚡ Elektrische Erklärung

Damit Sonnenlicht und Raumbeleuchtung deinen Fernseher nicht stören, versteckt jedes Fernbedienungsprotokoll seine Bits in einer hochfrequenten Trägerwelle:

- __Modulierter Träger (`38 kHz` / `40 kHz`):__ Während eines „Mark“-Pulses schaltet die **MCU** die IR-LED `38.000`-mal pro Sekunde ein und aus (NEC, Samsung, Acer) bzw. `40.000`-mal pro Sekunde (Sony SIRC). Während einer „Space“-Pause bleibt die LED aus.
- __Timer-freies Bit-Banging:__ Anders als klassische IR-Bibliotheken, die `Timer2` belegen und PWM oder Buzzer stören, erzeugt dieser Treiber den Träger rein per `micros()` und `delayMicroseconds()`. Du kannst die IR-LED an **jeden beliebigen Digitalausgang** anschließen.
- __Protokoll-Unterschiede:__ NEC/Acer starten mit `9 ms`, Samsung mit `4,5 ms`, und Sony sendet `12-Bit`-Frames `3`-mal hintereinander bei `40 kHz`.

### Wichtige Hardware-Fakten

- **Anschluss:** Beliebiger digitaler Ausgangspin (z. B. `D2` oder `D3` — kein PWM-Pin nötig).
- **Unterstützte Protokolle:** `38 kHz` NEC (`21-Tasten` & Acer), `38 kHz` Samsung, `40 kHz` Sony SIRC (`12-Bit`).
- **Wellenlänge & Spannung:** `940 nm` IR-LED, `3,3V` oder `5V` Logik (mit Vorwiderstand oder Treibertransistor).
- **Signalfluss:** **MCU** ➔ Bit-Banging `38/40-kHz`-Signal ➔ IR-LED (`940 nm`) ➔ Zielgerät (TV / Empfänger).

## Driver & API

### 📚 `kcomp_ir_transmitter.h`

Diese Bibliothek übernimmt die exakten Mikrosekunden-Trägerschleifen und bringt fertige `#define`-Tabellen für 21-Tasten-NEC (`IR_BTN_*`), Sony-TVs (`SONY_BTN_*`), Samsung-TVs (`SAMSUNG_BTN_*`) und Acer-Beamer (`ACER_BTN_*`) mit.

**Verwendung:** `#include <kcomp_ir_transmitter.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initIRTransmitter(uint8_t pin)` | **Setup:** Konfiguriert `pin` als `OUTPUT` und setzt ihn auf `LOW`, sodass die IR-LED aus startet.<br />▪ `pin`: Beliebiger digitaler Ausgangspin (z. B. `2`). |
| `void sendIR21Button(uint32_t hexCode)` | **NEC (`38 kHz`):** Sendet einen `32-Bit`-NEC-Frame (`9 ms` / `4,5 ms` Header, MSB zuerst).<br />▪ `hexCode`: z. B. `IR_BTN_POWER`, `IR_BTN_VOL_UP`. |
| `void sendIRSonyTV(uint32_t hexCode)` | **Sony SIRC (`40 kHz`):** Sendet einen `12-Bit`-Frame (LSB zuerst) `3`-mal mit `45 ms` Abstand.<br />▪ `hexCode`: z. B. `SONY_BTN_POWER`, `SONY_BTN_MUTE`. |
| `void sendIRSamsungTV(uint32_t hexCode)` | **Samsung (`38 kHz`):** Sendet einen `32-Bit`-Samsung-TV-Frame (`4,5 ms` / `4,5 ms` Header).<br />▪ `hexCode`: z. B. `SAMSUNG_BTN_POWER`, `SAMSUNG_BTN_VOL_UP`. |
| `void sendIRAcerBeamer(uint32_t hexCode)` | **Acer (`38 kHz`):** Sendet einen erweiterten `32-Bit`-NEC-Frame für Acer-Beamer.<br />▪ `hexCode`: z. B. `ACER_BTN_POWER`, `ACER_BTN_SOURCE`, `ACER_BTN_HIDE`. |

### 📝 Beispielprogramm

Dieses kompakte Programm sendet IR-Befehle für Samsung, Sony oder einen 21-Tasten-Empfänger direkt über den Seriellen Monitor.

```c
#include <kcomp_ir_transmitter.h>

#define IR_TX_PIN 2 // Jeder digitale Ausgangspin funktioniert!

void setup() {
  Serial.begin(115200);
  initIRTransmitter(IR_TX_PIN);
  Serial.println("--- IR Transmitter Ready ---");
  Serial.println("Send '1'=Samsung Power, '2'=Sony Mute, '3'=NEC Power");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == '1') {
      Serial.println("Sending Samsung TV POWER...");
      sendIRSamsungTV(SAMSUNG_BTN_POWER);
    } else if (cmd == '2') {
      Serial.println("Sending Sony TV MUTE...");
      sendIRSonyTV(SONY_BTN_MUTE);
    } else if (cmd == '3') {
      Serial.println("Sending 21-Button NEC POWER...");
      sendIR21Button(IR_BTN_POWER);
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Fernbedienungs-Programm mit OLED-Menü **IRTransmitter_SendCodes** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __„Es passiert nichts – ist die LED defekt?“ (Der Kamera-Trick):__ Das menschliche Auge sieht kein `940-nm`-Infrarotlicht.
  - __Die Lösung:__ Öffne deine Smartphone-Kamera (Frontkameras haben meist schwächere IR-Filter) und richte sie auf die IR-LED, während `sendIR21Button()` läuft — am Display siehst du hellviolettes Blinken!
- __Kurze Reichweite & Sichtlinie:__ Eine nackte IR-LED direkt an einem `20-mA`-MCU-Pin reicht nur `~1–2 m` bei direkter Ausrichtung. Für Wohnzimmer-Reichweite ein IR-Modul mit Transistorstufe verwenden.
- __Blockierende Sendezeit:__ Jeder Frame blockiert die CPU für `~65–70 ms` (NEC/Samsung/Acer) bzw. `~180 ms` (Sony `3x`-Wiederholung). Das ist normal, und es werden keine Hardware-Timer (`Timer1`/`Timer2`) belegt.

## Lab Tasks

1. **Smartphone-Kamera-Test:** Schließe die IR-LED an `D2` an, sende jede Sekunde `IR_BTN_POWER` und prüfe das violette Blinken über die Handykamera.
2. **Board-zu-Board-IR-Funk:** Verbinde ein Board mit `sendIR21Button()` und ein zweites Board mit `IRReceiver_DecodeRemote` und übertrage `IR_BTN_1`..`IR_BTN_3`.
3. **OLED-TV-Fernbedienung:** Starte `IRTransmitter_SendCodes` und ergänze das OLED-Menü um `ACER_BTN_HIDE` über `sendIRAcerBeamer()`.
