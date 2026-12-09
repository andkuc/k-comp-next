---
slug: oled_grid
driverId: oled_grid
componentId: oled_grid
icon: "🧩"
locale: en
title: "OLED Display Grid Extension"
runningHeader: "K-Comp V2 – OLED Grid Extension and kcomp_oled_grid.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "Software 2D grid & cursor layer (bit-packed 4-bit cells: 2 cells/byte, links with kcomp_oled or kcomp_oled_paged)"
flowDir: out
flow:
  - "MCU"
  - "Bit-Packed Grid RAM"
  - "Render Callbacks"
  - "OLED Display"
flowNote: "Two 4-bit cells share each RAM byte; renderGrid() draws borders and passes each non-empty cell's screen anchor to your callback."
hardwarePitfalls:
  - id: oled-grid-hw-oled-dep
    severity: critical
    category: api
    text: "Requires exactly one OLED display driver (kcomp_oled.h or kcomp_oled_paged.h) included before kcomp_oled_grid.h."
  - id: oled-grid-hw-static-ram
    severity: warning
    category: memory
    text: "Caller owns the board memory via a global uint8_t array sized with GRID_MEM_SIZE(rows, cols)."
ideas:
  - "Matrix visualizations"
  - "Interactive grid menus"
  - "Tile-based OLED demos"
---

## Hardware & Physics

### 🧩 What is it?

When building games like *Tic-Tac-Toe* or *Connect 4*, managing individual `X` and `Y` pixels for every single game piece quickly becomes cumbersome.

The **Grid Extension** (`kcomp_oled_grid.h`) acts as a bridge between logic and the screen. It allows you to stop thinking in pixels and start thinking in *Rows* and *Columns*. It calculates pixel offsets, draws borders, and manages memory so you can focus on the rules of your game.

### ⚡ Memory Architecture (Bit-Crunching)

Because RAM on the ATmega328P is very limited, the Grid Extension does *bit-crunching*. Instead of dedicating a full byte (`256` states) to a single cell, the library splits each byte into two **4-bit nibbles**:

- **The Rule:** Two grid cells share a single byte of RAM.
- **The Constraint:** A grid cell can hold a state between `0` and `15` (`0` means empty).
- **The Memory Macro:** You must claim your memory globally at the top of your program using `GRID_MEM_SIZE(rows, cols)`.

### 📉 Coordinate System (The Anchor Point)

The grid does not hide the physical screen from you. When the grid asks you to draw a game piece, it gives you the **Anchor Point** `(anchorX, anchorY)` of that specific cell — always the absolute **Top-Left corner** of the cell on the physical OLED screen. You use the anchor to calculate where to draw (e.g., a circle at `anchorX + w/2`).

## Driver & API

### 📚 `kcomp_oled_grid.h`

To use the Grid Extension, take care of three things:

1. **The Display Library:** Include **exactly one** OLED header first: `#include <kcomp_oled.h>` **or** `#include <kcomp_oled_paged.h>`.
2. **The Grid Library:** Include `#include <kcomp_oled_grid.h>` directly afterwards.
3. **The Memory Declaration:** Declare a global array using `GRID_MEM_SIZE(rows, cols)` and pass it to `initGrid()`.

### ⚙️ Function Reference – Setup & State Management

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initGrid(uint8_t rows, uint8_t cols, int16_t cellW, int16_t cellH, int16_t offsetX, int16_t offsetY, uint8_t* memoryPointer)` | **Setup:** Binds dimensions (`rows`, `cols`), cell pixel size (`cellW`, `cellH`), top-left screen offset (`offsetX`, `offsetY`), and your `GRID_MEM_SIZE` array. |
| `void attachGridRender(GridRenderCallback callback)` | **Hook:** Connects your custom piece-drawing function `(anchorX, anchorY, cellWidth, cellHeight, cellState)`. |
| `void attachGridCursorRender(GridCursorCallback callback)` | **Hook:** Connects your custom UI cursor-drawing function `(anchorX, anchorY, cellWidth, cellHeight)`. |
| `void clearGrid()` | **Erase:** Instantly wipes all cells back to state `0` (empty). |
| `void setGridCell(uint8_t row, uint8_t col, uint8_t state)` | **Write:** Sets cell `(row, col)` to a 4-bit `state` (`0..15`). |
| `uint8_t getGridCell(uint8_t row, uint8_t col)` | **Read:** Returns the current state (`0` if empty, or `1..15`). |

### 🕹️ Function Reference – Spatial Cursor & Rendering

| Function Name | Description & Parameters |
| :--- | :--- |
| `void setGridCursorEnabled(bool enable)` | **Visibility:** Turns cursor rendering on (`true`) or off (`false`). |
| `void setGridCursor(uint8_t row, uint8_t col)` | **Teleport:** Instantly moves the cursor to cell `(row, col)`. |
| `void moveGridCursor(int8_t deltaRow, int8_t deltaCol)` | **Navigate:** Moves the cursor relatively (e.g., `-1, 0` moves UP), automatically clamped to grid edges. |
| `uint8_t getGridCursorRow()` / `uint8_t getGridCursorCol()` | **Location:** Returns the cursor's current row or column. |
| `void drawGridFramework()` | **Borders Only:** Draws the physical white dividing lines between cells. |
| `void renderGrid()` | **Master Render:** Draws the grid borders, calls your render callback for every cell with `state > 0`, and draws the cursor on top. |

### 📝 Sample Program

This minimal program initializes a `3×3` grid, places a single `'X'` in the top corner, and enables a joystick-controlled cursor. __It uses the paged library.__

```c
#include <kcomp_oled_paged.h>
#include <kcomp_oled_grid.h>
#include <kcomp_joystick.h>

