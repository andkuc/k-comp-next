---
slug: motor_i2c
driverId: motor_i2c
componentId: tb6612fng
icon: "🚗"
locale: de
title: "Dual-DC-Motortreiber-Shield (I²C / TB6612FNG — HW-648 V1.0.1)"
runningHeader: "K-Comp V2 – Dual-DC-Motor-Shield (TB6612FNG) und kcomp_motor_i2c.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V Logik (+3V3), I2C-Bus (Standard 0x30; Alt. 0x2F/0x2E/0x2D), externe Motorspannung VM 4,5V–13,5V DC"
flowDir: out
flow:
  - "MCU"
  - "I2C-Bus (0x30)"
  - "STM32-Übersetzer"
  - "TB6612FNG H-Brücken"
  - "Externe Versorgung (VM)"
  - "Motoren A & B"
flowNote: "Der STM32 auf dem Shield decodiert I2C-Befehle und steuert beide TB6612FNG-H-Brücken aus der externen VM-Quelle."
hardwarePitfalls:
  - id: motor-i2c-hw-external-vm
    severity: critical
    category: power
    text: "VM niemals vom 5V-Pin der MCU versorgen; Anlaufstromspitzen starten das Board neu. Immer eigenen 4,5–13,5-V-Akkupack oder Netzteil mit gemeinsamem GND nutzen, für TT-Motoren höchstens 6 V."
  - id: motor-i2c-hw-3v3-logic
    severity: critical
    category: power
    text: "Die Logikversorgung (+3V3) darf nur 3,3V erhalten — niemals 5V oder VM an den 3V3-Pin legen."
  - id: motor-i2c-hw-jumpers
    severity: warning
    category: wiring
    text: "Auf der Rückseite des Shields prüfen, dass der mittlere STBY-Pad mit I2C gebrückt und die RST-Lötbrücke geschlossen ist."
ideas:
  - "2WD- oder 4WD-Roboterauto"
  - "Ferngesteuerter Rover"
  - "Motorisiertes Mini-Förderband"
---

## Hardware & Physics

### ⚙️ Was ist das?

Mit dem **I²C Dual-Motortreiber-Shield (HW-648 V1.0.1)** steuerst du bis zu zwei Gleichstrommotoren (oder vier Motoren durch Kaskadieren zweier Shields). Du kannst Tempo, Drehrichtung, Bremsmodus sowie zeit- und winkelgesteuerte Bewegungen mit einfachen Befehlen festlegen.

### ⚡ Elektrische Erklärung

Ein Mikrocontroller-Pin liefert nur winzige Ströme — viel zu wenig für einen Motor. Dieses Shield löst das Problem mit zwei Chips im Zusammenspiel:

- __Der I²C-Übersetzer (STM32-Chip):__ Ein kleiner Mikrocontroller sitzt direkt auf dem Shield. Er empfängt I²C-Befehle von der **MCU** und erzeugt lokal die Richtungs- und Geschwindigkeitssignale.
- __Die Doppel-H-Brücke (TB6612FNG):__ Im Treiber-IC stecken zwei H-Brücken (**Kanal A** und **Kanal B**). Der Chip kann die Polarität für Vorwärts- (Uhrzeigersinn) oder Rückwärtslauf umkehren und taktet die Leistung schnell (`PWM`), um die Geschwindigkeit zu regeln.
- __So funktioniert die Winkelsteuerung:__ Anders als ein Servo hat ein DC-Motor keinen Winkelsensor. Die Bibliothek schätzt Drehungen aus einer Kalibrierung (`setMotorTurnCalibration()` oder `setMotorRPM()`), lässt den Motor laufen und bremst ihn in `updateMotors()` automatisch ab, sobald die Zeit abgelaufen ist.

### Wichtige Hardware-Fakten

- **Logik- & I²C-Anschlüsse (5 Leitungen):** Shield `D1` ➔ `SCL` (`A5`), Shield `D2` ➔ `SDA` (`A4`), `GND` ➔ `GND`, `+3V3` ➔ `3,3V` und `RST` ➔ `RESET`.
- **Standard-I²C-Adresse:** `0x30` (`AD0` und `AD1` offen), änderbar auf `0x2F`, `0x2E` oder `0x2D` für ein zweites Shield (4WD).
- **Motorversorgung (`VM`):** `4,5V` bis `13,5V` DC aus einer externen Spannungsquelle, für TT-Motoren höchstens `6V`. Über `15V` geht der Treiberchip kaputt.
- **Signalfluss:** **MCU** ➔ I²C-Bus ➔ STM32-Übersetzer ➔ TB6612FNG H-Brücken ➔ Externe Versorgung (`VM`) ➔ Motoren A & B.

## Driver & API

