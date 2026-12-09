---
slug: ky039
driverId: ky039
componentId: ky039
icon: "💓"
locale: en
title: "Optical Pulse Sensor (KY-039)"
runningHeader: "K-Comp V2 – Optical Pulse Sensor KY-039 and kcomp_ky039.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply, 1 Analog ADC Pin (S, e.g. A0 or A3), IR LED + Phototransistor PPG"
flowDir: in
flow:
  - "IR LED & Finger"
  - "Phototransistor"
  - "Analog Voltage"
  - "ADC"
  - "MCU"
flowNote: "20 ms chunk averaging (50 Hz rejection) and a 5-window moving filter run in software on the MCU."
hardwarePitfalls:
  - id: ky039-hw-death-grip
    severity: warning
    category: physics
    text: "Pressing your finger too hard squeezes blood out of the fingertip capillaries (blanching) and erases the pulse signal."
  - id: ky039-hw-ambient-light
    severity: warning
    category: physics
    text: "The exposed phototransistor picks up ambient room light and 50 Hz lamp flicker; shield the sensor from bright overhead lamps."
ideas:
  - "Live heartbeat waveform on Serial Plotter"
  - "Simple pulse blinker with Red LED"
  - "Calm-breathing biofeedback game"
---

## Hardware & Physics

### 💓 What is it?

The **KY-039** is a very primitive optical sensor used to measure heart rate. It uses a technique called *Photoplethysmography* (PPG). It shines a light into your skin and measures how much light bounces back or passes through.

### ⚡ Electrical Explanation

The hardware consists of exactly two components:

- __Infrared LED__: Shines a bright, invisible light into your finger.
- __Phototransistor__: A light-sensitive receiver.

Every time your heart beats, blood rushes into the capillaries in your finger. Because blood is opaque, it temporarily blocks some of the infrared light. The phototransistor detects this microscopic dip in light, changing its analog output voltage.

### Key Hardware Facts

- **Connection:** Analog Pin (e.g. `A0` or `A3`).
- **Voltage:** `5V`
- **Signal Flow:** IR LED ➔ Finger Capillaries ➔ Phototransistor ➔ Analog Voltage ➔ ADC ➔ **MCU** ➔ *Digital Filter (Software)*.

## Driver & API

### 📚 `kcomp_ky039.h`

Because the hardware is incredibly basic, the raw signal is filled with electrical noise and light interference. This library acts like a primitive Digital Signal Processor (DSP). It averages readings in `20 ms` chunks (canceling `50 Hz` room-light flicker), runs a 5-window moving filter to clean noise, and calculates metrics like Heart Rate Variability (HRV).

**Usage:** `#include <kcomp_ky039.h>`

### 📦 The Data Structure

When you call `updateKY039()`, you receive a `KY039Data` struct containing:

| Field | Type | Description |
| :--- | :--- | :--- |
| `beatDetected` | `bool` | `true` for exactly one `updateKY039()` cycle the moment a pulse is found. |
| `bpm` | `uint8_t` | The estimated Beats Per Minute (weighted average, settles after 4 beats). |
| `intervalDiffMs` | `uint16_t` | Heart Rate Variability. The physical difference in milliseconds between your last two heartbeats. *(Higher HRV usually means you are relaxed!)* |
| `filteredSignal` | `uint16_t` | The clean, mathematically filtered waveform. |

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initKY039(uint8_t pin)` | **Setup:** Initializes the sensor. Must be called in `setup()`.<br />▪ `pin`: Analog Pin (e.g. `A0` or `A3`). |
| `KY039Data updateKY039()` | **The Worker:** CRITICAL! Call this in your `loop()` as often as possible (faster than every `5 ms`). If you don't call this, the math stops working. |

### 📝 Sample Program

This program monitors the sensor at maximum speed. It only prints data to the Serial Monitor on the exact moment a heartbeat is detected!

```c
#include <kcomp_ky039.h>

#define PULSE_PIN A0 // Connect the KY-039 'S' Pin to Analog 0

void setup() {
  Serial.begin(115200);
  initKY039(PULSE_PIN);
  Serial.println("K-Comp EKG System Online");
  Serial.println("Please place finger LIGHTLY on the sensor...");
}

void loop() {
  // 1. Run the DSP engine at maximum speed
  KY039Data heart = updateKY039();

  // 2. Only output data when the wave hits its peak!
  if (heart.beatDetected) {
    Serial.print("❤️ BEAT! | BPM: ");
    Serial.print(heart.bpm);
    Serial.print(" | HRV: ");
    Serial.print(heart.intervalDiffMs);
    Serial.println(" ms");
  } // Notice: There is absolutely NO delay() in this loop!
}
```

💡 **Try it out:** You can find the full sample program **KY039_PulseDetector** in the K-Comp examples folder!

## Pitfalls

- __The `delay()` Death Trap__
  This sensor measures things happening in milliseconds. If you put a `delay(100)` anywhere in your main `loop()`, the processor will be "asleep" while the heartbeat happens, the `20 ms` filter windows fall behind, and the library will miss the pulse entirely.
  **The Fix:** Write non-blocking code using `millis()`.
- __The Death Grip__
  If you press your finger against the sensor too hard, you will physically squeeze all the blood out of the capillaries in your fingertip (blanching).
  **The Fix:** Rest your finger *lightly* over the LED and receiver. Do not push down.
- __Ambient Light & Warm-Up__
  Overhead lamps can flood the exposed phototransistor with `50 Hz` flicker, and `bpm` stays `0` until the first 4 beats fill the weighted average. Shield the sensor slightly and hold still for a few seconds.

## Lab Tasks

1. **Zero-Delay Beat Monitor:** Run `KY039_PulseDetector` at `115200` baud, rest your finger lightly between the IR LED and phototransistor, and observe `BPM` and `HRV` after 4 beats.
2. **Waveform Plotter:** Print `heart.filteredSignal` every `20 ms` using `millis()` (no `delay()`) to visualize your live PPG pulse curve in the Serial Plotter.
3. **Pressure Experiment:** Compare the waveform amplitude with feather-light contact versus firm pressure to observe capillary blanching directly.
