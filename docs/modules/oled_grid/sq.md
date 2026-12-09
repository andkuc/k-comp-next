---
slug: oled_grid
driverId: oled_grid
componentId: oled_grid
icon: "🧩"
locale: sq
title: "Zgjerimi i Rrjetës për Ekranin OLED"
runningHeader: "K-Comp V2 – Zgjerimi i Rrjetës OLED dhe kcomp_oled_grid.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Shtresë softuerike rrjete 2D & kursori (qeliza 4-bit të paketuara: 2 qeliza/bajt, me kcomp_oled ose kcomp_oled_paged)"
flowDir: out
flow:
  - "MCU"
  - "RAM i Paketuar i Rrjetës"
  - "Render Callbacks"
  - "Ekran OLED"
flowNote: "Dy qeliza 4-bitëshe ndajnë çdo bajt RAM; renderGrid() vizaton kufijtë dhe kalon pikën e ankorimit të çdo qelize te callback-u juaj."
hardwarePitfalls:
  - id: oled-grid-hw-oled-dep
    severity: critical
    category: api
    text: "Kërkon saktësisht një drejtues OLED (kcomp_oled.h ose kcomp_oled_paged.h) të përfshirë para kcomp_oled_grid.h."
  - id: oled-grid-hw-static-ram
    severity: warning
    category: memory
    text: "Përdoruesi siguron memorien e tabelës me një varg global uint8_t me madhësi GRID_MEM_SIZE(rows, cols)."
ideas:
  - "Vizualizime matrice"
  - "Menu interaktive në rrjetë"
  - "Aplikacione OLED me qeliza"
---

## Hardware & Physics

### 🧩 Çfarë është?

Kur ndërtoni lojëra si *Tic-Tac-Toe* ose *Connect 4*, llogaritja e pikselëve `X` dhe `Y` për çdo figurë bëhet shpejt e lodhshme.

**Zgjerimi i Rrjetës** (`kcomp_oled_grid.h`) shërben si urë midis logjikës dhe ekranit. Ai ju lejon të ndaloni së menduari në pikselë dhe të mendoni në *Rreshta* dhe *Kolona*, duke llogaritur pozicionet, duke vizatuar kufijtë dhe duke menaxhuar memorien.

### ⚡ Arkitektura e Memories (Bit-Crunching)

Meqë RAM-i në ATmega328P është shumë i kufizuar, Zgjerimi i Rrjetës përdor *bit-crunching*. Në vend që t'i japë një bajt të plotë (`256` gjendje) një qelize, biblioteka e ndan çdo bajt në dy **gjysmë-bajte 4-bitëshe**:

- **Rregulli:** Dy qeliza ndajnë një bajt të vetëm RAM.
- **Kufizimi:** Çdo qelizë mban një gjendje nga `0` deri `15` (`0` do të thotë bosh).
- **Makroja e Memories:** Duhet ta rezervoni memorien globalisht në krye me `GRID_MEM_SIZE(rows, cols)`.

### 📉 Sistemi i Koordinatave (Pika e Ankorimit)

Rrjeta nuk e fsheh ekranin fizik. Kur ju kërkon të vizatoni një figurë, ajo ju jep **Pikën e Ankorimit** `(anchorX, anchorY)` të asaj qelize — gjithmonë këndi absolut **Lart-Majtas** në ekranin OLED. Ju e përdorni këtë pikë për të llogaritur ku të vizatoni (p.sh., një rreth në `anchorX + w/2`).

## Driver & API

### 📚 `kcomp_oled_grid.h`

Për ta përdorur Zgjerimin e Rrjetës, kujdesuni për tri gjëra:

1. **Biblioteka e Ekranit:** Përfshini fillimisht **saktësisht një** header OLED: `#include <kcomp_oled.h>` **ose** `#include <kcomp_oled_paged.h>`.
2. **Biblioteka e Rrjetës:** Menjëherë pas saj përfshini `#include <kcomp_oled_grid.h>`.
3. **Deklarimi i Memories:** Deklaroni një varg global me `GRID_MEM_SIZE(rows, cols)` dhe kalojeni te `initGrid()`.

### ⚙️ Referenca e Funksioneve – Setup & Menaxhimi i Gjendjes

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initGrid(uint8_t rows, uint8_t cols, int16_t cellW, int16_t cellH, int16_t offsetX, int16_t offsetY, uint8_t* memoryPointer)` | **Setup:** Lidh dimensionet (`rows`, `cols`), madhësinë e qelizës (`cellW`, `cellH`), pozicionin lart-majtas (`offsetX`, `offsetY`) dhe vargun tuaj `GRID_MEM_SIZE`. |
| `void attachGridRender(GridRenderCallback callback)` | **Hook:** Lidh funksionin tuaj të vizatimit të figurave `(anchorX, anchorY, cellWidth, cellHeight, cellState)`. |
| `void attachGridCursorRender(GridCursorCallback callback)` | **Hook:** Lidh funksionin tuaj të vizatimit të kursorit `(anchorX, anchorY, cellWidth, cellHeight)`. |
| `void clearGrid()` | **Fshirje:** Kthen menjëherë të gjitha qelizat në gjendjen `0` (bosh). |
| `void setGridCell(uint8_t row, uint8_t col, uint8_t state)` | **Shkrim:** Vendos qelizën `(row, col)` në një gjendje 4-bitëshe (`0..15`). |
| `uint8_t getGridCell(uint8_t row, uint8_t col)` | **Lexim:** Kthen gjendjen aktuale (`0` nëse bosh, ose `1..15`). |

### 🕹️ Referenca e Funksioneve – Kursori Hapësinor & Vizatimi

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void setGridCursorEnabled(bool enable)` | **Dukshmëria:** Aktivizon (`true`) ose fsheh (`false`) kursorin. |
| `void setGridCursor(uint8_t row, uint8_t col)` | **Zhvendosje:** E çon kursorin menjëherë te qeliza `(row, col)`. |
| `void moveGridCursor(int8_t deltaRow, int8_t deltaCol)` | **Navigim:** Lëviz kursorin relativisht (p.sh., `-1, 0` LART), i kufizuar automatikisht te skajet. |
| `uint8_t getGridCursorRow()` / `uint8_t getGridCursorCol()` | **Pozicioni:** Kthen rreshtin ose kolonën aktuale të kursorit. |
| `void drawGridFramework()` | **Vetëm Kufijtë:** Vizaton vijat e bardha ndarëse midis qelizave. |
| `void renderGrid()` | **Vizatimi Kryesor:** Vizaton kufijtë, thërret callback-un për çdo qelizë me `state > 0` dhe vizaton kursorin sipër. |

