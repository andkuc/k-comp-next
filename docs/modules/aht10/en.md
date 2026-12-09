---
slug: aht10
driverId: aht10
componentId: aht10
icon: "💧"
locale: en
title: "Temperature & Humidity Sensor (AHT10)"
runningHeader: "K-Comp V2 – Temperature & Humidity Sensor AHT10 and kcomp_aht10.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V or 5V, I2C Bus (SDA/SCL), Default Address 0x38 (Alt 0x39)"
flowDir: in
flow:
  - "Environmental Air"
  - "AHT10 Sensor"
  - "ADC"
  - "I2C Data"
  - "MCU"
flowNote: "Internal 20-bit conversion delivers calibrated digital readings over I2C."
hardwarePitfalls:
  - id: aht10-hw-conversion-wait
    severity: warning
    category: timing
    text: "The AHT10 requires at least 75 ms to finish each internal measurement (driver waits 80 ms per read)."
  - id: aht10-hw-self-heating
    severity: warning
    category: physics
    text: "Continuous back-to-back polling warms the chip; read only once every 2 to 5 seconds."
  - id: aht10-hw-i2c-address
    severity: tip
    category: wiring
    text: "Default I2C address is 0x38 (AHT10_ADDR_DEFAULT); alternate address 0x39 is available via AHT10_ADDR_ALT."
ideas:
  - "Smart classroom air-comfort monitor"
  - "Greenhouse humidity controller"
  - "Breath-humidity tester"
---

## Hardware & Physics

### 💧 What is it?

The **AHT10** is a high-precision digital sensor that measures two environmental factors: __Ambient Temperature__ (heat) and __Relative Humidity__ (moisture in the air). It is more accurate and reliable than older analog sensors because it processes data internally before sending it to the microcontroller.

### ⚡ Electrical Explanation

The sensor uses a specialized capacitive element to detect moisture and a semiconductor to measure heat.

- __Relative Humidity (RH):__ It measures how much water vapor is in the air compared to the maximum amount the air could hold at that temperature (`0%` to `100%`).
- __Digital Precision:__ The *AHT10* converts measurements internally into 20-bit digital values packed into a 6-byte I²C frame. Thus, the reading stays accurate even if your wires are long or near other electronics.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x38` (`AHT10_ADDR_DEFAULT`, alt `0x39` via `AHT10_ADDR_ALT`).
- **Logic Voltage:** `3.3V` or `5V`
- **Signal Flow:** Environmental Air ➔ AHT10 Sensor ➔ ADC ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_aht10.h`

This library simplifies the 20-bit math and I²C commands into easy-to-use functions.

**Usage:** `#include <kcomp_aht10.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initAHT10(uint8_t address = AHT10_ADDR_DEFAULT)` | **Setup:** Starts the I²C bus and sends a Calibration Command. **Must** be called once in `setup()`.<br />▪ `address`: Optional `0x38` (`AHT10_ADDR_DEFAULT`) or `0x39` (`AHT10_ADDR_ALT`).<br />▪ Returns `true` if connected, `false` if missing. |
| `float getAHT10Temperature()` | **Read Temp:** Returns the current temperature in `°C` as a decimal number (or `NAN` on I²C error). |
| `float getAHT10Humidity()` | **Read Humidity:** Returns the current relative humidity in `%` (or `NAN` on I²C error). |
| `bool resetAHT10()` | **Reset:** Performs a "Soft Reset" to reboot the sensor. |

### 📝 Sample Program

This program initializes the sensor and prints the temperature and humidity to the Serial Monitor every two seconds.

```c
#include <kcomp_aht10.h>

void setup() {
    Serial.begin(115200);

    // 1. Initialize the sensor hardware
    if (!initAHT10()) {
        Serial.println("Error: AHT10 not found on I2C bus.");
        while (1);
    }

    Serial.println("AHT10 System Online!");
}

void loop() {
    // 2. Read the Temperature
    float temp = getAHT10Temperature();

    // 3. Read the Humidity
    float hum = getAHT10Humidity();

    // 4. Output results
    Serial.print("Room Temp: ");
    Serial.print(temp);
    Serial.println(" *C");

    Serial.print("Humidity:  ");
    Serial.print(hum);
    Serial.println(" %");
    Serial.println("--------------------");

    // Wait 2 seconds to prevent self-heating
    delay(2000);
}
```

💡 **Try it out:** You can find the full sample program **AHT10_ReadClimate** in the K-Comp examples folder!

## Pitfalls

- __Wait for Measurement__
  The AHT10 is a high-precision device that needs time to "think." Every time you request a reading, the sensor requires at least `75ms` to finish its internal calculations before it can send the data.
  **The Fix:** The library handles this with a small `delay(80)` per read (`~160ms` when reading both temperature and humidity), so avoid calling these functions in extremely high-speed loops or alongside unspaced button callbacks.
- __Self-Heating__
  If you read the sensor constantly without any breaks, the electricity flowing through it can cause the chip to warm up slightly.
  **The Fix:** For the most accurate reading, only take a reading once every 2 to 5 seconds.
- __Singleton Address State__
  Calling `initAHT10()` a second time overwrites the stored static I²C address (`0x38` or `0x39`), so only one AHT10 sensor can be active per sketch.

## Lab Tasks

1. **Live Climate Monitor:** Run `AHT10_ReadClimate` at `115200` baud and watch humidity spike when gently breathing near the sensor.
2. **Non-Blocking Interval:** Replace `delay(2000)` with a `millis()` timer (every `3000 ms`) so other tasks keep running smoothly.
3. **Comfort Warning:** Print `"Ventilate!"` whenever relative humidity rises above `65%` and verify `isnan()` handling when unplugging `SDA`.
