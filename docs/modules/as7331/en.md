---
slug: as7331
driverId: as7331
componentId: as7331
icon: "☀️"
locale: en
title: "UV Radiation Sensor (AS7331)"
runningHeader: "K-Comp V2 – AS7331 UV Radiation Sensor and kcomp_as7331.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V to 5V, I2C Bus (SDA/SCL), Default Address 0x74"
flowDir: in
flow:
  - "UV Light"
  - "Optical Filter"
  - "Photodiode"
  - "ADC"
  - "I2C Data"
  - "MCU"
flowNote: "Three dedicated optical UV filters separate UV-A, UV-B, and UV-C into calibrated digital irradiance readings."
hardwarePitfalls:
  - id: as7331-hw-window-glass
    severity: tip
    category: physics
    text: "Window glass acts like a brick wall for UV radiation, blocking nearly 100% of UV-B and UV-C indoors."
  - id: as7331-hw-spectral-leakage
    severity: warning
    category: physics
    text: "In direct sunlight, intense visible light can bleed through the optical filter and produce ~10 µW/cm² spectral leakage on UV-C."
ideas:
  - "Sunscreen / sunglasses UV blocker tester"
  - "Outdoor UV-index warning badge"
  - "UV flashlight detector"
---

## Hardware & Physics

### ☀️ What is it?

The **AS7331** is a high-precision digital sensor designed to measure __Ultraviolet (UV) radiation__. It splits the light it sees into the three main UV bands: **UV-A** (blacklight/aging), **UV-B** (sunburn), and **UV-C** (germicidal/sterilization), giving you scientific-grade measurements of light intensity.

### ⚡ Electrical Explanation

Inside the chip are microscopic optical filters made of specially colored glass. These filters block out visible light and only let specific UV wavelengths pass through to a tiny photodiode.

- __Irradiance:__ It measures the **absolute intensity** of the UV light hitting it in microWatts per square centimeter (`µW/cm²`).
- __Digital Precision:__ It processes the tiny electrical charges built up on the photodiodes internally using a high-resolution ADC, converting them into a stable digital signal.

### Key Hardware Facts:

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x74` (`AS7331_I2C_ADDR`).
- **Voltage:** Operates at `3.3V` to `5V`.
- **Signal Flow:** UV Light ➔ Optical Filter ➔ Photodiode ➔ ADC ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as7331.h`

This library handles the internal state machine of the sensor and automatically applies the mathematical compensation formulas to turn raw values into `µW/cm²` floating-point numbers.

**Usage:** `#include <kcomp_as7331.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initAS7331(uint8_t address = AS7331_I2C_ADDR)` | **Setup:** Starts I²C and sets up a default continuous measurement loop (`AS7331_GAIN_64X`, `64 ms` integration).<br />▪ `address`: Optional 7-bit I²C address (default `0x74`).<br />▪ Returns `true` if sensor is connected, `false` if missing. |
| `void setAS7331Gain(uint8_t gainReg)` | **Set Sensitivity:** Changes the sensor's hardware amplification (~`30 ms` reconfiguration delay).<br />▪ `gainReg`: Use one of the built-in `AS7331Gain` constants:<br />`AS7331_GAIN_2048X` (Highest sensitivity - Dark black room)<br />`AS7331_GAIN_256X` (High sensitivity - Indoor lighting)<br />`AS7331_GAIN_64X` (Default - Mixed lighting)<br />`AS7331_GAIN_16X` (Low sensitivity - Direct sunlight)<br />`AS7331_GAIN_1X` (Lowest sensitivity) |
| `float getAS7331_UVA()` | **Read UV-A:** UV-A intensity in `µW/cm²`. *(Passes through glass).* |
| `float getAS7331_UVB()` | **Read UV-B:** UV-B intensity in `µW/cm²`. *(Mostly blocked by glass).* |
| `float getAS7331_UVC()` | **Read UV-C:** UV-C intensity in `µW/cm²`. *(Blocked by the ozone layer).* |
| `uint16_t getAS7331RawUVA()` | **Raw UV-A:** Returns the uncompensated 16-bit raw ADC count for UV-A. |
| `uint16_t getAS7331RawUVB()` | **Raw UV-B:** Returns the uncompensated 16-bit raw ADC count for UV-B. |
| `uint16_t getAS7331RawUVC()` | **Raw UV-C:** Returns the uncompensated 16-bit raw ADC count for UV-C. |

### 📝 Sample Program

This program initializes the sensor, adjusts the sensitivity, and prints UV radiation data to the Serial Monitor.

```c
#include <kcomp_as7331.h>

void setup() {
  Serial.begin(115200);
  delay(1000);

  // 1. Initialize the sensor hardware
  if (!initAS7331()) {
    Serial.println("Error: AS7331 not found. Check I2C wiring!");
    while(1);  // Stop here
  }
  Serial.println("AS7331 Online!");

  // Optional: Set Gain (Sensitivity)
  setAS7331Gain(AS7331_GAIN_64X);
}

void loop() {
  // 2. Read Values
  float uva = getAS7331_UVA();
  float uvb = getAS7331_UVB();
  float uvc = getAS7331_UVC();

  // 3. Output results
  Serial.print("UVA: "); Serial.print(uva); Serial.print(" uW/cm2  |  ");
  Serial.print("UVB: "); Serial.print(uvb); Serial.print(" uW/cm2  |  ");
  Serial.print("UVC: "); Serial.print(uvc); Serial.println(" uW/cm2");

  // Wait 1 second before taking the next reading
  delay(1000);
}
```

💡 **Try it out:** You can find the full sample program **AS7331_ReadUvIndex** in the K-Comp examples folder!

## Pitfalls

- **Why are my readings so weird? (Light Physics)**
  UV light interacts with the environment very differently than visible light!
  - __Near Zero Readings:__ You might read `0.05 µW/cm²` even in a bright room. Window glass acts like a brick wall for UV radiation. It blocks almost 100% of UV-B and UV-C.
  - __Outside in the Sun (UV-C > 0):__ The Earth's ozone layer blocks natural UV-C from the sun, so UV-C should be `0.00`. However, if you point the sensor at the sun, you might see `~10.00 µW/cm²`. This is called *"Spectral Leakage."* The sun is so bright that a fraction of visible light "bleeds" through the physical glass filter on the chip and tricks the sensor.
- **Gain Switching Delay & Inverted Enum Values**
  `setAS7331Gain()` pauses continuous measurements for about `30 ms` while reconfiguring the chip, so call it in `setup()` or only when changing lighting zones. Always pass the named `AS7331_GAIN_*` constants (register value `0x00` is highest `2048X`, `0x0B` is lowest `1X`).

## Lab Tasks

1. **UV Band Comparison:** Run `AS7331_ReadUvIndex` at `115200` baud indoors behind window glass and compare UV-A, UV-B, and UV-C against outdoor daylight.
2. **Gain Scaling Test:** Switch between `AS7331_GAIN_256X`, `AS7331_GAIN_64X`, and `AS7331_GAIN_16X` and compare `getAS7331RawUVA()` against calibrated `getAS7331_UVA()`.
3. **Sunscreen / Glasses Filter:** Hold sunglasses or transparent plastic above the sensor under a UV flashlight and calculate the percentage of UV-A blocked.
