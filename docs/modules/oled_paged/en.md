---
slug: oled_paged
driverId: oled_paged
componentId: onboard_oled
icon: "🖥️"
locale: en
title: "OLED Display – Paged Low-RAM Mode (SSD1306)"
runningHeader: "K-Comp V2 – OLED Display (Paged) and kcomp_oled_paged.h"
pitfallsHeading: "⚠️ The Rules of the Page Loop"
electrical: "0.96\" 128x64 monochrome SSD1306 OLED on I2C Bus (SDA A4, SCL A5, Address 0x3C / Alt 0x3D)"
flowDir: out
flow:
  - "MCU"
  - "I2C Bus (SDA/SCL)"
  - "SSD1306 Controller"
  - "128x64 OLED Pixels"
flowNote: "Two-wire I2C sends commands and 1-bit pixel data to the SSD1306 controller, which drives 8,192 self-lit OLED pixels."
hardwarePitfalls:
  - id: oled-hw-i2c-addr
    severity: warning
    category: wiring
    text: "Default I2C address is 0x3C (alt 0x3D). Shared with other I2C sensors on A4 (SDA) and A5 (SCL)."
  - id: oled-hw-charge-pump
    severity: tip
    category: power
    text: "The SSD1306 internal charge pump needs ~100 ms to stabilize on boot before displaying pixels."
ideas:
  - "Sensor dashboard"
  - "Live bar graph"
  - "Menu UI"
---

## Hardware & Physics

### 🖥️ What is it?

The **OLED** (Organic Light Emitting Diode) display is the primary visual output. Unlike traditional LCD screens that require a bulky backlight, every single pixel on an OLED screen is an independent microscopic LED that produces its own light.

### ⚡ Electrical Explanation

The screen is controlled via a communication protocol called **I²C** (Inter-Integrated Circuit). Instead of needing `8,192` individual wires to control every pixel, I²C allows the **MCU** to send thousands of commands per second over just two wires:

- **`SDA` (Data, `A4`):** Transmits the actual `1`s and `0`s of the picture data.
- **`SCL` (Clock, `A5`):** A metronome that keeps the sender and receiver perfectly synchronized.

### Key Hardware Facts:

- **Resolution:** **`128` pixels wide** by **`64` pixels high** (`1-bit` monochrome: ON White or OFF Black).
- **I²C Address:** `0x3C` (`OLED_I2C_ADDRESS`, alternative `0x3D`).
- **Coordinate System:** Origin **`(0, 0)`** is **Top-Left**; **`X`** increases **Right** (`0..127`), **`Y`** increases **Down** (`0..63`).

## Driver & API

### 🗂️ `kcomp_oled_paged.h` [only of relevance if you run out of RAM!]{.note-accent}

As your programs grow, `kcomp_oled.h` may trigger a memory crash because its `1024`-byte buffer consumes half of the ATmega328P's available RAM. `kcomp_oled_paged.h` slices the `128×64` screen into **8 horizontal bands (pages)** — each `128` pixels wide and `8` pixels high — shrinking the buffer down to **`128` bytes** (freeing **`896` bytes** of RAM!). **Usage:** `#include <kcomp_oled_paged.h>`

### 📉 Paging Concept Illustration

The diagram below shows how the `128×64` coordinate system is segmented into `8` independent, stacked memory bands:

```text
         X-Coordinate (0 to 127) ->
       +----------------------------------------------------------+
Page 0 | Y:  0 to  7 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 1 | Y:  8 to 15 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 2 | Y: 16 to 23 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 3 | Y: 24 to 31 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 4 | Y: 32 to 39 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 5 | Y: 40 to 47 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 6 | Y: 48 to 55 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
Page 7 | Y: 56 to 63 [ Holds exactly 128 x 8 bits = 128 Bytes ]   |
       +----------------------------------------------------------+
```

