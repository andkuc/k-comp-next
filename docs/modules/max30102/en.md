---
slug: max30102
driverId: max30102
componentId: max30102
icon: "❤️"
locale: en
title: "Heart Rate & Oxygen Sensor (MAX30102)"
runningHeader: "K-Comp V2 – Heart Rate & Oxygen Sensor MAX30102 and kcomp_max30102.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V or 5V breakout (I2C Bus SDA/SCL), Fixed Address 0x57, Red + IR LEDs & 18-bit ADC"
flowDir: in
flow:
  - "Red & IR LEDs"
  - "Finger Tissue"
  - "Photodiode & ADC"
  - "I2C FIFO"
  - "MCU"
flowNote: "18-bit Red and IR samples stream at 100 Hz through the 32-sample hardware FIFO to the MCU."
hardwarePitfalls:
  - id: max30102-hw-motion-pressure
    severity: warning
    category: physics
    text: "Shaking your finger creates optical noise, and pressing too hard cuts off capillary blood flow and stops the reading."
  - id: max30102-hw-fixed-address
    severity: tip
    category: wiring
    text: "The MAX30102 uses fixed I2C address 0x57 (Part ID 0x15), so only one MAX30102 can sit on the I2C bus without a multiplexer."
ideas:
  - "Fitness pulse meter on OLED"
  - "Stress / reaction-heartrate game"
  - "Lie-detector demo"
---

## Hardware & Physics

### ❤️ What is it?

The **MAX30102** is a high-sensitivity optical sensor that measures __Heart Rate (BPM)__ and __Blood Oxygen Saturation (SpO2)__. It is found in smartwatches and hospital pulse oximeters.

### ⚡ Electrical Explanation

The sensor uses two LEDs and a sensitive light detector (photodiode) to "look" through skin:

- __Red LED__: Used primarily to calculate __Oxygen Saturation__.
- __Infrared (IR) LED__: Used for the __Heart Rate__ and identifying if a finger is present.

#### 📉 How the Math Works

The library runs a "Math Engine" in the background to process the data.

- __Heart Rate__: Every time your heart beats, a "wave" of blood rushes into your finger. This blood absorbs more Infrared (IR) light, causing a drop in the light bouncing back. The library measures the time between waves (using the sensor's `100 Hz` sample clock) to calculate beats per minute.
- __Oxygen Saturation (SpO2)__: Hemoglobin absorbs Red and Infrared light differently based on its oxygen level. The library calculates the ratio between these signals and uses a formula to provide a percentage, usually `95% – 100%` for healthy users.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x57` (`MAX30102_I2C_ADDR`).
- **Logic Voltage:** `3.3V` or `5V`
- **Signal Flow:** LEDs shine light into skin ➔ Light bounces back ➔ Photodiode measures intensity ➔ ADC converts to digital numbers ➔ I²C ➔ **MCU** calculates vitals.

## Driver & API

### 📚 `kcomp_max30102.h`

To get accurate results, the sensor needs to be read very fast without stopping.

**Usage:** `#include <kcomp_max30102.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initMAX30102(uint8_t address = MAX30102_I2C_ADDR)` | **Setup:** Initializes the sensor (`0x57`), verifies Part ID (`0x15`), and enables the LEDs at `100 Hz`. Must be called in `setup()`. |
| `void updateMAX30102()` | **The Worker:** CRITICAL! Call this in your `loop()` as often as possible (at least every `50 ms`) to drain the 32-sample FIFO. If you don't call this, the math stops working. |
| `uint16_t getMAX30102HeartRate()` | **Read BPM:** Returns your heart rate. Returns `0` if no finger is detected. |
| `uint8_t getMAX30102SpO2()` | **Read Oxygen:** Returns the percentage of oxygen in your blood (settles over the first 5 heartbeats). |
| `void resetMAX30102()` | **Reset:** Issues a chip soft reset and clears internal signal buffers. Call `initMAX30102()` again afterwards to restart LEDs and sampling. |

### 📝 Sample Program

This program initializes the sensor and prints your vitals every second.

```c
#include <kcomp_max30102.h>

// Keeps track of the last time data was printed to the serial monitor
unsigned long last_print = 0;

void setup() {
  // Initialize the serial communication at 115200 baud rate
  Serial.begin(115200);

  // Initialize the MAX30102 sensor. Halt the program if it fails.
  if (!initMAX30102()) {
    Serial.println("Sensor Error!");
    while (1);
  }
  Serial.println("Place finger on sensor...");
}

void loop() {
  // Continually update the vital signs using the sensor data
  updateMAX30102();

  // Print the data to the serial monitor once every second
  if (millis() - last_print > 1000) {
    // Update the time of the last print operation
    last_print = millis();

    // Get the current heart rate and SpO2 values
    int bpm = getMAX30102HeartRate();
    int spo2 = getMAX30102SpO2();

    // If a valid heart rate is detected, print the BPM and SpO2 values
    if (bpm > 0) {
      Serial.print("BPM: "); Serial.print(bpm);
      Serial.print(" | SpO2: "); Serial.print(spo2);
      Serial.println("%");
    } else {
      // If no valid heart rate is detected, prompt the user
      Serial.println("Reading... (Keep Still)");
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **MAX30102_HeartRateAndSpO2** in the K-Comp examples folder!

## Pitfalls

- __Movement and Noise__
  The sensor measures tiny changes in light. Shaking your finger will create "noise".
  **The Fix:** Keep your finger very still and apply gentle and steady low pressure. Pressing too hard will cut off blood flow and stop the reading.
- __Blocking Code__
  When using `delay(1000)` or long `ledFade` functions, `updateMAX30102()` cannot run and the 32-sample hardware FIFO overflows after `320 ms`. This will cause the vital signs to become frozen or incorrect.
  **The Fix:** Use __Non-Blocking__ timers (like the `millis()` method shown).
- __Restarting After `resetMAX30102()` & SpO2 Warm-Up__
  `resetMAX30102()` soft-resets the chip and turns its LEDs back off—always follow it with `initMAX30102()`. Also allow 5 heartbeats after placing your finger for the 5-slot SpO2 average to ramp up to its true value.

## Lab Tasks

1. **Live Vitals Monitor:** Run `MAX30102_HeartRateAndSpO2` at `115200` baud, hold your finger gently over the optical window, and wait 5 beats for `BPM` and `SpO2` to stabilize.
2. **Finger-Off Detection:** Lift your finger briefly to confirm `getMAX30102HeartRate()` and `getMAX30102SpO2()` automatically reset to `0`.
3. **Reset & Re-Init Sequence:** Trigger `resetMAX30102()` followed by `initMAX30102()` on a serial command (e.g. `'r'`) to verify clean filter restart without power-cycling.
