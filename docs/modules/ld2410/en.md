---
slug: ld2410
driverId: ld2410
componentId: ld2410c
icon: "📡"
locale: en
title: "Human Presence Radar (LD2410C)"
runningHeader: "K-Comp V2 – Human Presence Radar LD2410C and kcomp_ld2410.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply (~80 mA), UART Serial RX/TX (e.g. D6 & D7, crossed), 9600 baud on AVR SoftwareSerial"
flowDir: in
flow:
  - "Radar Waves"
  - "Reflection"
  - "LD2410C Chip"
  - "UART Serial"
  - "MCU"
flowNote: "24 GHz FMCW reflections are decoded onboard and streamed continuously as binary UART frames."
hardwarePitfalls:
  - id: ld2410-hw-baud-rate
    severity: critical
    category: wiring
    text: "Factory baud rate is 256000 (too fast for AVR SoftwareSerial); switch to 9600 baud for AVR, or restore 256000 baud to reconnect the Bluetooth app."
  - id: ld2410-hw-metal-and-power
    severity: warning
    category: physics
    text: "24 GHz radar passes through plastic and thin wood but is blocked by metal; supply a stable 5V rail (~80 mA)."
ideas:
  - "Smart desk lamp that stays on while you sit still"
  - "Room occupancy counter"
  - "Touchless wake-up screen"
---

## Hardware & Physics

### 📡 What is it?

The **LD2410C** is a "mmWave Radar" sensor. Unlike simple motion sensors (PIR) that only see *movement*, this radar transmits high-frequency radio waves to detect __Presence__.

- It contains a __24 GHz__ radio transmitter and receiver.
- It can detect __stationary__ humans by sensing the tiny chest movements while breathing.

### ⚡ Electrical Explanation

- **Technology:** It uses "FMCW" (Frequency Modulated Continuous Wave) radar technology, like what is used in modern cars.
- **Beam Width:** It sees a cone of about `60°`. It cannot see through metal, but it __can see through plastic and thin wood__ (so you can hide it inside a 3D-printed case!).
- **Power:** It requires `5V` and consumes `~80 mA`.

### Key Hardware Facts

- **Connection:** UART Serial (`RX` / `TX`), e.g. Pin `6` and Pin `7` (crossed: sensor `TX` ➔ MCU `RX`, sensor `RX` ➔ MCU `TX`).
- **Default Baud Rate:** `256000` (too fast for SoftwareSerial on AVR; change to `9600`).
- **Student Baud Rate:** `9600` (required for SoftwareSerial).
- **Power / Logic Voltage:** `5V` supply (`~80 mA`).
- **Signal Flow:** Radar Waves ➔ Reflection ➔ LD2410C Chip ➔ UART Serial ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ld2410.h`

This library manages the continuous binary data stream and simplifies the radar's reporting.

**Usage:** `#include <kcomp_ld2410.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initLD2410(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 9600UL)` | **Setup:** Starts the radar connection and listens up to `1.5 s` for a valid frame.<br />▪ `rxPin` / `txPin`: MCU pins (e.g., `6` and `7`).<br />▪ `baudRate`: Speed (use `9600` for SoftwareSerial).<br />▪ Returns `true` if sensor is online. |
| `bool updateLD2410()` | **Process:** MUST be called continuously in `loop()`. Reads incoming data.<br />▪ Returns `true` if a complete frame arrived. |
| `bool isLD2410PresenceDetected()` | **Check:** Returns `true` if anyone is there (Moving OR Sitting). |
| `bool isLD2410Moving()` | **Check:** Returns `true` if walking/running is detected. |
| `bool isLD2410Stationary()` | **Check:** Returns `true` if sitting/breathing is detected. |
| `int16_t getLD2410DistanceCM()` | **Data:** Returns distance to the target in `cm`. |
| `uint8_t getLD2410MovingEnergy()` | **Energy:** Returns moving-target radar energy (`0–100`). |
| `uint8_t getLD2410StationaryEnergy()` | **Energy:** Returns stationary-target radar energy (`0–100`). |
| `void setLD2410BaudRate(uint32_t newBaud)` | **Config:** Sends a configuration command to permanently change the sensor baud rate (e.g., `9600` or `256000`) and restarts the radar. |

### 📝 Sample Program

This program displays whether there is someone in the room or not and, if so, writes information to the Serial Monitor (sitting, moving, distance).

```c
#include <kcomp_ld2410.h>

#define RX_PIN 6 // Remember: TX connects to RX,
#define TX_PIN 7 //           RX connects to TX!

void setup() {
  Serial.begin(115200);
  if (!initLD2410(RX_PIN, TX_PIN, 9600)) { // Initialize at 9600 baud
    Serial.println("CRITICAL ERROR: Sensor not found!");
    while(1); // Stop
  }
  Serial.println("Radar System Online.");
}

void loop() {
  // 1. Read Data (Must be called fast!)
  if (updateLD2410()) {
    // 2. Logic - Print distance and state if detected
    if (isLD2410PresenceDetected()) {
      Serial.print("Target at: ");
      Serial.print(getLD2410DistanceCM());
      Serial.print(" cm");
      if (isLD2410Stationary()) Serial.println(" [Sitting]");
      else Serial.println(" [Moving]");
    } else {
      // 3. Print room empty message
      Serial.println("Room Empty.");
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **LD2410_PresenceRadar** in the K-Comp examples folder!

## Pitfalls

- __"My App doesn't connect anymore!"__
  - **The Cause:** You changed the baud rate to `9600` for the K-Comp. The *HLKRadarTool* Bluetooth App expects `256,000`.
  - **The Fix:** You cannot use both at the same time. If you need the App, use the Restoration Sketch to reset the sensor to `256,000` baud.
- __Dropped Frames & `delay()` in `loop()`:__
  - **The Cause:** On ATmega328P, SoftwareSerial uses a `64`-byte receive buffer. Adding `delay()` causes incoming radar frames to overflow and get discarded.
  - **The Fix:** Never block `loop()` — call `updateLD2410()` on every pass and double-check that `TX` and `RX` are crossed.

## Lab Tasks

1. **Smart Desk Lamp:** Run `LD2410_PresenceRadar` on `D6`/`D7` (`9600` baud) and turn an LED ON whenever `isLD2410PresenceDetected()` is `true` while sitting completely still.
2. **Energy Threshold Filter:** Print `getLD2410MovingEnergy()` and `getLD2410StationaryEnergy()` (`0–100`) and trigger only when stationary energy exceeds `40`.
3. **Hidden Enclosure Test:** Place a plastic box or thin wooden board in front of the radar to verify `24 GHz` waves pass through, then test with a metal lid to observe shielding.