### ⚙️ Function Reference – Paged Loop Control Functions

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initDisplay(uint8_t address = OLED_I2C_ADDRESS)` | **Setup:** Configures SSD1306 in Page Addressing Mode (`0x02`), starts the charge pump, and clears all `8` GDDRAM pages. |
| `void firstPage()` | **Loop Anchor:** Resets the internal page pointer to page `0` and clears the `128`-byte buffer. Always call right before entering your render block. |
| `bool nextPage()` | **Frame Advance:** Pushes the current `128`-byte page to the physical screen and moves to the next band.<br />▪ **Returns:** `true` while more pages need rendering, `false` once all `8` pages are drawn. |

**Shared Graphics & Text API:** All standard shapes (`drawPixel`, `drawLine`, `drawFastVLine`, `drawFastHLine`, `drawRect`, `fillRect`, `drawCircle`, `fillCircle`, `drawTriangle`, `fillTriangle`), text & bitmap calls (`setCursor`, `printChar`, `printText`, `drawBitmap`), orientation/effects (`getDisplayRotation`, `setDisplayRotation`, `invertDisplay`, `dimDisplay`, `startScrollRight`, `startScrollLeft`, `stopScroll`), and all `OLED_*` layout macros operate identically inside the page loop. *(Only `clearDisplay()`, `updateDisplay()`, and `getPixel()` are removed.)*

### 📝 Sample Program (Paged Architecture)

This program draws a centered title and an expanding circle using the memory-saving paged loop architecture.

```c
#include <kcomp_oled_paged.h> // Use the paged library header

int radius = 2; // Global state variables stay safely outside the loops

void setup() {
  Serial.begin(115200);
  if (!initDisplay()) { // Setup: Initializes the screen
    Serial.println("OLED not found!");
    while (1);
  }
}

void loop() {
  // --- RENDERING LAYER ---
  // The controller runs this block 8 times to construct the full frame
  firstPage();
  do {
    // Draw text centered horizontally at the top
    setCursor(OLED_ALIGN_CENTER_X(11, 1), 5);
    printText("HELLO WORLD", OLED_COLOR_WHITE, OLED_TEXT_NORMAL);

    // Draw the growing circle in the center
    drawCircle(64, 32, radius, OLED_COLOR_WHITE);

    // CRITICAL: Do NOT modify variables or counters here!
  } while (nextPage()); // Pushes the slice data to the physical screen

  // --- LOGIC LAYER (SAFE ZONE) ---
  // Modify your variables exactly ONCE per complete frame update
  radius++;
  if (radius > 20) radius = 2;

  delay(50);
}
```

💡 **Try it out:** You can find the full sample program **OLEDPaged_DisplayDiagnostics** in the K-Comp examples folder!

## Pitfalls

Because only one `128`-byte slice exists in RAM at a time, the **MCU** must redraw your entire screen **`8`** times per frame (once for each page). __This introduces three critical rules:__

- **The Frame Loop:** All geometry drawing and text printing functions *must* live inside the `firstPage()` / `do { ... } while (nextPage());` loop.
- **Pure Determinism:** Never change variables or read sensors inside the page loop. Because the loop repeats `8` times per frame, a command like `score++` inside the loop would erroneously add `8` points every single frame! __Always handle your logic completely outside the display loop.__
- **Removed Functions & Exclusivity:** `clearDisplay()`, `updateDisplay()`, and `getPixel()` do not exist in `kcomp_oled_paged.h`, and you must never include both `kcomp_oled_paged.h` and `kcomp_oled.h` together.

## Lab Tasks

1. **Full-to-Paged Migration:** Port a sketch from `kcomp_oled.h` to `kcomp_oled_paged.h` and compare the compiler's reported SRAM usage (expect `~896` bytes saved).
2. **Determinism Check:** Place a counter outside the `firstPage()` / `nextPage()` loop and verify it increments by `1` per frame instead of `8`.
3. **Sensor HUD:** Read the potentiometer and distance sensor *before* `firstPage()`, then render both values inside the `do { ... } while (nextPage());` loop.
