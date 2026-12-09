---
slug: tcs34725
driverId: tcs34725
componentId: tcs34725
icon: "🎨"
locale: en
title: "TCS34725 RGB Color Sensor"
runningHeader: "K-Comp V2 – TCS34725 RGB Color Sensor and kcomp_tcs34725.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V to 5V, I2C Bus (SDA/SCL), Fixed Address 0x29"
flowDir: in
flow:
  - "Object"
  - "Bounced Light"
  - "RGB Filters"
  - "ADC"
  - "I2C Bus"
  - "MCU"
flowNote: "RGBC photodiodes with an IR-blocking filter measure reflected light from the onboard white LED."
hardwarePitfalls:
  - id: tcs34725-hw-distance
    severity: warning
    category: physics
    text: "If color readings look random or near zero, the object is too far away; hold objects 5 to 15 mm above the black sensor lens."
  - id: tcs34725-hw-fixed-addr
    severity: warning
    category: wiring
    text: "The TCS34725 uses fixed I2C address 0x29; watch for address conflicts with ToF laser sensors on the same bus."
ideas:
  - "M&M / Skittles color sorter"
  - "Color-matching quiz game"
  - "Line-following / colored-zone robot"
---

## Hardware & Physics

### 🎨 What is it?

The **TCS34725 Module** is an optical sensor that measures the composition of light. Unlike a simple light sensor (which only measures dark vs. bright), this chip contains a grid of microscopic photodiodes covered in physical **red, green, and blue glass filters**.

### ⚡ Electrical Explanation

- __The "Camera Shutter" (Integration Time):__ The sensor works like a digital camera. To measure color, it opens an internal electronic "shutter," collects light for a specific amount of time (e.g., `100 milliseconds`), and then closes the shutter.
- __Active Sensing (The White LED):__ To read the color of a solid object (like a Lego brick), the sensor blasts the object with pure white light and measures what colors bounce back into the lens.

### Key Hardware Facts:

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x29` (`TCS34725_I2C_ADDR`).
- **Voltage:** Operates at `3.3V` to `5V`.
- **Signal Flow:** Object ➔ Bounced Light ➔ RGB Filters ➔ Analog-to-Digital Converter ➔ I²C Bus ➔ **MCU**.

## Driver & API

### 📚 `kcomp_tcs34725.h`

This library handles the I²C communication as well as a perceptual HSV color classification algorithm for color estimation.

When you ask the library to estimate a color, it does not give you a word. It gives you a number which is assigned to a named `ColorCode` constant in the library. The following constants are defined:

`COLOR_UNKNOWN`, `COLOR_BLACK`, `COLOR_WHITE`, `COLOR_GREY`, `COLOR_RED`, `COLOR_DARK_RED`, `COLOR_GREEN`, `COLOR_FOREST_GREEN`, `COLOR_LIME_GREEN`, `COLOR_BLUE`, `COLOR_NAVY_BLUE`, `COLOR_LIGHT_BLUE`, `COLOR_YELLOW`, `COLOR_LIGHT_YELLOW`, `COLOR_ORANGE`, `COLOR_PINK`, `COLOR_BROWN`, `COLOR_PURPLE`, `COLOR_CYAN`

**Usage:** `#include <kcomp_tcs34725.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initColorSensor(uint8_t address = TCS34725_I2C_ADDR)` | **Setup:** Initializes the sensor (`101 ms`, `4×` gain). Returns `true` if successful, `false` if not found.<br />▪ `address`: Optional 7-bit I²C address (default `0x29`). |
| `void setColorIntegrationTime(uint8_t timeSetting)` | **Setup:** Changes shutter speed. Expects a `COLOR_TIME_...` macro: `COLOR_TIME_2_4MS`, `COLOR_TIME_24MS`, `COLOR_TIME_50MS`, `COLOR_TIME_101MS` (best for general scanning), `COLOR_TIME_154MS`, `COLOR_TIME_700MS`. |
| `void setColorGain(uint8_t gainSetting)` | **Setup:** Changes sensor amplification (`COLOR_GAIN_1X`, `4X`, `16X`, `60X`). |
| `void calibrateColorEngine(uint16_t blackThreshold, uint16_t whiteThreshold)` | **Setup:** Sets the raw channel limits to catch noise and glare. `250` and `10000` might do. |
| `void calibrateWhiteBalance()` | **Setup:** Samples a white surface to balance the RGB channels for ambient light. |
| `void calibrateBlackLevel()` | **Setup:** Samples a black surface to set the dark baseline threshold. |
| `void updateColorSensor()` | **The Worker:** Must be called in `loop()`. Checks hardware and updates memory. |
| `uint16_t getColorRed()` | Returns the raw red count. |
| `uint16_t getColorGreen()` | Returns the raw green count. |
| `uint16_t getColorBlue()` | Returns the raw blue count. |
| `uint16_t getColorClear()` | Returns total unfiltered brightness. Used for calibration. |
| `uint16_t getColorLux()` | Calculates human-perceived Illuminance (`Lux`). |
| `uint16_t getColorTemperature()` | Calculates light temperature in Kelvin (`K`). |
| `uint16_t getColorHue()` | **HSV:** Returns color hue angle in degrees (`0` to `359`). |
| `uint8_t getColorSaturation()` | **HSV:** Returns color saturation from `0` to `100%`. |
| `uint8_t getColorBrightness()` | **HSV:** Returns perceived brightness (Value) from `0` to `100%`. |
| `uint8_t estimateColor()` | Runs the estimation algorithm. Returns a `ColorCode` constant (e.g., `COLOR_RED = 4`). |
| `const char* getColorName(uint8_t colorCode)` | Translates the `ColorCode` into an English string. |

