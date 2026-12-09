---
slug: drv2605l
driverId: drv2605l
componentId: drv2605l
icon: "📳"
locale: de
title: "DRV2605L Haptik-Motortreiber & Audio-Engine"
runningHeader: "K-Comp V2 – DRV2605L Haptik-Treiber und kcomp_drv2605l.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V oder 5V Logik, I2C-Bus (SDA/SCL), feste Adresse 0x5A, ERM/LRA-Ausgang + analoger Audio-Eingang IN"
flowDir: out
flow:
  - "MCU"
  - "I2C-Bus (0x5A)"
  - "DRV2605L Controller & ROM"
  - "Verstärker"
  - "Motor (OUT)"
  - "Physische Vibration"
flowNote: "Aktives Overdrive und Gegenpol-Bremsen verwandeln ROM-Profile oder analoges Audio (IN-Pin) in präzise Haptik."
hardwarePitfalls:
  - id: drv2605l-hw-common-ground
    severity: critical
    category: wiring
    text: "Im Audio-to-Vibe-Modus braucht die Audioquelle ein gemeinsames GND mit der MCU, sonst bleibt der Motor stumm."
  - id: drv2605l-hw-fixed-address
    severity: warning
    category: wiring
    text: "Der DRV2605L hat die feste I2C-Adresse 0x5A; ohne Multiplexer ist nur ein Modul pro I2C-Bus möglich."
ideas:
  - "Gamecontroller mit Rumble-Feedback"
  - "Lautloser Vibrations-Timer / Morse-Geber"
  - "Taktiler Navigator für Barrierefreiheit"
---

## Hardware & Physics

### ⌨️ Was ist das?

Das **DRV2605L-Modul** ist ein **Hardware-Koprozessor**. Seine Aufgabe ist es, die Motorphysik zu steuern. Er enthält einen internen Festwertspeicher (**ROM**) voller vorprogrammierter Profile — etwa genau die Spannungskurve, die einen mechanischen „Klick“, einen „Doppel-Stoß“ oder einen ausklingenden „Herzschlag“ nachbildet.

### ⚡ Elektrische Erklärung: PWM vs. Aktive Ansteuerung

- __Reines PWM (der alte Weg):__ Mit einem einfachen Transistor schaltet die **MCU** die Versorgung manuell ein und aus (`PWM`). Beim Abschalten läuft das Gewicht des Motors langsam aus, was eine „schwammige“ Vibration ergibt.
- __Aktive Ansteuerung:__ Der **DRV2605L** ersetzt den Transistor durch eine aktive Verstärkerschaltung. Für einen knackigen „Klick“ legt er erst einen kurzen Spannungsimpuls (Overdrive) an, um den Motor sofort anzureißen, und polt unmittelbar danach die Spannung um, um ihn abrupt abzubremsen.

### 🧠 Kernkonzept: ROM-Speicher & Betriebsarten

Für den Betrieb konfigurierst du den Chip in einen von drei Modi:

- __ROM-Modus:__ Der Chip spielt vorprogrammierte Profile aus dem Speicher ab (ERM-Bibliothek 1). Du kannst mehrere Effekte (wie `VIBE_RAMP_UP_SHORT`) in bis zu 8 Sequenz-Slots (`0`–`7`) hintereinander ketten.
- __Audio-Modus:__ Ein interner Filteralgorithmus übersetzt ein AC-gekoppeltes analoges Audiosignal am `IN`-Pin direkt in fühlbare Vibration.
- __Echtzeit-Modus (RTP):__ Umgeht den ROM-Speicher, sodass du rohe Leistungsstufen für benutzerdefinierte Vibrationsdauern sendest.

### Wichtige Hardware-Fakten

- **Anschluss:** I²C-Bus (`SDA`/`SCL`).
- **Standardadresse:** `0x5A` *(feste Hardware-Adresse)*.
- **Logikspannung:** `3,3V` oder `5V` *(5V am K-Comp)*.
- **Signalfluss:** **MCU** ➔ I²C-Bus ➔ DRV2605L Controller ➔ Internes ROM ➔ Verstärker ➔ Motor (`OUT`) ➔ Physische Vibration.
- **Signalfluss (Audio-Modus):** `IN`-Pin ➔ DRV2605L Controller ➔ Interner ADC ➔ Filteralgorithmus ➔ Verstärker ➔ Motor (`OUT`) ➔ Physische Vibration.

