---
slug: ir_receiver_21_button
driverId: ir_receiver_21_button
componentId: ir-rx
icon: "📺"
locale: en
title: "21-Button IR Remote & Receiver"
runningHeader: "K-Comp V2 – 21-Button IR Remote & Receiver and kcomp_ir_receiver_21_button.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V or 5V logic, 38 kHz NEC 32-bit IR demodulator on external hardware interrupt pin (D2 or D3 on ATmega328P)"
flowDir: in
flow:
  - "IR Light (38 kHz)"
  - "IR Receiver"
  - "Hardware Interrupt (D2/D3)"
  - "MCU"
flowNote: "Demodulated 38 kHz NEC pulses trigger falling-edge hardware interrupts so commands are decoded in the background."
hardwarePitfalls:
  - id: ir-rx-hw-d2-d3-only
    severity: critical
    category: wiring
    text: "External hardware interrupts on ATmega328P exist ONLY on Digital Pins D2 (INT0) and D3 (INT1); other pins will not trigger decoding."
  - id: ir-rx-hw-d3-dip-s1-4
    severity: warning
    category: wiring
    text: "On K-Comp V2, D3 is shared with the onboard Start button when DIP S1-4 is ON — use D2 or switch DIP S1-4 OFF."
ideas:
  - "Remote-controlled robot or servo"
  - "Wireless menu navigation on OLED"
  - "Classroom quiz buzzer remote"
---

## Hardware & Physics

### 📺 What is it?

The **21-button remote** is a classic wireless controller that sends commands via invisible infrared (IR) light. The **IR receiver module** acts as the "eye" for the **MCU**, detecting these rapid flashes of light and translating them into actionable digital commands.

### ⚡ Electrical Explanation

The system uses the standard **NEC Protocol** to communicate.

- __Carrier Wave (`38 kHz`):__ To prevent the receiver from being confused by sunlight or room lamps, the remote flashes its IR LED extremely fast (`38,000` times per second). The receiver is specifically tuned to only "see" this frequency.
- __Pulse Distance Encoding:__ The remote transmits data by waiting. A short gap between flashes (`~1.1 ms`) represents `0`. A long gap (`~2.2 ms`) represents `1`.
- __Background Interrupts:__ The receiver sends these pulses to a specific hardware pin on the microcontroller that can trigger an "interrupt", pausing briefly to record the data without freezing the main loop (and without claiming any hardware timer).

### Key Hardware Facts

- **Connection:** Hardware Interrupt Pin (Digital Pin `D2` or `D3` on ATmega328P).
- **Protocol:** NEC `32-bit`.
- **Logic Voltage:** `3.3V` or `5V`
- **Signal Flow:** IR Light ➔ IR Receiver ➔ Hardware Interrupt ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ir_receiver_21_button.h`

This library hides the microsecond timing mathematics and manages the background hardware interrupts for you. It also includes the built-in dictionary mapping for all 21 buttons (e.g., `IR_BTN_POWER`, `IR_BTN_MODE`).

**Usage:** `#include <kcomp_ir_receiver_21_button.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initIRReceiver(uint8_t interruptPin)` | **Setup:** Starts the background listening engine. **MUST** be attached to Pin `2` or `3` on ATmega328P. Call once in `setup()`. |
| `bool isIRAvailable()` | **Check:** Returns `true` once when a brand new, complete `32-bit` button command has been successfully captured. |
| `uint32_t getIRCommand()` | **Read:** Retrieves the raw hex code of the last pressed button. |

### 📝 Sample Program

This program initializes the IR receiver and uses a `switch` statement to map physical button presses to K-Comp hardware feedback.

```c
#include <kcomp_ir_receiver_21_button.h>
#include <kcomp_buzzer.h>
#include <kcomp_led.h>

#define IR_PIN 2 // The IR Receiver MUST be on Pin 2 or 3

void setup() {
  Serial.begin(115200);
  initBuzzer();
  initLed();              // 1. Initialize the K-Comp hardware
  initIRReceiver(IR_PIN); // 2. Initialize the background IR Engine
  Serial.println("IR System Online! Press a button...");
}

void loop() {
  updateBuzzer(); // Keep the audio engine running in the background

  // 3. Check if a new button was pressed
  if (isIRAvailable()) {
    // 4. Retrieve the button code
    uint32_t irCommand = getIRCommand();

    // 5. Evaluate the command using the built-in dictionary
    switch (irCommand) {
      case IR_BTN_POWER:
        Serial.println("POWER Pressed!");
        setLedOff();
        playBuzzerBeep(200, 500); // Low, long tone
        break;
      case IR_BTN_VOL_UP:
        Serial.println("VOLUME UP Pressed!");
        setLed(100);
        playBuzzerBeep(1200, 100); // High, short tone
        break;
      case IR_BTN_VOL_DOWN:
        Serial.println("VOLUME DOWN Pressed!");
        setLed(10);
        playBuzzerBeep(400, 100); // Mid, short tone
        break;
      default: // Ignore unknown or held buttons
        setLedOff();
        break;
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **IRReceiver_DecodeRemote** in the K-Comp examples folder!

## Pitfalls

- __The Interrupt Limit:__ The library relies on a specific physical feature of the ATmega328P chip to read the pulses in the background.
  - __The Fix:__ Hardware interrupts only exist on Digital Pins `2` and `3`. If you wire the receiver to Pin `4`, the red LED on the module will flash, but the code will be completely blind!
- __Keep `loop()` Responsive:__ Holding a button sends NEC repeat frames that reset the bit collector, so avoid long `delay()` calls and poll `isIRAvailable()` frequently.
- __No Timer Conflict:__ Because timing uses `micros()` inside the external pin interrupt, this driver never conflicts with PWM or buzzer timers.

## Lab Tasks

1. **Button Hex Inspector:** Run `IRReceiver_DecodeRemote` on `D2` and record the hex codes for `IR_BTN_0` through `IR_BTN_9`.
2. **LED Dimmer Remote:** Map `IR_BTN_VOL_UP` and `IR_BTN_VOL_DOWN` to step onboard LED brightness between `0%` and `100%`.
3. **Interrupt Pin Test:** Move the signal wire briefly to `D4`, observe the module LED flashing without Serial output, and move it back to `D2`.
