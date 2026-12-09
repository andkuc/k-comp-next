---
slug: button_start
driverId: button_start
componentId: onboard_start
icon: "🔘"
locale: de
title: "Start- & Select-Taster"
runningHeader: "K-Comp V2 – Taster und kcomp_button_start.h / kcomp_button_select.h"
pitfallsHeading: "⚠️ Typischer Fehler: „Prellen“ (Bouncing)"
electrical: "Aktiv-HIGH-Kurzhubtaster mit externem 10kΩ Pull-down & 220Ω Serienwiderstand (D3, DIP S1-4 ON)"
flowDir: in
flow:
  - "5V"
  - "Taster"
  - "10kΩ Pull-down & 220Ω"
  - "MCU"
flowNote: "Der externe 10-kΩ-Pull-down hält den offenen Eingang stabil auf 0 V (LOW); beim Drücken liegen +5 V (HIGH) an."
hardwarePitfalls:
  - id: button-hw-bounce
    severity: warning
    category: physics
    text: "Beim Drücken eines Tasters prellen die Kontakte — ein einzelner Druck wirkt ohne Entprellung wie 10 Klicks."
  - id: button-hw-pulldown
    severity: critical
    category: wiring
    text: "Der externe 10-kΩ-Pull-down hält den Aktiv-HIGH-Eingang im Ruhezustand sicher auf 0 V (LOW)."
ideas:
  - "Modus-Umschalter"
  - "Reaktionsspiel"
  - "Not-Aus-Taster"
---

## Hardware & Physics

### 🔘 Was sind sie?

Die **START (`S2_B`)**- und **SELECT (`S3_B`)**-Taster sind einfache Kurzhubtaster. Sie sind __Digitale Eingänge__.

[(Hinweis: Beide Taster funktionieren exakt gleich. In dieser Dokumentation konzentrieren wir uns auf den **Start-Taster**, aber alles gilt genauso für den **Select-Taster** – ersetze im Code einfach „Start“ durch „Select“!)]{.note-accent}

### ⚡ Elektrische Erklärung

Taster wirken einfach, brauchen elektrisch aber Hilfe, um zuverlässig zu sein. Auf dem K-Comp sind sie als **`Active HIGH`** verdrahtet (mit externem `10kΩ`-Pull-down und `220Ω`-Serienwiderstand).

1. **Ruhezustand (nicht gedrückt):** Der Taster ist offen. Die **MCU** liest **`0V` (`LOW`)**.
2. **Gedrückt:** Der Kontakt schließt. Die **MCU** liest **`5V` (`HIGH`)**.

### Wichtige Hardware-Fakten:

- **Start-Anschluss:** Verbunden mit **Digital-Pin `D3`** (benötigt **DIP-Schalter `S1-4` = ON**).
- **Signalfluss:** **5V ➔ Taster ➔ 10kΩ Pull-down & 220Ω Widerstand ➔ MCU**

## Driver & API

### 📚 `kcomp_button_start.h` [(für den Select-Taster verwende `kcomp_button_select.h`)]{.note-accent}

#### Methode A: „Polling“ (Die einfache Abfrage)

Das ist der einfachste Weg. Du fragst den K-Comp einfach: *„Ist der Taster gerade gedrückt?“*

- **Ideal für:** Prüfen, ob ein Taster gehalten wird (wie ein Gaspedal).
- **Nachteil:** Verpasst schnelle Klicks oder zählt einen Druck mehrfach (Prellen).

#### Methode B: „Event-Driven“ (Der smarte Manager)

Statt ständig selbst zu prüfen, sagst du: __*„Hier ist eine Funktion. Führe sie NUR aus, wenn du einen Klick erkennst.“*__

