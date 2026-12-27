---
slug: motor_i2c
driverId: motor_i2c
componentId: tb6612fng
icon: "🚗"
locale: en
title: "Dual DC Motor Driver Shield (I²C / TB6612FNG — HW-648 V1.0.1)"
runningHeader: "K-Comp V2 – Dual DC Motor Shield (TB6612FNG) and kcomp_motor_i2c.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V logic (+3V3), I2C Bus (0x30 default; 0x2F/0x2E/0x2D alt), External Motor Power VM 4.5V–13.5V DC"
flowDir: out
flow:
  - "MCU"
  - "I2C Bus (0x30)"
  - "STM32 Translator"
  - "TB6612FNG H-Bridges"
  - "External Power (VM)"
  - "Motors A & B"
flowNote: "The onboard STM32 decodes I2C packets and drives the dual TB6612FNG H-bridges using external VM power."
hardwarePitfalls:
  - id: motor-i2c-hw-external-vm
    severity: critical
    category: power
    text: "Never power VM from the MCU 5V pin; motor startup spikes reset the board. Always use an external 4.5–13.5 V battery pack or bench supply with common GND, at most 6 V for TT motors."
  - id: motor-i2c-hw-3v3-logic
    severity: critical
    category: power
    text: "Logic supply (+3V3) must be 3.3V only — never connect 5V or VM to the 3V3 pin."
  - id: motor-i2c-hw-jumpers
    severity: warning
    category: wiring
    text: "On the back of the shield, ensure the middle STBY pad is bridged to I2C and the RST solder jumper is bridged."
ideas:
  - "2WD or 4WD autonomous robot car"
  - "Remote-controlled rover"
  - "Motorized mini conveyor belt"
---

## Hardware & Physics

### ⚙️ What is it?

The **I²C Dual Motor Driver Shield (HW-648 V1.0.1)** lets you control up to two DC motors (four motors by chaining two shields). You can set each motor's speed, spin direction, braking mode, and timed or angle-based movements with simple commands.

### ⚡ Electrical Explanation

A microcontroller pin can only deliver small currents — far too little to spin a motor. This shield solves that problem with two chips working together:

- __The I²C Translator (STM32 Chip):__ A small microcontroller sits on the shield. It listens to I²C commands from the **MCU** and generates direction and speed signals locally.
- __The Dual H-Bridge (TB6612FNG):__ Inside this driver chip are two H-Bridges (**Channel A** and **Channel B**). The chip reverses polarity to spin forward (clockwise) or backward (counterclockwise) and pulses power rapidly (`PWM`) to control speed.
- __How it handles angle control:__ Unlike a servo motor, a DC motor has no angle sensor. The library estimates turns from a calibration (`setMotorTurnCalibration()` or `setMotorRPM()`), runs the motor, and applies the brake automatically inside `updateMotors()` when the time expires.

### Key Hardware Facts

- **Logic & I²C Connections (5 Wires):** Shield `D1` ➔ `SCL` (`A5`), Shield `D2` ➔ `SDA` (`A4`), `GND` ➔ `GND`, `+3V3` ➔ `3.3V`, and `RST` ➔ `RESET`.
- **Default I²C Address:** `0x30` (`AD0` and `AD1` open), changeable to `0x2F`, `0x2E`, or `0x2D` for a second shield (4WD).
- **Motor Power (`VM`):** `4.5V` to `13.5V` DC from an external supply, at most `6V` for TT motors. Above `15V` the driver chip breaks.
- **Signal Flow:** **MCU** ➔ I²C Bus ➔ STM32 Translator ➔ TB6612FNG H-Bridges ➔ External Power (`VM`) ➔ Motors A & B.

## Driver & API

### 📚 `kcomp_motor_i2c.h`

This library handles the I²C communication, provides routines for motor and chassis control, and tracks independent non-blocking timers for up to four motors.

**Usage:** `#include <kcomp_motor_i2c.h>`

