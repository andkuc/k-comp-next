---
slug: tof400c
driverId: tof400c
componentId: vl53l1x
icon: "🎯"
locale: en
title: "Time-of-Flight Laser Distance Sensor (TOF400C/VL53L1X)"
runningHeader: "K-Comp V2 – Time-of-Flight Laser Distance Sensor TOF400C/VL53L1X and kcomp_tof400c.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply, I2C Bus (SDA/SCL), Default Address 0x29, 940 nm Class 1 IR Laser"
flowDir: in
flow:
  - "Infrared Laser"
  - "Target Object"
  - "SPAD Receiver"
  - "I2C Data"
  - "MCU"
flowNote: "940 nm Class 1 laser round-trip time (~10 ns at 1.5 m) is converted to mm via Dynamic SPAD Selection."
hardwarePitfalls:
  - id: tof400c-hw-crosstalk-cap
    severity: critical
    category: physics
    text: "Remove any protective film or misaligned black cap over the optics; clipping the plastic causes optical crosstalk ('20 cm wall')."
  - id: tof400c-hw-sunlight-and-min
    severity: warning
    category: physics
    text: "Direct sunlight blinds the 940 nm SPAD receiver (use TOF400C_MODE_SHORT outdoors), and targets closer than 40 mm sit in the blindspot."
ideas:
  - "Laser tape measure on OLED"
  - "People counter at a doorway"
  - "Robot obstacle avoidance"
---

## Hardware & Physics

### 🎯 What is it?

The **TOF400C** is a long-distance ranging module built around the **VL53L1X** chip. It acts as a *LIDAR (Light Detection and Ranging)* system, measuring distances up to `400 cm` with `mm` resolution.

### ⚡ Electrical Explanation

Unlike ultrasonic sensors (e.g. *HC-SR04*) that use sound, this is a *Time-of-Flight (ToF)* optical sensor.

- **The Laser:** It fires fast pulses of invisible, eye-safe `940 nm` infrared laser light (Class 1).
- **The Stopwatch:** It uses a highly sensitive *SPAD (Single Photon Avalanche Diode)* array to detect the light bouncing back off an object. By measuring the nanoseconds it took the light to return, it calculates the distance!
- __Example:__ If you place your hand `1.5 m` away from the sensor, the laser pulse travels `3.0 m` total. The round-trip time is about `10 ns`.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x29` (`TOF400C_I2C_ADDR`).
- **Voltage:** Operates at **5V**.
- **Signal Flow:** Infrared Laser ➔ Target Object ➔ SPAD Receiver ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_tof400c.h`

This library manages an array of tuning parameters and dynamic sensitivity adjustments (DSS) required by the VL53L1X chip. It handles the laser firing in the background (`50 ms` period, default `TOF400C_MODE_LONG`) and retrieves the data.

**Usage:** `#include <kcomp_tof400c.h>`

### 📦 The Data Structure

Unlike other sensors that give you a single number (like `int`), the library gives you a `struct` (a package of variables). When you call `getTOF400CData()`, you get a package containing all of this:

| Field | Type | Description |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true` if a laser pulse has successfully bounced back and the value in `distanceMM` is valid. |
| `distanceMM` | `uint16_t` | The distance to the target in millimeters (`mm`). |

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initTOF400C(uint8_t address = TOF400C_I2C_ADDR)` | **Setup:** Starts I²C, checks the device ID (`0xEACC`), boots the firmware, and applies the tuning parameters.<br />▪ Returns `true` if connected, `false` if missing. |
| `void setTOF400CMode(TOF400CMode mode)` | **Configure:** Changes the maximum range of the laser.<br />▪ `mode`: Use `TOF400C_MODE_SHORT` (`~1.3 m`), `TOF400C_MODE_MEDIUM` (`~3.0 m`), or `TOF400C_MODE_LONG` (`~4.0 m`). |
| `TOF400CData getTOF400CData()` | **Read Data:** Checks if a pulse has returned and provides the `TOF400CData` struct. |

### 📝 Sample Program

This program initializes the sensor and continuously prints the distance of the nearest object to the Serial Monitor.

```c
#include <kcomp_tof400c.h>

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("K-Comp Laser LIDAR System");

  if (!initTOF400C()) { // 1. Initialize the sensor hardware
    Serial.println("Error: TOF400C not found. Check I2C wiring!");
    while(1); // Stop here
  }
  // setTOF400CMode(TOF400C_MODE_SHORT); // Optional: Set to short/medium
}

void loop() {
  // 2. Read the sensor; automatically runs the background state-machine
  TOF400CData laser = getTOF400CData();

  // 3. Only print if a new pulse has successfully bounced back
  if (laser.isValid) {
    Serial.print("Distance: "); Serial.print(laser.distanceMM);
    Serial.println(" mm");
  }
  // No delay() needed! The isValid check handles the timing naturally.
}
```

💡 **Try it out:** You can find the full sample program **TOF400C_LaserRanging** in the K-Comp examples folder!

## Pitfalls

- **The "20cm Wall" (Optical Crosstalk):**
  If your sensor only works from `0–20 cm` properly, you are experiencing *Optical Crosstalk*.
  **The Fix:** Remove the black cap (or protective film) over the sensor. The laser is clipping the edge of the plastic.
- **The "Sunlight Blindness" Problem:**
  If you take your sensor outside on a sunny day, it might max out at `0 mm` or freeze.
  **The Reason:** The sun produces a massive amount of infrared radiation. Outside, the sensor gets overwhelmed by the background infrared light, blinding it.
  **The Fix:** ToF sensors work best indoors. If you must use it outside, lower the laser's sensitivity by calling `setTOF400CMode(TOF400C_MODE_SHORT)` in your `setup()`.
- **The Minimum Distance Blindspot:**
  The sensor requires a minimum of `40 mm` of physical space to work properly.

## Lab Tasks

1. **Laser Tape Measure:** Run `TOF400C_LaserRanging` at `115200` baud and compare `distanceMM` against a physical ruler at `100 mm`, `500 mm`, and `1500 mm`.
2. **Range Mode Comparison:** Switch between `TOF400C_MODE_SHORT`, `TOF400C_MODE_MEDIUM`, and `TOF400C_MODE_LONG` near a bright window to compare maximum range and stability.
3. **Parking Distance Alarm:** Map `distanceMM` (`40–500 mm`) to buzzer beep intervals or LED zones (`Green > 300 mm`, `Yellow 150–300 mm`, `Red < 150 mm`).
