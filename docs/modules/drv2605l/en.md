---
slug: drv2605l
driverId: drv2605l
componentId: drv2605l
icon: "📳"
locale: en
title: "DRV2605L Advanced Haptic Driver & Audio Engine"
runningHeader: "K-Comp V2 – DRV2605L Haptic Driver and kcomp_drv2605l.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V or 5V logic, I2C Bus (SDA/SCL), Fixed Address 0x5A, ERM/LRA Haptic Output + Analog Audio IN"
flowDir: out
flow:
  - "MCU"
  - "I2C Bus (0x5A)"
  - "DRV2605L Controller & ROM"
  - "Amplifier"
  - "Motor (OUT)"
  - "Physical Vibration"
flowNote: "Active overdrive and reverse-polarity braking turn ROM profiles or analog audio (IN pin) into crisp tactile effects."
hardwarePitfalls:
  - id: drv2605l-hw-common-ground
    severity: critical
    category: wiring
    text: "In Audio-to-Vibe mode, the analog audio source must share a common GND with the MCU or the motor stays silent."
  - id: drv2605l-hw-fixed-address
    severity: warning
    category: wiring
    text: "The DRV2605L has a fixed I2C address of 0x5A, so only one module can share an I2C bus without a multiplexer."
ideas:
  - "Game controller with rumble feedback"
  - "Silent tactile timer / Morse code buzzer"
  - "Braille / accessibility navigator"
---

## Hardware & Physics

### ⌨️ What is it?

The **DRV2605L Module** is a **Hardware Coprocessor**. Its job is to manage motor physics. It contains an internal memory (**ROM**) filled with pre-programmed profiles—such as the exact voltage curve required to simulate a mechanical "click," a "double-bump," or a decaying "heartbeat."

### ⚡ Electrical Explanation: PWM vs. Active Driving

- __Raw PWM (The Old Way):__ Using a basic transistor, the **MCU** manually pulses power (`PWM`). When turned off, the motor's weight slowly coasts to a halt, creating a "mushy" vibration.
- __Active Driving:__ The **DRV2605L** replaces the transistor with an active amplifier circuit. To create a crisp "Click", it applies a voltage spike to instantly jerk the motor into motion, followed immediately by reversing the electrical polarity to brake and stop it cleanly.

### 🧠 Core Concept: Read-Only Memory (ROM) Constraints

To use this chip, you configure it into one of three operating modes:

- __ROM-Mode:__ The chip plays pre-programmed profiles from memory (ERM Library 1). You can chain multiple effects (like `VIBE_RAMP_UP_SHORT`) back-to-back in up to 8 sequence slots (`0`–`7`).
- __Audio-Mode:__ The chip uses an internal filter algorithm to translate an AC-coupled analog audio signal from the `IN` pin into tactile vibration.
- __Realtime-Mode (RTP):__ Bypasses the internal memory, allowing you to send raw power levels to manually control custom-length vibrations.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x5A` *(fixed hardware address)*.
- **Logic Voltage:** `3.3V` or `5V` *(5V on K-Comp)*.
- **Signal Flow:** **MCU** ➔ I²C Bus ➔ DRV2605L Controller ➔ Internal ROM ➔ Amplifier ➔ Motor (`OUT`) ➔ Physical Vibration.
- **Signal Flow (Audio-Mode):** `IN` Pin ➔ DRV2605L Controller ➔ Internal ADC ➔ Filter Algorithm ➔ Amplifier ➔ Motor (`OUT`) ➔ Physical Vibration.

## Driver & API

### 📚 `kcomp_drv2605l.h`

This library acts as a bridge, allowing the **MCU** to trigger pre-programmed vibrations, translate live audio into tactile feedback, or manually control the vibration intensity.

**Usage:** `#include <kcomp_drv2605l.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initDRV2605L(uint8_t address = DRV2605L_I2C_ADDR)` | **Setup:** Starts the module over I²C and selects ERM Library 1.<br />▪ `address`: Optional 7-bit address (default `0x5A`).<br />▪ Returns `true` if the hardware is found, `false` if not. |
| `void setDRV2605LRomMode()` | **Config:** Enables ROM mode for using pre-programmed haptic effects. |
| `void playDRV2605LEffect(uint8_t effectId)` | **Action:** Plays a single effect from the haptic effects list immediately.<br />▪ `effectId`: The predefined macro representing the physical effect (e.g., `VIBE_HEARTBEAT`). |
| `void setDRV2605LSequenceSlot(uint8_t slotNumber, uint8_t effectId)` | **Config:** Places a specific effect into an internal memory slot.<br />▪ `slotNumber`: The memory slot to overwrite (`0` to `7`).<br />▪ `effectId`: The predefined macro to load (or `VIBE_STOP`). |
| `void playDRV2605LSequence()` | **Action:** Plays the chained sequence starting from slot `0`. **Rule:** Ensure the slot after your last effect is set to `VIBE_STOP` (`0`)! |
| `void stopDRV2605L()` | **Action:** Clears the trigger bit and halts active ROM waveform playback. |
| `void setDRV2605LAudioMode()` | **Config:** Hands control over to the physical `IN` pin. Wire an audio source here, and the motor will pulse to the beat. |
| `void setDRV2605LRealTimeMode()` | **Config:** Bypasses the ROM. The chip holds whatever intensity you send it until you change it. |
| `void setDRV2605LIntensity(uint8_t intensity)` | **Action:** Sets the raw motor power while in Real-Time Playback mode.<br />▪ `intensity`: From `0` (off) to `255` (maximum power). |