*Note: All listed functions specific to Motor A (e.g., `setMotorASpeed()`, `getMotorASpeed()`) also exist for Motors B, C, and D (`setMotorBSpeed()`–`setMotorDSpeed()`, `getMotorBSpeed()`–`getMotorDSpeed()`) and are condensed below for readability.*

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initMotorI2C(uint8_t addr1 = MOTOR_ADDR_0x30, uint8_t addr2 = 0x00U)` | **Setup:** Initializes up to two motor shields (`addr1` defaults to `0x30` for Motors A & B; `addr2` defaults to `0x00` for 2-motor mode, or e.g. `0x2D` for Motors C & D). Returns `true` if successful. |
| `void updateMotors()` | **Heartbeat:** Must be called continuously inside `loop()`. Monitors non-blocking timers and sends the 2 s I²C keep-alive packet. |
| `void setMotorASpeed(int16_t speed, uint16_t timeMs = 0U)` | **Motor A (Endless / Timed):** Sets Motor A speed from `-100` to `+100` (`0` = Short Brake). Optional `timeMs > 0` runs for `timeMs` milliseconds without blocking (also for `B`, `C`, `D`). |
| `void driveMotorForward(int16_t speed, uint16_t timeMs = 0U)` | **Drive Forward:** Drives all initialized wheels forward at `speed` (`0` to `100`), optionally for `timeMs` ms without blocking. |
| `void driveMotorBackward(int16_t speed, uint16_t timeMs = 0U)` | **Drive Backward:** Drives all initialized wheels in reverse at `speed` (`0` to `100`), optionally for `timeMs` ms without blocking. |
| `void turnMotorLeft(int16_t speed, uint16_t timeMs = 0U)` | **Arc Turn Left:** Stops the left side (`A`/`C`) and drives the right side (`B`/`D`) forward at `speed` (optional `timeMs`). |
| `void turnMotorRight(int16_t speed, uint16_t timeMs = 0U)` | **Arc Turn Right:** Drives the left side (`A`/`C`) forward at `speed` and stops the right side (`B`/`D`) (optional `timeMs`). |
| `void pivotMotorLeft(int16_t speed, uint16_t timeMs = 0U)` | **Pivot Left:** Spins the chassis counter-clockwise in place at `speed` (optional `timeMs`). |
| `void pivotMotorRight(int16_t speed, uint16_t timeMs = 0U)` | **Pivot Right:** Spins the chassis clockwise in place at `speed` (optional `timeMs`). |
| `void setMotorTurnCalibration(uint16_t msFor90Deg, int16_t refSpeed = 60)` | **Calibrate Chassis Turns:** Sets how many milliseconds the robot needs for a `90°` pivot at `refSpeed` (defaults: `450 ms` at speed `60`). |
| `void turnMotorChassisAngle(int16_t degrees, int16_t speed = 60)` | **Chassis Angle:** Pivots the chassis by `degrees` (`+` right, `-` left) at `speed` (default `60`) using turn calibration. |
| `void setMotorRPM(uint16_t rpmAtFullSpeed)` | **Calibrate Shaft:** Sets the rated motor RPM at `100%` speed (e.g., `200` for yellow TT motors). |
| `void turnMotorShaftAngle(uint8_t motorId, int16_t degrees, int16_t speed = 60)` | **Shaft Angle:** Rotates a single motor (`MOTOR_A`..`MOTOR_D`) by the estimated `degrees` at `speed` (default `60`). |
| `void setMotorInvert(bool invA, bool invB, bool invC = false, bool invD = false)` | **Software Polarity Flip:** Inverts the logical direction of individual motors in code to compensate for mirrored chassis mounting without rewiring. |
| `void setMotorTrim(int8_t trim)` | **Drift Compensation:** Trims the left side (`A`/`C`) against the right side (`B`/`D`) from `-100` to `+100`; negative throttles left, positive throttles right. |
| `void stopMotors()` | **Stop All:** Stops all initialized motors (`A` to `D`) immediately using Short Brake. |
| `void brakeMotors()` | **Electronic Brake:** Applies a short-circuit brake to all motors for an abrupt halt. |
| `void coastMotors()` | **Free-Spin Stop:** Disconnects power from all motors for smooth coasting. |
| `bool isMotorBusy()` | **Status Check:** Returns `true` while any timed or angle-based command is still running; useful for state machines. |
| `int16_t getMotorASpeed()` | **Speed Getter (A):** Returns the current target speed of Motor A (`-100` to `+100`; also exists for `B`, `C`, `D`). |

### 📝 Sample Program

This sample program initializes one motor shield at `0x30` and cycles through four basic movements (forward, backward, pivot right, and stop).

```c
#include <kcomp_motor_i2c.h>

