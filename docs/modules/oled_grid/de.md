---
slug: oled_grid
driverId: oled_grid
componentId: oled_grid
icon: "🧩"
locale: de
title: "OLED-Display Grid-Erweiterung"
runningHeader: "K-Comp V2 – OLED Grid-Erweiterung und kcomp_oled_grid.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "Software-2D-Grid- & Cursor-Engine (bitgepackte 4-Bit-Zellen: 2 Zellen/Byte, für kcomp_oled oder kcomp_oled_paged)"
flowDir: out
flow:
  - "MCU"
  - "Bitgepackter Grid-RAM"
  - "Render-Callbacks"
  - "OLED-Display"
flowNote: "Zwei 4-Bit-Zellen teilen sich ein RAM-Byte; renderGrid() zeichnet das Raster und übergibt den Bildschirm-Ankerpunkt jeder belegten Zelle an deinen Callback."
hardwarePitfalls:
  - id: oled-grid-hw-oled-dep
    severity: critical
    category: api
    text: "Benötigt genau einen OLED-Treiber (kcomp_oled.h oder kcomp_oled_paged.h), der vor kcomp_oled_grid.h eingebunden wird."
  - id: oled-grid-hw-static-ram
    severity: warning
    category: memory
    text: "Der Spielfeldspeicher wird global per uint8_t-Array mit GRID_MEM_SIZE(rows, cols) bereitgestellt."
ideas:
  - "Matrix-Visualisierungen"
  - "Interaktive Raster-Menüs"
  - "Zellen-basierte OLED-Anwendungen"
---

## Hardware & Physics

### 🧩 Was ist das?

Bei Spielen wie *Tic-Tac-Toe* oder *Vier Gewinnt* wird es schnell mühsam, für jede Spielfigur einzelne `X`- und `Y`-Pixel zu berechnen.

Die **Grid-Erweiterung** (`kcomp_oled_grid.h`) bildet die Brücke zwischen Spiellogik und Bildschirm. Statt in Pixeln denkst du in *Zeilen* und *Spalten*. Die Engine berechnet Pixel-Offsets, zeichnet Rahmenlinien und verwaltet den Speicher, damit du dich ganz auf deine Spielregeln konzentrieren kannst.

### ⚡ Speicherarchitektur (Bit-Crunching)

Da der RAM am ATmega328P sehr knapp ist, nutzt die Grid-Erweiterung *Bit-Crunching*. Statt ein ganzes Byte (`256` Zustände) pro Zelle zu verschwenden, teilt die Bibliothek jedes Byte in zwei **4-Bit-Nibbles**:

- **Die Regel:** Zwei Grid-Zellen teilen sich ein einziges Byte RAM.
- **Die Grenze:** Jede Zelle speichert einen Zustand von `0` bis `15` (`0` bedeutet leer).
- **Das Speichermakro:** Den benötigten Speicher reservierst du global ganz oben mit `GRID_MEM_SIZE(rows, cols)`.

### 📉 Koordinatensystem (Der Ankerpunkt)

Das Grid versteckt den Bildschirm nicht vor dir. Wenn die Engine dich bittet, eine Figur zu zeichnen, übergibt sie dir den **Ankerpunkt** `(anchorX, anchorY)` der jeweiligen Zelle — immer die absolute **linke obere Ecke** auf dem OLED. Alle Zeichnungen berechnest du relativ dazu (z. B. einen Kreis bei `anchorX + w/2`).

## Driver & API

### 📚 `kcomp_oled_grid.h`

Für die Grid-Erweiterung beachte drei Punkte:

1. **Die Display-Bibliothek:** Binde zuerst **genau einen** OLED-Header ein: `#include <kcomp_oled.h>` **oder** `#include <kcomp_oled_paged.h>`.
2. **Die Grid-Bibliothek:** Direkt danach `#include <kcomp_oled_grid.h>` einbinden.
3. **Die Speicherdeklaration:** Ein globales Array mit `GRID_MEM_SIZE(rows, cols)` deklarieren und an `initGrid()` übergeben.

### ⚙️ Funktionsreferenz – Setup & Zustandsverwaltung

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initGrid(uint8_t rows, uint8_t cols, int16_t cellW, int16_t cellH, int16_t offsetX, int16_t offsetY, uint8_t* memoryPointer)` | **Setup:** Bindet Größe (`rows`, `cols`), Zellmaße (`cellW`, `cellH`), linken oberen Offset (`offsetX`, `offsetY`) und dein `GRID_MEM_SIZE`-Array ein. |
| `void attachGridRender(GridRenderCallback callback)` | **Hook:** Verbindet deine Figuren-Zeichenfunktion `(anchorX, anchorY, cellWidth, cellHeight, cellState)`. |
| `void attachGridCursorRender(GridCursorCallback callback)` | **Hook:** Verbindet deine Cursor-Zeichenfunktion `(anchorX, anchorY, cellWidth, cellHeight)`. |
| `void clearGrid()` | **Löschen:** Setzt alle Zellen sofort auf Zustand `0` (leer) zurück. |
| `void setGridCell(uint8_t row, uint8_t col, uint8_t state)` | **Schreiben:** Setzt Zelle `(row, col)` auf einen 4-Bit-Zustand (`0..15`). |
| `uint8_t getGridCell(uint8_t row, uint8_t col)` | **Lesen:** Gibt den aktuellen Zustand zurück (`0` wenn leer, sonst `1..15`). |

### 🕹️ Funktionsreferenz – Cursor & Rendering

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void setGridCursorEnabled(bool enable)` | **Sichtbarkeit:** Schaltet die Cursor-Anzeige ein (`true`) oder aus (`false`). |
| `void setGridCursor(uint8_t row, uint8_t col)` | **Teleport:** Setzt den Cursor sofort auf Zelle `(row, col)`. |
| `void moveGridCursor(int8_t deltaRow, int8_t deltaCol)` | **Navigieren:** Verschiebt den Cursor relativ (z. B. `-1, 0` nach OBEN), automatisch an den Rändern begrenzt. |
| `uint8_t getGridCursorRow()` / `uint8_t getGridCursorCol()` | **Position:** Gibt aktuelle Zeile bzw. Spalte des Cursors zurück. |
| `void drawGridFramework()` | **Nur Rahmen:** Zeichnet die weißen Trennlinien zwischen den Zellen. |
| `void renderGrid()` | **Master-Render:** Zeichnet Rahmen, ruft deinen Render-Callback für alle Zellen mit `state > 0` auf und zeichnet den Cursor darüber. |

