---
slug: button_select
driverId: button_select
componentId: onboard_select
icon: "🔘"
locale: de
title: "Select- & Start-Taster"
runningHeader: "K-Comp V2 – Taster und kcomp_button_select.h / kcomp_button_start.h"
pitfallsHeading: "⚠️ Typischer Fehler: „Prellen“ (Bouncing)"
electrical: "Aktiv-HIGH-Kurzhubtaster mit externem 10kΩ Pull-down & 220Ω Serienwiderstand (D4, DIP S1-5 ON)"
flowDir: in
flow:
  - "5V"
  - "Taster"
  - "10kΩ Pull-down & 220Ω"
  - "MCU"
flowNote: "Der externe 10-kΩ-Pull-down hält den offenen Eingang stabil auf 0 V (LOW); beim Drücken liegen +5 V (HIGH) an."
hardwarePitfalls:
  - id: button-select-hw-bounce
    severity: warning
    category: physics
    text: "Beim Drücken eines Tasters prellen die Kontakte — ein einzelner Druck wirkt ohne Entprellung wie 10 Klicks."
  - id: button-select-hw-pulldown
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

Die **SELECT (`S3_B`)**- und **START (`S2_B`)**-Taster sind einfache Kurzhubtaster. Sie sind __Digitale Eingänge__.

[(Hinweis: Beide Taster funktionieren exakt gleich. In dieser Dokumentation konzentrieren wir uns auf den **Select-Taster**, aber alles gilt genauso für den **Start-Taster** – ersetze im Code einfach „Select“ durch „Start“!)]{.note-accent}

### ⚡ Elektrische Erklärung

Taster wirken einfach, brauchen elektrisch aber Hilfe, um zuverlässig zu sein. Auf dem K-Comp sind sie als **`Active HIGH`** verdrahtet (mit externem `10kΩ`-Pull-down und `220Ω`-Serienwiderstand).

1. **Ruhezustand (nicht gedrückt):** Der Taster ist offen. Die **MCU** liest **`0V` (`LOW`)**.
2. **Gedrückt:** Der Kontakt schließt. Die **MCU** liest **`5V` (`HIGH`)**.

### Wichtige Hardware-Fakten:

- **Select-Anschluss:** Verbunden mit **Digital-Pin `D4`** (benötigt **DIP-Schalter `S1-5` = ON**).
- **Signalfluss:** **5V ➔ Taster ➔ 10kΩ Pull-down & 220Ω Widerstand ➔ MCU**

## Driver & API

### 📚 `kcomp_button_select.h` [(für den Start-Taster verwende `kcomp_button_start.h`)]{.note-accent}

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
| `void initButtonSelect()` | **Setup:** Konfiguriert Pin `D4`. Einmal in **`setup()`** aufrufen. |
| `bool isButtonSelectPressed()` | **Polling-Methode:** Gibt `true` zurück, solange der Taster gehalten wird, sonst `false`. |
| `void updateButtonSelect()` | **Der Manager:** Prüft Hardware, filtert Prellen (`25ms`) und löst Events aus. **Muss laufend in `loop()` (alle `<= 20ms`) aufgerufen werden, damit Methode B funktioniert.** |
| `void attachButtonSelectClick(ButtonCallback callback)` | **Event-Setup:** Registriert `callback` für einen Einfachklick. |
| `void attachButtonSelectDoubleClick(ButtonCallback callback)` | **Event-Setup:** Registriert `callback` für einen Doppelklick (`200ms`-Fenster). |
| `void attachButtonSelectLongPressed(ButtonCallback callback)` | **Event-Setup:** Registriert `callback`, wenn der Taster lange gehalten wird (`>= 600ms`). |
| `void attachButtonSelectLongReleased(ButtonCallback callback)` | **Event-Setup:** Registriert `callback` beim Loslassen nach einem Langdruck. |

### 🚀 Implementierungs-Guide: Events nutzen

Methode B (Events) braucht 3 Schritte. Danach reagiert dein Code auf Eingaben, ohne einzufrieren.

- __Schritt 1 (Aktion definieren):__ Erstelle eine `void`-Funktion mit dem gewünschten Code.
  ```c
  void myJumpAction() { Serial.println("JUMP!"); }
  ```
- __Schritt 2 (Aktion verbinden):__ Sage dem Manager in `setup()`, welche Funktion er nutzen soll.
  ```c
  void setup() {
    initButtonSelect();
    // Verbinde "myJumpAction" mit dem Click-Event
    attachButtonSelectClick(myJumpAction);
  }
  ```
- __Schritt 3 (Manager laufen lassen):__ Halte den Manager in `loop()` aktiv. __Achte darauf, dass `updateButtonSelect()` mindestens alle `20ms` aufgerufen wird (kein langes `delay()`).__
  ```c
  void loop() { updateButtonSelect(); }
  ```

### 📝 Beispielprogramm

Dieses Programm zeigt den Event-gesteuerten Ansatz für Einfachklicks.

```c
#include <kcomp_button_select.h>

// --- Schritt 1: Aktionsfunktionen definieren ---
void onSingleClick() { Serial.println("Action: Single Click!"); }

void setup() {
  Serial.begin(115200);
  initButtonSelect(); // Hardware initialisieren (DIP S1-5 auf ON!)

  // --- Schritt 2: Funktionen an Events binden ---
  // Hinweis: Funktionsnamen OHNE "()"-Klammern schreiben!
  attachButtonSelectClick(onSingleClick);

  Serial.println("System Ready. Click the button!");
}

void loop() {
  // --- Schritt 3: Manager laufen lassen ---
  // Muss haeufig aufgerufen werden (mindestens alle 20ms)!
  updateButtonSelect();

  // Hier kann anderer Code laufen, der Taster reagiert trotzdem.
  delay(10);
}
```

💡 **Probier es aus:** Die vollständigen Beispiele **ButtonSelect_Polling**, **ButtonSelect_EventCallbacks**, **ButtonStart_Polling** und **ButtonStart_EventCallbacks** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Beim Drücken eines Tasters vibrieren die Kontakte. Ein einzelner Druck wirkt für die **MCU** wie 10 Klicks.

- **Methode A (Polling)** sieht das gesamte Rauschen — **Methode B (Events)** filtert es heraus („Entprellen“, `25ms`).
- **DIP-Schalter `S1-5` & `delay()`:** DIP `S1-5` muss ON sein, vermeide `delay()` über `20ms` in `loop()` und schreibe Callback-Namen *ohne* `()`.

## Lab Tasks

1. **Gesten-Konsole:** Registriere Click, DoubleClick, LongPressed und LongReleased für SELECT und prüfe jede Geste im Seriellen Monitor.
2. **Menü-Auswahl:** Schalte Menüpunkte `0..3` per Klick weiter, zurück per Doppelklick und bestätige per Langdruck ohne blockierendes `delay()`.
3. **Zwei-Taster-Steuerung:** Kombiniere `kcomp_button_select.h` (D4, DIP `S1-5`) und `kcomp_button_start.h` (D3, DIP `S1-4`) in einer nicht-blockierenden Schleife.