void setup() {
    Serial.begin(115200);
    // 1. Initialize the motor shield at default address 0x30
    if (!initMotorI2C(MOTOR_ADDR_0x30)) {
        Serial.println("Hardware Error: Motor Shield not found at 0x30!");
        while (1); // Halt if wiring is wrong
    }
    // Optional: flip Motor B in code if mounted mirrored on a chassis
    // setMotorInvert(false, true);
    Serial.println("Motor Shield Ready!");
}

void loop() {
    updateMotors(); // Keep the shield awake (prevents standby lockup)
    Serial.println("Driving forward...");
    driveMotorForward(60); // 2. Drive forward at 60% speed for 1.5 s
    delay(1500);
    stopMotors(); // 3. Stop briefly
    delay(500);
    Serial.println("Driving backward...");
    driveMotorBackward(60); // 4. Drive backward at 60% speed for 1.5 s
    delay(1500);
    Serial.println("Pivoting right...");
    pivotMotorRight(60); // 5. Pivot right in place at 60% speed for 1 s
    delay(1000);
    Serial.println("Stopped.");
    stopMotors(); // 6. Stop and pause for 2 s before repeating
    delay(2000);
}
```

💡 **Try it out:** You can find the full sample program **MotorI2C_ChassisControl** in the K-Comp examples folder!

💡 **Note:** When you need non-blocking programs (e.g., reading sensors while driving), switch to the timed variants like `driveMotorForward(60, 1500)` combined with `isMotorBusy()` and call `updateMotors()` every loop iteration.

## Pitfalls

- __Never Power Motors (`VM`) From Board `5V`:__ DC motors draw heavy startup current spikes. Wiring `VM` to the board `5V` pin will collapse the supply voltage and force the MCU into a reset loop. Always connect `VM` and `GND` to a separate battery pack or bench supply: 4× AA or at most `6V` for TT motors, up to `13.5V` for motors made for it.
- __`3V3` Powers the Logic — Not `5V`:__ Always wire MCU `3.3V` to shield `+3V3` — and never connect `5V` or `9V` to the `3V3` pin!
- __Check the Back-Side `STBY` & `RST` Jumpers:__ Flip the shield over and verify that the middle pad of `STBY` is bridged to `I2C` and that the `RST` jumper is bridged.
- __Call `updateMotors()` Continuously for Timed Moves:__ Non-blocking timed and angle moves only auto-brake inside `updateMotors()`, which also sends a `2 s` keep-alive packet to prevent STM32 standby lockup.

## Lab Tasks

1. **Bench Verification:** Run `MotorI2C_ChassisControl` with external `VM` power and verify Motor A/B directions, `brakeMotors()`, and `coastMotors()`.
2. **Non-Blocking Square Path:** Drive forward `1500 ms` then pivot `90°` (`turnMotorChassisAngle(90, 60)`) four times using `updateMotors()` and `isMotorBusy()` with zero `delay()`.
3. **Straight-Line Tuning:** Adjust `setMotorInvert()` and `setMotorTrim()` until your chassis tracks straight for 1 meter.
