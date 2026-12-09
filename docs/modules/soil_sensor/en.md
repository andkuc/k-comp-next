---
slug: soil_sensor
driverId: soil_sensor
componentId: soil-moisture
icon: "🌱"
locale: en
title: "Capacitive Soil Moisture Sensor (v1.2)"
runningHeader: "K-Comp V2 – Capacitive Soil Moisture Sensor v1.2 and kcomp_soil_sensor.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply, Analog Pin (e.g. A0 or A3), inverted analog voltage output"
flowDir: in
flow:
  - "Ambient Moisture"
  - "PCB Traces (Capacitor)"
  - "555 Timer IC"
  - "Analog Voltage"
  - "ADC"
  - "MCU"
flowNote: "Higher soil water content raises capacitance and lowers the analog output voltage."
hardwarePitfalls:
  - id: soil-hw-inverted-output
    severity: warning
    category: physics
    text: "Dry air yields a HIGH analog voltage while water yields a LOW voltage (inverted curve)."
  - id: soil-hw-tolerance-calibration
    severity: warning
    category: api
    text: "Budget v1.2 sensors vary widely between units; measure your specific probe dry and submerged before calibrating."
  - id: soil-hw-submerge-limit
    severity: critical
    category: wiring
    text: "Only insert the lower coated prongs up to the white line — never submerge the upper electronics or connector."
ideas:
  - "\"Water me!\" smart plant monitor"
  - "Two-plant moisture comparison (up to 2 probes)"
  - "Automatic servo watering system"
---

## Hardware & Physics

### 🌱 What is it?

This **Capacitive Soil Moisture Sensor** is a robust, corrosion-resistant sensor used to measure how much water is in soil or dirt. Unlike older, cheaper sensors that pass electricity directly through the soil (which causes them to rust and dissolve in days), this sensor acts like a giant capacitor, making it practically indestructible in normal use.

### ⚡ Electrical Explanation

The sensor uses a specialized high-frequency circuit to detect moisture without ever exposing its metal parts to the water.

- __Capacitance:__ The two black prongs pushed into the dirt create an invisible electromagnetic field. Water has a very high dielectric constant, meaning it heavily disrupts this field.
- __Analog conversion:__ A microchip on the board (a `555` timer) measures that disruption and turns it into a raw analog voltage. The more water there is, the lower the voltage output!

### Key Hardware Facts

- **Connection:** Analog Pin (e.g., `A0` or `A3`).
- **Voltage:** `5V`
- **Signal Flow:** Ambient Moisture ➔ PCB Traces (Capacitor) ➔ 555 Timer IC ➔ Analog Voltage ➔ ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_soil_sensor.h`

This library simplifies the analog reading process, smooths out electrical noise (by averaging 5 readings), and handles the inverted mathematical mapping required to get a clean `0-100%` reading. It further supports software-sided calibration.

**Usage:** `#include <kcomp_soil_sensor.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initSoilSensor(uint8_t pin)` | **Setup:** Initializes the specified analog pin (e.g., `A0` or `A3`) as an input. **Must** be called once in `setup()`. |
| `void setSoilSensorCalibration(uint16_t dryRaw, uint16_t wetRaw)` | **Calibrate:** Maps the sensor's unique raw voltages to `0%` and `100%`. Pass in the raw number when dry (`dryRaw`, default `800`) and the raw number when submerged (`wetRaw`, default `300`). Calling `setSoilSensorCalibration(560, 220);` should give acceptable results for typical v1.2 probes. |
| `uint16_t getSoilSensorRaw()` | **Read Raw:** Averages 5 readings (`~8ms`) and returns the raw 10-bit analog value (`0-1023`) from the microcontroller's Analog-to-Digital Converter (ADC). |
| `uint8_t getSoilSensorMoisture()` | **Read Moisture:** Calculates and returns the calibrated moisture level as a percentage (`0%` to `100%`). |

### 📝 Sample Program

This program initializes the sensor using custom calibration values and prints the raw data alongside the human-readable percentage every second.

```c
#include <kcomp_soil_sensor.h>

void setup() {
    Serial.begin(115200);

    // 1. Initialize the sensor on Analog Pin 0
    initSoilSensor(A0);

    // 2. Set your custom calibration values!
    // Example Values: Dry Air = 560, Glass of Water = 220
    setSoilSensorCalibration(560, 220);

    Serial.println("K-Comp Soil Monitor Online!");
}

void loop() {
    // 3. Read the Raw Hardware Value
    uint16_t raw_val = getSoilSensorRaw();

    // 4. Read the Calculated Percentage
    uint8_t moisture = getSoilSensorMoisture();

    // 5. Output results
    Serial.print("Raw Analog: ");
    Serial.print(raw_val);
    Serial.print("  |  Moisture: ");
    Serial.print(moisture);
    Serial.println(" %");

    // Wait 1 second before checking again
    delay(1000);
}
```

💡 **Try it out:** You can find the full sample program **SoilSensor_ReadMoisture** in the K-Comp examples folder!

## Pitfalls

- __The "Inverted Logic" Trap__
  One naturally assumes that more water equals a higher number. This sensor does the exact opposite.
  **The Fix:** Because of how the internal timer circuit works, dry air yields a high voltage, and being submerged in water yields a low voltage. The library automatically handles this backwards math using the calibration values you provide!
- __The Calibration Drift__
  Because these are budget hardware modules, the manufacturing tolerances vary wildly. Two identical sensors can have completely different baseline readings (and the library's built-in defaults are `800` dry / `300` wet).
  **The Fix:** Do not trust "textbook" numbers. You must physically test your specific sensor in dry air and a glass of water (only up to the white line — keep the upper electronics dry!) to find its unique values, then enter them into `setSoilSensorCalibration()`.
- __Singleton State__
  This driver stores one static pin and one calibration pair, so only one soil moisture probe can be active per sketch.

## Lab Tasks

1. **Two-Point Calibration:** Run `SoilSensor_ReadMoisture`, record `getSoilSensorRaw()` in dry air and dipped in water (up to the white line), and update `setSoilSensorCalibration(dryRaw, wetRaw)`.
2. **Thirsty Plant Alert:** Print `"Water me!"` whenever `getSoilSensorMoisture()` drops below `30%` and `"Soil OK"` once it rises above `40%` (hysteresis).
3. **Soil vs. Water Test:** Compare the raw reading in damp potting soil against plain tap water and note why air pockets lower the capacitance.