### 📝 Beispielprogramm

Dieses Minimalprogramm initialisiert ein `3×3`-Grid, setzt ein `'X'` in die erste Zelle und aktiviert einen Joystick-Cursor. __Es nutzt die Paged-Bibliothek.__

```c
#include <kcomp_oled_paged.h>
#include <kcomp_oled_grid.h>
#include <kcomp_joystick.h>

// 1. Systemspeicher fuer ein 3x3-Grid reservieren
uint8_t myGameMemory[GRID_MEM_SIZE(3, 3)] = {0};

// 2. Aussehen der Spielfiguren festlegen (wird automatisch aufgerufen)
void drawPieces(int16_t anchorX, int16_t anchorY, int16_t w, int16_t h, uint8_t state) {
  if (state == 1) {
    // Ein 'X' relativ zum Ankerpunkt zeichnen
    drawLine(anchorX, anchorY, anchorX + w, anchorY + h, OLED_COLOR_WHITE);
    drawLine(anchorX + w, anchorY, anchorX, anchorY + h, OLED_COLOR_WHITE);
  }
}

// 3. Aussehen des Auswahl-Cursors festlegen
void drawMyCursor(int16_t anchorX, int16_t anchorY, int16_t w, int16_t h) {
  drawRect(anchorX, anchorY, w, h, OLED_COLOR_INVERT);
}

void setup() {
  initDisplay();
  initJoystick();

  // Einstellungen und Speicher an die Engine binden
  initGrid(3, 3, 20, 20, 34, 2, myGameMemory);

  // Zeichenfunktionen verbinden
  attachGridRender(drawPieces);
  attachGridCursorRender(drawMyCursor);
  setGridCursorEnabled(true);

  // Testfigur in Zeile 0, Spalte 0 setzen
  setGridCell(0, 0, 1);
}

void loop() {
  // --- EINGABESCHICHT ---
  int16_t joyX = getJoystickXValue();
  int16_t joyY = getJoystickYValue();
  if (joyX > 250)  moveGridCursor(0, 1);  // Rechts
  if (joyX < -250) moveGridCursor(0, -1); // Links
  if (joyY > 250)  moveGridCursor(-1, 0); // Oben
  if (joyY < -250) moveGridCursor(1, 0);  // Unten

  // --- ZEICHENSCHICHT ---
  firstPage();
  do {
    renderGrid();
  } while (nextPage());
  delay(120);
}
```

💡 **Probier es aus:** Das vollständige Beispiel **OLEDGrid_InteractiveBoard** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Das fehlende Array:** Wenn du dein Speicher-Array oben im Programm vergisst (z. B. `uint8_t gridData[GRID_MEM_SIZE(3, 3)] = {0};`) oder `NULL` an `initGrid()` übergibst, speichert und zeichnet das Grid stillschweigend nichts.
- **Zeichnen außerhalb des Ankers:** Im Render-Callback sind `anchorX` und `anchorY` die absoluten Bildschirmkoordinaten der Zelle. Schreibst du `drawCircle(10, 10, ...)`, wird immer oben links gezeichnet und die Zellposition ignoriert. __Rechne immer relativ zum Ankerpunkt!__
- **Genau einen OLED-Treiber einbinden:** `kcomp_oled_grid.h` nutzt `drawFastVLine()` / `drawFastHLine()`. Binde davor entweder `kcomp_oled.h` oder `kcomp_oled_paged.h` ein — niemals beide und niemals keinen.

## Lab Tasks

1. **Tic-Tac-Toe-Brett:** Erweitere `drawPieces()` so, dass Zustand `1` ein `'X'` und Zustand `2` einen Kreis `'O'` zeichnet, und platziere abwechselnd per START-Klick.
2. **Brett leeren:** Registriere einen SELECT-Doppelklick, der `clearGrid()` aufruft und den Cursor mit `setGridCursor(0, 0)` zurücksetzt.
3. **Mini-Pixel-Editor:** Erstelle ein `8×8`-Grid (`cellW = 7, cellH = 7`) mit `GRID_MEM_SIZE(8, 8)` (`32` Byte!) und schalte Zellen per Joystick + START um.