## Driver & API

### 📚 `kcomp_drv2605l.h`

Diese Bibliothek bildet die Brücke, mit der die **MCU** vorprogrammierte Vibrationen auslöst, Live-Audio in taktiles Feedback verwandelt oder die Stärke direkt regelt.

**Verwendung:** `#include <kcomp_drv2605l.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initDRV2605L(uint8_t address = DRV2605L_I2C_ADDR)` | **Setup:** Startet das Modul über I²C und wählt ERM-Bibliothek 1.<br />▪ `address`: Optionale 7-Bit-Adresse (Standard `0x5A`).<br />▪ Liefert `true`, wenn die Hardware gefunden wurde, sonst `false`. |
| `void setDRV2605LRomMode()` | **Konfiguration:** Aktiviert den ROM-Modus für vordefinierte Haptik-Effekte. |
| `void playDRV2605LEffect(uint8_t effectId)` | **Aktion:** Spielt sofort einen einzelnen Effekt aus der Effektliste ab.<br />▪ `effectId`: Das vordefinierte Makro für den Effekt (z. B. `VIBE_HEARTBEAT`). |
| `void setDRV2605LSequenceSlot(uint8_t slotNumber, uint8_t effectId)` | **Konfiguration:** Speichert einen Effekt in einem internen Sequenz-Slot.<br />▪ `slotNumber`: Zu beschreibender Slot (`0` bis `7`).<br />▪ `effectId`: Zu ladendes Makro (oder `VIBE_STOP`). |
| `void playDRV2605LSequence()` | **Aktion:** Spielt die gespeicherte Sequenz ab Slot `0` ab. **Regel:** Der Slot direkt nach dem letzten Effekt muss `VIBE_STOP` (`0`) enthalten! |
| `void stopDRV2605L()` | **Aktion:** Löscht das Trigger-Bit und stoppt laufende ROM-Effekte. |
| `void setDRV2605LAudioMode()` | **Konfiguration:** Übergibt die Steuerung an den `IN`-Pin. Schließe eine Audioquelle an und der Motor pulsiert im Takt. |
| `void setDRV2605LRealTimeMode()` | **Konfiguration:** Umgeht das ROM. Der Chip hält jede gesendete Intensität, bis du sie änderst. |
| `void setDRV2605LIntensity(uint8_t intensity)` | **Aktion:** Setzt die rohe Motorleistung im Echtzeit-Modus.<br />▪ `intensity`: Von `0` (aus) bis `255` (maximale Leistung). |

### Vordefinierte Makros (`effectId`)

- **Klicks & Stöße:** `VIBE_STRONG_CLICK_100` / `60` / `30`, `VIBE_SHARP_CLICK_100` / `60` / `30`, `VIBE_SHARP_TICK_100` / `60` / `30`, `VIBE_SOFT_BUMP_100` / `60` / `30`, `VIBE_DOUBLE_CLICK_100` / `60`, `VIBE_TRIPLE_CLICK_100`, `VIBE_SOFT_FUZZ_60`
- **Alarme & Pulse:** `VIBE_STRONG_BUZZ_100` / `80` / `60` / `40` / `20`, `VIBE_PULSE_ALERT_100` / `80` / `60` / `40` / `20`
- **Übergänge & Spezial:** `VIBE_TRANSITION_UP`, `VIBE_TRANSITION_DOWN`, `VIBE_RAMP_UP_LONG`, `VIBE_RAMP_DOWN_LONG`, `VIBE_RAMP_UP_SHORT`, `VIBE_RAMP_DOWN_SHORT`, `VIBE_HEARTBEAT`, `VIBE_HEARTBEAT_FAST`, `VIBE_HEARTBEAT_SLOW`

### 📝 Beispielprogramm

Dieses Programm wechselt zwischen einer autonomen Sequenz, dem Audio-to-Vibe-Modus (sensorische Substitution) und einem manuell getimten Echtzeit-Impuls.