### 📝 Sample Program

This program initializes the sensor and prints some data.

```c
#include <kcomp_tcs34725.h>

void setup() {
  Serial.begin(115200);
  if (!initColorSensor()) {
    Serial.println("Hardware Error: Sensor not found. Check wiring!");
    while(1); // Halt the processor
  }
  setColorIntegrationTime(COLOR_TIME_101MS);
  // STANDARD CALIBRATION: Black Threshold: 250 | White Threshold: 10000
  calibrateColorEngine(250, 10000);
  Serial.println("--- Sensor Initialized & Calibrated ---");
}

void loop() {
  // 1. Keep the internal state machine running constantly
  updateColorSensor();

  // 2. Trigger a scan every 2000 milliseconds (2 seconds)
  static unsigned long lastScan = 0;
  if (millis() - lastScan >= 2000) {
    lastScan = millis();
    // Fetch and print all telemetry in a single line
    Serial.print("RGB: ");
    Serial.print(getColorRed()); Serial.print(", ");
    Serial.print(getColorGreen()); Serial.print(", ");
    Serial.print(getColorBlue());
    Serial.print(" | Clear: "); Serial.print(getColorClear());
    Serial.print(" | Lux: "); Serial.print(getColorLux());
    Serial.print(" | Temp [K]: "); Serial.print(getColorTemperature());
    Serial.print(" Est.: "); Serial.println(getColorName(estimateColor()));
  }
}
```

💡 **Try it out:** You can find the full sample program **TCS34725_ColorRecognition** in the K-Comp examples folder!

## Pitfalls

- **The "Blind" Sensor (Distance)**
  If your color values are random or hovering near zero, the object is too far away.
  **The Fix:** The object must be held about `5` to `15 mm` above the black sensor lens.
- **Ambient Lighting & First-Read Timeout**
  Room lighting shifts color estimates—call `calibrateBlackLevel()` and `calibrateWhiteBalance()` under your actual lighting. Note that the very first `updateColorSensor()` call after init or changing timing/gain waits up to `160 ms`, so with `COLOR_TIME_700MS` discard the first reading.

## Lab Tasks

1. **Color Brick Classifier:** Run `TCS34725_ColorRecognition` at `115200` baud and test red, green, blue, yellow, black, and white objects held `5–15 mm` above the lens.
2. **Two-Point Calibration:** Call `calibrateBlackLevel()` over matte black paper and `calibrateWhiteBalance()` over white paper in `setup()` and compare `estimateColor()` accuracy before and after.
3. **HSV Telemetry Inspector:** Print `getColorHue()`, `getColorSaturation()`, and `getColorBrightness()` alongside `getColorName(estimateColor())` to see how hue boundaries map to color names.
