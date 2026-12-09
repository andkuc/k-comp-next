---
slug: oled
driverId: oled
componentId: onboard_oled
icon: "🖥️"
locale: en
title: "OLED Display (SSD1306)"
runningHeader: "K-Comp V2 – OLED Display and kcomp_oled.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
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

### 📚 `kcomp_oled.h`

Instead of heavy general-purpose libraries, we use a custom zero-heap library designed specifically for the ATmega328P. **Usage:** `#include <kcomp_oled.h>`

### 🧠 The Framebuffer (The "Shadow Screen")

Writing to the screen takes time. To prevent flicker, K-Comp creates a "virtual screen" in RAM called a **Buffer** (`1024 bytes`): draw shapes and text to the buffer, then call `updateDisplay()` to **push** everything to the physical screen at once. Use `OLED_COLOR_WHITE`, `OLED_COLOR_BLACK`, or `OLED_COLOR_INVERT` for color parameters.

### ⚙️ Function Reference – OLED Control & Scrolling

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initDisplay(uint8_t address = OLED_I2C_ADDRESS)` | **Setup:** Wakes up the screen (`0x3C` default), starts the charge pump, and clears memory. Returns `true` if found. |
| `void clearDisplay()` | **Erase:** Wipes the `1024`-byte memory buffer clean (all black). Call before drawing a new frame. |
| `void updateDisplay()` | **Show:** Pushes the buffer to the physical screen over I²C. Nothing appears until you call this! |
| `uint8_t getDisplayRotation()` / `void setDisplayRotation(uint8_t rotation)` | **Orientation:** Reads or sets rotation (`OLED_ROTATION_0`, `90`, `180`, `270`). |
| `void invertDisplay(bool invert)` / `void dimDisplay(bool dim)` | **Hardware Effects:** Instantly swaps Black/White (`invert`) or drops contrast to dim and save power (`dim`). |
| `void startScrollRight(uint8_t startPage, uint8_t endPage)` / `startScrollLeft(...)` / `stopScroll()` | **Scroll:** Hardware-scrolls pages `startPage..endPage` (`0–7`) right or left, or stops scrolling. |

### 🛠️ Function Reference – Geometry, Text & Bitmaps

| Function Name | Description & Parameters |
| :--- | :--- |
| `void drawPixel(int16_t x, int16_t y, uint8_t color)` / `bool getPixel(int16_t x, int16_t y)` | **Pixel:** Sets a pixel or reads whether `(x, y)` is ON *(full framebuffer only)*. |
| `void drawLine(int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t color)` | **Line:** Draws a straight line between `(x0, y0)` and `(x1, y1)`. |
| `void drawFastVLine(int16_t x, int16_t y, int16_t h, uint8_t color)` / `drawFastHLine(..., int16_t w, ...)` | **Fast Lines:** High-speed vertical (height `h`) and horizontal (width `w`) lines. |
| `void drawRect(int16_t x, int16_t y, int16_t w, int16_t h, uint8_t color)` / `fillRect(...)` | **Box:** Hollow outline or solid filled rectangle from top-left `(x, y)`. |
| `void drawCircle(int16_t x0, int16_t y0, int16_t r, uint8_t color)` / `fillCircle(...)` | **Circle:** Hollow outline or solid circle centered at `(x0, y0)` with radius `r`. |
| `void drawTriangle(int16_t x0, int16_t y0, int16_t x1, int16_t y1, int16_t x2, int16_t y2, uint8_t color)` / `fillTriangle(...)` | **Triangle:** Hollow outline or solid filled triangle connecting three points. |
| `void setCursor(int16_t x, int16_t y)` | **Cursor:** Sets the top-left starting coordinate for text. |
| `void printChar(char c, uint8_t color, uint8_t size)` / `void printText(const char* text, uint8_t color, uint8_t size)` | **Text:** Draws a single character or string (`size`: `OLED_TEXT_NORMAL`, `OLED_TEXT_LARGE`, `OLED_TEXT_HUGE`). |
| `void drawBitmap(int16_t x, int16_t y, const uint8_t* bitmap, int16_t w, int16_t h, uint8_t color)` | **Image:** Renders a 1-bit `PROGMEM` byte array (`w × h` pixels) at `(x, y)`. |

### ✨ Zero-Cost Layout Macros

Compile-time helpers: `CURRENT_WIDTH`, `CURRENT_HEIGHT`, `OLED_PCT_X(percent)`, `OLED_PCT_Y(percent)`, `OLED_TEXT_WIDTH(charCount, size)`, `OLED_TEXT_HEIGHT(size)`, `OLED_ALIGN_CENTER_X(charCount, size)`, `OLED_ALIGN_RIGHT_X(charCount, size)`, `OLED_ALIGN_CENTER_Y(size)`, and `OLED_ALIGN_BOTTOM_Y(size)`.

### 📝 Sample Program

This program draws a centered title and an expanding circle.

```c
#include <kcomp_oled.h>

int radius = 2;

void setup() {
  Serial.begin(115200);
  if (!initDisplay()) {
    Serial.println("OLED not found!");
    while (1);
  }
}

void loop() {
  clearDisplay(); // 1. Erase the virtual buffer

  // 2. Draw text centered at the top (11 characters)
  setCursor(OLED_ALIGN_CENTER_X(11, 1), 5);
  printText("HELLO WORLD", OLED_COLOR_WHITE, OLED_TEXT_NORMAL);

  // 3. Draw a growing circle in the center of the screen
  drawCircle(64, 32, radius, OLED_COLOR_WHITE);
  radius++;
  if (radius > 20) radius = 2;

  updateDisplay(); // 4. Push everything to the physical screen!
  delay(50);
}
```

💡 **Try it out:** You can find the full sample program **OLED_DisplayDiagnostics** in the K-Comp examples folder!

## Pitfalls

- **The Invisible Drawing:** If your screen is completely black, check whether you called `updateDisplay()` at the end of your loop. Drawing to the buffer does nothing to the physical screen until it is pushed!
- **The Memory Crash:** Because the standard library requires a `1024`-byte buffer, it consumes half of the ATmega328P's `2048` bytes of RAM before you write a single line of logic. __If your program behaves weirdly, resets randomly, or crashes when adding variables, you have likely hit the hardware memory ceiling.__ **The Fix:** Switch to the **Paged Library** (`#include <kcomp_oled_paged.h>`), shrinking the buffer from `1024` bytes down to `128` bytes (freeing `896` bytes of RAM!).
- **Do Not Mix Headers:** Never include both `kcomp_oled.h` and `kcomp_oled_paged.h` in the same sketch — they share identical function names.

## Lab Tasks

1. **Layout Dashboard:** Use `OLED_ALIGN_CENTER_X`, `OLED_ALIGN_RIGHT_X`, and `OLED_ALIGN_BOTTOM_Y` to place a title, live potentiometer percentage, and a progress bar.
2. **Bounce Ball:** Animate a `fillCircle()` bouncing off all four walls (`0..127`, `0..63`) using `clearDisplay()` and `updateDisplay()`.
3. **Orientation & Invert:** Toggle `invertDisplay()` on a START click and cycle `setDisplayRotation(0..3)` on a SELECT click.
