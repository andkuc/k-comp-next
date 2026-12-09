---
slug: ina219
driverId: ina219
componentId: ina219
icon: "⚡"
locale: en
title: "DC Current & Power Sensor (INA219)"
runningHeader: "K-Comp V2 – Current and Power Sensor INA219 and kcomp_ina219.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V logic, I2C Bus (SDA/SCL), Default Address 0x40 (Alt 0x41/0x44/0x45), High-Side up to 32V / 3200mA"
flowDir: in
flow:
  - "Power Supply"
  - "0.1 Ω Shunt"
  - "INA219"
  - "I2C Data"
  - "MCU"
flowNote: "High-side 0.1 Ω shunt drop and VIN- bus voltage are digitized with 128x hardware averaging."
hardwarePitfalls:
  - id: ina219-hw-high-side
    severity: critical
    category: wiring
    text: "Always wire the INA219 on the High-Side ([Supply +] -> [VIN+ | INA219 | VIN-] -> [Load] -> [GND]); Low-Side wiring reads 0.00 V bus and 0.0 mW power."
  - id: ina219-hw-common-gnd
    severity: critical
    category: wiring
    text: "The monitored load power supply must share a common GND with the MCU and INA219."
ideas:
  - "Solar panel power meter"
  - "USB / battery capacity tester"
  - "Motor load & stall monitor"
---

## Hardware & Physics

### ⚡ What is it?

The **INA219** acts like a digital multimeter built directly into your circuit. It measures __voltage__, __current__, and energy consumption (__power__) at the same time over the I²C bus.

### ⚡ Electrical Explanation

A microcontroller can only measure voltage, not current. The INA219 solves this problem with two main parts:

- __Shunt resistor:__ A `0.1 Ω` resistor (labeled `R100`) sits between the `VIN+` and `VIN-` terminals. All electricity traveling to your component must flow through this resistor.
- __The Voltmeter Chip (INA219):__ The chip measures the voltage before and after the resistor to see how much electrical pressure drops across it.

**How it measures voltage, current, and power:**

- __Bus Voltage (V):__ The sensor measures the supply voltage between `VIN-` and `GND` to check how many Volts reach your consumer.
- __Current (mA):__ When electricity flows through the `0.1 Ω` resistor, it loses a tiny amount of voltage called the shunt voltage. Since the resistance is fixed at `0.1 Ω`, the chip uses Ohm's Law to calculate the current: `Current = Shunt Voltage / 0.1 Ω`.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x40` (`INA219_ADDR_DEFAULT`; jumper options `0x41`, `0x44`, `0x45`).
- **Voltage:** Operates at **5V** (logic/VCC).
- **Range:** Up to `32 V` and `3200 mA` in *Standard Mode*, or up to `16 V` and `400 mA` in *High-Precision Mode*.
- **Signal Flow:** Power Supply ➔ Current through `0.1 Ω` Shunt ➔ INA219 ➔ I²C Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ina219.h`

Calculating the register calibration, 16-bit two's complement, and I²C communication is complex, so this library does the conversion and `128x` signal smoothing for you.

**Usage:** `#include <kcomp_ina219.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initINA219(uint8_t address = INA219_ADDR_DEFAULT)` | **Setup:** Initializes the INA219 in Standard Mode (`32V / 3200mA`). Returns `true` if connected. |
| `float getINA219BusVoltage_V()` | **Measure Supply Voltage:** Reads the voltage between `VIN-` and `GND`. Returns the voltage in Volts (`V`). |
| `float getINA219ShuntVoltage_mV()` | **Measure Shunt Drop:** Reads the voltage drop across the `0.1 Ω` resistor. Returns the drop in Millivolts (`mV`). |
| `float getINA219Current_mA()` | **Measure Current:** Calculates the current flowing from `VIN+` to `VIN-`. Returns the current in Milliamps (`mA`). |
| `float getINA219Power_mW()` | **Measure Power:** Returns the consumed power in milliwatts (`mW`). |
| `void setINA219HighPrecision(bool enable)` | **Change Sensitivity:** Pass `true` for High-Precision Mode (`16V / 400 mA`) or `false` for Standard Mode (`32V / 3200 mA`). |
| `bool isINA219Overflow()` | **Check Range Limit:** Returns `true` if the measured current or power exceeds the active measurement range. |

### 📝 Sample Program

This program initializes the sensor and prints bus voltage, shunt voltage, current, and power to the Serial Monitor.

```c
#include <kcomp_ina219.h>

void setup() {
  Serial.begin(115200);
  if (!initINA219()) {
    Serial.println("Error: INA219 not found! Check I2C wiring.");
    while (1);
  }
  Serial.println("INA219 Power Monitor Online!");
}

void loop() {
  float busVoltage_V = getINA219BusVoltage_V();
  float shuntVolt_mV = getINA219ShuntVoltage_mV();
  float current_mA   = getINA219Current_mA();
  float power_mW     = getINA219Power_mW();

  Serial.print("Bus: "); Serial.print(busVoltage_V, 2);
  Serial.print(" V | Shunt: "); Serial.print(shuntVolt_mV, 2);
  Serial.print(" mV | Current: "); Serial.print(current_mA, 1);
  Serial.print(" mA | Power: "); Serial.print(power_mW, 1);
  Serial.println(" mW");
  delay(500);
}
```

💡 **Try it out:** You can find the full sample program **INA219_PowerMonitor** in the K-Comp examples folder!

## Pitfalls

- **The Low-Side Wiring Trap (`0.00 V` Bus & `0.0 mW` Power):**
  The INA219 must be wired on the High-Side (between the `5V` supply and your component). Because the chip measures the bus voltage between `VIN-` and `GND`, placing the sensor *after* your component means all `5V` are already used up by the load before reaching `VIN-`. This causes Bus Voltage to read `0.00 V` and Power to read `0.0 mW`.
  **The Fix:** Wire the INA219 on the High-Side and ensure a shared `GND` with the MCU:
  ```text
  [5V] --> [VIN+ | INA219 | VIN-] --> [Load] --> [GND]
  ```
- **Overflow in High-Precision Mode:** Calling `setINA219HighPrecision(true)` lowers the ceiling to `16 V` and `±400 mA` (and waits `70 ms` for a new `128x` average).
  **The Fix:** Poll `isINA219Overflow()` and switch back to Standard Mode (`false`) if your load spikes above `400 mA`.

## Lab Tasks

1. **Load Profiling:** Run `INA219_PowerMonitor` on an LED or DC motor and compare idle versus active current (`mA`) and power (`mW`).
2. **Auto-Ranging Monitor:** Start in High-Precision Mode (`true`) and automatically switch to Standard Mode (`false`) whenever `isINA219Overflow()` returns `true`.
3. **Energy Counter (mWh):** Integrate `getINA219Power_mW()` over elapsed seconds using `millis()` to display cumulative energy consumed in `mWh`.
