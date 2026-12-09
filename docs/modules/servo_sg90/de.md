---
slug: servo_sg90
driverId: servo_sg90
componentId: sg90-180
componentIds:
  - sg90-180
  - sg90-360
  - hcsr04-sg90
icon: "⚙️"
locale: de
title: "SG90 Mikro-Servo"
runningHeader: "K-Comp V2 – SG90 Mikro-Servo und kcomp_servo_sg90.h"
pitfallsHeading: "⚠️ Typischer Fehler: „Falsche Funktion, falscher Servo“"
electrical: "5V Versorgung (eigene 5V-Quelle ab 2 Servos / Last), 50-Hz-Puls (544–2400 µs) an beliebigem Digital-Ausgang"
flowDir: out
flow:
  - "MCU"
  - "Orange Signalleitung"
  - "Interne Servo-Regelung"
  - "DC-Motor & Getriebe"
  - "Mechanische Drehung"
flowNote: "Die Pulsdauer (544–2400 µs alle 20 ms) bestimmt Winkel oder Drehgeschwindigkeit."
hardwarePitfalls:
  - id: servo-hw-brownout
    severity: critical
    category: power
    text: "Blockierte oder mehrere SG90 ziehen Spitzen von 500–700 mA und können die MCU am USB-Port neu starten; ab 2 Servos eigene 5V-Quelle mit gemeinsamem GND nutzen."
  - id: servo-hw-mechanical-stop
    severity: warning
    category: physics
    text: "Das Überdrücken der 0°/180°-Anschläge beschädigt das Kunststoffgetriebe."
ideasByComponent:
  sg90-180:
    - "Roboterarm / Schwenk-Neige-Kopf (2–3 Servos)"
    - "Automatischer Schranken oder Süßigkeiten-Spender"
    - "Analoge Zeigeranzeige"
  sg90-360:
    - "Mini-Seilwinde oder Aufzug"
    - "Langsamer Drehteller / Präsentationsständer"
    - "Kompakter 2-Rad-Mini-Rover"
  hcsr04-sg90:
    - "180°-Sonar-Radar am OLED"
    - "Autonomer Hindernis-Scanner für Roboter"
    - "Bewegungswinkel-Tracker"
---

## Hardware & Physics

### ⚙️ Was ist das?

Der **SG90 Mikro-Servo** ist ein kleiner, leichter Motor für präzise Bewegungen. Anders als ein normaler Gleichstrommotor, der frei dreht, kann man einem Servo genau sagen, wohin er zeigen oder wie schnell er drehen soll. Sie werden von Roboterarmen bis zu Antriebsrädern eingesetzt.

### ⚡ Elektrische Erklärung

Servos werden alle `20ms` (`50 Hz`) über einen bestimmten elektrischen Impuls gesteuert, ähnlich einem **PWM-Signal**.

- __Adern:__ Der Servo hat üblicherweise drei Leitungen: [Braun (GND/0V)]{.wire-brown}, [Rot (Strom/5V)]{.wire-red} und [Orange (Steuersignal)]{.wire-orange}.
- __Signal:__ Die **MCU** sendet Impulse über die orange Leitung (`544–2400 µs`). Die Dauer (Breite) dieses Impulses sagt dem Servo, welchen Winkel er halten oder wie schnell er drehen soll.

### Wichtige Hardware-Fakten

- **Anschluss:** Verbunden mit **jedem beliebigen Digital-Ausgangspin** (z. B. `D6` — ein Hardware-PWM-Pin ist *nicht* erforderlich).
- **Servo-IDs:** Unterstützt bis zu 4 Servos (`ID 0` bis `3`) gleichzeitig.
- **Spannung:** `5V` *(ab 2 Servos oder Last eine eigene 5V-Versorgung mit gemeinsamem GND verwenden)*.
- **Signalfluss:** **MCU** ➔ Orange Signalleitung ➔ Interne Servo-Regelung ➔ PWM-Logik ➔ DC-Motor & Getriebe ➔ Mechanische Drehung.

### 🔄 Zwei Arten von Servos

Die Bibliothek unterstützt zwei unterschiedliche Verhaltensweisen:

