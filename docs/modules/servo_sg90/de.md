---
slug: servo_sg90
driverId: servo_sg90
componentId: sg90-180
locale: de
title: "SG90 Mikro-Servo (180° Positionier-Servo)"
subtitle: "50-Hz-pulsweiten-gesteuerter Mikro-Aktor mit interner Positionsregelung"
electrical: "4,8 V–6,0 V Versorgung (100–250 mA Betrieb, bis 500–700 mA Blockierstrom), 50-Hz-Steuerpuls (544–2400 µs Pulsbreite, 20-ms-Rahmen)"
flowDir: out
flow:
  - "MCU"
  - "50-Hz-Steuerpuls (544–2400 µs)"
  - "Interne Servo-Regelung"
  - "DC-Motor & Getriebe"
  - "Wellenwinkel (0°–180°)"
flowNote: "Ein internes Potentiometer regelt die Welle im geschlossenen Regelkreis auf die vorgegebene Pulsbreite."
hardwarePitfalls:
  - id: servo-hw-brownout
    severity: critical
    category: power
    text: "SG90-Blockierströme erreichen 500–700 mA; mehrere oder belastete Servos am USB-5-V-Port verursachen MCU-Resets (Brown-out). Eigene 5-V-Versorgung mit gemeinsamem GND nutzen."
  - id: servo-hw-mechanical-stop
    severity: warning
    category: physics
    text: "Mechanisches Blockieren an den 0°/180°-Anschlägen beschädigt das Kunststoffgetriebe und führt zu dauerhaft hohem Blockierstrom."
---

## Hardware & Physics

Der **SG90 Mikro-Servo** ist ein kompakter geregelter Drehaktor aus DC-Motor, mehrstufigem Getriebe, internem Positionspotentiometer und Regel-IC. Anders als beim Dimmen einer LED zählt nicht das Tastverhältnis von 0–100 %, sondern die **exakte HIGH-Pulsdauer** innerhalb eines **20-ms-Rahmens (50 Hz)**:

- **~544 µs Puls:** 0° Endlage
- **1500 µs Puls:** 90° Mittelstellung (bzw. Stillstand bei 360°-Endlos-Servos)
- **~2400 µs Puls:** 180° Endlage

### Anschluss & Leistungsbedarf

| Aderfarbe | Signal | Anschluss |
| :--- | :--- | :--- |
| Braun | `GND` | Gemeinsame Masse (0 V) — externe Versorgungsmasse immer mit MCU-GND verbinden |
| Rot | `VCC` | 5-V-Versorgung (ab 2 Servos oder Last eigene 5-V-Quelle verwenden) |
| Orange | `SIG` | Steuerpuls-Ausgang der **MCU** |

## Driver & API

Mit `#include <kcomp_servo_sg90.h>` wird der abhängigkeitsfreie Treiber für bis zu **4 unabhängige Servokanäle (`id = 0..3`)** ohne `Servo.h` eingebunden:
- **ATmega328P:** Nutzt eine eigene **Timer1-Compare-ISR (`TIMER1_COMPA`)** mit direktem Port-Register-Zugriff — daher funktioniert **jeder beliebige digitale Ausgangspin** (kein Hardware-PWM-Pin nötig!). Durch die exklusive Timer1-Belegung ist `analogWrite()`-PWM auf **`D9` und `D10` deaktiviert** und der Treiber kollidiert mit anderen Timer1-Treibern (z. B. RF433).
- **ESP32-S3:** Erzeugt 14-Bit-50-Hz-Signale per Hardware-LEDC auf jedem ausgangsfähigen GPIO.

### Öffentliche Makros & Funktionen

| Symbol | Phase | Beschreibung |
| :--- | :--- | :--- |
| `SERVO_TYPE_180` / `SERVO_TYPE_360` / `SERVO_MAX_COUNT` | Makro | Typkonstanten (`0`, `1`) und Kanalanzahl (`4`) |
| `bool initServo(uint8_t id, uint8_t pin, uint8_t type)` | `init` | Bindet Kanal `0..3` an einen digitalen Ausgangspin und setzt 1500-µs-Neutralpuls |
| `void setServoAngle(uint8_t id, uint8_t angle)` | `act` | Fährt einen `SERVO_TYPE_180`-Kanal auf `0..180°` (544–2400 µs); bei 360° ignoriert |
| `void setServoSpeed(uint8_t id, int8_t speed)` | `act` | Setzt `-100..+100 %` bei `SERVO_TYPE_360`; bei 180° ignoriert |
| `void stopServo(uint8_t id)` | `act` | Stoppt einen `SERVO_TYPE_360`-Servo (1500 µs); `SERVO_TYPE_180` hält seinen Winkel |

### Minimalbeispiel Positionierung

```c
#include <kcomp_servo_sg90.h>

#define SERVO0_ID  0
#define SERVO0_PIN 6

void setup() {
  initServo(SERVO0_ID, SERVO0_PIN, SERVO_TYPE_180);
  setServoAngle(SERVO0_ID, 90);
}

void loop() {
  setServoAngle(SERVO0_ID, 0);
  delay(1000);
  setServoAngle(SERVO0_ID, 90);
  delay(1000);
  setServoAngle(SERVO0_ID, 180);
  delay(1000);
}
```

## Pitfalls

- **Timer1 deaktiviert PWM auf `D9`/`D10` (ATmega328P):** `kcomp_servo_sg90` niemals zusammen mit `analogWrite()` auf `D9`/`D10` oder RF433-Timer1-Treibern einsetzen.
- **Kein Hardware-PWM-Pin nötig:** Anders als `analogWrite()` arbeitet `initServo()` an jedem digitalen Ausgangspin (nur `D0`/`D1` für Serial freihalten).
- **Spannungseinbrüche (Brown-out):** Schnelle Richtungswechsel oder blockierte Hörner ziehen bis zu 700 mA. Bei MCU-Resets eine getrennte 5-V-Versorgung (gemeinsames GND) und optional einen 470-µF-Stützkondensator einsetzen.
- **Typprüfung ignoriert falsche Aufrufe:** `setServoAngle()` auf einem `SERVO_TYPE_360`-Kanal (oder `setServoSpeed()` auf `SERVO_TYPE_180`) wird sicher ignoriert.

## Lab Tasks

1. **Aufgabe 1 — Sanfter Schwenk ohne Anschlag (Basis):** Schließe einen SG90 an `D6` an, schwenke per `millis()` (ohne blockierendes `delay()`) in `5°`-Schritten zwischen `10°` und `170°` und prüfe, dass der Servo an den Endpunkten nicht brummt.
2. **Aufgabe 2 — Synchroner Zweikanal-Betrieb (Erweiterung):** Betreibe zwei Servos (`id = 0` an `D6`, `id = 1` an `D7`) gegenläufig (`angle` bzw. `180 - angle`) und achte auf die Stromversorgung sowie freie `D9`/`D10`-Pins.
3. **Aufgabe 3 — Timer1- & Typ-Diagnose (Fehlersuche):** Teste gezielt einen `setServoSpeed()`-Aufruf auf einem `SERVO_TYPE_180`-Kanal und erkläre anhand der Timer1-Register, warum ein LED-Fade per `analogWrite()` auf `D9` nach `initServo()` nicht mehr funktioniert.
