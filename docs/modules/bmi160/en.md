---
slug: bmi160
driverId: bmi160
componentId: bmi160
icon: "🧭"
locale: en
title: "6-Axis Motion Sensor (BMI160)"
runningHeader: "K-Comp V2 – 6-Axis Motion Sensor BMI160 and kcomp_bmi160.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V (3.3V breakout regulator), I2C Bus (SDA/SCL), Default Address 0x69 (Alt 0x68)"
flowDir: in
flow:
  - "Motion"
  - "BMI160 Chip"
  - "Analog Voltage / ADC"
  - "I2C Data"
  - "MCU"
flowNote: "Gravity anchors Pitch & Roll digitally; Yaw is numerically integrated from gyroZ."
hardwarePitfalls:
  - id: bmi160-hw-address-sdo
    severity: warning
    category: wiring
    text: "Default I2C address is 0x69 (SDO floating/HIGH); breakouts with SDO pulled LOW use 0x68."
  - id: bmi160-hw-yaw-drift
    severity: warning
    category: physics
    text: "Gravity cannot measure flat rotation, so Yaw (angleZ) drifts over time and requires fast sampling (<= 50 ms)."
ideas:
  - "Tilt-controlled marble maze on OLED"
  - "Digital spirit level"
  - "Step counter / shake-to-roll dice"
---

## Hardware & Physics

### 🧭 What is it?

The **BMI160** is a "6-axis" Inertial Measurement Unit (IMU). It contains two sensors in one tiny package: a __3-axis Accelerometer__ (gravity and tilt) and a __3-axis Gyroscope__ (rotation speed). It allows you to detect if the device is being tilted, shaken, or spun and to get __X__, __Y__ and __Z__ angle.

### ⚡ Electrical Explanation

- **Accelerometer:** Measures the force of gravity (`9.81 m/s²`). By seeing which direction gravity is pulling, the chip calculates **Pitch** and **Roll**.
- **Gyroscope:** Measures how fast the device is spinning in degrees per second. Unlike the accelerometer, it doesn't care about gravity; it only feels movement.
- **Communication:** It uses the **I²C protocol** and shares `SDA` and `SCL` wires with the display.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x69` (`BMI160_ADDR_DEFAULT`, alt `0x68` via `BMI160_ADDR_ALT` if `SDO` is LOW).
- **Logic Voltage:** `5V` (breakout with onboard `3.3V` regulator).
- **Signal Flow:** Motion ➔ BMI160 Chip ➔ Analog Voltage / ADC ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_bmi160.h`

This library handles the complex trigonometry required to turn raw G-forces into degrees of tilt.

**Usage:** `#include <kcomp_bmi160.h>`

### 📦 The Data Structure

When you call `getBMI160Data()`, you receive a `BMI160Data` struct containing:

| Field | Type | Description |
| :--- | :--- | :--- |
| `accelX` / `Y` / `Z` | `float` | Raw acceleration in `m/s²`. |
| `gyroX` / `Y` / `Z` | `float` | Raw rotation speed in `deg/s`. |
| `angleX` | `float` | Pitch: Forward/Backward tilt in degrees. |
| `angleY` | `float` | Roll: Left/Right tilt in degrees. |
| `angleZ` | `float` | Yaw: Left/Right rotation (heading) in degrees. |
| `temperature` | `float` | Internal chip temperature in `°C`. |

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initBMI160(uint8_t address = BMI160_ADDR_DEFAULT)` | **Setup:** Initializes the sensor (`0x69` default or `0x68` via `BMI160_ADDR_ALT`). Must be called in `setup()`.<br />▪ Returns `true` if the sensor was initialized successfully (chip ID `0xD1`). |
| `BMI160Data getBMI160Data()` | **Read:** Returns the latest motion, angle, and temperature data. |
| `void resetBMI160Yaw()` | **Reset:** Sets the Z-angle (Yaw) back to zero. |

### 📝 Sample Program

This program reads the tilt angles from the BMI160 and prints them to the Serial Monitor.

```c
#include <kcomp_bmi160.h>

void setup() {
  Serial.begin(115200);

  // --- THE INITIALIZATION CHECK ---
  // initBMI160() returns 'true' if the Chip ID (0xD1) is found.
  // We stop the program if the sensor is missing.
  if (!initBMI160()) {
    Serial.println("CRITICAL ERROR: BMI160 sensor not found!");
    Serial.println("1. Check SDA/SCL wiring.");
    Serial.println("2. Check if the module has power (VCC/GND).");
    // Stop the program here (infinite loop).
    while(1);
  }
  Serial.println("Motion Sensor Ready!");
}

void loop() {
  // 1. Get the latest data
  BMI160Data data = getBMI160Data();

  // 2. Print the angles
  Serial.print("Pitch: "); Serial.print(data.angleX);
  Serial.print(" | Roll: "); Serial.println(data.angleY);

  // 3. Logic Example: Tilt-to-Action
  if (data.angleX > 30) { Serial.println("Action: MOVING FORWARD"); }
  else if (data.angleX < -30) { Serial.println("Action: BRAKING"); }

  // IMPORTANT: For accurate Z-angle (Yaw), keep the loop fast!
  delay(50);
}
```

💡 **Try it out:** You can find the full sample program **BMI160_TiltAndYaw** in the K-Comp examples folder!

## Pitfalls

There is a major difference between how the library calculates X/Y and Z angles:

- __Pitch & Roll (X and Y):__ These use gravity as an "anchor." They are very stable and never drift.
- __Yaw (Z):__ Gravity doesn't change when you spin flat on a table. Therefore, the library must estimate the Z-angle by adding up gyro speeds over time (by numerical integration, with a `1.0 deg/s` deadzone).
- **The Consequence:** Because of tiny mathematical errors that add up, the Z-angle will slowly "drift" even if the sensor is perfectly still. You should provide a button in your code to call `resetBMI160Yaw()` occasionally. Furthermore, you have to call `getBMI160Data()` at least every __50ms__ to get acceptable Z-angle readings.
- **Address `0x69` vs. `0x68`:** If `initBMI160()` returns `false`, check `SDA`/`SCL` wiring and test `initBMI160(BMI160_ADDR_ALT)` (`0x68`) in case `SDO` is pulled LOW.

## Lab Tasks

1. **Digital Spirit Level:** Print `angleX` and `angleY` live at `115200` baud and light an LED whenever both angles stay within `±3°`.
2. **Yaw Heading & Reset:** Print `angleZ` every `20 ms` and wire a button that calls `resetBMI160Yaw()` to zero the heading before spinning the board `90°`.
3. **Shake Detector:** Compute the acceleration magnitude from `accelX`, `accelY`, and `accelZ` and trigger a Serial alert whenever a sharp shake exceeds `18 m/s²`.