### 📚 `kcomp_motor_i2c.h`

Diese Bibliothek übernimmt die I²C-Kommunikation, stellt Fahr- und Motorbefehle bereit und verwaltet unabhängige nicht-blockierende Timer für bis zu vier Motoren.

**Verwendung:** `#include <kcomp_motor_i2c.h>`

*Hinweis: Alle für Motor A genannten Funktionen (z. B. `setMotorASpeed()`, `getMotorASpeed()`) existieren genauso für Motor B, C und D (`setMotorBSpeed()`–`setMotorDSpeed()`, `getMotorBSpeed()`–`getMotorDSpeed()`) und sind zur Übersichtlichkeit zusammengefasst.*

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initMotorI2C(uint8_t addr1 = MOTOR_ADDR_0x30, uint8_t addr2 = 0x00U)` | **Setup:** Initialisiert bis zu zwei Motor-Shields (`addr1` Standard `0x30` für Motor A & B; `addr2` Standard `0x00` für 2-Motor-Betrieb, z. B. `0x2D` für C & D). Liefert `true` bei Erfolg. |
| `void updateMotors()` | **Heartbeat:** Muss laufend in `loop()` aufgerufen werden. Überwacht nicht-blockierende Timer und sendet alle 2 s ein I²C-Keep-Alive. |
| `void setMotorASpeed(int16_t speed, uint16_t timeMs = 0U)` | **Motor A (Dauer / Zeit):** Setzt das Tempo von `-100` bis `+100` (`0` = Kurzschlussbremse). Optionales `timeMs > 0` fährt `timeMs` ms ohne zu blockieren (auch für `B`, `C`, `D`). |
| `void driveMotorForward(int16_t speed, uint16_t timeMs = 0U)` | **Vorwärts fahren:** Treibt alle initialisierten Räder mit `speed` (`0` bis `100`) vorwärts, optional `timeMs` ms nicht-blockierend. |
| `void driveMotorBackward(int16_t speed, uint16_t timeMs = 0U)` | **Rückwärts fahren:** Treibt alle initialisierten Räder mit `speed` (`0` bis `100`) rückwärts, optional `timeMs` ms nicht-blockierend. |
| `void turnMotorLeft(int16_t speed, uint16_t timeMs = 0U)` | **Linkskurve:** Stoppt links (`A`/`C`) und fährt rechts (`B`/`D`) mit `speed` vorwärts (optional `timeMs`). |
| `void turnMotorRight(int16_t speed, uint16_t timeMs = 0U)` | **Rechtskurve:** Fährt links (`A`/`C`) mit `speed` vorwärts und stoppt rechts (`B`/`D`) (optional `timeMs`). |
| `void pivotMotorLeft(int16_t speed, uint16_t timeMs = 0U)` | **Links auf der Stelle drehen:** Dreht das Fahrgestell gegen den Uhrzeigersinn mit `speed` (optional `timeMs`). |
| `void pivotMotorRight(int16_t speed, uint16_t timeMs = 0U)` | **Rechts auf der Stelle drehen:** Dreht das Fahrgestell im Uhrzeigersinn mit `speed` (optional `timeMs`). |
| `void setMotorTurnCalibration(uint16_t msFor90Deg, int16_t refSpeed = 60)` | **Drehkalibrierung:** Legt fest, wie viele ms der Roboter für eine `90°`-Drehung bei `refSpeed` braucht (Standard: `450 ms` bei Tempo `60`). |
| `void turnMotorChassisAngle(int16_t degrees, int16_t speed = 60)` | **Fahrgestell-Winkel:** Dreht um `degrees` (`+` rechts, `-` links) bei `speed` (Standard `60`) gemäß Kalibrierung. |
| `void setMotorRPM(uint16_t rpmAtFullSpeed)` | **Wellenkalibrierung:** Setzt die Nenndrehzahl bei `100%` Leistung (z. B. `200` für gelbe TT-Getriebemotoren). |
| `void turnMotorShaftAngle(uint8_t motorId, int16_t degrees, int16_t speed = 60)` | **Wellenwinkel:** Dreht einen einzelnen Motor (`MOTOR_A`..`MOTOR_D`) um geschätzte `degrees` bei `speed` (Standard `60`). |
| `void setMotorInvert(bool invA, bool invB, bool invC = false, bool invD = false)` | **Software-Polarität:** Invertiert einzelne Motoren im Code, um spiegelverkehrte Montage ohne Umverdrahten auszugleichen. |
| `void setMotorTrim(int8_t trim)` | **Drift-Ausgleich:** Trimmt linke (`A`/`C`) gegen rechte Seite (`B`/`D`) von `-100` bis `+100`; negativ drosselt links, positiv drosselt rechts. |
| `void stopMotors()` | **Alle stoppen:** Stoppt alle initialisierten Motoren (`A` bis `D`) sofort per Kurzschlussbremse. |
| `void brakeMotors()` | **Elektronische Bremse:** Legt an allen Motoren die Kurzschlussbremse für sofortigen Halt an. |
| `void coastMotors()` | **Freilauf-Stopp:** Trennt die Motorleistung, sodass alle Motoren sanft auslaufen. |
| `bool isMotorBusy()` | **Statusabfrage:** Liefert `true`, solange noch ein Zeit- oder Winkelbefehl läuft; ideal für Zustandsmaschinen. |
| `int16_t getMotorASpeed()` | **Tempo abfragen (A):** Liefert das aktuelle Zieltempo von Motor A (`-100` bis `+100`; ebenso für `B`, `C`, `D`). |

### 📝 Beispielprogramm

Dieses Beispiel initialisiert ein Motor-Shield an `0x30` und durchläuft vier Grundbewegungen (vorwärts, rückwärts, rechts drehen und Stopp).

```c
#include <kcomp_motor_i2c.h>

