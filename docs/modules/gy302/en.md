---
slug: gy302
driverId: gy302
componentId: gy302
icon: "🔆"
locale: en
title: "Light Intensity Sensor GY-302"
runningHeader: "K-Comp V2 – Light Intensity Sensor GY-302 and kcomp_gy302.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V or 5V, I2C Bus (SDA/SCL), Default Address 0x23 (Alt 0x5C)"
flowDir: in
flow:
  - "Ambient Light"
  - "BH1750 Sensor"
  - "I2C Data"
  - "MCU"
flowNote: "An integrated photodiode and 16-bit ADC convert ambient light directly into Lux."
hardwarePitfalls:
  - id: gy302-hw-addr-pin
    severity: warning
    category: wiring
    text: "Default I2C address is 0x23 (ADDR LOW/unconnected); pulling ADDR HIGH changes it to 0x5C."
  - id: gy302-hw-high-mode-range
    severity: tip
    category: physics
    text: "GY302_MODE_HIGH improves resolution to 0.5 lx for dim environments but halves the maximum measurable Lux (~27,306 lx)."
ideas:
  - "Automatic night light"
  - "Screen auto-brightness demo"
  - "Laser tripwire alarm"
---

## Hardware & Physics

### 🔆 What is it?

The **GY-302** (featuring the **BH1750** chip) is a digital ambient light sensor that measures light intensity in __Lux__. It features resolution switching, allowing you to choose between standard reading, high-precision scanning for dark environments, or fast/low-resolution readings.

### ⚡ Electrical Explanation

Think of the GY-302 like a microscopic solar panel combined with a bucket and a stopwatch.

- __The Photodiode (Catching Light):__ Inside the chip is a semiconductor called a photodiode. When photons hit this diode, it converts that light energy into a tiny electrical current. The brighter the room, the stronger the current.
- __The ADC (Counting the Light):__ The sensor uses an internal Analog-to-Digital Converter (ADC) to collect this current for a specific amount of time. It then turns that measurement into a 16-bit raw digital number.
- __The Math (Lux Conversion):__ To translate this raw machine number into a true Lux value, the standard conversion factor requires us to divide the raw number by `1.2` (and by `2` in `GY302_MODE_HIGH`).

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x23` (`GY302_ADDR_DEFAULT`, alt `0x5C` via `GY302_ADDR_HIGH` if `ADDR` is HIGH).
- **Logic Voltage:** `3.3V` or `5V`
- **Signal Flow:** Ambient Light ➔ BH1750 Sensor ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_gy302.h`

This library handles the I²C communication, resolution switching, and math conversion factor.

**Usage:** `#include <kcomp_gy302.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initGY302(uint8_t address = GY302_ADDR_DEFAULT)` | **Setup:** Starts the sensor, sends a reset command, and sets the default mode to Normal.<br />▪ `address`: Optional `0x23` (`GY302_ADDR_DEFAULT`) or `0x5C` (`GY302_ADDR_HIGH`).<br />▪ Returns `true` if the sensor responded correctly. |
| `float getGY302Lux()` | **Read Lux:** Returns the current light level in Lux as a decimal. Returns `-1.0` if the reading failed. |
| `void setGY302Mode(GY302Mode mode)` | **Change Resolution/Speed:** Changes the active measurement mode of the sensor. Accepts:<br />▪ `GY302_MODE_NORMAL`: `1 Lux` precision, `~120ms` measurement time.<br />▪ `GY302_MODE_HIGH`: `0.5 Lux` precision for dark environments, `~120ms` measurement time.<br />▪ `GY302_MODE_FAST`: `4 Lux` precision, `~16ms` measurement time for quick updates. |

### 📝 Sample Program

This program initializes the GY-302 sensor and prints the ambient light level in Lux to the Serial Monitor.

```c
#include <kcomp_gy302.h>

void setup() {
  Serial.begin(115200);

  // 1. Initialize the sensor hardware using the default address
  if (initGY302()) {
    Serial.println("GY-302 System Online!");
  } else {
    Serial.println("Failed to connect to GY-302.");
  }
}

void loop() {
  // 2. Read the Light Intensity
  float lux = getGY302Lux();

  // 3. Output results
  Serial.print("Ambient Light: ");
  Serial.print(lux);
  Serial.println(" Lux");
  Serial.println("--------------------");

  // Wait 1 second before the next read
  delay(1000);
}
```

💡 **Try it out:** You can find the full sample program **GY302_ReadLux** in the K-Comp examples folder!

## Pitfalls

- **Wait for Measurement**
  When you change the resolution mode of the sensor, it needs time to complete its internal measurement cycle before the next read is valid.
  **The Fix:** The library handles this automatically when you call `setGY302Mode()`. It applies a `delay(20)` for Fast mode (which needs `~16ms`) and a `delay(180)` for Normal/High modes (which need `~120ms`). Avoid switching modes constantly in high-speed loops.
- **Address `0x23` vs. `0x5C` & Error Checking**
  If `initGY302()` fails, verify whether the breakout's `ADDR` pin is pulled HIGH (`initGY302(GY302_ADDR_HIGH)` for `0x5C`). Always check `lux >= 0` because `getGY302Lux()` returns `-1.0f` on I²C read errors.

## Lab Tasks

1. **Room Light Survey:** Run `GY302_ReadLux` at `115200` baud and record Lux levels under a desk lamp, near a window, and covered by your hand.
2. **Mode Precision vs. Speed:** Compare readings in a dimly lit corner using `GY302_MODE_HIGH` (`0.5 lx`) versus `GY302_MODE_FAST` (`4 lx`).
3. **Auto Night-Light Trigger:** Turn on an onboard LED whenever `getGY302Lux()` drops below `50.0f` Lux (ignoring `-1.0f` read errors) with hysteresis at `70.0f` Lux.
