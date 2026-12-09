---
slug: as7331
driverId: as7331
componentId: as7331
icon: "☀️"
locale: de
title: "UV-Strahlungssensor (AS7331)"
runningHeader: "K-Comp V2 – AS7331 UV-Strahlungssensor und kcomp_as7331.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V bis 5V, I2C-Bus (SDA/SCL), Standardadresse 0x74"
flowDir: in
flow:
  - "UV-Licht"
  - "Optischer Filter"
  - "Fotodiode"
  - "ADC"
  - "I2C-Daten"
  - "MCU"
flowNote: "Drei spezielle optische UV-Filter trennen UV-A, UV-B und UV-C für kalibrierte digitale Bestrahlungsstärken."
hardwarePitfalls:
  - id: as7331-hw-window-glass
    severity: tip
    category: physics
    text: "Fensterglas wirkt für UV-Strahlung wie eine Mauer und blockiert in Innenräumen fast 100 % von UV-B und UV-C."
  - id: as7331-hw-spectral-leakage
    severity: warning
    category: physics
    text: "Im direkten Sonnenlicht dringt intensives sichtbares Licht leicht durch den Glasfilter und erzeugt ~10 µW/cm² Spectral Leakage bei UV-C."
ideas:
  - "Sonnencreme- & Sonnenbrillen-UV-Tester"
  - "Outdoor-UV-Index-Warner"
  - "UV-Taschenlampen-Detektor"
---

## Hardware & Physics

### ☀️ Was ist das?

Der **AS7331** ist ein hochpräziser digitaler Sensor zur Messung von __ultravioletter (UV-)Strahlung__. Er teilt das einfallende Licht in die drei wichtigsten UV-Bänder auf: **UV-A** (Schwarzlicht/Hautalterung), **UV-B** (Sonnenbrand) und **UV-C** (Entkeimung/Sterilisation) und liefert Messwerte auf wissenschaftlichem Niveau.

### ⚡ Elektrische Erklärung

Im Inneren des Chips sitzen mikroskopisch kleine optische Filter aus Spezialglas. Diese Filter blockieren sichtbares Licht und lassen nur ganz bestimmte UV-Wellenlängen bis zur winzigen Fotodiode durch.

- __Bestrahlungsstärke:__ Er misst die **absolute Intensität** der auftreffenden UV-Strahlung in Mikrowatt pro Quadratzentimeter (`µW/cm²`).
- __Digitale Präzision:__ Ein hochauflösender ADC im Chip wandelt die winzigen elektrischen Ladungen der Fotodioden direkt intern in ein stabiles digitales Signal um.

### Wichtige Hardware-Fakten:

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x74` (`AS7331_I2C_ADDR`).
- **Spannung:** Betrieb bei `3,3V` bis `5V`.
- **Signalfluss:** UV-Licht ➔ Optischer Filter ➔ Fotodiode ➔ ADC ➔ I²C-Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as7331.h`

Diese Bibliothek steuert die interne Zustandsmaschine des Sensors und wendet automatisch die mathematischen Kompensationsformeln an, um Rohwerte in `µW/cm²`-Gleitkommazahlen umzurechnen.

**Verwendung:** `#include <kcomp_as7331.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initAS7331(uint8_t address = AS7331_I2C_ADDR)` | **Setup:** Startet I²C und richtet den standardmäßigen Dauermessbetrieb ein (`AS7331_GAIN_64X`, `64 ms` Integration).<br />▪ `address`: Optionale 7-Bit-I²C-Adresse (Standard `0x74`).<br />▪ Gibt `true` zurück, wenn der Sensor verbunden ist, sonst `false`. |
| `void setAS7331Gain(uint8_t gainReg)` | **Empfindlichkeit:** Ändert die Hardware-Verstärkung des Sensors (~`30 ms` Umschaltdauer).<br />▪ `gainReg`: Nutze eine der eingebauten `AS7331Gain`-Konstanten:<br />`AS7331_GAIN_2048X` (Höchste Empfindlichkeit – dunkler Raum)<br />`AS7331_GAIN_256X` (Hohe Empfindlichkeit – Innenbeleuchtung)<br />`AS7331_GAIN_64X` (Standard – gemischtes Licht)<br />`AS7331_GAIN_16X` (Geringe Empfindlichkeit – direktes Sonnenlicht)<br />`AS7331_GAIN_1X` (Niedrigste Empfindlichkeit) |
| `float getAS7331_UVA()` | **UV-A lesen:** UV-A-Intensität in `µW/cm²`. *(Dringt durch Glas).* |
| `float getAS7331_UVB()` | **UV-B lesen:** UV-B-Intensität in `µW/cm²`. *(Wird von Glas größtenteils blockiert).* |
| `float getAS7331_UVC()` | **UV-C lesen:** UV-C-Intensität in `µW/cm²`. *(Wird von der Ozonschicht blockiert).* |
| `uint16_t getAS7331RawUVA()` | **Rohwert UV-A:** Gibt den unkompensierten 16-Bit-ADC-Rohwert für UV-A zurück. |
| `uint16_t getAS7331RawUVB()` | **Rohwert UV-B:** Gibt den unkompensierten 16-Bit-ADC-Rohwert für UV-B zurück. |
| `uint16_t getAS7331RawUVC()` | **Rohwert UV-C:** Gibt den unkompensierten 16-Bit-ADC-Rohwert für UV-C zurück. |