### 📝 Program Shembull

Ky program minimal inicializon një rrjetë `3×3`, vendos një `'X'` në këndin lart dhe aktivizon kursorin me joystick. __Përdor bibliotekën paged.__

```c
#include <kcomp_oled_paged.h>
#include <kcomp_oled_grid.h>
#include <kcomp_joystick.h>

// 1. Rezervo memorien per nje rrjete 3x3
uint8_t myGameMemory[GRID_MEM_SIZE(3, 3)] = {0};

// 2. Percakto si duken figurat (thirret automatikisht nga motori)
void drawPieces(int16_t anchorX, int16_t anchorY, int16_t w, int16_t h, uint8_t state) {
  if (state == 1) {
    // Vizato nje 'X' duke perdorur pikat e ankorimit
    drawLine(anchorX, anchorY, anchorX + w, anchorY + h, OLED_COLOR_WHITE);
    drawLine(anchorX + w, anchorY, anchorX, anchorY + h, OLED_COLOR_WHITE);
  }
}

// 3. Percakto si duket kursori i zgjedhjes
void drawMyCursor(int16_t anchorX, int16_t anchorY, int16_t w, int16_t h) {
  drawRect(anchorX, anchorY, w, h, OLED_COLOR_INVERT);
}

void setup() {
  initDisplay();
  initJoystick();

  // Lidh cilesimet dhe memorien me motorin
  initGrid(3, 3, 20, 20, 34, 2, myGameMemory);

  // Lidh funksionet e vizatimit
  attachGridRender(drawPieces);
  attachGridCursorRender(drawMyCursor);
  setGridCursorEnabled(true);

  // Vendos nje figure test ne Rreshtin 0, Kolonen 0
  setGridCell(0, 0, 1);
}

void loop() {
  // --- SHTRESA E HYRJES ---
  int16_t joyX = getJoystickXValue();
  int16_t joyY = getJoystickYValue();
  if (joyX > 250)  moveGridCursor(0, 1);  // Djathtas
  if (joyX < -250) moveGridCursor(0, -1); // Majtas
  if (joyY > 250)  moveGridCursor(-1, 0); // Lart
  if (joyY < -250) moveGridCursor(1, 0);  // Poshte

  // --- SHTRESA E VIZATIMIT ---
  firstPage();
  do {
    renderGrid();
  } while (nextPage());
  delay(120);
}
```

💡 **Provoje vetë:** Shembullin e plotë **OLEDGrid_InteractiveBoard** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

- **Vargu që Mungon:** Nëse harroni të deklaroni vargun e memories në krye (p.sh., `uint8_t gridData[GRID_MEM_SIZE(3, 3)] = {0};`) ose kaloni `NULL` te `initGrid()`, rrjeta nuk do të ruajë dhe nuk do të vizatojë asgjë.
- **Vizatimi Jashtë Ankorimit:** Në callback-un tuaj, `anchorX` dhe `anchorY` janë koordinatat absolute të qelizës. Nëse shkruani `drawCircle(10, 10, ...)`, rrethi vizatohet gjithmonë lart-majtas duke injoruar qelizën. __Lidhini gjithmonë llogaritjet me pikën e ankorimit!__
- **Përfshini Saktësisht Një Drejtues OLED:** `kcomp_oled_grid.h` lidhet me `drawFastVLine()` / `drawFastHLine()`. Përfshini para saj ose `kcomp_oled.h` ose `kcomp_oled_paged.h` — kurrë të dyja dhe kurrë asnjërën.

## Lab Tasks

1. **Tabela Tic-Tac-Toe:** Zgjeroni `drawPieces()` që gjendja `1` të vizatojë `'X'` dhe gjendja `2` një rreth `'O'`, duke i vendosur me klik të butonit START.
2. **Pastrimi i Tabelës:** Regjistroni një klik të dyfishtë në SELECT që thërret `clearGrid()` dhe e kthen kursorin në `(0, 0)` me `setGridCursor(0, 0)`.
3. **Editor Pikselësh:** Ndërtoni një rrjetë `8×8` (`cellW = 7, cellH = 7`) me `GRID_MEM_SIZE(8, 8)` (`32` bajt!) dhe ndizni/fikni qelizat me joystick dhe START.