- **Ideal für:** Menü-Navigation, Auslöser oder Umschalter.

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initButtonStart()` | **Setup:** Konfiguriert Pin `D3`. Einmal in **`setup()`** aufrufen. |
| `bool isButtonStartPressed()` | **Polling-Methode:** Gibt `true` zurück, solange der Taster gehalten wird, sonst `false`. |
| `void updateButtonStart()` | **Der Manager:** Prüft Hardware, filtert Prellen (`25ms`) und löst Events aus. **Muss laufend in `loop()` (alle `<= 20ms`) aufgerufen werden, damit Methode B funktioniert.** |
| `void attachButtonStartClick(ButtonCallback callback)` | **Event-Setup:** Registriert `callback` für einen Einfachklick. |
| `void attachButtonStartDoubleClick(ButtonCallback callback)` | **Event-Setup:** Registriert `callback` für einen Doppelklick (`200ms`-Fenster). |
| `void attachButtonStartLongPressed(ButtonCallback callback)` | **Event-Setup:** Registriert `callback`, wenn der Taster lange gehalten wird (`>= 600ms`). |
| `void attachButtonStartLongReleased(ButtonCallback callback)` | **Event-Setup:** Registriert `callback` beim Loslassen nach einem Langdruck. |

### 🚀 Implementierungs-Guide: Events nutzen

Methode B (Events) braucht 3 Schritte. Danach reagiert dein Code auf Eingaben, ohne einzufrieren.

- __Schritt 1 (Aktion definieren):__ Erstelle eine `void`-Funktion mit dem gewünschten Code.
  ```c
  void myJumpAction() { Serial.println("JUMP!"); }
  ```
- __Schritt 2 (Aktion verbinden):__ Sage dem Manager in `setup()`, welche Funktion er nutzen soll.
  ```c
  void setup() {
    initButtonStart();
    // Verbinde "myJumpAction" mit dem Click-Event
    attachButtonStartClick(myJumpAction);
  }
  ```
- __Schritt 3 (Manager laufen lassen):__ Halte den Manager in `loop()` aktiv. __Achte darauf, dass `updateButtonStart()` mindestens alle `20ms` aufgerufen wird (kein langes `delay()`).__
  ```c
  void loop() { updateButtonStart(); }
  ```

### 📝 Beispielprogramm

Dieses Programm zeigt den Event-gesteuerten Ansatz für Einfachklicks.

```c
#include <kcomp_button_start.h>

// --- Schritt 1: Aktionsfunktionen definieren ---
void onSingleClick() { Serial.println("Action: Single Click!"); }

void setup() {
  Serial.begin(115200);
  initButtonStart(); // Hardware initialisieren (DIP S1-4 auf ON!)

  // --- Schritt 2: Funktionen an Events binden ---
  // Hinweis: Funktionsnamen OHNE "()"-Klammern schreiben!
  attachButtonStartClick(onSingleClick);

  Serial.println("System Ready. Click the button!");
}

void loop() {
  // --- Schritt 3: Manager laufen lassen ---
  // Muss haeufig aufgerufen werden (mindestens alle 20ms)!
  updateButtonStart();

  // Hier kann anderer Code laufen, der Taster reagiert trotzdem.
  delay(10);
}
```

💡 **Probier es aus:** Die vollständigen Beispiele **ButtonStart_Polling**, **ButtonStart_EventCallbacks**, **ButtonSelect_Polling** und **ButtonSelect_EventCallbacks** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Beim Drücken eines Tasters vibrieren die Kontakte. Ein einzelner Druck wirkt für die **MCU** wie 10 Klicks.

- **Methode A (Polling)** sieht das gesamte Rauschen — **Methode B (Events)** filtert es heraus („Entprellen“, `25ms`).
- **DIP-Schalter `S1-4` & `delay()`:** DIP `S1-4` muss ON sein, vermeide `delay()` über `20ms` in `loop()` und schreibe Callback-Namen *ohne* `()`.

## Lab Tasks

1. **Gesten-Konsole:** Registriere Click, DoubleClick, LongPressed und LongReleased und prüfe jede Geste im Seriellen Monitor.
2. **Modus-Zähler:** Zähle Modi `0..3` per Klick hoch, Reset per Doppelklick, Pause per Langdruck ohne `delay()`.
3. **Prell- & Timing-Check:** Vergleiche ungefiltertes Polling mit entprellten Callbacks und teste die Wirkung von `delay(250)`.
