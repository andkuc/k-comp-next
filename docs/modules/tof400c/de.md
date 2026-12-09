---
slug: tof400c
driverId: tof400c
componentId: vl53l1x
icon: "🎯"
locale: de
title: "Time-of-Flight Laser-Abstandssensor (TOF400C/VL53L1X)"
runningHeader: "K-Comp V2 – Time-of-Flight Laser-Abstandssensor TOF400C/VL53L1X und kcomp_tof400c.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung, I2C-Bus (SDA/SCL), Standardadresse 0x29, 940-nm-Klasse-1-IR-Laser"
flowDir: in
flow:
  - "Infrarot-Laser"
  - "Zielobjekt"
  - "SPAD-Empfänger"
  - "I2C-Daten"
  - "MCU"
flowNote: "Die Laufzeit des 940-nm-Klasse-1-Lasers (~10 ns bei 1,5 m) wird mit dynamischer SPAD-Auswahl in mm berechnet."
hardwarePitfalls:
  - id: tof400c-hw-crosstalk-cap
    severity: critical
    category: physics
    text: "Schutzfolie oder schlecht sitzende schwarze Kappe über der Optik entfernen; streift der Laser den Kunststoff, entsteht optisches Übersprechen („20-cm-Wand“)."
  - id: tof400c-hw-sunlight-and-min
    severity: warning
    category: physics
    text: "Direktes Sonnenlicht blendet den 940-nm-SPAD-Empfänger (im Freien TOF400C_MODE_SHORT nutzen), und Ziele unter 40 mm liegen im Totbereich."
ideas:
  - "Laser-Maßband am OLED"
  - "Personenzähler am Türrahmen"
  - "Roboter-Hinderniserkennung"
---

## Hardware & Physics

### 🎯 Was ist das?

Der **TOF400C** ist ein Langstrecken-Abstandssensor auf Basis des **VL53L1X**-Chips. Er arbeitet wie ein *LIDAR (Light Detection and Ranging)*-System und misst Entfernungen bis `400 cm` mit `mm`-Auflösung.

### ⚡ Elektrische Erklärung

Anders als Ultraschallsensoren (z. B. *HC-SR04*), die Schall verwenden, ist dies ein optischer *Time-of-Flight (ToF)*-Sensor.

- **Der Laser:** Er feuert extrem kurze Pulse unsichtbaren, augensicheren `940-nm`-Infrarot-Laserlichts ab (Laserklasse 1).
- **Die Stoppuhr:** Ein hochempfindliches *SPAD (Single Photon Avalanche Diode)*-Array erkennt das vom Objekt reflektierte Licht. Aus den Nanosekunden der Lichtlaufzeit berechnet der Chip die exakte Distanz!
- __Beispiel:__ Hältst du deine Hand `1,5 m` vor den Sensor, legt der Laserpuls insgesamt `3,0 m` zurück. Die Laufzeit beträgt rund `10 ns`.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x29` (`TOF400C_I2C_ADDR`).
- **Spannung:** Betrieb mit **5V**.
- **Signalfluss:** Infrarot-Laser ➔ Zielobjekt ➔ SPAD-Empfänger ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_tof400c.h`

Diese Bibliothek verwaltet die zahlreichen Tuning-Parameter und die dynamische Empfindlichkeitsanpassung (DSS) des VL53L1X. Sie steuert den Laser automatisch im Hintergrund (`50 ms` Intervall, Standard `TOF400C_MODE_LONG`) und liest fertige Messwerte aus.

**Verwendung:** `#include <kcomp_tof400c.h>`

### 📦 Die Datenstruktur

Anders als Sensoren, die nur eine einzelne Zahl liefern (wie `int`), gibt diese Bibliothek ein `struct` (ein Paket aus Variablen) zurück. Beim Aufruf von `getTOF400CData()` erhältst du:

