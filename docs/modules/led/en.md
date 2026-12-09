---
slug: led
driverId: led
componentId: onboard_led
icon: "💡"
locale: en
title: "Red Status LED"
runningHeader: "K-Comp V2 – LED and kcomp_led.h"
pitfallsHeading: "⚠️ Pitfall: \"Blocking\" Code"
electrical: "Red LED with series current-limiting resistor on PWM Pin D5 (DIP S1-2 ON, AVR Timer0)"
flowDir: out
flow:
  - "MCU"
  - "DIP S1-2"
  - "Resistor"
  - "Red LED"
  - "0V (GND)"
flowNote: "Hardware PWM on D5 (Timer0) switches the LED rapidly between 0 V and 5 V so your eyes perceive smooth average brightness."
hardwarePitfalls:
  - id: led-hw-dip-s1-2
    severity: critical
    category: wiring
    text: "DIP switch S1-2 must be switched ON to connect the onboard red LED to D5."
  - id: led-hw-polarity
    severity: tip
    category: physics
    text: "An LED is a one-way diode — current flows from Anode (+) through the current-limiting resistor to Cathode (GND)."
ideas:
  - "Traffic light"
  - "Status indicator"
  - "PWM breathing light"
---

## Hardware & Physics

### 💡 What is it?

The **Red LED** (Light Emitting Diode) is a simple output device used to give visual feedback to the user. On your K-Comp board, this LED can indicate an error, or pulse to add atmosphere to a game.

### ⚡ Electrical Explanation

An LED is a specific type of **diode**, which acts like a one-way street for electricity. Current flows from the **Anode (`+`)** to the **Cathode (`-`)**, emitting light as it passes through.

### Key Hardware Facts:

- **Connection:** The LED is wired to **Digital Pin `D5`** on the **MCU** (requires **DIP switch `S1-2` = ON**).
- **PWM Control:** Because Pin `D5` supports **Pulse Width Modulation** (Timer0), we can do more than just turn it **ON** or **OFF** — we can control its brightness (dimming) via software.
- **Signal Flow:** **MCU (`Pin D5`) ➔ DIP `S1-2` ➔ Resistor ➔ LED ➔ 0V**

### 📉 How Dimming Works: PWM (Pulse Width Modulation)

Digital pins usually only have two states: **`HIGH` (`5V`)** or **`LOW` (`0V`)**. How do we dim the LED to `50%` brightness? We cheat by switching it ON and OFF very, very fast! This technique is called **Pulse Width Modulation (PWM)**.

- The **"Duty Cycle"** is the percentage of time the signal is **ON**.
- Your eyes are too slow to see the flickering; instead, you see the *average* brightness.

| Brightness | Duty Cycle | Graphical Representation |
| :--- | :--- | :--- |
| `0%` (OFF) | `0%` | `____________________` (Always Low) |
| `25%` (Dim) | `25%` | `_█____█____█____█___` (Mostly Low, short pulses) |
| `50%` (Medium) | `50%` | `_██___██___██___██__` (Half ON, Half OFF) |
| `100%` (Bright) | `100%` | `████████████████████` (Always High) |

## Driver & API

### 📚 `kcomp_led.h`

To make controlling the LED easier, we use a custom library. **How to use it:** Always add `#include <kcomp_led.h>` at the very top of your code.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initLed()` | **Setup:** Prepares Pin `D5` for output. Must be called once inside **`setup()`**. |
| `void setLed(uint8_t brightness)` | **Turn On:** Sets the brightness.<br />▪ `brightness`: A number from `0` (OFF) to `100` (max brightness). *(Automatically mapped to `0–255` PWM.)* |
| `void setLedOff()` | **Turn Off:** Switches the LED off. It is the same as `setLed(0)`. |
| `void fadeLedInBlocking(uint8_t brightness, uint16_t durationMs)` | **Animation:** Smoothly brightens the LED (quadratic ease-in).<br />▪ `brightness`: Target brightness (`0–100`).<br />▪ `durationMs`: Time in milliseconds (e.g., `1000` = `1s`). |
| `void fadeLedOutBlocking(uint8_t brightness, uint16_t durationMs)` | **Animation:** Smoothly dims the LED to darkness (quadratic ease-out).<br />▪ `brightness`: Starting brightness (`0–100`).<br />▪ `durationMs`: Time in `ms`. |

### 📝 Sample Program

Below is a simple program to test your LED.

```c
#include <kcomp_led.h> // 1. Include the library

void setup() {
  Serial.begin(115200);
  initLed();         // 2. Initialize the LED pin (make sure DIP S1-2 is ON!)
  Serial.println("LED Ready!");
}

void loop() {
  // Turn LED on at 50% brightness
  setLed(50);
  delay(1000);       // Wait 1 second

  // Smoothly fade out to 0 over 1 second (Blocking!)
  fadeLedOutBlocking(50, 1000);
  delay(1000);       // Wait before starting again
}
```

💡 **Try it out:** You can find the full sample program **LED_BrightnessAndFade** in the K-Comp examples folder!

## Pitfalls

The animation functions (`fadeLedInBlocking` and `fadeLedOutBlocking`) are **Blocking**.

- **What this means:** When you call `fadeLedInBlocking(100, 2000)`, the **MCU** stays inside that function for the full `2` seconds to calculate the light curve.
- **The Consequence:** During those `2` seconds, the **MCU** **cannot** read button presses, update the display, or check sensors.
- **DIP Switch `S1-2`:** Make sure **DIP `S1-2` = ON**, otherwise the LED stays completely dark.

## Lab Tasks

1. **Breathing Heartbeat:** Pulse the LED smoothly with `fadeLedInBlocking(100, 800)` and `fadeLedOutBlocking(100, 800)`.
2. **Potentiometer Dimmer:** Feed `getPotentiometerValue()` (`0..100`) directly into `setLed()` for flicker-free manual dimming.
3. **Non-Blocking Blink:** Replace `delay()` with `millis()` to blink the LED at `2 Hz` while still responding to START button clicks.
