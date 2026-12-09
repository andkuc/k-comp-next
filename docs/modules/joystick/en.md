---
slug: joystick
driverId: joystick
componentId: onboard_joystick
icon: "🕹️"
locale: en
title: "2-Axis Analog Joystick (KY-023)"
runningHeader: "K-Comp V2 – Joystick and kcomp_joystick.h"
pitfallsHeading: "⚠️ Pitfall: The \"Deadzone\" (Gap)"
electrical: "2-axis analog potentiometers at 90° (X on A2, Y on A1, 0–5V, 10-bit ADC centered at 512)"
flowDir: in
flow:
  - "Stick Movement"
  - "2x Potentiometers"
  - "Voltage (0-5V)"
  - "ADC"
  - "MCU"
flowNote: "Two 90° potentiometers convert stick deflection into 0–5 V analog voltages sampled by the MCU's 10-bit ADC."
hardwarePitfalls:
  - id: joystick-hw-deadzone
    severity: tip
    category: physics
    text: "Mechanical centering springs rarely settle at exactly 512; a ±50 deadzone prevents phantom drift."
  - id: joystick-hw-axes-only
    severity: warning
    category: wiring
    text: "Only the X (A2) and Y (A1) analog axes are wired on K-Comp V2; use START (D3) or SELECT (D4) for button clicks."
ideas:
  - "Robot remote control"
  - "Pan/tilt servo aim"
  - "OLED menu navigation"
---

## Hardware & Physics

### 🕹️ What is it?

The **Joystick** (Model **KY-023**) is your main input device for movement. On the K-Comp, you can use it to control a character in a game, steer a robot, or navigate menus.

### ⚡ Electrical Explanation

Inside the joystick, there are **two potentiometers** (variable resistors) at a `90°` angle to each other.

- One measures the **Left/Right** movement (X-axis).
- One measures the **Up/Down** movement (Y-axis).
- As you move the stick, it turns the internal wipers, changing the resistance. This changes the output voltage between `0V` and `5V`. The **MCU** reads this voltage and converts it into a number.

### Key Hardware Facts:

- **Connection (Y-Axis):** Connected to **Analog Pin `A1`**.
- **Connection (X-Axis):** Connected to **Analog Pin `A2`**.
- **Signal Flow:** **Movement ➔ Resistance Change ➔ Voltage Change (`0-5V`) ➔ ADC ➔ Digital Number (MCU)**

### 📉 How Coordinates Work: The "Centered" System

Standard analog inputs read a value from `0` to `1023`. However, the **K-Comp library** automatically does the math to make the **center position `0`**.

| Stick Position | Raw Value | K-Comp Library Value |
| :--- | :--- | :--- |
| Left / Down | `0` | `-512` |
| Center | `~512` | `0` |
| Right / Up | `1023` | `+511` |

- **Negative Numbers:** left or down.
- **Positive Numbers:** right or up.
- **Zero:** center (resting position).

## Driver & API

### 📚 `kcomp_joystick.h`

This library processes the raw data for you. It can calculate the **Direction** (e.g., `JOYSTICK_UP_LEFT`) and the **Intensity** (`0–100%`) automatically. **Usage:** `#include <kcomp_joystick.h>`.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initJoystick()` | **Setup:** Initializes the joystick. Sets pins `A1` and `A2` as inputs. Must be called once inside **`setup()`**. |
| `uint16_t getJoystickXRaw()` | **Raw ADC:** Returns the raw 10-bit X-axis reading (`0` to `1023`). |
| `int16_t getJoystickXValue()` | **X-Axis:** Gets the centered horizontal position (`-512` left to `+511` right). |
| `uint16_t getJoystickYRaw()` | **Raw ADC:** Returns the raw 10-bit Y-axis reading (`0` to `1023`). |
| `int16_t getJoystickYValue()` | **Y-Axis:** Gets the centered vertical position (`-512` down to `+511` up). |
| `JoystickDirection getJoystickDirection()` | **Direction:** Returns only the current `JoystickDirection` enum value (with `±50` deadzone). |
| `JoystickState getJoystickState()` | **Read Everything:** The "All-in-One" function. Samples X and Y once and returns a `JoystickState` struct containing both `.direction` and `.intensity` (`0..100%`). |

### 🧭 Joystick Directions (States)

When you access `state.direction`, it will be exactly **one** of these 9 values:

`JOYSTICK_CENTER`, `JOYSTICK_UP`, `JOYSTICK_DOWN`, `JOYSTICK_LEFT`, `JOYSTICK_RIGHT`, `JOYSTICK_UP_LEFT`, `JOYSTICK_UP_RIGHT`, `JOYSTICK_DOWN_LEFT`, `JOYSTICK_DOWN_RIGHT`.

```c
if (state.direction == JOYSTICK_UP_RIGHT) {
  // Move character diagonally
}
```

### 📝 Sample Program

This program prints the direction and intensity to the Serial Monitor.

```c
#include <kcomp_joystick.h>

void setup() {
  Serial.begin(115200);
  initJoystick(); // Initialize the hardware
  Serial.println("Joystick Ready!");
}

void loop() {
  // Get the calculated state (Direction + Intensity)
  JoystickState state = getJoystickState();

  // Print Intensity (0% to 100%)
  Serial.print("Speed: ");
  Serial.print(state.intensity);
  Serial.print("%");

  // Check specific directions
  if (state.direction == JOYSTICK_UP) {
    Serial.println(" -> Moving UP");
  } else if (state.direction == JOYSTICK_CENTER) {
    Serial.println(" -> Stopped");
  } else {
    Serial.println();
  }

  delay(200);
}
```

💡 **Try it out:** You can find the full sample program **Joystick_DirectionAndIntensity** in the K-Comp examples folder!

## Pitfalls

Mechanical joysticks are never perfect; when you let go, they might not settle at exactly `0` (it might be `2` or `-5`).

- **Built-in Deadzone (`±50`):** `getJoystickDirection()` and `getJoystickState()` automatically ignore any movement smaller than `50`, while `getJoystickXValue()` / `getJoystickYValue()` return the unfiltered offset.
- **One Sample via `getJoystickState()`:** Prefer `getJoystickState()` when you need both direction and intensity so both come from the same ADC reading.
- **Step Cooldown for Menus:** Reading the joystick directly in a fast `loop()` shifts menu or grid cursors hundreds of times per second — add a small `millis()` cooldown for step-by-step movement.

## Lab Tasks

1. **8-Way Compass:** Print all 9 `JoystickDirection` names and `.intensity` percentages cleanly over Serial at `115200` baud.
2. **Proportional Dimmer:** Control the onboard red LED brightness (`setLed()`) proportionally with `getJoystickState().intensity`.
3. **OLED Crosshair:** Map `getJoystickXValue()` and `getJoystickYValue()` onto `(0..127, 0..63)` to steer a dot across the OLED display.
