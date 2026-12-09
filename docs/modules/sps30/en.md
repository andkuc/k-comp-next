---
slug: sps30
driverId: sps30
componentId: sps30
icon: "🌫️"
locale: en
title: "Particulate Matter & Air Quality Sensor (SPS-30)"
runningHeader: "K-Comp V2 – Particulate Matter & Air Quality Sensor SPS-30 and kcomp_sps30.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply (~60 mA fan + laser), I2C Bus (SDA/SCL), Fixed Address 0x69 (SEL pin to GND)"
flowDir: in
flow:
  - "Air"
  - "Internal Fan"
  - "Laser Beam"
  - "Photodiode"
  - "I2C Data"
  - "MCU"
flowNote: "Laser light scattering counts and sizes airborne particles at ~1 Hz over I2C."
hardwarePitfalls:
  - id: sps30-hw-sel-gnd
    severity: critical
    category: wiring
    text: "Pin 4 (SEL) on the SPS30 connector MUST be tied to GND for I2C mode; leaving it floating selects UART mode."
  - id: sps30-hw-5v-power
    severity: warning
    category: power
    text: "Requires a stable 5V supply (~60 mA continuous, ~80 mA fan startup peak); 3.3V is insufficient."
  - id: sps30-hw-16bit-cap
    severity: tip
    category: api
    text: "In 16-bit integer mode, extreme particle density (e.g. candle smoke) saturates readings at 65535."
ideas:
  - "Classroom air-quality traffic light"
  - "3D-printer / soldering fume detector"
  - "Portable dust logger"
---

## Hardware & Physics

### 🌫️ What is it?

The **SPS-30** is a scientific-grade optical particle counter. It acts as an *air quality monitor*, pulling in environmental air to __measure the microscopic specks of dust__, __smoke__, and __pollen__ floating around.

### ⚡ Electrical Explanation

A fan inside the sensor pulls air through a chamber. As the air passes, a __laser beam__ illuminates the particles.

- **Laser Scattering:** When a particle passes through the laser a photodiode catches this light. By measuring the flash, the sensor knows how big the particle was!
- **Categorization:** It sorts these particles based on their size: `PM1.0` (tiny smoke), `PM2.5` (fine dust/exhaust), `PM4.0`, and `PM10.0` (large pollen/heavy dust).

### Key Hardware Facts:

- **Connection:** I²C Bus (`SDA`/`SCL`) with interface pin `SEL` wired to `GND`.
- **Default Address:** `0x69` (`SPS30_I2C_ADDR`).
- **Voltage:** Operates at **5V**.
- **Signal Flow:** Air ➔ Internal Fan ➔ Laser Beam ➔ Photodiode ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_sps30.h`

Parsing the raw data from the sensor is difficult. This library handles reading, parsing, and math.

**Usage:** `#include <kcomp_sps30.h>`

### 📦 The Data Structure

Unlike other sensors that give you a single number (like `int`), the library gives you a `struct` (a package of variables). When you call `getSPS30Data()`, you get a package containing all of this:

