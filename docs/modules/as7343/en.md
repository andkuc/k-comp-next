---
slug: as7343
driverId: as7343
componentId: as7343
icon: "🌈"
locale: en
title: "AS7343 Spectral Sensor"
runningHeader: "K-Comp V2 – AS7343 Spectral Sensor and kcomp_as7343.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V to 5V, I2C Bus (SDA/SCL), Fixed Address 0x39"
flowDir: in
flow:
  - "Light"
  - "Optical Filters"
  - "Photodiodes"
  - "I2C Bus"
  - "MCU"
flowNote: "18-channel Auto-SMUX reads 11 visible bands (405–745 nm), clear light, and 855 nm NIR."
hardwarePitfalls:
  - id: as7343-hw-glare
    severity: warning
    category: physics
    text: "Holding a glossy object directly against the lens reflects the white LED straight back and blinds the sensor; hold objects at a slight angle 2–3 cm away."
  - id: as7343-hw-fixed-addr
    severity: warning
    category: wiring
    text: "The AS7343 has a fixed I2C address of 0x39; only one unit can sit directly on the same I2C bus."
ideas:
  - "Plant health / leaf analyzer"
  - "Drink or candy color sorter"
  - "LED light-bulb spectrum tester"
---

## Hardware & Physics

### 🌈 What is it?

The **AS7343 Spectral Sensor** is a light and color sensor. Unlike a camera that only sees Red, Green, and Blue, it can detect __14 specific wavelengths of light__, ranging from invisible Ultraviolet (UV) to Near-Infrared (NIR). It is used to analyze the physical "fingerprint" of the light bouncing off an object.

### ⚡ Electrical Explanation

The sensor contains a grid of photodiodes. Over these diodes are optical filters (like tiny glass windows) that only let very specific colors of light pass through.

- __Auto-Multiplexing:__ Because it has many "windows," the chip has to quickly switch its internal wiring back and forth to read all the colors.
- __The Flashlight:__ The board also includes a bright white LED. By shining this pure white light onto an object and measuring what bounces back, you can figure out the object's color.

### Key Hardware Facts:

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x39` (`AS7343_I2C_ADDR`).
- **Voltage:** Operates at `3.3V` to `5V`.
- **Signal Flow:** Light ➔ Optical Filters ➔ Photodiodes ➔ I²C Bus ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as7343.h`

Because the sensor takes over `100 milliseconds` to physically switch its internal wiring and read all 14 channels, reading it manually is a bit complicated. This library handles all the timing and I²C communication.

**Usage:** `#include <kcomp_as7343.h>`

### 📦 The Data Structure

Unlike other sensors that give you a single number (like `int`), the AS7343 gives you a `struct` (a package of variables). When you call `getAS7343Data()`, you get a package containing all of this:

| Field | Type | Description |
| :--- | :--- | :--- |
| `valid` | `bool` | `true` if the sensor successfully read data. |
| `updated` | `bool` | `true` when the latest `updateAS7343()` call captured a fresh scan. |
| `clear` | `uint16_t` | The total unfiltered brightness of the light. |
| `f1_405nm`, `f2_425nm`, `fz_450nm` | `uint16_t` | Deep Violet and Blue light bands. |
| `f3_475nm`, `f4_515nm`, `f5_550nm` | `uint16_t` | Cyan and Green light bands. |
| `fy_555nm`, `fxl_600nm`, `f6_640nm` | `uint16_t` | Yellow, Orange, and Red light bands. |
| `f7_690nm`, `f8_745nm` | `uint16_t` | Deep Red and border-line infrared bands. |
| `nir` | `uint16_t` | Near-Infrared (`855 nm`, invisible heat/light). |

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initAS7343(uint8_t address = AS7343_I2C_ADDR)` | **Setup:** Wakes up the sensor and configures it.<br />▪ `address`: Optional 7-bit I²C address (default `0x39`).<br />▪ Returns `true` if successful. |
| `bool updateAS7343()` | **The Worker:** Tells the sensor to scan the light. Takes about `~150ms` (up to `800ms` timeout). Returns `true` when data is ready. |
| `AS7343Data getAS7343Data()` | Returns the package of spectral data described above. |
| `void setAS7343LED(bool enable, uint8_t current_mA = 10U)` | **Config:** Turns the onboard white LED on or off.<br />▪ `enable`: `true` or `false`.<br />▪ `current_mA`: LED current in mA (`4..255`, default `10`; `4..12 mA` is a safe range for close scans). |
| `void setAS7343Gain(uint8_t gain_level)` | **Config:** Changes how sensitive the sensor is to light.<br />▪ `gain_level`: `0` to `12` (`6` = 32× is a suitable default). |

### 📝 Sample Program

This program turns on the LED and prints some spectral data.

```c
#include <kcomp_as7343.h>

void setup() {
  Serial.begin(115200);
  if (!initAS7343()) {
    Serial.println("❌ ERROR: Sensor not found. Are the wires plugged in?");
    while (1) { delay(100); }
  }
  setAS7343Gain(6);
  setAS7343LED(true, 12);
}

void loop() {
  if (updateAS7343()) {
    AS7343Data lightData = getAS7343Data();

    // The Brightness Reading
    Serial.print("☀️ Total Brightness: "); Serial.println(lightData.clear);
    Serial.println("\n🔬 Raw Spectral Data (Yellow, Orange, & Red)");

    // Yellow, Orange, & Red
    Serial.print("555nm: "); Serial.print(lightData.fy_555nm); Serial.print("\t");
    Serial.print("600nm: "); Serial.print(lightData.fxl_600nm); Serial.print("\t");
    Serial.print("640nm: "); Serial.print(lightData.f6_640nm); Serial.println();
  } else {
    Serial.println("⚠️ Oops! Couldn't read the sensor. Is a wire loose?");
  }
  delay(1000);
}
```

💡 **Try it out:** You can find the full sample program **AS7343_SpectralChannels** in the K-Comp examples folder!

## Pitfalls

- **The "Glare" Blindness**
  If you hold a glossy plastic object directly against the sensor, the white LED will reflect straight back into the lens. This blinds the sensor and washes out the colors.
  **The Fix:** Hold objects at a slight angle, about `2` to `3 centimeters` above the sensor!
- **Blocking Scan Time & LED Current**
  Each `updateAS7343()` call waits `~150 ms` (up to `800 ms` timeout) for the 18-channel Auto-SMUX cycle to finish, so avoid polling it rapidly alongside delay-sensitive buttons or gesture sensors. Keep `current_mA` low (`4–20 mA`) to prevent glare and LED heating.

## Lab Tasks

1. **Light Source Fingerprint:** Run `AS7343_SpectralChannels` at `115200` baud with the onboard LED off and compare daylight, a white LED, and a screen across `405–855 nm`.
2. **Peak Wavelength Finder:** Scan all 11 visible channels in `AS7343Data` and print which wavelength band has the highest count for colored paper samples.
3. **Glare vs. Distance Test:** Measure a glossy colored card flat on the sensor versus tilted at `2–3 cm` with `setAS7343LED(true, 10)` to see how specular reflection distorts `clear` and RGB bands.