### 📝 Beispielprogramm

Dieses Programm initialisiert den Sensor, stellt die Empfindlichkeit ein und gibt die UV-Strahlungsdaten im Seriellen Monitor aus.

```c
#include <kcomp_as7331.h>

void setup() {
  Serial.begin(115200);
  delay(1000);

  // 1. Sensor-Hardware initialisieren
  if (!initAS7331()) {
    Serial.println("Error: AS7331 not found. Check I2C wiring!");
    while(1);  // Hier stoppen
  }
  Serial.println("AS7331 Online!");

  // Optional: Verstaerkung (Empfindlichkeit) einstellen
  setAS7331Gain(AS7331_GAIN_64X);
}

void loop() {
  // 2. Messwerte lesen
  float uva = getAS7331_UVA();
  float uvb = getAS7331_UVB();
  float uvc = getAS7331_UVC();

  // 3. Ergebnisse ausgeben
  Serial.print("UVA: "); Serial.print(uva); Serial.print(" uW/cm2  |  ");
  Serial.print("UVB: "); Serial.print(uvb); Serial.print(" uW/cm2  |  ");
  Serial.print("UVC: "); Serial.print(uvc); Serial.println(" uW/cm2");

  // 1 Sekunde bis zur naechsten Messung warten
  delay(1000);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **AS7331_ReadUvIndex** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Warum sehen meine Messwerte so seltsam aus? (Lichtphysik)**
  UV-Licht verhält sich in unserer Umgebung ganz anders als sichtbares Licht!
  - __Werte nahe Null:__ Selbst in einem hellen Raum misst du vielleicht nur `0.05 µW/cm²`. Fensterglas wirkt für UV-Strahlung wie eine Ziegelmauer und blockiert fast 100 % von UV-B und UV-C.
  - __Draußen in der Sonne (UV-C > 0):__ Die Ozonschicht blockiert natürliches UV-C der Sonne, also sollte UV-C `0.00` sein. Richtest du den Sensor jedoch direkt auf die Sonne, erscheinen oft `~10.00 µW/cm²`. Das nennt man *„Spectral Leakage“*: Die Sonne ist so extrem hell, dass ein winziger Anteil des sichtbaren Lichts durch den Glasfilter dringt und den Sensor austrickst.
- **Umschaltzeit & invertierte Gain-Werte**
  `setAS7331Gain()` pausiert die Messung für ca. `30 ms` beim Umschalten der Register – rufe es in `setup()` oder nur bei Lichtwechsel auf. Nutze immer die benannten `AS7331_GAIN_*`-Konstanten (`0x00` entspricht der höchsten Verstärkung `2048X`, `0x0B` der niedrigsten `1X`).

## Lab Tasks

1. **UV-Bänder vergleichen:** Starte `AS7331_ReadUvIndex` bei `115200` Baud hinter Fensterglas und vergleiche UV-A, UV-B und UV-C mit Tageslicht im Freien.
2. **Gain-Skalierung testen:** Wechsle zwischen `AS7331_GAIN_256X`, `AS7331_GAIN_64X` und `AS7331_GAIN_16X` und vergleiche `getAS7331RawUVA()` mit dem kalibrierten `getAS7331_UVA()`.
3. **UV-Filter-Test:** Halte eine Sonnenbrille oder klares Plastik unter einer UV-Taschenlampe über den Sensor und berechne, wie viel Prozent UV-A blockiert werden.