| Field(s) | Type | Description |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true` if data was successfully downloaded. |
| `pm1_0`, `pm2_5`, `pm4_0`, `pm10_0` | `uint16_t` | **Mass Concentration:** Particle weight in `µg/m³`. |
| `nc0_5`, `nc1_0`, `nc2_5`, `nc4_0`, `nc10_0` | `uint16_t` | **Number Concentration:** Particle count per `cm³`. |
| `typicalParticleSizeUm` | `float` | Average size of the particles in the air in `µm`. |

### 🔠 The Enums (Smart Categories)

Before reading the data, understand the categories (`enum`) the library uses to describe the air:

- **SPS30AirQuality:** Represents the official *US EPA Air Quality Index*. Possible values are: `SPS30_AQI_GOOD`, `SPS30_AQI_MODERATE`, `SPS30_AQI_UNHEALTHY_SENSITIVE`, `SPS30_AQI_UNHEALTHY`, `SPS30_AQI_VERY_UNHEALTHY`, `SPS30_AQI_HAZARDOUS`.
- **SPS30PollutionSource:** Guesses the pollution based on particle sizes. Values are: `SPS30_SOURCE_CLEAN`, `SPS30_SOURCE_COMBUSTION`, `SPS30_SOURCE_DUST`, `SPS30_SOURCE_MIXED`.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initSPS30(uint8_t address = SPS30_I2C_ADDR)` | **Setup:** Starts I²C and spins up the sensor's internal fan.<br />▪ `address`: Optional 7-bit I²C address (default `SPS30_I2C_ADDR` = `0x69`).<br />▪ Returns `true` if connected, `false` if missing. |
| `SPS30Data getSPS30Data()` | **Read Data:** Asks the sensor for new data and returns the `SPS30Data` struct described above. |
| `uint8_t getSPS30AirQualityLevel()` | **Smart AQI:** Returns an enum representing the official *US EPA air quality index* (e.g., `SPS30_AQI_GOOD`) from the latest valid sample. |
| `uint8_t getSPS30PollutionSource()` | **Smart Detective:** Returns an enum guessing the pollution source (e.g., `SPS30_SOURCE_COMBUSTION`) from the latest valid sample. |
| `uint8_t getSPS30AirQualityScore()` | **Clean Score:** Returns a simple `0` (heavily polluted) to `100` (perfectly clean) integer score. |

### 📝 Sample Program

This program initializes the sensor, retrieves data, and prints the air quality to the Serial Monitor.

```c
#include <kcomp_sps30.h>

void setup() {
  Serial.begin(115200); delay(1000);
  Serial.println("K-Comp Smart Air Quality Monitor");
  if (!initSPS30()) { // 1. Initialize the sensor hardware
    Serial.println("Error: SPS30 not found. Check wiring!");
    while(1); // Stop here
  }
}

void loop() {
  // 2. Read Values
  SPS30Data air = getSPS30Data();
  // Only process if the data is fresh and valid
  if (air.isValid) {
    Serial.print("\nPM2.5 Level: "); // 3. Print the Raw PM2.5 Data
    Serial.print(air.pm2_5); Serial.println(" ug/m3");
    Serial.print("Quality Score: "); // 4. Print the "Clean Score" (0-100)
    Serial.print(getSPS30AirQualityScore()); Serial.println(" / 100");
    // 5. Use the Smart Detective Enum to trigger warnings!
    uint8_t source = getSPS30PollutionSource();
    if (source == SPS30_SOURCE_COMBUSTION) {
      Serial.println("Warning: Smoke or Exhaust detected!");
    } // ... more categories available
  }
  delay(500); // Wait half a second before checking again
}
```

💡 **Try it out:** You can find the full sample program **SPS30_ParticulateMonitor** in the K-Comp examples folder!

## Pitfalls

- **The "Candle Flatline" (Hardware Limits)**
  If you look at the particle data, you will see it shoot up and then freeze at `65535` if the air is very polluted. The sensor isn't broken! E.g. a candle produces a vast amount of particles.
  **Reason:** To save memory (and fit cleanly inside the 32-byte I²C receive buffer), this library runs the SPS-30 in "16-bit Integer Mode." The absolute highest number a 16-bit integer can hold is `65535`.
- **I²C Mode Pin (`SEL` to `GND`) & 5V Fan Power**
  The SPS-30 defaults to UART unless pin 4 (`SEL`) is connected to `GND`. It also requires a solid `5V` rail for its internal fan and laser; only read the derived AQI/source helpers after `getSPS30Data()` returns `air.isValid == true`.

## Lab Tasks

1. **Particulate Spectrum:** Run `SPS30_ParticulateMonitor` at `115200` baud and compare `pm1_0`, `pm2_5`, `pm10_0`, and `typicalParticleSizeUm` in normal room air.
2. **AQI Classification:** Switch on `getSPS30AirQualityLevel()` to print all six US EPA labels from `GOOD` to `HAZARDOUS`.
3. **Source Detective:** Test dust (shaking a dry cloth nearby) versus safe combustion/aerosol (extinguished match) and observe how `getSPS30PollutionSource()` switches between `SPS30_SOURCE_DUST` and `SPS30_SOURCE_COMBUSTION`.
