---
slug: vibration_motor
driverId: vibration_motor
componentId: vib-motor
icon: "〰️"
locale: de
title: "Mini-Vibrationsmotor-Modul"
runningHeader: "K-Comp V2 – Mini-Vibrationsmotor-Modul und kcomp_vibration_motor.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung, Transistor-Breakout-Platine, Hardware-PWM-Pin (ATmega328P: D3, D5, D6, D9, D10, D11)"
flowDir: out
flow:
  - "MCU"
  - "PWM-Steuersignal (Digital-Pin)"
  - "Breakout-Platine (Transistor)"
  - "5V Motorleistung"
  - "Vibrationsmotor"
flowNote: "Schnelles Ein-/Ausschalten von 5V per PWM steuert über den Schalttransistor die Drehzahl des Exzentermotors."
hardwarePitfalls:
  - id: vib-hw-stall-threshold
    severity: warning
    category: physics
    text: "PWM-Werte unter ca. 80–100 lassen den Motor oft nur brummen, da das Drehmoment die Haftreibung des Unwuchtgewichts nicht überwindet."
  - id: vib-hw-transistor-required
    severity: critical
    category: power
    text: "Einen nackten DC-Vibrationsmotor niemals direkt an einen MCU-Pin anschließen; immer das Transistor-Breakout zum Schutz vor Überstrom und Induktionsspitzen nutzen."
ideas:
  - "Lautloser tragbarer Timer / Wecker"
  - "Links/Rechts-Vibrations-Navigator (mit 2 Motoren!)"
  - "Treffer- / Kollisions-Feedback für Spiele"
---

## Hardware & Physics

### 〰️ Was ist das?

Das **Vibrationsmodul** ist ein winziger Gleichstrommotor mit einem exzentrischen Gewicht (Unwucht) auf der Welle. Wenn der Motor dreht, bringt das ungleichmäßige Gewicht das gesamte Modul kräftig zum Vibrieren. Es ist genau dieselbe Technik, die in Gamecontrollern und Smartphones für haptisches Feedback steckt.

### ⚡ Elektrische Erklärung

- __Das Breakout-Board (Schutzschaltung):__ Wenn der Motor läuft, zieht er relativ viel Strom, und beim Abschalten entsteht eine Gegeninduktions-Spannungsspitze. Würdest du den Motor direkt an den Mikrocontroller anschließen, würde der Pin sofort zerstört werden. Deshalb sitzt ein **Transistor** auf dem Modul: Er wirkt wie ein elektronisches Schleusentor, über das die **MCU** den Motorstrom sicher schalten kann.
- __PWM (Pulsweitenmodulation):__ Um die Vibrationsstärke zu regeln, senken wir nicht die Spannung. Stattdessen schalten wir die `5V`-Versorgung hunderte Male pro Sekunde (`~490–980 Hz`) EIN und AUS. Über die Breite dieser EIN-Impulse steuern wir die Drehzahl des Motors.

### Wichtige Hardware-Fakten

- **Anschluss:** Verbunden mit einem **Digitalen PWM-Pin** (z. B. `D6`; Hardware-PWM-Pins auf ATmega328P: `D3`, `D5`, `D6`, `D9`, `D10`, `D11`).
- **Spannung:** Arbeitet mit `5V`.
- **Signalfluss:** **MCU** ➔ PWM-Steuersignal (Digital-Pin) ➔ Breakout-Platine (Transistor) ➔ „Hochstrom“-Versorgung ➔ Vibrationsmotor.

## Driver & API

### 📚 `kcomp_vibration_motor.h`

Mit dieser Bibliothek kannst du eine dauerhafte Vibrationsstärke setzen oder kurze, nicht-blockierende Haptik-„Klicks“ auslösen, ohne den Rest deines Programms anzuhalten.

