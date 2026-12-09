---
slug: bmi160
driverId: bmi160
componentId: bmi160
icon: "🧭"
locale: de
title: "6-Achsen-Bewegungssensor (BMI160)"
runningHeader: "K-Comp V2 – 6-Achsen-Bewegungssensor BMI160 und kcomp_bmi160.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V (3,3V-Breakout-Regler), I2C-Bus (SDA/SCL), Standardadresse 0x69 (Alt 0x68)"
flowDir: in
flow:
  - "Bewegung"
  - "BMI160-Chip"
  - "Analogspannung / ADC"
  - "I2C-Daten"
  - "MCU"
flowNote: "Die Schwerkraft verankert Pitch & Roll digital; Yaw wird numerisch aus gyroZ integriert."
hardwarePitfalls:
  - id: bmi160-hw-address-sdo
    severity: warning
    category: wiring
    text: "Standard-I2C-Adresse ist 0x69 (SDO offen/HIGH); Module mit SDO auf LOW nutzen 0x68."
  - id: bmi160-hw-yaw-drift
    severity: warning
    category: physics
    text: "Die Schwerkraft erkennt kein flaches Drehen, daher driftet Yaw (angleZ) langsam und braucht schnelle Abfragen (<= 50 ms)."
ideas:
  - "Kipp-gesteuertes Kugellabyrinth am OLED"
  - "Digitale Wasserwaage"
  - "Schrittzähler / Schüttel-Würfel"
---

## Hardware & Physics

### 🧭 Was ist das?

Der **BMI160** ist eine „6-Achsen“-Inertialmesseinheit (IMU). Er vereint zwei Sensoren in einem winzigen Gehäuse: einen __3-Achsen-Beschleunigungssensor__ (Schwerkraft und Neigung) sowie ein __3-Achsen-Gyroskop__ (Drehgeschwindigkeit). Damit erkennst du, ob das Gerät gekippt, geschüttelt oder gedreht wird, und erhältst die Winkel für __X__, __Y__ und __Z__.

### ⚡ Elektrische Erklärung

- **Beschleunigungssensor:** Misst die Schwerkraft (`9,81 m/s²`). Anhand der Richtung der Erdanziehung berechnet der Chip **Pitch** und **Roll**.
- **Gyroskop:** Misst, wie schnell sich das Gerät in Grad pro Sekunde dreht. Anders als der Beschleunigungssensor interessiert es sich nicht für die Schwerkraft, sondern nur für Drehbewegungen.
- **Kommunikation:** Er nutzt das **I²C-Protokoll** und teilt sich die Leitungen `SDA` und `SCL` mit dem Display.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x69` (`BMI160_ADDR_DEFAULT`, alternativ `0x68` über `BMI160_ADDR_ALT` bei `SDO` = LOW).
- **Logikspannung:** `5V` (Breakout mit eigenem `3,3V`-Regler).
- **Signalfluss:** Bewegung ➔ BMI160-Chip ➔ Analogspannung / ADC ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_bmi160.h`

Diese Bibliothek übernimmt die komplexe Trigonometrie, um aus rohen Beschleunigungswerten Neigungswinkel in Grad zu berechnen.

**Verwendung:** `#include <kcomp_bmi160.h>`

### 📦 Die Datenstruktur

Beim Aufruf von `getBMI160Data()` erhältst du ein `BMI160Data`-Struct mit folgenden Feldern:

