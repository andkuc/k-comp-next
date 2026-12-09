---
slug: ir_transmitter
driverId: ir_transmitter
componentId: ir-tx
icon: "🔦"
locale: en
title: "Infrared Transmitter (IR LED)"
runningHeader: "K-Comp V2 – Infrared Transmitter and kcomp_ir_transmitter.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting - Is My IR LED Actually Flashing?"
electrical: "5V/3.3V digital output pin driving a 940 nm IR LED (with resistor or transistor driver), bit-banged 38/40 kHz carrier"
flowDir: out
flow:
  - "MCU"
  - "Bit-Banged 38/40 kHz Signal"
  - "IR LED (940 nm)"
  - "Target Device (TV / Receiver)"
flowNote: "Bit-banged micros()/delayMicroseconds() pulses modulate a 38 kHz or 40 kHz carrier with zero hardware timer conflicts."
hardwarePitfalls:
  - id: ir-tx-hw-invisible-light
    severity: tip
    category: physics
    text: "940 nm infrared light is invisible to human eyes; check with a smartphone camera to see the IR LED flash pale purple."
  - id: ir-tx-hw-resistor-range
    severity: warning
    category: wiring
    text: "Always wire a series resistor (e.g. 100 Ω) or use a transistor-buffered IR transmitter module; direct GPIO drive limits range to ~1–2 m."
ideas:
  - "Universal classroom projector remote"
  - "Infrared laser-tag blaster (with IR Receiver)"
  - "Two-board IR secret message sender"
---

## Hardware & Physics

### 🔦 What is it?

The **Infrared Transmitter** is a specialized **IR LED** (`940 nm` wavelength) that turns your microcontroller into a programmable universal remote control. Instead of shining visible light, it sends rapid invisible pulses to control TVs, projectors, or another **MCU** equipped with an IR receiver.

### ⚡ Electrical Explanation

To prevent sunlight and room lamps from triggering your TV, every remote protocol hides its binary data inside a high-frequency carrier wave:

- __Modulated Carrier (`38 kHz` / `40 kHz`):__ During a "mark" burst, the **MCU** toggles the IR LED on and off `38,000` times per second (for NEC, Samsung, and Acer) or `40,000` times per second (for Sony SIRC). During a "space", the LED stays off.
- __Timer-Free Bit-Banging:__ Unlike classic IR libraries that hijack `Timer2` and break PWM or buzzers, this driver generates the carrier purely with `micros()` and `delayMicroseconds()`. You can wire the IR LED to **any digital output pin**.
- __Protocol Differences:__ NEC/Acer use a `9 ms` start pulse, Samsung uses `4.5 ms`, and Sony sends `12-bit` frames `3` times in a row at `40 kHz`.

### Key Hardware Facts

- **Connection:** Any Digital Output Pin (e.g. `D2` or `D3` — no PWM pin required).
- **Supported Protocols:** `38 kHz` NEC (`21-button` & Acer), `38 kHz` Samsung, `40 kHz` Sony SIRC (`12-bit`).
- **Wavelength & Voltage:** `940 nm` IR LED, `3.3V` or `5V` logic (with current-limiting resistor or driver transistor).
- **Signal Flow:** **MCU** ➔ Bit-Banged `38/40 kHz` Signal ➔ IR LED (`940 nm`) ➔ Target Device (TV / Receiver).

## Driver & API

### 📚 `kcomp_ir_transmitter.h`

This library hides the microsecond carrier loops and comes with ready-to-use `#define` code tables for 21-button NEC remotes (`IR_BTN_*`), Sony TVs (`SONY_BTN_*`), Samsung TVs (`SAMSUNG_BTN_*`), and Acer projectors (`ACER_BTN_*`).

