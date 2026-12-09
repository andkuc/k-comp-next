---
slug: buzzer
driverId: buzzer
componentId: onboard_buzzer
icon: "🔊"
locale: de
title: "Passiver Buzzer"
runningHeader: "K-Comp V2 – Buzzer und kcomp_buzzer.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "Passiver Piezo-Buzzer über NPN-Transistor T1_Z mit Freilaufdiode (D9, DIP S1-6 ON, AVR Timer2)"
flowDir: out
flow:
  - "MCU"
  - "Transistor (T1_Z)"
  - "Passiver Buzzer"
  - "Schallwellen"
flowNote: "Der NPN-Transistor T1_Z verstärkt das Rechtecksignal von D9, da der Buzzer mehr Strom benötigt als ein MCU-Pin direkt liefern kann."
hardwarePitfalls:
  - id: buzzer-hw-dip-s1-6
    severity: critical
    category: wiring
    text: "Der DIP-Schalter S1-6 muss auf ON stehen, damit die Transistor-Treiberstufe (T1_Z) des Buzzers mit D9 verbunden ist."
  - id: buzzer-hw-timer2-pwm
    severity: critical
    category: timing
    text: "AVR tone() belegt Timer2, wodurch analogWrite()-PWM auf den Pins D3 und D11 deaktiviert wird."
ideas:
  - "Alarmsirene"
  - "Einparkhilfe-Piepton"
  - "Retro-Spielmelodie"
---

## Hardware & Physics

### 🔊 Was ist das?

Der **Passive Buzzer** ist ein kleines Bauteil zur Tonerzeugung. Er verhält sich wie ein winziger Lautsprecher. Über die **Tonhöhe** (Frequenz) kannst du beliebige musikalische Noten spielen.

### ⚡ Elektrische Erklärung

Im Gehäuse sitzt ein **Piezoelement**. Legt man eine Spannung an, verformt es sich minimal.

- Schaltet man die Spannung sehr schnell EIN und AUS, beginnt das Element zu schwingen.
- Diese Schwingungen bewegen die Luft und erzeugen Schallwellen.
- **Frequenz:** Je schneller geschaltet wird, desto höher der Ton (z. B. `440Hz` = Kammerton `A4`).

### Wichtige Hardware-Fakten:

- **Anschluss:** Verbunden mit **Digital-Pin `D9`** (benötigt **DIP-Schalter `S1-6` = ON**).
- **Signalfluss:** **MCU (`Pin D9`) ➔ Transistor (`T1_Z` Verstärker) ➔ Buzzer ➔ 0V**
- *(Hinweis: Der Schaltplan nutzt einen NPN-Transistor (`T1_Z`) mit Freilaufdiode, weil der Buzzer mehr Strom braucht, als ein Mikrocontroller-Pin direkt liefern kann.)*

## Driver & API

### 📚 `kcomp_buzzer.h`

Mit dieser Bibliothek spielst du mühelos einzelne Töne oder ganze Melodien. **Verwendung:** `#include <kcomp_buzzer.h>`.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initBuzzer()` | **Setup:** Konfiguriert Pin `D9`. Einmal in **`setup()`** aufrufen. |
| `void playBuzzerTone(uint16_t frequency)` | **Dauerton:** Startet einen Ton mit `frequency` (Hz), bis er gestoppt wird (`NOTE_REST` / `0` schaltet stumm). |
| `void stopBuzzer()` | **Stille:** Stoppt sofort jeden laufenden Ton oder jede Melodie. |
| `void playBuzzerBeep(uint16_t frequency, uint16_t durationMs)` | **Kurzer Beep:** Spielt einen Ton für `durationMs` Millisekunden im Hintergrund und kehrt sofort zurück. |
| `void playBuzzerBeepBlocking(uint16_t frequency, uint16_t durationMs)` | **Beep (Warten):** Spielt einen Ton für `durationMs` Millisekunden und wartet bis zum Ende. |
| `void playBuzzerMelodyBlocking(const uint16_t* notes, const uint16_t* durations, uint8_t length)` | **Melodie (Warten):** Spielt eine komplette Melodie (`notes` in Hz, `durations` als Notenteiler wie `4` = Viertel, `8` = Achtel). Der Prozessor wartet bis zum Ende. |
| `void playBuzzerMelody(const uint16_t* notes, const uint16_t* durations, uint8_t length)` | **Melodie (Hintergrund):** Spielt eine Melodie ab, während dein übriger Code weiterläuft. *(Benötigt `updateBuzzer()` in `loop()` sowie globale/statische Arrays.)* |
| `void updateBuzzer()` | **Der Manager:** Prüft, ob die nächste Note fällig ist. **Muss für Hintergrundmelodien laufend in `loop()` aufgerufen werden.** |
| `bool isBuzzerPlaying()` | **Status:** Gibt `true` zurück, solange ein Dauerton, Beep oder eine Melodie aktiv ist. |

### 🎵 Musikalische Noten

Die Bibliothek bringt eine komplette Notentabelle mit — z. B. `NOTE_C4` (eingestrichenes C), `NOTE_A4` (`440 Hz`), `NOTE_FS5` (Fis5) und `NOTE_REST` (`0` = Pause). Alle Definitionen stehen in `kcomp_buzzer.h`!

### 📝 Beispielprogramm

Dieses Programm zeigt einen manuellen Ton, einen nicht-blockierenden Beep und eine Hintergrundmelodie.

```c
#include <kcomp_buzzer.h>

