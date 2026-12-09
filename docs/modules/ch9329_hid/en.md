---
slug: ch9329_hid
driverId: ch9329_hid
componentId: ch9329
icon: "⌨️"
locale: en
title: "CH9329 HID (Mouse & Keyboard) Module"
runningHeader: "K-Comp V2 – CH9329 HID (Mouse & Keyboard) and kcomp_ch9329_hid.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V power, UART Serial (9600 baud, Mode 0), USB HID output to host computer"
flowDir: out
flow:
  - "MCU"
  - "Serial Data (UART)"
  - "CH9329 Chip"
  - "USB Cable"
  - "Target Computer"
flowNote: "UART frames from the MCU are translated by the CH9329 into standard USB HID mouse and keyboard reports."
hardwarePitfalls:
  - id: ch9329-hw-mode-baud
    severity: warning
    category: wiring
    text: "The CH9329 must be in Mode 0 (Mouse & Keyboard) at 9600 baud; if altered to 115200 baud or another mode, it will ignore commands."
  - id: ch9329-hw-uart-crossover
    severity: warning
    category: wiring
    text: "Cross UART lines between the MCU and the module (MCU RX to CH9329 TX, MCU TX to CH9329 RX) with common 5V/GND."
ideas:
  - "Tilt-controlled PC game controller (with GY-BMI160)"
  - "Custom macro keypad for shortcuts"
  - "Joystick mouse for accessibility"
---

## Hardware & Physics

### ⌨️ What is it?

The **CH9329 Module** is a serial-to-HID (__Human Interface Device__) converter. When you plug it into a computer via USB, the computer believes you have plugged in a standard mouse and keyboard.

### ⚡ Electrical Explanation

- __Simulation:__ The module does not have physical keys or a laser sensor. Instead, it listens for serial commands from the **MCU** and translates them into standard USB HID packets.
- __The "Unbrick" Mode:__ The CH9329 chip has several modes. It must be in **Mode 0** (Standard Mouse & Keyboard) to work with this library.
- __Baud-Rate:__ The CH9329 must be configured to `9600` baud. If your module was altered to `115200` baud it will not understand the commands sent by this library.

### Key Hardware Facts

- **RX Pin:** The MCU receives data on e.g. Digital Pin `D6` (connected to CH9329 `TX`).
- **TX Pin:** The MCU sends commands on e.g. Digital Pin `D7` (connected to CH9329 `RX`).
- **Baud-Rate:** `9600`
- **Voltage:** Operates at `5V`.
- **Signal Flow:** **MCU** ➔ Serial Data ➔ CH9329 Chip ➔ USB Cable ➔ Target Computer.

## Driver & API

### 📚 `kcomp_ch9329_hid.h`

Building raw USB HID packets and checksums manually is complex. This library handles the serial framing, keycodes, and mouse reports for you.

**Usage:** `#include <kcomp_ch9329_hid.h>`

### 💡 The Hidden Key Map

