---
slug: servo_sg90
driverId: servo_sg90
componentId: sg90-180
componentIds:
  - sg90-180
  - sg90-360
  - hcsr04-sg90
icon: "⚙️"
locale: en
title: "SG90 Micro Servo"
runningHeader: "K-Comp V2 – SG90 Micro Servo and kcomp_servo_sg90.h"
pitfallsHeading: "⚠️ Pitfall: \"Wrong Function, Wrong Servo\""
electrical: "5V power (external 5V supply for 2+ servos / load), 50 Hz pulse (544–2400 µs) on any digital output pin"
flowDir: out
flow:
  - "MCU"
  - "Orange Signal Wire"
  - "Internal Servo Controller"
  - "DC Motor & Gearbox"
  - "Physical Rotation"
flowNote: "Pulse duration (544–2400 µs every 20 ms) tells the servo what angle to hold or speed to rotate at."
hardwarePitfalls:
  - id: servo-hw-brownout
    severity: critical
    category: power
    text: "Stalled or multiple SG90 servos draw 500–700 mA peaks and can reset the MCU on USB power; use an external 5V supply with shared GND."
  - id: servo-hw-mechanical-stop
    severity: warning
    category: physics
    text: "Forcing the arm past its 0°/180° mechanical stops damages the plastic gears."
ideasByComponent:
  sg90-180:
    - "Robotic arm / pan-tilt head (2–3 servos)"
    - "Automatic barrier gate or candy dispenser"
    - "Analog gauge needle pointer"
  sg90-360:
    - "Mini winch or elevator pulley"
    - "Slow rotating turntable / display stand"
    - "Compact 2-wheel mini rover"
  hcsr04-sg90:
    - "180° sonar sweep radar on OLED"
    - "Automatic obstacle-avoiding robot turret"
    - "Intruder angle tracker"
---

## Hardware & Physics

### ⚙️ What is it?

The **SG90 Micro Servo** is a small, lightweight motor used to create precise movements. Unlike a standard DC motor that spins freely, a servo can be told exactly where to point or how fast to spin. They are used for everything from robotic arms to driving wheels.

### ⚡ Electrical Explanation

Servos are controlled by sending a specific electrical pulse to them every `20ms` (`50 Hz`), similar in idea to a **PWM signal**.

- __Wires:__ The servo usually has three wires: [Brown (GND/0V)]{.wire-brown}, [Red (Power/5V)]{.wire-red}, and [Orange (Control Signal)]{.wire-orange}.
- __Signal:__ The **MCU** sends pulses through the orange wire (`544–2400 µs`). The duration (width) of this pulse tells the servo what angle to hold or what speed to rotate at.

### Key Hardware Facts

- **Connection:** Wired to **any Digital Output Pin** (e.g. `D6` — a hardware PWM pin is *not* required).
- **Servo IDs:** Supports up to 4 servos (`ID 0` to `3`) simultaneously.
- **Voltage:** `5V` *(for 2+ servos or heavy load, use a dedicated 5V supply with shared GND)*.
- **Signal Flow:** **MCU** ➔ Orange Signal Wire ➔ Internal Servo Controller ➔ PWM Logic ➔ DC Motor & Gearbox ➔ Physical Rotation.

### 🔄 Two Types of Servos

The library supports two distinct behaviors:

1. __Standard Positional (`180°`):__ Moves to a specific angle between `0°` and `180°` and holds that position. Used for joints, latches, or steering.
2. __Continuous Rotation (`360°`):__ Spins continuously like a wheel. You control the __speed__ and __direction__, not the position.

## Driver & API

### 📚 `kcomp_servo_sg90.h`

This library provides a simplified functional interface for controlling both positional and continuous rotation servos (without needing `Servo.h`).

**Usage:** `#include <kcomp_servo_sg90.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initServo(uint8_t id, uint8_t pin, uint8_t type)` | **Setup:** Attaches a servo to a specific pin.<br />▪ `id`: The unique ID (`0`–`3`).<br />▪ `pin`: Any digital output pin number (e.g., `6`).<br />▪ `type`: Use `SERVO_TYPE_180` or `SERVO_TYPE_360`. |
| `void setServoAngle(uint8_t id, uint8_t angle)` | **Control (180° Only):** Sets the target position.<br />▪ `angle`: Target in degrees (`0` to `180`). |
| `void setServoSpeed(uint8_t id, int8_t speed)` | **Control (360° Only):** Sets direction and speed.<br />▪ `speed`: Percentage from `-100` (backward) to `100` (forward).<br />▪ `0` = Stop |
| `void stopServo(uint8_t id)` | **Stop:** Halts the motor immediately.<br />▪ For `360°`: Sets speed to `0`.<br />▪ For `180°`: No effect (motor holds current angle). |

### 📝 Sample Program

Below is a simple program to test a standard `180°` servo on ID `0`.

```c
#include <kcomp_servo_sg90.h>

#define MY_SERVO_PIN  6
#define MY_SERVO_ID   0

void setup() {
  Serial.begin(115200);

  // Initialize servo 0 on Pin 6 as a 180-degree type
  initServo(MY_SERVO_ID, MY_SERVO_PIN, SERVO_TYPE_180);
  Serial.println("Servo Ready!");
}

void loop() {
  // Move to 0 degrees
  setServoAngle(MY_SERVO_ID, 0);
  delay(1000); // Wait for the arm to get there

  // Move to 90 degrees (Middle)
  setServoAngle(MY_SERVO_ID, 90);
  delay(1000);

  // Move to 180 degrees
  setServoAngle(MY_SERVO_ID, 180);
  delay(1000);
}
```

💡 **Try it out:** You can find the full sample program **ServoSG90_AngleSweep** in the K-Comp examples folder!

## Pitfalls

The library includes safety checks. If you try to set an __angle__ on a __`360°` servo__, or set a __speed__ on a __`180°` servo__, the command will be ignored.

**Why?** Sending an "angle" command to a wheel servo would just make it spin at a specific weird speed, which is confusing. The library prevents this mistake.

- **Timer1 & Pins `D9`/`D10` (ATmega328P):** Because this library uses **Timer1** in the background (so any digital pin works), `analogWrite()` PWM on `D9`/`D10` is disabled and it conflicts with other Timer1 libraries (e.g. RF433).
- **Power Supply:** Loaded or multiple servos draw `500–700 mA` peaks and can reset the MCU on USB — use an external `5V` supply with common `GND` when running 2+ servos.

## Lab Tasks

1. **Smooth Sweep:** Sweep an SG90 on `D6` between `10°` and `170°` in `5°` steps using `millis()`.
2. **Dual-Servo Control:** Drive two servos (`ID 0` on `D6`, `ID 1` on `D7`) in opposite directions.
3. **Safety & Timer1 Check:** Verify `setServoSpeed()` is ignored on a `SERVO_TYPE_180` channel and explain why `D9`/`D10` PWM is disabled.