// --- Globale Variablen (Melodiedaten) ---
// Ausserhalb von setup/loop definieren, damit sie im Speicher bleiben!
uint16_t melody[] = { NOTE_C4, NOTE_E4, NOTE_G4, NOTE_C5 };
uint16_t durations[] = { 8, 8, 8, 4 }; // 8=Achtelnote, 4=Viertelnote

void setup() {
  Serial.begin(115200);
  initBuzzer(); // Hardware initialisieren (DIP S1-6 auf ON!)

  // --- Demo 1: Manueller blockierender Ton ---
  Serial.println("Test 1: Manual Beep (1 second)");
  playBuzzerTone(NOTE_A4); // Ton EIN (440Hz)
  delay(1000);             // 1s warten (Prozessor blockiert)
  stopBuzzer();            // Ton manuell AUS
  delay(500);

  // --- Demo 2: Nicht-blockierender Soundeffekt ---
  Serial.println("Test 2: Coin Sound (Non-Blocking)");
  // Hoher Ton fuer 200ms. Der Code laeuft SOFORT weiter.
  playBuzzerBeep(NOTE_E6, 200);
  delay(1000); // Kurze Pause zum deutlichen Hoeren

  // --- Demo 3: Hintergrundmelodie ---
  Serial.println("Test 3: Playing Melody in Background...");
  // Globale Melodie starten (4 Noten)
  playBuzzerMelody(melody, durations, 4);
}

void loop() {
  // --- Wichtig: Musik am Laufen halten ---
  // Prueft die Zeit und schaltet zur naechsten Note weiter.
  updateBuzzer();

  // Hier kann anderer Code laufen (z. B. Taster oder Sensoren),
  // und die Musik spielt automatisch weiter!
  delay(10);
}
```

💡 **Probier es aus:** Das vollständige Beispiel **Buzzer_TonesAndMelody** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __DIP-Schalter `S1-6`:__ Achte darauf, dass **DIP `S1-6` = ON** steht — sonst ist `D9` von der Transistorstufe (`T1_Z`) getrennt und der Buzzer bleibt stumm.
- __Timer2 & PWM auf `D3` / `D11`:__ Auf dem ATmega328P belegt `tone()` **Timer2** exklusiv. Dadurch funktioniert `analogWrite()`-PWM auf **`D3`** und **`D11`** nicht mehr und kollidiert mit anderen Timer2-Bibliotheken.
- __Globale Melodie-Arrays:__ `playBuzzerMelody()` merkt sich nur Zeiger auf `notes` und `durations`, ohne sie zu kopieren. Lege sie immer **global** oder `static` an — lokale Arrays verschwinden nach Funktionsende!
- __Blockierend vs. Hintergrund:__ `playBuzzerBeepBlocking()` und `playBuzzerMelodyBlocking()` frieren die **MCU** bis zum Ende ein. Nutze `playBuzzerMelody()` + `updateBuzzer()`, wenn Taster oder Spiele reaktionsschnell bleiben sollen.

## Lab Tasks

1. **Münz- & Alarm-Effekte:** Löse mit START und SELECT zwei verschiedene nicht-blockierende Soundeffekte aus, während `updateBuzzer()` flüssig weiterläuft.
2. **Eigener Jingle:** Komponiere eine 8-Noten-Melodie mit `NOTE_REST`-Pausen in globalen Arrays und starte sie neu, sobald `isBuzzerPlaying()` wieder `false` wird.
3. **Potentiometer-Synthesizer:** Bilde `getPotentiometerRaw()` auf `200..2000 Hz` ab, steuere `playBuzzerTone()` laufend und schalte bei `0%` stumm.