How do you tell a computer to press `F12`, the Windows Key, or `Enter`? These aren't normal letters. They are raw hexadecimal numbers. Open `kcomp_ch9329_hid.h`! You will find a list of `#define` macros mapping out every key (e.g., `#define KEY_RETURN 0xB0U`).

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initCH9329(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = CH9329_BAUD_DEFAULT)` | **Setup:** Starts the module.<br />▪ `rxPin` / `txPin`: The pins connected to the module.<br />▪ `baudRate`: Optional UART speed (default `9600`). |
| `void resetCH9329Mode()` | **Repair:** Forces the chip into the correct operating mode (Mode 0). Only use this if the computer stops recognizing the chip as a keyboard. Wait `3` seconds after calling this for the chip to reboot. |
| `void typeCH9329Text(const char* text)` | **Action:** Automatically types out a full string (letters, digits, spaces, tabs, newlines).<br />▪ Example: `typeCH9329Text("Hello from K-Comp");` |
| `size_t writeCH9329Key(uint8_t key)` | **Action:** Presses and releases a single key.<br />▪ Example: `writeCH9329Key('a');` |
| `size_t pressCH9329Key(uint8_t key)` | **Action:** Presses and holds a key down. Useful for modifiers (Shift, Ctrl, Alt, Win/GUI). |
| `size_t releaseCH9329Key(uint8_t key)` | **Action:** Releases a key that was held down. |
| `void releaseCH9329AllKeys()` | **Action:** Lifts all fingers off the fake keyboard (and releases mouse buttons). Always call this after using `pressCH9329Key()`. |
| `void moveCH9329Mouse(int8_t dx, int8_t dy)` | **Action:** Moves the mouse relative to its position.<br />▪ `dx`, `dy`: Values from `-128` to `+127`. Negative = Left/Up, Positive = Right/Down. |
| `void moveCH9329MouseAbsolute(uint16_t x, uint16_t y)` | **Action:** Moves the mouse to a specific coordinate.<br />▪ `x`, `y`: Values range from `0` to `4096`. |
| `void clickCH9329Mouse(uint8_t buttons)` | **Action:** Presses mouse buttons.<br />▪ `1` (`CH9329_MOUSE_LEFT`) = Left, `2` (`CH9329_MOUSE_RIGHT`) = Right, `4` (`CH9329_MOUSE_MIDDLE`) = Middle, `0` = Release. |
| `void scrollCH9329Mouse(int8_t wheel)` | **Action:** Scrolls the mouse wheel.<br />▪ `1` = Up, `-1` = Down. |

### 📝 Sample Program

This program waits for you to type a number into the Serial Monitor, and then executes a macro or mouse movement on the target computer.

```c
#include <kcomp_ch9329_hid.h>

#define RX_PIN 6
#define TX_PIN 7

void setup() {
  Serial.begin(115200);
  initCH9329(RX_PIN, TX_PIN);

  Serial.println("--- CH9329 HID Controller ---");
  Serial.println("Type '1' to draw a square with the mouse.");
  Serial.println("Type '2' to type a message.");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while (Serial.available()) Serial.read(); // Clear buffer

    if (cmd == '1') {
      Serial.println("Moving Mouse...");
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(10, 0); delay(20); }  // Right
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(0, 10); delay(20); }  // Down
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(-10, 0); delay(20); } // Left
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(0, -10); delay(20); } // Up
    }
    else if (cmd == '2') {
      Serial.println("Make sure a text window is active!");
      delay(2000); // Give user 2 seconds to click into a text box
      typeCH9329Text("Hello from the K Comp");
      writeCH9329Key(KEY_RETURN); // Press Enter
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **CH9329HID_MouseAndKeyboard** in the K-Comp examples folder!

## Pitfalls

- __The "Stuck Key" Trap:__ If you use `pressCH9329Key(KEY_LEFT_CTRL)` but forget to call `releaseCH9329AllKeys()`, the target computer will think the Control key is permanently pressed!
  - __The Fix:__ Always, always call `releaseCH9329AllKeys()` after executing a macro combination.
- __The Device is Not Recognized:__ If the computer says `"USB Device Not Recognized"`, the chip might be in a different communication mode.
  - __The Fix:__ Call `resetCH9329Mode()` once in your `setup()`, wait `3` seconds, and unplug/replug the USB cable.
- __Supported Characters:__ The built-in key lookup table translates letters (`A–Z`, `a–z`), digits (`0–9`), spaces, tabs, newlines, and `KEY_*` navigation/F1–F12 macros; punctuation symbols like `!` or `.` are ignored.

## Lab Tasks

1. **Mouse Square & Click:** Run `CH9329HID_MouseAndKeyboard` and trigger both relative mouse motion and a left-click/release sequence.
2. **Safe Shortcut Macro:** Send `Ctrl+A` followed by `releaseCH9329AllKeys()` on button press and confirm no modifier key stays stuck.
3. **Absolute Pointer:** Jump the cursor to the center of the screen using `moveCH9329MouseAbsolute(2048, 2048)` and scroll down 5 ticks.