| Feld | Typ | Beschreibung |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true`, wenn ein Laserpuls erfolgreich reflektiert wurde und `distanceMM` gültig ist. |
| `distanceMM` | `uint16_t` | Die Entfernung zum Ziel in Millimetern (`mm`). |

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initTOF400C(uint8_t address = TOF400C_I2C_ADDR)` | **Setup:** Startet I²C, prüft die Modell-ID (`0xEACC`), bootet die Firmware und lädt die Kalibrierparameter.<br />▪ Gibt `true` zurück, wenn verbunden, sonst `false`. |
| `void setTOF400CMode(TOF400CMode mode)` | **Konfigurieren:** Ändert die maximale Reichweite des Lasers.<br />▪ `mode`: Nutze `TOF400C_MODE_SHORT` (`~1,3 m`), `TOF400C_MODE_MEDIUM` (`~3,0 m`) oder `TOF400C_MODE_LONG` (`~4,0 m`). |
| `TOF400CData getTOF400CData()` | **Daten lesen:** Prüft, ob ein neuer Messwert vorliegt, und liefert das `TOF400CData`-Struct. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor und gibt fortlaufend den Abstand zum nächsten Objekt im Seriellen Monitor aus.

```c
#include <kcomp_tof400c.h>

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("K-Comp Laser LIDAR System");

  if (!initTOF400C()) { // 1. Sensor-Hardware initialisieren
    Serial.println("Error: TOF400C not found. Check I2C wiring!");
    while(1); // Hier stoppen
  }
  // setTOF400CMode(TOF400C_MODE_SHORT); // Optional: Short/Medium setzen
}

void loop() {
  // 2. Sensor abfragen; die Hintergrund-Messung laeuft automatisch
  TOF400CData laser = getTOF400CData();

  // 3. Nur ausgeben, wenn ein neuer Puls gueltig zurueckkam
  if (laser.isValid) {
    Serial.print("Distance: "); Serial.print(laser.distanceMM);
    Serial.println(" mm");
  }
  // Kein delay() noetig! Die isValid-Pruefung steuert das Timing selbst.
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **TOF400C_LaserRanging** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Die „20-cm-Wand“ (Optisches Übersprechen):**
  Funktioniert dein Sensor nur im Bereich `0–20 cm` richtig, liegt *Optisches Übersprechen (Optical Crosstalk)* vor.
  **Die Lösung:** Entferne die schwarze Kappe (oder Schutzfolie) über dem Sensor. Der Laser streift sonst die Kunststoffkante.
- **Das „Sonnenlicht-Blindheits“-Problem:**
  Nimmst du den Sensor an einem sonnigen Tag nach draußen, zeigt er womöglich `0 mm` oder friert ein.
  **Der Grund:** Die Sonne sendet enorme Mengen Infrarotstrahlung aus. Im Freien wird der Empfänger vom Hintergrund-IR-Licht überflutet und geblendet.
  **Die Lösung:** ToF-Sensoren funktionieren am besten in Innenräumen. Falls er draußen genutzt werden muss, reduziere die Empfindlichkeit in `setup()` mit `setTOF400CMode(TOF400C_MODE_SHORT)`.
- **Der Mindestabstand-Totbereich:**
  Der Sensor benötigt mindestens `40 mm` freien Abstand zum Objekt, um zuverlässig zu messen.

## Lab Tasks

1. **Laser-Maßband:** Starte `TOF400C_LaserRanging` bei `115200` Baud und vergleiche `distanceMM` mit einem Maßband bei `100 mm`, `500 mm` und `1500 mm`.
2. **Reichweiten-Vergleich:** Schalte neben einem hellen Fenster zwischen `TOF400C_MODE_SHORT`, `TOF400C_MODE_MEDIUM` und `TOF400C_MODE_LONG` um und vergleiche Reichweite sowie Stabilität.
3. **Einparkhilfe:** Ordne `distanceMM` (`40–500 mm`) LED-Zonen (`Grün > 300 mm`, `Gelb 150–300 mm`, `Rot < 150 mm`) oder schneller werdenden Pieptönen zu.