### The Predefined Macros (`effectId`)

- **Clicks & Bumps:** `VIBE_STRONG_CLICK_100` / `60` / `30`, `VIBE_SHARP_CLICK_100` / `60` / `30`, `VIBE_SHARP_TICK_100` / `60` / `30`, `VIBE_SOFT_BUMP_100` / `60` / `30`, `VIBE_DOUBLE_CLICK_100` / `60`, `VIBE_TRIPLE_CLICK_100`, `VIBE_SOFT_FUZZ_60`
- **Alerts & Pulses:** `VIBE_STRONG_BUZZ_100` / `80` / `60` / `40` / `20`, `VIBE_PULSE_ALERT_100` / `80` / `60` / `40` / `20`
- **Transitions & Special:** `VIBE_TRANSITION_UP`, `VIBE_TRANSITION_DOWN`, `VIBE_RAMP_UP_LONG`, `VIBE_RAMP_DOWN_LONG`, `VIBE_RAMP_UP_SHORT`, `VIBE_RAMP_DOWN_SHORT`, `VIBE_HEARTBEAT`, `VIBE_HEARTBEAT_FAST`, `VIBE_HEARTBEAT_SLOW`

### 📝 Sample Program

This program switches between playing an autonomous sequence, entering sensory substitution (Audio-to-Vibe) mode, and executing a manually timed real-time pulse.

```c
#include <kcomp_drv2605l.h>

void setup() {
  Serial.begin(115200);
  if (!initDRV2605L()) {
    Serial.println("Hardware Error: DRV2605L not found. Check wiring!");
    while(1);
  }
  Serial.println("--- Tactile Interface Ready ---");
  Serial.println("1: Play 8-Slot Complex Sequence (Fire and Forget)");
  Serial.println("2: Enter Audio-to-Vibe Mode (Sensory Substitution)");
  Serial.println("4: Real-Time Playback (3-Second Custom Vibe)");
  Serial.println("0: Exit Audio Mode / Stop Motor");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while(Serial.available()) Serial.read(); // Clear buffer

    if (cmd == '1') {
      Serial.println(">> Playing 8-Slot Complex Sequence...");
      setDRV2605LRomMode(); // Ensure we are in standard code mode
      // Build a sequence
      setDRV2605LSequenceSlot(0, VIBE_SOFT_BUMP_100);   // 1. Gentle start
      setDRV2605LSequenceSlot(1, VIBE_SHARP_TICK_100);  // 2. Quick tick
      setDRV2605LSequenceSlot(2, VIBE_RAMP_UP_SHORT);   // 3. Build up power
      setDRV2605LSequenceSlot(3, VIBE_RAMP_DOWN_SHORT); // 4. Fade out
      setDRV2605LSequenceSlot(4, VIBE_STOP);            // 5. End marker
      playDRV2605LSequence();
    }
    else if (cmd == '2') {
      Serial.println(">> AUDIO MODE. Send audio into the 'IN' pin.");
      setDRV2605LAudioMode();
    }
    else if (cmd == '4') {
      Serial.println(">> Bypassing ROM: Starting 3-second vibration...");
      setDRV2605LRealTimeMode(); // 1. Switch the chip into Real-Time Mode
      setDRV2605LIntensity(127); // 2. Turn the motor on at 50% power
      delay(3000);               // 3. You are responsible for the timing!
      setDRV2605LIntensity(0);   // 4. Turn the motor off
      setDRV2605LRomMode();      // 5. Return to ROM mode so '1' works again
      Serial.println(">> Done.");
    }
    else if (cmd == '0') {
      Serial.println(">> Stopped. Returned to standard mode.");
      setDRV2605LRomMode();
      stopDRV2605L();
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **DRV2605L_HapticEffects** in the K-Comp examples folder!

## Pitfalls

- __The "Endless Fuzz" (The Runaway Sequence):__ You programmed a sequence, but when it finishes, leftover effects keep buzzing.
  - **The Fix:** You must end every sequence by placing a `VIBE_STOP` (or simply `0`) in the slot immediately following your last effect.
- __The "Silent Audio" Trap (Missing the Common Ground):__ You switched into Audio mode and applied a music signal at the `IN` pin, but the motor is dead.
  - **The Fix:** You must connect the Ground wire from your audio source to the `GND` pin of the board. This is called establishing a **"Common Ground"**.
- __Stopping Real-Time Mode (RTP):__ Calling `stopDRV2605L()` alone only clears the ROM trigger bit. When leaving Real-Time mode, always set `setDRV2605LIntensity(0)` and call `setDRV2605LRomMode()`.

## Lab Tasks

1. **Effect Explorer:** Run `DRV2605L_HapticEffects` and compare `VIBE_STRONG_CLICK_100`, `VIBE_DOUBLE_CLICK_100`, and `VIBE_HEARTBEAT`.
2. **Custom 5-Slot Sequence:** Chain five distinct ROM effects in slots `0`–`4`, terminate slot `5` with `VIBE_STOP`, and trigger playback via Serial.
3. **Real-Time Ramp:** In RTP mode, step `setDRV2605LIntensity()` smoothly from `30` to `127` and back to `0` using `millis()`, then return to ROM mode.