**Usage:** `#include <kcomp_ir_transmitter.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initIRTransmitter(uint8_t pin)` | **Setup:** Configures `pin` as `OUTPUT` and drives it `LOW` so the IR LED starts off.<br />▪ `pin`: Any valid digital output pin (e.g. `2`). |
| `void sendIR21Button(uint32_t hexCode)` | **NEC (`38 kHz`):** Sends a `32-bit` NEC frame (`9 ms` / `4.5 ms` header, MSB-first).<br />▪ `hexCode`: e.g. `IR_BTN_POWER`, `IR_BTN_VOL_UP`. |
| `void sendIRSonyTV(uint32_t hexCode)` | **Sony SIRC (`40 kHz`):** Sends a `12-bit` frame (LSB-first) repeated `3` times (`45 ms` apart).<br />▪ `hexCode`: e.g. `SONY_BTN_POWER`, `SONY_BTN_MUTE`. |
| `void sendIRSamsungTV(uint32_t hexCode)` | **Samsung (`38 kHz`):** Sends a `32-bit` Samsung TV frame (`4.5 ms` / `4.5 ms` header).<br />▪ `hexCode`: e.g. `SAMSUNG_BTN_POWER`, `SAMSUNG_BTN_VOL_UP`. |
| `void sendIRAcerBeamer(uint32_t hexCode)` | **Acer (`38 kHz`):** Sends a `32-bit` NEC extended frame for Acer projectors.<br />▪ `hexCode`: e.g. `ACER_BTN_POWER`, `ACER_BTN_SOURCE`, `ACER_BTN_HIDE`. |

### 📝 Sample Program

This compact program lets you send IR commands for Samsung, Sony, Acer, or a 21-button receiver directly from the Serial Monitor.

```c
#include <kcomp_ir_transmitter.h>

#define IR_TX_PIN 2 // Any digital output pin works!

void setup() {
  Serial.begin(115200);
  initIRTransmitter(IR_TX_PIN);
  Serial.println("--- IR Transmitter Ready ---");
  Serial.println("Send '1'=Samsung Power, '2'=Sony Mute, '3'=NEC Power");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == '1') {
      Serial.println("Sending Samsung TV POWER...");
      sendIRSamsungTV(SAMSUNG_BTN_POWER);
    } else if (cmd == '2') {
      Serial.println("Sending Sony TV MUTE...");
      sendIRSonyTV(SONY_BTN_MUTE);
    } else if (cmd == '3') {
      Serial.println("Sending 21-Button NEC POWER...");
      sendIR21Button(IR_BTN_POWER);
    }
  }
}
```

💡 **Try it out:** You can find the full OLED-menu TV remote program **IRTransmitter_SendCodes** in the K-Comp examples folder!

## Pitfalls

- __"Nothing Happened — Is It Broken?" (The Camera Trick):__ Human eyes cannot see `940 nm` infrared light.
  - __The Fix:__ Open your smartphone camera (front selfie cameras usually have weaker IR filters) and aim it at the IR LED while calling `sendIR21Button()` — you will see bright purple flashes on screen!
- __Short Range & Direct Line of Sight:__ A bare IR LED driven directly from a `20 mA` MCU pin reaches only `~1–2 m` and must point straight at the receiver. Use a transistor-buffered IR module for full room range.
- __Blocking Transmission Time:__ Each frame blocks the CPU for `~65–70 ms` (NEC/Samsung/Acer) or `~180 ms` (Sony `3x` repeat). That is completely normal, and no hardware timers (`Timer1`/`Timer2`) are touched.

## Lab Tasks

1. **Smartphone Camera Check:** Wire the IR LED to `D2`, send `IR_BTN_POWER` every second, and verify the purple IR pulse through a phone camera.
2. **Board-to-Board IR Link:** Pair one board running `sendIR21Button()` with a second board running `IRReceiver_DecodeRemote` and transmit `IR_BTN_1`..`IR_BTN_3`.
3. **OLED TV Remote:** Run `IRTransmitter_SendCodes` and extend the OLED menu with `ACER_BTN_HIDE` using `sendIRAcerBeamer()`.
