---
slug: vibration_motor
driverId: vibration_motor
componentId: vib-motor
icon: "〰️"
locale: en
title: "Mini Vibration Motor Module"
runningHeader: "K-Comp V2 – Mini Vibration Motor Module and kcomp_vibration_motor.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V power, Transistor Driver Breakout, Hardware PWM Pin (ATmega328P: D3, D5, D6, D9, D10, D11)"
flowDir: out
flow:
  - "MCU"
  - "PWM Control Signal (Digital Pin)"
  - "Breakout Board (Transistor)"
  - "5V Motor Power"
  - "Vibration Motor"
flowNote: "Switching 5V ON/OFF via PWM controls the eccentric motor's speed through the onboard transistor floodgate."
hardwarePitfalls:
  - id: vib-hw-stall-threshold
    severity: warning
    category: physics
    text: "PWM values below ~80–100 may only hum because torque is too low to overcome the unbalanced weight's static friction."
  - id: vib-hw-transistor-required
    severity: critical
    category: power
    text: "Never wire a bare DC vibration motor directly to an MCU pin; always use the transistor breakout board to block overcurrent and reverse-voltage spikes."
ideas:
  - "Silent wearable timer / alarm"
  - "Left/right turn haptic navigator (use 2!)"
  - "Game hit / collision feedback"
---

## Hardware & Physics

### 〰️ What is it?

The **Vibration Module** is a tiny DC motor with an unbalanced weight attached to its shaft. When the motor spins, the uneven weight causes the entire module to violently shake. It is exactly the same hardware used inside video game controllers and smartphones for haptic feedback.

### ⚡ Electrical Explanation

- __The Breakout Board (The Shield):__ When the motor spins, it draws large amounts of current, and when it stops, it shoots a spike of reverse voltage. If you plugged a motor directly into the microcontroller, it would instantly fry it. There is a **transistor** on the breakout board that acts as an electronic floodgate, allowing the **MCU** to safely control the current for the motor.
- __PWM (Pulse Width Modulation):__ To control the intensity of the vibration, we do not lower the voltage. Instead, we turn the `5V` power ON and OFF hundreds of times per second (`~490–980 Hz`). By changing how wide those ON pulses are, we control the speed of the motor.

### Key Hardware Facts

- **Connection:** Wired to a **Digital PWM Pin** (e.g., `D6`; valid ATmega328P hardware PWM pins: `D3`, `D5`, `D6`, `D9`, `D10`, `D11`).
- **Voltage:** Operates at `5V`.
- **Signal Flow:** **MCU** ➔ PWM Control Signal (Digital Pin) ➔ Breakout Board (Transistor) ➔ "High"-Current Power ➔ Vibration Motor.

## Driver & API

### 📚 `kcomp_vibration_motor.h`

This library allows you to set a constant vibration speed or trigger short, non-blocking haptic "clicks" without freezing the rest of your program.

**Usage:** `#include <kcomp_vibration_motor.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initVibrationMotor(uint8_t pin)` | **Setup:** Initializes the motor on the PWM pin specified.<br />▪ `pin`: Hardware PWM-capable digital output pin (e.g., `6`). |
| `void setVibrationMotor(uint8_t intensity)` | **Action:** Turns the motor on at a specific speed (and cancels any active pulse).<br />▪ `intensity`: `0` (off) to `255` (full power). |
| `void stopVibrationMotor()` | **Action:** Instantly cuts power to the motor and cancels any active pulse. |
| `void pulseVibrationMotor(uint8_t intensity, uint16_t durationMs)` | **Action:** Starts a temporary non-blocking haptic pulse.<br />▪ `intensity`: `0` to `255`.<br />▪ `durationMs`: Time in ms (e.g., `200` for a short click). |
| `void updateVibrationMotor()` | **The Worker:** If you use the pulse function, you **MUST** call this constantly inside `loop()`. It checks the clock and turns the motor off when the time is up. |

### 📝 Sample Program

This program demonstrates constant control and non-blocking haptic pulses via the Serial Monitor.

```c
#include <kcomp_vibration_motor.h>

#define VIB_PIN 6 // Must be a PWM capable pin

void setup() {
  Serial.begin(115200);
  initVibrationMotor(VIB_PIN);
  Serial.println("Send '1' for a short click.");
  Serial.println("Send '2' for a long, heavy rumble.");
  Serial.println("Send '3' to turn ON permanently at 50% power.");
  Serial.println("Send '0' to stop all vibration.");
}

void loop() {
  // CRITICAL: Must be called in loop IF you use pulseVibrationMotor!
  updateVibrationMotor();

  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while(Serial.available()) Serial.read(); // Clear the serial buffer

    if (cmd == '1') {
      Serial.println("Short Click (Max Power, 100ms)");
      pulseVibrationMotor(255, 100);
    } else if (cmd == '2') {
      Serial.println("Heavy Rumble (Power 150, 800ms)");
      pulseVibrationMotor(150, 800);
    } else if (cmd == '3') {
      Serial.println("Permanent ON (Power 127)");
      setVibrationMotor(127); // 127 is exactly half of 255
    } else if (cmd == '0') {
      Serial.println("Emergency Stop.");
      stopVibrationMotor();
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **VibrationMotor_HapticPulses** in the K-Comp examples folder!

## Pitfalls

- __The "Stall" Voltage (It hums, but doesn't shake):__ If you use `setVibrationMotor(20)`, the motor won't spin. This is because the magnetic force is too weak to overcome the physical friction of the unbalanced weight.
  - **The Fix:** You must supply an intensity of at least `80` to `100` to get the weight moving.
- __The Never-Ending Vibration:__ If you call `pulseVibrationMotor(255, 500)` but the motor turns on and never stops, you have forgotten the worker function (or blocked it with `delay()`).
  - **The Fix:** Ensure `updateVibrationMotor();` is written inside your `loop()`. If the MCU isn't constantly checking the clock, it will never know when to shut the motor off.
- __PWM Pin & Timer1 Compatibility:__ Always connect to a hardware PWM pin (`D3`, `D5`, `D6`, `D9`, `D10`, `D11` on ATmega328P), and avoid `D9`/`D10` if combined with Timer1 drivers such as `kcomp_servo_sg90.h`.

## Lab Tasks

1. **Stall Threshold Test:** Increase `setVibrationMotor()` from `40` to `140` in steps of `10` to find the exact start-up intensity of your module.
2. **Double-Tap Alert:** Trigger two `100 ms` pulses at `255` separated by a `150 ms` pause using `millis()` and `updateVibrationMotor()` without `delay()`.
3. **Interactive Haptics:** Pair the vibration motor on `D6` with a button so short clicks trigger `pulseVibrationMotor(255, 100)` and long presses hold `setVibrationMotor(150)`.
