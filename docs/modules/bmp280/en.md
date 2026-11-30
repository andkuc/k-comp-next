---
slug: bmp280
driverId: bmp280
componentId: bmp280
locale: en
title: "BMP280 Barometric Pressure & Temperature Sensor"
subtitle: "Digital I2C absolute pressure, temperature, and barometric altitude sensing"
electrical: "3.3 V / 5 V (breakout regulator), I2C bus (SDA/SCL), 7-bit address 0x76 (SDO LOW) or 0x77 (SDO HIGH)"
flowDir: in
flow:
  - "Ambient air"
  - "Piezoresistive diaphragm"
  - "20-bit ADC"
  - "I2C bus"
  - "MCU"
flowNote: "Factory calibration coefficients stored in sensor NVM compensate temperature and pressure digitally."
hardwarePitfalls:
  - id: bmp280-hw-address-sdo
    severity: warning
    category: wiring
    text: "The SDO pin selects the I2C address: LOW sets 0x76, HIGH sets 0x77. Leave SDO defined so the address does not float."
  - id: bmp280-hw-weather-drift
    severity: tip
    category: physics
    text: "Barometric altitude shifts by roughly 8.5 m per 1 hPa of atmospheric weather pressure change."
  - id: bmp280-hw-chip-id
    severity: critical
    category: wiring
    text: "BMP280 reports chip ID 0x58, whereas the visually similar BME280 reports 0x60."
---

## Hardware & Physics

The **BMP280** is a compact digital barometric pressure and temperature sensor built around a microscopic **piezoresistive silicon diaphragm**. As atmospheric pressure changes, the diaphragm flexes slightly, altering the resistance of an integrated Wheatstone bridge. An internal 20-bit analog-to-digital converter digitizes both pressure and die temperature so the signal travels noise-free over the I2C bus to the **MCU**.

Because air density and silicon strain depend on temperature, every pressure reading requires thermal compensation using factory-trimmed coefficients stored inside the sensor's non-volatile memory.

### Key Electrical Specifications

| Parameter | Typical Value | Notes |
| :--- | :--- | :--- |
| Operating voltage | 3.3 V (chip) / 5 V (breakout with regulator) | Check breakout level shifting before wiring to a 5 V bus |
| Interface | I2C (`SDA`, `SCL`) | Standard 100 kHz or Fast 400 kHz |
| I2C addresses | `0x76` (SDO = GND) / `0x77` (SDO = VCC) | Verify SDO wiring on your breakout board |
| Measurement range | 300–1100 hPa, -40 °C to +85 °C | Relative pressure accuracy ±0.12 hPa (~±1 m) |
| Altitude sensitivity | ~8.5 m per 1 hPa | Derived via the international barometric formula |

## Driver & API

Include `#include <kcomp_bmp280.h>` to access the zero-heap C driver. The driver reads the factory calibration table during initialization, runs Bosch's 32-bit temperature and 64-bit pressure integer compensation formulas, and exposes four flat C functions.

### Public Constants & Functions

| Symbol | Phase | Behavior |
| :--- | :--- | :--- |
| `BMP280_ADDR_DEFAULT` / `BMP280_ADDR_ALT` | Macro | `0x76` (default) and `0x77` (alternate I2C address) |
| `bool initBMP280(uint8_t address = BMP280_ADDR_DEFAULT)` | `init` | Starts I2C, verifies chip ID `0x58`, loads calibration data, configures normal mode (~5 ms) |
| `float getBMP280Temperature()` | `read` | Returns compensated temperature in `°C` (or `NAN` on I2C error) |
| `float getBMP280Pressure()` | `read` | Refreshes `tFine` and returns absolute pressure in `Pa` (divide by `100.0f` for `hPa`) |
| `float getBMP280Altitude(float seaLevelhPa = 1013.25f)` | `read` | Computes elevation in meters from current pressure and reference `seaLevelhPa` |

### Minimal Example

```c
#include <kcomp_bmp280.h>

void setup() {
  Serial.begin(115200);
  if (!initBMP280(BMP280_ADDR_DEFAULT)) {
    Serial.println("BMP280 not found (try BMP280_ADDR_ALT)");
    while (1) { delay(100); }
  }
}

void loop() {
  float tempC = getBMP280Temperature();
  float pressureHpa = getBMP280Pressure() / 100.0f;
  float altitudeM = getBMP280Altitude(1013.25f);

  Serial.print("T="); Serial.print(tempC);
  Serial.print(" C  P="); Serial.print(pressureHpa);
  Serial.print(" hPa  Alt="); Serial.print(altitudeM); Serial.println(" m");
  delay(1000);
}
```

## Pitfalls

- **Default address `0x76` vs. `0x77`:** Some breakouts pull SDO HIGH (`0x77`). If `initBMP280()` returns `false`, call `initBMP280(BMP280_ADDR_ALT)` and check `SDA`/`SCL` wiring.
- **BMP280 vs. BME280 chip ID:** The driver strictly checks chip ID `0x58`. A BME280 reports `0x60` and will be rejected by `initBMP280()`.
- **Weather-induced altitude drift:** A 2 hPa weather front shifts calculated altitude by ~17 m. Always pass local sea-level pressure (QNH) to `getBMP280Altitude()` or measure relative elevation differences.
- **Single-instance driver state:** Calibration coefficients and the active I2C address are stored in static module globals. Calling `initBMP280()` twice overwrites the first sensor's calibration table.

## Lab Tasks

1. **Task 1 — Live Climate Monitor (Basic):** Initialize the BMP280, print temperature (`°C`) and pressure (`hPa`) every second over Serial, and verify that `isnan()` catches a disconnected sensor cable gracefully.
2. **Task 2 — Relative Staircase Altimeter (Intermediate):** Record the baseline pressure at floor level during `setup()` (converting `Pa` to `hPa`) and pass it as `seaLevelhPa` to `getBMP280Altitude()` so the output displays relative height change (`0.0 m` at start) when lifting the board by 1–2 meters.
3. **Task 3 — Address & Bus Fault Diagnostics (Troubleshooting):** Test fallback initialization by trying `BMP280_ADDR_DEFAULT` first and automatically retrying `BMP280_ADDR_ALT`, printing which address succeeded and explaining why chip ID verification prevents reading garbage data.
