---
slug: potentiometer
driverId: potentiometer
componentId: onboard_pot
icon: "🎛️"
locale: en
title: "Potentiometer"
runningHeader: "K-Comp V2 – Potentiometer and kcomp_potentiometer.h"
pitfallsHeading: "⚠️ Pitfall: \"Signal Jitter\" (Noise)"
electrical: "Rotary voltage divider (0–5V) wired to Analog Pin A0 (DIP S1-3 ON, 10-bit ADC)"
flowDir: in
flow:
  - "Knob Rotation"
  - "Voltage Divider (0-5V)"
  - "ADC (A0, DIP S1-3)"
  - "MCU"
flowNote: "Sliding the wiper across the resistive track creates a 0–5 V voltage divider digitized into 1024 steps (0–1023) by the MCU."
hardwarePitfalls:
  - id: pot-hw-dip-s1-3
    severity: critical
    category: wiring
    text: "DIP switch S1-3 must be switched ON to connect the potentiometer wiper to A0; when OFF, A0 floats and outputs noise."
  - id: pot-hw-jitter
    severity: tip
    category: physics
    text: "Analog ADC readings naturally wiggle by ±1–2 counts even when the knob is untouched."
ideas:
  - "LED dimmer"
  - "Servo angle dial"
  - "Threshold adjuster"
---

## Hardware & Physics

### 🎛️ What is it?

The **Potentiometer** is a rotating knob, like a volume dial. It is an **Analog Input** device. On K-Comp, you can use it to set a precise value, like controlling the speed of a game, or the frequency of a sound.

### ⚡ Electrical Explanation

Inside the metal housing is a resistive strip. The knob controls a **Wiper** that slides along this strip.

- Turning the knob changes the length of the strip the electricity must flow through.
- This creates a variable **Voltage Divider**.
- The output voltage changes from **`0V`** to **`5V`** depending on the knob's angle.

### Key Hardware Facts:

- **Connection:** The wiper is connected to **Analog Pin `A0`** on the **MCU** (requires **DIP switch `S1-3` = ON**).
- **Function:** It converts physical rotation (angle) into electrical voltage.
- **Signal Flow:** **Rotation ➔ Resistance Change ➔ Voltage Change (`0-5V`) ➔ ADC ➔ Number (MCU)**

| Knob Position | Voltage | Digital Value |
| :--- | :--- | :--- |
| Far Left | `0V` | `0` |
| Middle | `2.5V` | `~512` |
| Far Right | `5V` | `1023` |

### 📉 How It Works: Analog to Digital (ADC)

The **MCU** cannot understand "Voltage". It only understands numbers. The **ADC (Analog-to-Digital Converter)** takes the `0-5V` signal and chops it into **`1024` steps** (`0` to `1023`). On the K-Comp V2 board, the library automatically orients the reading so turning **clockwise** increases the value, and also scales it to a clean `0` to `100` percentage.

## Driver & API

### 📚 `kcomp_potentiometer.h`

To use the knob, you must include the library at the top of your sketch: `#include <kcomp_potentiometer.h>`.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initPotentiometer()` | **Setup:** Initializes the hardware connection on Pin `A0`. This must be called once inside your **`setup()`** function. |
| `uint16_t getPotentiometerRaw()` | **Read Raw Value:** Returns the precise position of the knob (clockwise increasing).<br />▪ **Returns:** An integer between `0` (Min) and `1023` (Max). |
| `uint8_t getPotentiometerValue()` | **Read Percentage:** Returns the position as a simple percentage.<br />▪ **Returns:** An integer between `0` and `100` *(useful for screen brightness or volume)*. |

### 📝 Sample Program

This program reads the potentiometer raw value and percentage and prints them to the Serial Monitor.

```c
#include <kcomp_potentiometer.h> // 1. Include the library

void setup() {
  Serial.begin(115200);
  initPotentiometer();      // 2. Initialize the hardware (make sure DIP S1-3 is ON!)
  Serial.println("Potentiometer Ready!");
}

void loop() {
  // 3. Read the raw precision value (0-1023)
  uint16_t raw = getPotentiometerRaw();

  // 4. Read the simple percentage value (0-100)
  uint8_t percent = getPotentiometerValue();

  Serial.print("Raw: ");
  Serial.print(raw);
  Serial.print(" | Percent: ");
  Serial.println(percent);

  delay(500); // Wait 0.5s so the screen doesn't scroll too fast
}
```

💡 **Try it out:** You can find the full sample program **Potentiometer_ReadPosition** in the K-Comp examples folder!

## Pitfalls

Analog sensors are never perfectly stable. Even if you don't touch the knob, the value might wiggle slightly (e.g., jumping between `500`, `501`, and `499`).

- **The Solution:** If you need a perfectly steady number, ignore tiny changes in your code (e.g., "only update if the value changes by more than `2`").
- **DIP Switch `S1-3`:** Always verify **DIP `S1-3` = ON**. When `S1-3` is OFF, pin `A0` is floating and reads unpredictable random noise.

## Lab Tasks

1. **Range Verification:** Turn the knob slowly from far left to far right and verify `getPotentiometerRaw()` sweeps `0..1023` and `getPotentiometerValue()` sweeps `0..100`.
2. **Jitter Filter:** Only print a new Serial line when `abs((int)raw - lastRaw) > 3` so untouched readings stay completely quiet.
3. **OLED Progress Bar:** Draw a horizontal bar (`fillRect()`) on the OLED whose width tracks `getPotentiometerValue()` live.