**Verwendung:** `#include <kcomp_vibration_motor.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initVibrationMotor(uint8_t pin)` | **Setup:** Initialisiert den Motor am angegebenen PWM-Pin.<br />▪ `pin`: Hardware-PWM-fähiger Ausgangspin (z. B. `6`). |
| `void setVibrationMotor(uint8_t intensity)` | **Aktion:** Schaltet den Motor dauerhaft auf eine Stärke ein (und bricht aktive Impulse ab).<br />▪ `intensity`: `0` (aus) bis `255` (volle Leistung). |
| `void stopVibrationMotor()` | **Aktion:** Unterbricht sofort die Stromzufuhr und bricht aktive Impulse ab. |
| `void pulseVibrationMotor(uint8_t intensity, uint16_t durationMs)` | **Aktion:** Startet einen zeitbegrenzten, nicht-blockierenden Haptik-Impuls.<br />▪ `intensity`: `0` bis `255`.<br />▪ `durationMs`: Dauer in ms (z. B. `200` für einen kurzen Klick). |
| `void updateVibrationMotor()` | **Der Arbeiter:** Wenn du die Impulsfunktion nutzt, **MUSST** du diese Funktion dauerhaft in `loop()` aufrufen. Sie prüft die Uhr und schaltet den Motor nach Ablauf ab. |

### 📝 Beispielprogramm

Dieses Programm zeigt Dauerbetrieb und nicht-blockierende Haptik-Impulse über den Seriellen Monitor.

```c
#include <kcomp_vibration_motor.h>

#define VIB_PIN 6 // Muss ein PWM-fähiger Pin sein

void setup() {
  Serial.begin(115200);
  initVibrationMotor(VIB_PIN);
  Serial.println("Send '1' for a short click.");
  Serial.println("Send '2' for a long, heavy rumble.");
  Serial.println("Send '3' to turn ON permanently at 50% power.");
  Serial.println("Send '0' to stop all vibration.");
}

void loop() {
  // WICHTIG: Muss in loop() aufgerufen werden, WENN pulseVibrationMotor genutzt wird!
  updateVibrationMotor();

  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while(Serial.available()) Serial.read(); // Seriellen Puffer leeren

    if (cmd == '1') {
      Serial.println("Short Click (Max Power, 100ms)");
      pulseVibrationMotor(255, 100);
    } else if (cmd == '2') {
      Serial.println("Heavy Rumble (Power 150, 800ms)");
      pulseVibrationMotor(150, 800);
    } else if (cmd == '3') {
      Serial.println("Permanent ON (Power 127)");
      setVibrationMotor(127); // 127 ist genau die Hälfte von 255
    } else if (cmd == '0') {
      Serial.println("Emergency Stop.");
      stopVibrationMotor();
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **VibrationMotor_HapticPulses** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Die „Anlauf-Schwelle“ (Er brummt, aber vibriert nicht):__ Bei `setVibrationMotor(20)` dreht sich der Motor nicht. Die Magnetkraft reicht noch nicht aus, um die Haftreibung des Unwuchtgewichts zu überwinden.
  - **Die Lösung:** Verwende eine Intensität von mindestens `80` bis `100`, damit das Gewicht sicher anläuft.
- __Die endlose Vibration:__ Wenn du `pulseVibrationMotor(255, 500)` aufrufst und der Motor nicht mehr aufhört zu brummen, fehlt die Arbeiter-Funktion (oder wird durch `delay()` blockiert).
  - **Die Lösung:** Stelle sicher, dass `updateVibrationMotor();` in `loop()` steht. Wenn die MCU nicht ständig auf die Uhr schaut, erfährt sie nie, wann der Motor abgeschaltet werden soll.
- __PWM-Pin & Timer1-Verträglichkeit:__ Immer einen Hardware-PWM-Pin nutzen (`D3`, `D5`, `D6`, `D9`, `D10`, `D11` auf ATmega328P) und `D9`/`D10` meiden, wenn gleichzeitig Timer1-Treiber wie `kcomp_servo_sg90.h` verwendet werden.

## Lab Tasks

1. **Anlaufschwelle bestimmen:** Erhöhe `setVibrationMotor()` in `10`er-Schritten von `40` bis `140`, um den genauen Startwert deines Moduls zu ermitteln.
2. **Doppel-Klick-Alarm:** Löse zwei `100 ms`-Impulse bei `255` mit `150 ms` Pause per `millis()` und `updateVibrationMotor()` ganz ohne `delay()` aus.
3. **Taster-Haptik:** Kombiniere den Motor an `D6` mit einem Taster, sodass kurze Klicks `pulseVibrationMotor(255, 100)` und langes Halten `setVibrationMotor(150)` auslösen.