```c
#include <kcomp_drv2605l.h>

void setup() {
  Serial.begin(115200);
  if (!initDRV2605L()) {
    Serial.println("Hardware Error: DRV2605L not found. Check wiring!");
    while(1);
  }
  Serial.println("--- Tactile Interface Ready ---");
  Serial.println("1: Play 8-Slot Complex Sequence (Fire and Forget)");
  Serial.println("2: Enter Audio-to-Vibe Mode (Sensory Substitution)");
  Serial.println("4: Real-Time Playback (3-Second Custom Vibe)");
  Serial.println("0: Exit Audio Mode / Stop Motor");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while(Serial.available()) Serial.read(); // Puffer leeren

    if (cmd == '1') {
      Serial.println(">> Playing 8-Slot Complex Sequence...");
      setDRV2605LRomMode(); // Sicherstellen, dass ROM-Modus aktiv ist
      // Sequenz aufbauen
      setDRV2605LSequenceSlot(0, VIBE_SOFT_BUMP_100);   // 1. Sanfter Start
      setDRV2605LSequenceSlot(1, VIBE_SHARP_TICK_100);  // 2. Kurzer Tick
      setDRV2605LSequenceSlot(2, VIBE_RAMP_UP_SHORT);   // 3. Leistung aufbauen
      setDRV2605LSequenceSlot(3, VIBE_RAMP_DOWN_SHORT); // 4. Ausklingen
      setDRV2605LSequenceSlot(4, VIBE_STOP);            // 5. Endmarkierung
      playDRV2605LSequence();
    }
    else if (cmd == '2') {
      Serial.println(">> AUDIO MODE. Send audio into the 'IN' pin.");
      setDRV2605LAudioMode();
    }
    else if (cmd == '4') {
      Serial.println(">> Bypassing ROM: Starting 3-second vibration...");
      setDRV2605LRealTimeMode(); // 1. In den Echtzeit-Modus wechseln
      setDRV2605LIntensity(127); // 2. Motor mit 50% Leistung starten
      delay(3000);               // 3. Du übernimmst das Timing selbst!
      setDRV2605LIntensity(0);   // 4. Motor ausschalten
      setDRV2605LRomMode();      // 5. Zurück in ROM-Modus, damit '1' wieder läuft
      Serial.println(">> Done.");
    }
    else if (cmd == '0') {
      Serial.println(">> Stopped. Returned to standard mode.");
      setDRV2605LRomMode();
      stopDRV2605L();
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **DRV2605L_HapticEffects** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Das „Endlos-Brummen“ (Ausreißer-Sequenz):__ Du hast eine Sequenz programmiert, aber nach dem Ende laufen alte Effekte weiter.
  - **Die Lösung:** Beende jede Sequenz mit `VIBE_STOP` (oder einfach `0`) im Slot direkt nach dem letzten Effekt.
- __Die „Stumme Audio“-Falle (Fehlende gemeinsame Masse):__ Du hast den Audio-Modus aktiviert und Musik an den `IN`-Pin gelegt, doch der Motor bleibt tot.
  - **Die Lösung:** Verbinde die Masseleitung deiner Audioquelle mit dem `GND`-Pin des Boards. Das nennt man eine **„Gemeinsame Masse“ (Common Ground)**.
- __Echtzeit-Modus (RTP) sauber beenden:__ `stopDRV2605L()` löscht nur das ROM-Trigger-Bit. Beim Beenden des Echtzeit-Modus immer `setDRV2605LIntensity(0)` und danach `setDRV2605LRomMode()` aufrufen.

## Lab Tasks

1. **Effekt-Erkundung:** Starte `DRV2605L_HapticEffects` und vergleiche `VIBE_STRONG_CLICK_100`, `VIBE_DOUBLE_CLICK_100` und `VIBE_HEARTBEAT`.
2. **Eigene 5-Slot-Sequenz:** Verkette fünf ROM-Effekte in Slot `0`–`4`, schließe Slot `5` mit `VIBE_STOP` ab und löse sie über Serial aus.
3. **Echtzeit-Rampe:** Erhöhe im RTP-Modus `setDRV2605LIntensity()` per `millis()` sanft von `30` auf `127` und zurück auf `0`, danach zurück in den ROM-Modus.