| Feld | Typ | Beschreibung |
| :--- | :--- | :--- |
| `accelX` / `Y` / `Z` | `float` | Rohbeschleunigung in `m/s²`. |
| `gyroX` / `Y` / `Z` | `float` | Roh-Drehgeschwindigkeit in `°/s`. |
| `angleX` | `float` | Pitch: Neigung nach vorne/hinten in Grad. |
| `angleY` | `float` | Roll: Neigung nach links/rechts in Grad. |
| `angleZ` | `float` | Yaw: Drehung nach links/rechts (Ausrichtung) in Grad. |
| `temperature` | `float` | Interne Chiptemperatur in `°C`. |

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initBMI160(uint8_t address = BMI160_ADDR_DEFAULT)` | **Setup:** Initialisiert den Sensor (`0x69` Standard oder `0x68` über `BMI160_ADDR_ALT`). Muss in `setup()` aufgerufen werden.<br />▪ Gibt `true` zurück, wenn der Sensor erfolgreich gestartet wurde (Chip-ID `0xD1`). |
| `BMI160Data getBMI160Data()` | **Lesen:** Gibt die aktuellen Bewegungs-, Winkel- und Temperaturdaten zurück. |
| `void resetBMI160Yaw()` | **Reset:** Setzt den Z-Winkel (Yaw) wieder auf Null zurück. |

### 📝 Beispielprogramm

Dieses Programm liest die Neigungswinkel des BMI160 aus und gibt sie im Seriellen Monitor aus.

```c
#include <kcomp_bmi160.h>

void setup() {
  Serial.begin(115200);

  // --- INITIALISIERUNGSPRUEFUNG ---
  // initBMI160() gibt 'true' zurueck, wenn die Chip-ID (0xD1) gefunden wird.
  // Wir stoppen das Programm, falls der Sensor fehlt.
  if (!initBMI160()) {
    Serial.println("CRITICAL ERROR: BMI160 sensor not found!");
    Serial.println("1. Check SDA/SCL wiring.");
    Serial.println("2. Check if the module has power (VCC/GND).");
    // Programm hier anhalten (Endlosschleife).
    while(1);
  }
  Serial.println("Motion Sensor Ready!");
}

void loop() {
  // 1. Aktuelle Daten lesen
  BMI160Data data = getBMI160Data();

  // 2. Winkel ausgeben
  Serial.print("Pitch: "); Serial.print(data.angleX);
  Serial.print(" | Roll: "); Serial.println(data.angleY);

  // 3. Logikbeispiel: Neigung als Steuerung
  if (data.angleX > 30) { Serial.println("Action: MOVING FORWARD"); }
  else if (data.angleX < -30) { Serial.println("Action: BRAKING"); }

  // WICHTIG: Fuer genaue Z-Winkel (Yaw) muss loop() schnell laufen!
  delay(50);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **BMI160_TiltAndYaw** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Es gibt einen wichtigen Unterschied zwischen der Berechnung der X/Y-Winkel und des Z-Winkels:

- __Pitch & Roll (X und Y):__ Sie nutzen die Schwerkraft als „Anker“. Sie sind sehr stabil und driften niemals.
- __Yaw (Z):__ Die Schwerkraft ändert sich nicht, wenn man den Sensor flach auf dem Tisch dreht. Deshalb muss die Bibliothek den Z-Winkel durch Aufsummieren der Gyroskop-Drehraten über die Zeit schätzen (numerische Integration mit `1,0 °/s` Totzone).
- **Die Folge:** Durch winzige Rechenfehler, die sich summieren, „driftet“ der Z-Winkel langsam, selbst wenn der Sensor völlig still liegt. Bau am besten einen Taster ein, der gelegentlich `resetBMI160Yaw()` aufruft. Außerdem muss `getBMI160Data()` mindestens alle __50ms__ aufgerufen werden, um brauchbare Z-Winkel zu erhalten.
- **Adresse `0x69` vs. `0x68`:** Gibt `initBMI160()` `false` zurück, prüfe `SDA`/`SCL` und teste `initBMI160(BMI160_ADDR_ALT)` (`0x68`), falls `SDO` auf LOW liegt.

## Lab Tasks

1. **Digitale Wasserwaage:** Gib `angleX` und `angleY` live bei `115200` Baud aus und schalte eine LED ein, sobald beide Winkel innerhalb von `±3°` liegen.
2. **Yaw-Richtung & Reset:** Gib `angleZ` alle `20 ms` aus und nutze einen Taster für `resetBMI160Yaw()`, um vor einer `90°`-Drehung auf `0°` zu stellen.
3. **Schüttel-Detektor:** Berechne den Betrag der Gesamtbeschleunigung aus `accelX`, `accelY` und `accelZ` und melde kräftiges Schütteln ab `18 m/s²`.
