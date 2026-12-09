---
slug: gy302
driverId: gy302
componentId: gy302
icon: "🔆"
locale: de
title: "Lichtintensitätssensor GY-302"
runningHeader: "K-Comp V2 – Lichtintensitätssensor GY-302 und kcomp_gy302.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V oder 5V, I2C-Bus (SDA/SCL), Standardadresse 0x23 (Alt 0x5C)"
flowDir: in
flow:
  - "Umgebungslicht"
  - "BH1750-Sensor"
  - "I2C-Daten"
  - "MCU"
flowNote: "Eine integrierte Fotodiode und ein 16-Bit-ADC wandeln Umgebungslicht direkt in Lux um."
hardwarePitfalls:
  - id: gy302-hw-addr-pin
    severity: warning
    category: wiring
    text: "Standard-I2C-Adresse ist 0x23 (ADDR LOW/offen); liegt ADDR auf HIGH, wechselt die Adresse auf 0x5C."
  - id: gy302-hw-high-mode-range
    severity: tip
    category: physics
    text: "GY302_MODE_HIGH erhöht die Auflösung auf 0,5 lx für dunkle Räume, halbiert aber den maximalen Messbereich (~27.306 lx)."
ideas:
  - "Automatisches Nachtlicht"
  - "Automatische Display-Helligkeit"
  - "Laser-Lichtschranken-Alarm"
---

## Hardware & Physics

### 🔆 Was ist das?

Der **GY-302** (mit dem **BH1750**-Chip) ist ein digitaler Umgebungslichtsensor, der die Lichtintensität in __Lux__ misst. Dank umschaltbarer Auflösung kannst du zwischen Standardmessung, hoher Präzision für dunkle Umgebungen oder schnellen Messungen mit gröberer Auflösung wählen.

### ⚡ Elektrische Erklärung

Stell dir den GY-302 wie ein mikroskopisch kleines Solarpanel kombiniert mit einem Eimer und einer Stoppuhr vor.

- __Die Fotodiode (Licht einfangen):__ Im Chip sitzt ein Halbleiter namens Fotodiode. Treffen Photonen auf diese Diode, wandelt sie die Lichtenergie in einen winzigen elektrischen Strom um. Je heller der Raum, desto stärker der Strom.
- __Der ADC (Licht zählen):__ Ein interner Analog-Digital-Wandler (ADC) sammelt diesen Strom über eine festgelegte Zeitspanne und wandelt das Ergebnis in eine 16-Bit-Rohzahl um.
- __Die Mathematik (Lux-Umrechnung):__ Um diese Rohzahl in einen echten Lux-Wert umzurechnen, teilt der Standard-Umrechnungsfaktor durch `1.2` (und im `GY302_MODE_HIGH` zusätzlich durch `2`).

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x23` (`GY302_ADDR_DEFAULT`, alternativ `0x5C` über `GY302_ADDR_HIGH` bei `ADDR` = HIGH).
- **Logikspannung:** `3,3V` oder `5V`
- **Signalfluss:** Umgebungslicht ➔ BH1750-Sensor ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_gy302.h`

Diese Bibliothek übernimmt die I²C-Kommunikation, die Auflösungsumschaltung und den mathematischen Umrechnungsfaktor.

**Verwendung:** `#include <kcomp_gy302.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initGY302(uint8_t address = GY302_ADDR_DEFAULT)` | **Setup:** Startet den Sensor, sendet einen Reset-Befehl und aktiviert den Standardmodus Normal.<br />▪ `address`: Optional `0x23` (`GY302_ADDR_DEFAULT`) oder `0x5C` (`GY302_ADDR_HIGH`).<br />▪ Gibt `true` zurück, wenn der Sensor korrekt antwortet. |
| `float getGY302Lux()` | **Lux lesen:** Gibt die aktuelle Helligkeit in Lux als Dezimalzahl zurück. Gibt `-1.0` bei Lesefehler zurück. |
| `void setGY302Mode(GY302Mode mode)` | **Auflösung/Tempo ändern:** Ändert den aktiven Messmodus des Sensors. Akzeptiert:<br />▪ `GY302_MODE_NORMAL`: `1 Lux` Genauigkeit, `~120ms` Messzeit.<br />▪ `GY302_MODE_HIGH`: `0,5 Lux` Genauigkeit für dunkle Räume, `~120ms` Messzeit.<br />▪ `GY302_MODE_FAST`: `4 Lux` Genauigkeit, `~16ms` Messzeit für schnelle Updates. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den GY-302-Sensor und gibt die Umgebungshelligkeit in Lux im Seriellen Monitor aus.

```c
#include <kcomp_gy302.h>

void setup() {
  Serial.begin(115200);

  // 1. Sensor-Hardware mit der Standardadresse starten
  if (initGY302()) {
    Serial.println("GY-302 System Online!");
  } else {
    Serial.println("Failed to connect to GY-302.");
  }
}

void loop() {
  // 2. Lichtintensitaet auslesen
  float lux = getGY302Lux();

  // 3. Ergebnisse ausgeben
  Serial.print("Ambient Light: ");
  Serial.print(lux);
  Serial.println(" Lux");
  Serial.println("--------------------");

  // 1 Sekunde bis zur naechsten Messung warten
  delay(1000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **GY302_ReadLux** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Messzyklus abwarten**
  Wenn du den Auflösungsmodus des Sensors änderst, braucht er Zeit, um seinen internen Messzyklus abzuschließen, bevor der nächste Wert gültig ist.
  **Die Lösung:** Die Bibliothek erledigt das automatisch in `setGY302Mode()`. Sie wartet `delay(20)` im Fast-Modus (benötigt `~16ms`) und `delay(180)` im Normal-/High-Modus (benötigt `~120ms`). Vermeide ständiges Umschalten in schnellen Schleifen.
- **Adresse `0x23` vs. `0x5C` & Fehlerprüfung**
  Schlägt `initGY302()` fehl, prüfe ob der `ADDR`-Pin auf HIGH liegt (`initGY302(GY302_ADDR_HIGH)` für `0x5C`). Prüfe immer auf `lux >= 0`, da `getGY302Lux()` bei I²C-Fehlern `-1.0f` liefert.

## Lab Tasks

1. **Raumlicht-Profil:** Starte `GY302_ReadLux` bei `115200` Baud und notiere die Lux-Werte unter einer Schreibtischlampe, am Fenster und abgedeckt mit der Hand.
2. **Genauigkeit vs. Geschwindigkeit:** Vergleiche Messwerte in einer dunklen Ecke im `GY302_MODE_HIGH` (`0,5 lx`) und im `GY302_MODE_FAST` (`4 lx`).
3. **Automatisches Nachtlicht:** Schalte eine LED ein, sobald `getGY302Lux()` unter `50.0f` Lux fällt (`-1.0f` Fehler ignorieren) und erst über `70.0f` Lux wieder aus.