1. __Standard-Positionier-Servo (`180°`):__ Fährt auf einen bestimmten Winkel zwischen `0°` und `180°` und hält diese Position. Ideal für Gelenke, Riegel oder Lenkungen.
2. __Endlos-Servo (`360°`):__ Dreht sich dauerhaft wie ein Rad. Du steuerst __Geschwindigkeit__ und __Richtung__, nicht die Position.

## Driver & API

### 📚 `kcomp_servo_sg90.h`

Diese Bibliothek bietet eine einfache funktionale Schnittstelle für Positionier- und Endlos-Servos (ohne `Servo.h`).

**Verwendung:** `#include <kcomp_servo_sg90.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initServo(uint8_t id, uint8_t pin, uint8_t type)` | **Setup:** Bindet einen Servo an einen Pin.<br />▪ `id`: Eindeutige ID (`0`–`3`).<br />▪ `pin`: Beliebiger digitaler Ausgangspin (z. B. `6`).<br />▪ `type`: `SERVO_TYPE_180` oder `SERVO_TYPE_360`. |
| `void setServoAngle(uint8_t id, uint8_t angle)` | **Steuerung (nur 180°):** Setzt die Zielposition.<br />▪ `angle`: Zielwinkel in Grad (`0` bis `180`). |
| `void setServoSpeed(uint8_t id, int8_t speed)` | **Steuerung (nur 360°):** Setzt Richtung und Tempo.<br />▪ `speed`: Prozent von `-100` (rückwärts) bis `100` (vorwärts).<br />▪ `0` = Stopp |
| `void stopServo(uint8_t id)` | **Stopp:** Hält den Motor sofort an.<br />▪ Bei `360°`: Setzt Tempo auf `0`.<br />▪ Bei `180°`: Keine Wirkung (Motor hält aktuellen Winkel). |

### 📝 Beispielprogramm

Unten findest du ein einfaches Programm zum Testen eines `180°`-Servos an ID `0`.

```c
#include <kcomp_servo_sg90.h>

#define MY_SERVO_PIN  6
#define MY_SERVO_ID   0

void setup() {
  Serial.begin(115200);

  // Servo 0 an Pin 6 als 180-Grad-Typ initialisieren
  initServo(MY_SERVO_ID, MY_SERVO_PIN, SERVO_TYPE_180);
  Serial.println("Servo Ready!");
}

void loop() {
  // Auf 0 Grad fahren
  setServoAngle(MY_SERVO_ID, 0);
  delay(1000); // Warten, bis der Arm angekommen ist

  // Auf 90 Grad (Mitte) fahren
  setServoAngle(MY_SERVO_ID, 90);
  delay(1000);

  // Auf 180 Grad fahren
  setServoAngle(MY_SERVO_ID, 180);
  delay(1000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **ServoSG90_AngleSweep** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Die Bibliothek enthält Sicherheitsprüfungen. Wenn du versuchst, bei einem __`360°`-Servo__ einen __Winkel__ oder bei einem __`180°`-Servo__ eine __Geschwindigkeit__ zu setzen, wird der Befehl ignoriert.

**Warum?** Ein Winkel-Befehl an einen Rad-Servo ließe ihn einfach mit einer seltsamen Geschwindigkeit drehen, was verwirrend ist. Die Bibliothek verhindert diesen Fehler.

- **Timer1 & Pins `D9`/`D10` (ATmega328P):** Da die Bibliothek im Hintergrund **Timer1** nutzt (damit jeder Digital-Pin funktioniert), ist `analogWrite()`-PWM auf `D9`/`D10` deaktiviert und es gibt Konflikte mit anderen Timer1-Bibliotheken (z. B. RF433).
- **Stromversorgung:** Belastete oder mehrere Servos ziehen `500–700 mA`-Spitzen und können die MCU am USB-Port neu starten — ab 2 Servos eine eigene `5V`-Quelle mit gemeinsamem `GND` verwenden.

## Lab Tasks

1. **Sanfter Schwenk:** Schwenke einen SG90 an `D6` per `millis()` in `5°`-Schritten zwischen `10°` und `170°`.
2. **Zweikanal-Betrieb:** Steuere zwei Servos (`ID 0` an `D6`, `ID 1` an `D7`) gegenläufig.
3. **Schutz- & Timer1-Check:** Prüfe, dass `setServoSpeed()` bei `SERVO_TYPE_180` ignoriert wird und erkläre die `D9`/`D10`-Timer1-Sperre.
