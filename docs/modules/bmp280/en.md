---
slug: bmp280
driverId: bmp280
componentId: bmp280
icon: "☁️"
locale: en
title: "Barometric Pressure & Altitude Sensor (BMP280)"
runningHeader: "K-Comp V2 – Temperature & Pressure Sensor BMP280 and kcomp_bmp280.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting - My Altitude is Wrong! (The Weather Problem)"
electrical: "3.3V or 5V, I2C Bus (SDA/SCL), Default Address 0x76 (Alt 0x77)"
flowDir: in
flow:
  - "Environmental Air"
  - "BMP280 Diaphragm"
  - "ADC"
  - "I2C Data"
  - "MCU"
flowNote: "Factory calibration values compensate temperature and pressure digitally."
hardwarePitfalls:
  - id: bmp280-hw-address-sdo
    severity: warning
    category: wiring
    text: "Default I2C address is 0x76 (SDO LOW); modules with SDO HIGH use 0x77."
  - id: bmp280-hw-weather-drift
    severity: tip
    category: physics
    text: "If air pressure changes by 1 hPa due to weather, calculated altitude shifts by ~8.5 m."
  - id: bmp280-hw-chip-id
    severity: critical
    category: wiring
    text: "BMP280 reports chip ID 0x58, whereas the visually similar BME280 reports 0x60."
ideas:
  - "Classroom weather station"
  - "Elevator floor / altitude tracker"
  - "Storm pressure-drop alarm"
---

## Hardware & Physics

### ☁️ What is it?

The **BMP280** is a high-precision digital sensor designed to measure __Barometric Pressure__ and __Temperature__. Because air pressure changes predictably with elevation, this sensor is famously used to calculate __Altitude__ (height above sea level).

### ⚡ Electrical Explanation

Inside the chip is a tiny "piezoresistive" diaphragm that bends slightly under the weight of the atmosphere.

- __Pressure:__ It measures the **Absolute Pressure** of the air around it in Pascals (`Pa`).
- __Temperature:__ It includes a temperature sensor needed to compensate for the pressure readings (cold air is denser than hot air).
- __Digital Precision:__ Like the **AHT10**, it processes data internally and sends a digital signal, making it immune to electrical noise.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x76` (`BMP280_ADDR_DEFAULT`, alt `0x77` via `BMP280_ADDR_ALT` if `SDO` is HIGH).
- **Logic Voltage:** `3.3V` or `5V`
- **Signal Flow:** Environmental Air ➔ BMP280 Diaphragm ➔ ADC ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_bmp280.h`

This library handles the mathematical compensation formulas required to convert raw sensor data into readable units.

**Usage:** `#include <kcomp_bmp280.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initBMP280(uint8_t address = BMP280_ADDR_DEFAULT)` | **Setup:** Starts I²C, checks chip ID (`0x58`), and reads calibration data.<br />▪ `address`: Optional `0x76` (`BMP280_ADDR_DEFAULT`) or `0x77` (`BMP280_ADDR_ALT`).<br />▪ Returns `true` if sensor is connected, `false` if missing. |
| `float getBMP280Temperature()` | **Read Temp:** Returns temperature in `°C`. |
| `float getBMP280Pressure()` | **Read Pressure:** Returns absolute pressure in `Pa`. *Divide by 100 to get `hPa` (hectopascals).* |
| `float getBMP280Altitude(float seaLevelhPa = 1013.25f)` | **Read Altitude:** Calculates height in `m`.<br />▪ `seaLevelhPa`: Pressure at sea level (usually `~1013.25 hPa`). |

### 📝 Sample Program

This program initializes the sensor and prints weather data to the Serial Monitor.

```c
#include <kcomp_bmp280.h>

void setup() {
  Serial.begin(115200);

  // 1. Initialize sensor (0x76 default; BMP280_ADDR_ALT for 0x77)
  if (!initBMP280()) {
    Serial.println("Error: BMP280 not found.");
    while(1); // Stop here
  }
  Serial.println("BMP280 System Online!");
}

void loop() {
  // 2. Read Values
  float temp  = getBMP280Temperature();
  float press = getBMP280Pressure();

  // To get accurate altitude, update 1013.25 with the actual pressure
  float alt   = getBMP280Altitude(1013.25);

  // 3. Output results
  Serial.print("Temp: ");
  Serial.print(temp);
  Serial.println(" *C");

  Serial.print("Pressure: ");
  Serial.print(press / 100.0); // Convert Pa to hPa
  Serial.println(" hPa");

  Serial.print("Approx Alt: ");
  Serial.print(alt);
  Serial.println(" m");

  // Wait 2 seconds
  delay(2000);
}
```

💡 **Try it out:** You can find the full sample program **BMP280_PressureAndAltitude** in the K-Comp examples folder!

## Pitfalls

You might find your altitude drifts even if the sensor is sitting still on your desk.

- __The Reason:__ The sensor calculates altitude based on air pressure. However, the weather also changes air pressure.
  - Sunny day (high pressure): The sensor thinks it is *lower* (closer to sea level).
  - Stormy day (low pressure): The sensor thinks it is *higher* (up a mountain).
- __The Math:__ The formula relies on a constant "Sea Level Pressure", usually about `1013.25 hPa`. If the pressure changes by `1 hPa`, the altitude changes by `~8.5 m`.
- __The Fix:__ For accurate absolute altitude, you must update the `seaLevelhPa` parameter in `getBMP280Altitude()` with the current pressure reported by a local weather station.
- __Address `0x76` vs. `0x77`, BME280 & Singleton:__ If `initBMP280()` returns `false`, try `initBMP280(BMP280_ADDR_ALT)` (`0x77`) and make sure it is a BMP280 (chip ID `0x58`, not BME280 `0x60`). Only one BMP280 can be active per sketch.

## Lab Tasks

1. **Live Climate Output:** Run `BMP280_PressureAndAltitude` at `115200` baud and verify temperature (`°C`) and pressure (`hPa`).
2. **Relative Altimeter:** Store startup pressure (`getBMP280Pressure() / 100.0f`) in `setup()` and pass it to `getBMP280Altitude()` to measure relative height changes from `0.0 m`.
3. **Address Fallback:** Try `BMP280_ADDR_DEFAULT` first and automatically fall back to `BMP280_ADDR_ALT` if not detected.
