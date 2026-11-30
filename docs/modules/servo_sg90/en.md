---
slug: servo_sg90
driverId: servo_sg90
componentId: sg90-180
locale: en
title: "SG90 Micro Servo (180° Positional)"
subtitle: "50 Hz pulse-width-controlled micro actuator with closed-loop position feedback"
electrical: "4.8 V–6.0 V power (100–250 mA running, up to 500–700 mA stall), 50 Hz control pulse (544–2400 µs width, 20 ms frame)"
flowDir: out
flow:
  - "MCU"
  - "50 Hz control pulse (544–2400 µs)"
  - "Internal servo controller"
  - "DC motor & gearbox"
  - "Shaft angle (0°–180°)"
flowNote: "Closed-loop potentiometer feedback inside the servo holds the shaft at the commanded pulse width."
hardwarePitfalls:
  - id: servo-hw-brownout
    severity: critical
    category: power
    text: "SG90 stall current peaks at 500–700 mA; powering multiple or loaded servos from a USB 5 V rail causes MCU brown-out resets. Use a dedicated 5 V supply with shared GND."
  - id: servo-hw-mechanical-stop
    severity: warning
    category: physics
    text: "Forcing the horn past its 0°/180° mechanical end-stops strips the nylon gears and causes sustained stall current."
---

## Hardware & Physics

The **SG90 Micro Servo** is a compact closed-loop rotary actuator combining a small DC motor, a multi-stage reduction gearbox, an internal position potentiometer, and a comparator IC. Rather than varying duty cycle from 0–100% like LED dimming, standard RC servos decode the **exact HIGH pulse width** arriving every **20 ms (50 Hz)**:

- **~544 µs pulse:** 0° end position
- **1500 µs pulse:** 90° neutral center (or stop on 360° continuous variants)
- **~2400 µs pulse:** 180° end position

### Wiring & Power Budget

| Wire Color | Signal | Connection |
| :--- | :--- | :--- |
| Brown | `GND` | Common ground (0 V) — always tie external power GND to MCU GND |
| Red | `VCC` | 5 V power rail (use external 5 V supply for ≥ 2 servos or heavy load) |
| Orange | `SIG` | Control pulse output from **MCU** |

## Driver & API

Include `#include <kcomp_servo_sg90.h>`. The zero-dependency driver manages up to **4 independent servo channels (`id = 0..3`)** simultaneously without `Servo.h`:
- **ATmega328P:** Uses a dedicated **Timer1 compare-match ISR (`TIMER1_COMPA`)** with direct port-register toggling, so **any digital output pin works** (a hardware PWM pin is NOT required). Because Timer1 is claimed exclusively, `analogWrite()` PWM on **`D9` and `D10` is disabled**, and the driver conflicts with other Timer1 ISR drivers (e.g. RF433).
- **ESP32-S3:** Routes 14-bit 50 Hz hardware LEDC PWM to any output-capable GPIO.

### Public Macros & Functions

| Symbol | Phase | Behavior |
| :--- | :--- | :--- |
| `SERVO_TYPE_180` / `SERVO_TYPE_360` / `SERVO_MAX_COUNT` | Macro | Mode constants (`0`, `1`) and max channels (`4`) |
| `bool initServo(uint8_t id, uint8_t pin, uint8_t type)` | `init` | Attaches channel `0..3` to any digital output `pin` and initializes 1500 µs neutral pulse |
| `void setServoAngle(uint8_t id, uint8_t angle)` | `act` | Moves a `SERVO_TYPE_180` channel to `0..180°` (544–2400 µs); ignored on 360° channels |
| `void setServoSpeed(uint8_t id, int8_t speed)` | `act` | Sets `-100..+100 %` speed on `SERVO_TYPE_360` channels; ignored on 180° channels |
| `void stopServo(uint8_t id)` | `act` | Halts a `SERVO_TYPE_360` servo (1500 µs); `SERVO_TYPE_180` keeps holding its angle |

### Minimal Positional Example

```c
#include <kcomp_servo_sg90.h>

#define SERVO0_ID  0
#define SERVO0_PIN 6

void setup() {
  initServo(SERVO0_ID, SERVO0_PIN, SERVO_TYPE_180);
  setServoAngle(SERVO0_ID, 90);
}

void loop() {
  setServoAngle(SERVO0_ID, 0);
  delay(1000);
  setServoAngle(SERVO0_ID, 90);
  delay(1000);
  setServoAngle(SERVO0_ID, 180);
  delay(1000);
}
```

## Pitfalls

- **Timer1 disables PWM on `D9`/`D10` (ATmega328P):** Never pair `kcomp_servo_sg90` with `analogWrite()` on `D9` or `D10`, or with RF433 Timer1 libraries.
- **No hardware PWM pin needed:** Unlike `analogWrite()`, `initServo()` works on any digital output pin (avoid `D0`/`D1` Serial pins).
- **Power supply brown-outs:** Rapid direction reversals or stalled horns draw up to 700 mA. Add a separate 5 V supply (with common GND) and optional 470 µF decoupling capacitor if the MCU resets.
- **Type mismatch silently ignored:** Calling `setServoAngle()` on a `SERVO_TYPE_360` channel (or `setServoSpeed()` on `SERVO_TYPE_180`) is safely ignored by the driver.

## Lab Tasks

1. **Task 1 — Calibrated Sweep (Basic):** Connect an SG90 to `D6`, sweep smoothly from `10°` to `170°` in `5°` steps using `millis()` (no blocking `delay()`), and observe how keeping a 10° safety margin avoids buzzing at the mechanical stops.
2. **Task 2 — Dual-Channel Synchronization (Intermediate):** Attach two servos (`id = 0` on `D6`, `id = 1` on `D7`) and mirror their motion (`angle` vs. `180 - angle`) while verifying that `D9`/`D10` are left unused for `analogWrite()`.
3. **Task 3 — Timer1 Resource & Type-Safety Audit (Troubleshooting):** Deliberately test what happens when calling `setServoSpeed()` on a `SERVO_TYPE_180` channel, and explain why connecting an LED fade on `D9` stops working once `initServo()` starts Timer1.