void setup() {
    Serial.begin(115200);
    // 1. Motor-Shield an Standardadresse 0x30 initialisieren
    if (!initMotorI2C(MOTOR_ADDR_0x30)) {
        Serial.println("Hardware Error: Motor Shield not found at 0x30!");
        while (1); // Stoppen bei Verkabelungsfehler
    }
    // Optional: Motor B im Code umdrehen, falls gespiegelt montiert
    // setMotorInvert(false, true);
    Serial.println("Motor Shield Ready!");
}

void loop() {
    updateMotors(); // Shield wach halten (verhindert Standby-Sperre)
    Serial.println("Driving forward...");
    driveMotorForward(60); // 2. 1,5 s mit 60% vorwärts fahren
    delay(1500);
    stopMotors(); // 3. Kurz anhalten
    delay(500);
    Serial.println("Driving backward...");
    driveMotorBackward(60); // 4. 1,5 s mit 60% rückwärts fahren
    delay(1500);
    Serial.println("Pivoting right...");
    pivotMotorRight(60); // 5. 1 s mit 60% rechts drehen
    delay(1000);
    Serial.println("Stopped.");
    stopMotors(); // 6. Stoppen und 2 s pausieren
    delay(2000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **MotorI2C_ChassisControl** findest du im K-Comp-Beispiele-Ordner!

💡 **Hinweis:** Wenn du nicht-blockierende Programme brauchst (z. B. Sensoren während der Fahrt auslesen), nutze die Zeit-Varianten wie `driveMotorForward(60, 1500)` zusammen mit `isMotorBusy()` und rufe `updateMotors()` in jedem Schleifendurchlauf auf.

## Pitfalls

- __Motoren (`VM`) niemals über Board-`5V` versorgen:__ Gleichstrommotoren ziehen hohe Anlaufstromspitzen. Wird `VM` an den `5V`-Pin angeschlossen, bricht die Spannung ein und die MCU startet ständig neu. `VM` und `GND` immer an einen eigenen Akkupack oder ein Netzteil anschließen: 4× AA oder höchstens `6V` für TT-Motoren, bis `13,5V` für Motoren, die dafür gebaut sind.
- __`3V3` versorgt die Logik — niemals `5V`:__ Verbinde stets `3,3V` der MCU mit `+3V3` am Shield — und lege niemals `5V` oder `9V` an den `3V3`-Pin!
- __Rückseitige `STBY`- & `RST`-Lötbrücken prüfen:__ Drehe das Shield um und prüfe, dass der mittlere `STBY`-Pad mit `I2C` gebrückt und der `RST`-Jumper geschlossen ist.
- __`updateMotors()` für Zeitbefehle laufend aufrufen:__ Nicht-blockierende Zeit- und Winkelbefehle bremsen nur in `updateMotors()` automatisch ab; gleichzeitig verhindert das `2-s`-Keep-Alive-Paket eine STM32-Standby-Sperre.

## Lab Tasks

1. **Prüfstand-Test:** Starte `MotorI2C_ChassisControl` mit externer `VM`-Versorgung und prüfe Drehrichtung von Motor A/B sowie `brakeMotors()` vs. `coastMotors()`.
2. **Nicht-blockierendes Quadrat:** Fahre viermal `1500 ms` geradeaus und drehe `90°` (`turnMotorChassisAngle(90, 60)`) per `updateMotors()` und `isMotorBusy()` ganz ohne `delay()`.
3. **Geradeauslauf-Abgleich:** Stelle `setMotorInvert()` und `setMotorTrim()` ein, bis das Fahrgestell 1 Meter schnurgerade fährt.
