---
slug: paj7620
driverId: paj7620
componentId: paj7620u2
icon: "👋"
locale: en
title: "9-Gesture Recognition Sensor (PAJ7620U2)"
runningHeader: "K-Comp V2 – 9-Gesture Recognition Sensor PAJ7620U2 and kcomp_paj7620.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply, I2C Bus (SDA/SCL), Fixed Address 0x73"
flowDir: in
flow:
  - "Hand Movement"
  - "IR LED & Optical Array"
  - "Gesture DSP"
  - "I2C Bus"
  - "MCU"
flowNote: "An integrated IR LED and optical CMOS array track 9 hand gestures at up to 240 fps."
hardwarePitfalls:
  - id: paj7620-hw-range
    severity: tip
    category: physics
    text: "Keep hand gestures 5 to 15 cm above the lens inside the 60° field of view for reliable tracking."
  - id: paj7620-hw-ir-interference
    severity: warning
    category: physics
    text: "Strong direct sunlight or external infrared lamps can saturate the optical CMOS array and cause missed gestures."
ideas:
  - "Touchless Snake or Pong controller"
  - "Swipe-controlled music / presentation clicker"
  - "Magic wave door lock"
---

## Hardware & Physics

### 👋 What is it?

The **PAJ7620U2** is an optical sensor that recognizes __nine 3D hand gestures__ over the K-Comp I²C bus. It detects **Up**, **Down**, **Left**, **Right**, **Forward**, **Backward**, **Clockwise**, **Counter-Clockwise**, and **Wave** motions without physical contact.

### ⚡ Electrical Explanation

The module combines an integrated **infrared LED** with an **optical CMOS array** to track hand movement. An internal **Digital Signal Processor (DSP)** analyzes reflected infrared light at up to `240 fps`.

### Key Hardware Facts:

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x73` (`PAJ7620_I2C_ADDR`).
- **Voltage:** Operates at `5V`.
- **Detection Range:** `5 cm` to `15 cm` above the sensor lens within a `60°` field-of-view.
- **Signal Flow:** Hand Movement ➔ IR LED & Optical Array ➔ Gesture DSP ➔ I²C Bus ➔ **MCU**.

## Driver & API

### 📚 `kcomp_paj7620.h`

This library handles the I²C communication and polls the gesture flags.

When you ask the library to tell you the type of gesture recognized, it does not give you a word. It gives you a number which is assigned to a `#define` in the library. The following constants are defined:

`PAJ7620_GESTURE_NONE`, `PAJ7620_GESTURE_UP`, `PAJ7620_GESTURE_DOWN`, `PAJ7620_GESTURE_LEFT`, `PAJ7620_GESTURE_RIGHT`, `PAJ7620_GESTURE_FORWARD`, `PAJ7620_GESTURE_BACKWARD`, `PAJ7620_GESTURE_CLOCKWISE`, `PAJ7620_GESTURE_COUNTER_CLOCKWISE`, `PAJ7620_GESTURE_WAVE`

**Usage:** `#include <kcomp_paj7620.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initPAJ7620(uint8_t address = PAJ7620_I2C_ADDR)` | **Setup:** Initializes the sensor and loads its Flash register table.<br />▪ `address`: Optional 7-bit I²C address (default `0x73`).<br />▪ Returns `true` if successful, `false` if not found. |
| `bool updatePAJ7620()` | **Poll:** Reads the sensor over I²C and returns `true` when a new gesture was detected. |
| `uint8_t getPAJ7620Gesture()` | **Read:** Returns the recognized gesture (e.g., `PAJ7620_GESTURE_LEFT`). |
| `void setPAJ7620FastMode(bool enable)` | **Config:** Pass `true` for `240fps` rapid swipe detection, or `false` for standard `120fps` tracking. |
| `void setPAJ7620CooldownMs(uint16_t cooldownMs)` | **Config:** Ignores new triggers for `cooldownMs` milliseconds after a valid read to prevent rebound false positives. `250ms` by default. |

### 📝 Sample Program

This program initializes the sensor and sends the recognized gesture to the Serial Monitor.

```c
#include <kcomp_paj7620.h>

void setup() {
  Serial.begin(115200);

  if (!initPAJ7620()) {
    Serial.println("Error: PAJ7620U2 not found! Check I2C wiring.");
    while (1);
  }
  Serial.println("PAJ7620U2 Online! Swipe your hand over the sensor...");
}

void loop() {
  if (updatePAJ7620()) { // Poll the sensor for a new gesture
    uint8_t gesture = getPAJ7620Gesture();

    switch (gesture) {
      case PAJ7620_GESTURE_UP: Serial.println("Gesture: UP");
        break;
      case PAJ7620_GESTURE_DOWN: Serial.println("Gesture: DOWN");
        break;
      case PAJ7620_GESTURE_LEFT: Serial.println("Gesture: LEFT");
        break;
      case PAJ7620_GESTURE_RIGHT: Serial.println("Gesture: RIGHT");
        break;
      case PAJ7620_GESTURE_FORWARD: Serial.println("Gesture: FORWARD");
        break;
      case PAJ7620_GESTURE_BACKWARD: Serial.println("Gesture: BACKWARD");
        break;
      case PAJ7620_GESTURE_CLOCKWISE: Serial.println("Gesture: C-WISE");
        break;
      case PAJ7620_GESTURE_COUNTER_CLOCKWISE:
        Serial.println("Gesture: COUNTER-CLOCKWISE");
        break;
      case PAJ7620_GESTURE_WAVE: Serial.println("Gesture: WAVE");
        break;
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **PAJ7620_GestureDetection** in the K-Comp examples folder!

## Pitfalls

- **Blocking Delays:**
  Using `delay(...)` freezes the main `loop()` and delays gesture polling.
  **The Fix:** Use non-blocking `millis()` timers and call `updatePAJ7620()` every frame so the system responds immediately.
- **Rebound Swipes & Per-Poll Reset:**
  Moving your hand back after a swipe can trigger the opposite direction; increase `setPAJ7620CooldownMs()` (default `250ms`) if needed. Always call `getPAJ7620Gesture()` inside `if (updatePAJ7620())`, because each poll clears the previous gesture.

## Lab Tasks

1. **All 9 Gestures Check:** Run `PAJ7620_GestureDetection` at `115200` baud and test all nine gestures at `5–15 cm` distance.
2. **Touchless Counter:** Increment a counter on `PAJ7620_GESTURE_RIGHT`, decrement on `PAJ7620_GESTURE_LEFT`, and reset to `0` on `PAJ7620_GESTURE_WAVE`.
3. **Cooldown & Speed Tuning:** Enable `setPAJ7620FastMode(true)` and compare `setPAJ7620CooldownMs(0)` against `setPAJ7620CooldownMs(400)` to observe rebound suppression.