// 1. Claim the system memory for a 3x3 grid
uint8_t myGameMemory[GRID_MEM_SIZE(3, 3)] = {0};

// 2. Define how game pieces look (Triggered automatically by the engine)
void drawPieces(int16_t anchorX, int16_t anchorY, int16_t w, int16_t h, uint8_t state) {
  if (state == 1) {
    // Draw an 'X' using the anchor points
    drawLine(anchorX, anchorY, anchorX + w, anchorY + h, OLED_COLOR_WHITE);
    drawLine(anchorX + w, anchorY, anchorX, anchorY + h, OLED_COLOR_WHITE);
  }
}

// 3. Define how the selection cursor looks
void drawMyCursor(int16_t anchorX, int16_t anchorY, int16_t w, int16_t h) {
  drawRect(anchorX, anchorY, w, h, OLED_COLOR_INVERT);
}

void setup() {
  initDisplay();
  initJoystick();

  // Bind the settings and memory to the engine
  initGrid(3, 3, 20, 20, 34, 2, myGameMemory);

  // Attach rendering functions
  attachGridRender(drawPieces);
  attachGridCursorRender(drawMyCursor);
  setGridCursorEnabled(true);

  // Place a test piece in Row 0, Col 0
  setGridCell(0, 0, 1);
}

void loop() {
  // --- INPUT LAYER ---
  int16_t joyX = getJoystickXValue();
  int16_t joyY = getJoystickYValue();
  if (joyX > 250)  moveGridCursor(0, 1);  // Right
  if (joyX < -250) moveGridCursor(0, -1); // Left
  if (joyY > 250)  moveGridCursor(-1, 0); // Up
  if (joyY < -250) moveGridCursor(1, 0);  // Down

  // --- RENDERING LAYER ---
  firstPage();
  do {
    renderGrid();
  } while (nextPage());
  delay(120);
}
```

💡 **Try it out:** You can find the full sample program **OLEDGrid_InteractiveBoard** in the K-Comp examples folder!

## Pitfalls

- **The Missing Array:** If you forget to define your memory array at the top of your program (e.g., `uint8_t gridData[GRID_MEM_SIZE(3, 3)] = {0};`) or pass `NULL` into `initGrid()`, the grid will silently fail to draw or store any pieces.
- **Drawing Outside the Anchor:** Inside your render callback, `anchorX` and `anchorY` are the absolute screen position of the cell. If you write `drawCircle(10, 10, ...)`, it always draws in the top-left of the physical screen, ignoring the cell's location. __Always tether your math to the anchor!__
- **Include Exactly One OLED Driver:** `kcomp_oled_grid.h` links against `drawFastVLine()` / `drawFastHLine()`. Include either `kcomp_oled.h` or `kcomp_oled_paged.h` before it — never both and never neither.

## Lab Tasks

1. **Tic-Tac-Toe Board:** Extend `drawPieces()` so state `1` draws `'X'` and state `2` draws a circle `'O'`, placing alternating marks on START clicks.
2. **Board Reset:** Attach a SELECT double-click callback that calls `clearGrid()` and moves the cursor back to `(0, 0)` with `setGridCursor(0, 0)`.
3. **Custom Pixel Paint:** Build an `8×8` grid (`cellW = 7, cellH = 7`) using `GRID_MEM_SIZE(8, 8)` (`32` bytes!) and toggle filled cells with the joystick and START button.
