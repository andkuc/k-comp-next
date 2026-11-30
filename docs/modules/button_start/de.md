---
slug: button_start
driverId: button_start
componentId: onboard_start
locale: de
title: "Onboard START-Taster"
subtitle: "Aktiv-HIGH-Kurzhubtaster mit externem Pull-down, Software-Entprellung und Gesten-Callbacks"
electrical: "5-V-Aktiv-HIGH-Taster mit externem 10-kΩ-Pull-down-Widerstand und 220-Ω-Serienschutzwiderstand"
flowDir: in
flow:
  - "5-V-Versorgung"
  - "Kurzhubtaster"
  - "220 Ω Serie & 10 kΩ Pull-down"
  - "Digitaleingang"
  - "MCU"
flowNote: "Der externe 10-kΩ-Pull-down hält den offenen Eingang stabil auf 0 V (LOW); beim Drücken liegen +5 V (HIGH) an."
hardwarePitfalls:
  - id: button-hw-bounce
    severity: warning
    category: physics
    text: "Mechanische Schaltkontakte prellen beim Drücken und Loslassen für 5–20 ms und erzeugen ohne Entprellung mehrfache Flanken."
  - id: button-hw-pulldown
    severity: critical
    category: wiring
    text: "Ein Aktiv-HIGH-Taster benötigt einen Pull-down-Widerstand gegen GND, damit der Eingang im Ruhezustand nicht schwebt."
---

## Hardware & Physics

Ein **Kurzhubtaster** schließt einen elektrischen Kontakt nur solange er gedrückt wird. Da ein offener Digitaleingang Umgebungsstörungen auffängt (schwebender Pegel), nutzt die Schaltung eine **Aktiv-HIGH-Topologie mit externem 10-kΩ-Pull-down-Widerstand** gegen GND sowie einem **220-Ω-Serienschutzwiderstand** zur **MCU**.

- **Losgelassen (Ruhezustand):** Kontakt offen — der 10-kΩ-Pull-down zieht den Eingang sicher auf **0 V (`LOW`)**.
- **Gedrückt:** Kontakt geschlossen — am Eingang liegen **5 V (`HIGH`)** an.

### Mechanisches Kontaktprellen

Beim Schließen federn Metallkontakte innerhalb von **5–20 ms** mehrfach zurück. Ein schneller Digitaleingang erkennt ohne Entprellung einen einzigen Tastendruck als 5–15 Schaltvorgänge.

| Zustand | Elektrischer Pegel | Logikwert |
| :--- | :--- | :--- |
| Ruhezustand (offen) | 0 V über 10-kΩ-Pull-down | `LOW` (`false`) |
| Gedrückt | 5 V über 220-Ω-Serienwiderstand | `HIGH` (`true`) |

## Driver & API

Mit `#include <kcomp_button_start.h>` (bindet auch die Zeitkonstanten und `ButtonCallback` aus `kcomp_button.h` ein) wird der Treiber eingebunden. Auf dem K-Comp V2 liegt der START-Taster fest an **`D3`** (`BUTTON_START_PIN`), sobald **DIP-Schalter S1-4 auf ON** steht.

Der Treiber bietet zwei Betriebsarten:
1. **Direktabfrage (`isButtonStartPressed()`):** Unmittelbarer Rohpegel (z. B. solange eine Taste gehalten wird).
2. **Nicht-blockierende Gesten-Callbacks (`updateButtonStart()`):** 25 ms Entprellung (`BUTTON_DEBOUNCE_MS`), 200 ms Doppelklick-Fenster (`BUTTON_CLICK_MS`) und 600 ms Langdruck-Schwelle (`BUTTON_LONG_PRESS_MS`). **`updateButtonStart()` mindestens alle 20 ms (≥ 50 Hz) in `loop()` aufrufen.**

### Öffentliche Symbole & Funktionen

| Symbol | Phase | Beschreibung |
| :--- | :--- | :--- |
| `BUTTON_START_PIN` | Makro | Fester Pin `3` (`D3`, DIP S1-4 ON) |
| `typedef void (*ButtonCallback)(void)` | Typ | Funktionszeiger-Signatur für Callbacks (aus `kcomp_button.h`) |
| `void initButtonStart()` | `init` | Konfiguriert `D3` als `INPUT` und setzt Entprellung & FSM zurück |
| `bool isButtonStartPressed()` | `read` | Liefert unmittelbaren Rohzustand (`true` bei `HIGH`, ungefiltert) |
| `void updateButtonStart()` | `update` | Führt 25-ms-Entprellung und Gesten-FSM aus; alle ≤ 20 ms aufrufen |
| `void attachButtonStartClick(ButtonCallback callback)` | `callback` | Registriert Einfachklick-Handler (`NULL` zum Abmelden) |
| `void attachButtonStartDoubleClick(ButtonCallback callback)` | `callback` | Registriert Doppelklick-Handler (innerhalb von 200 ms) |
| `void attachButtonStartLongPressed(ButtonCallback callback)` | `callback` | Registriert Handler nach ≥ 600 ms Haltedauer |
| `void attachButtonStartLongReleased(ButtonCallback callback)` | `callback` | Registriert Handler beim Loslassen nach einem Langdruck |

### Ereignisgesteuertes Minimalbeispiel

```c
#include <kcomp_button_start.h>

void onStartClick()       { Serial.println("Einfachklick"); }
void onStartDoubleClick() { Serial.println("Doppelklick"); }
void onStartLongPress()   { Serial.println("Langdruck"); }

void setup() {
  Serial.begin(115200);
  initButtonStart();
  attachButtonStartClick(onStartClick);
  attachButtonStartDoubleClick(onStartDoubleClick);
  attachButtonStartLongPressed(onStartLongPress);
}

void loop() {
  updateButtonStart(); // Zykluszeit <= 20 ms einhalten
}
```

## Pitfalls

- **DIP-Schalter S1-4 auf OFF:** Auf dem K-Comp V2 ist der START-Taster nur mit `D3` verbunden, wenn DIP S1-4 auf ON steht.
- **Blockierendes `delay()` stört Gestenerkennung:** Ein `delay(200)` verhindert die Abtastung des 25-ms-Entprellfilters und des 200-ms-Klickfensters. `loop()` nicht-blockierend halten (≤ 20 ms pro Durchlauf).
- **Klammern `()` beim Registrieren:** Immer `attachButtonStartClick(onStartClick)` schreiben, niemals `attachButtonStartClick(onStartClick())`.
- **Prellen bei Direktabfrage:** `isButtonStartPressed()` filtert bewusst nicht; zum Zählen einzelner Klicks immer `attachButtonStartClick()` verwenden.

## Lab Tasks

1. **Aufgabe 1 — Gesten-Konsole (Basis):** Prüfe DIP S1-4 = ON, registriere alle vier Callbacks (`Click`, `DoubleClick`, `LongPressed`, `LongReleased`) und überprüfe jede Geste im seriellen Monitor.
2. **Aufgabe 2 — Modus-Umschalter mit Zähler (Erweiterung):** Implementiere eine Zustandssteuerung: Einfachklick erhöht den Modus (`0..3`), Doppelklick setzt auf `0` zurück und Langdruck schaltet zwischen Aktiv und Pause um — komplett ohne `delay()`.
3. **Aufgabe 3 — Prell- & Timing-Analyse (Fehlersuche):** Füge testweise ein `delay(250)` in `loop()` ein und dokumentiere, warum Klicks/Doppelklicks verloren gehen; vergleiche danach Rohflanken-Zählung über `isButtonStartPressed()` mit dem entprellten `attachButtonStartClick()`.
