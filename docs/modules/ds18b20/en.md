---
slug: ds18b20
driverId: ds18b20
componentId: ds18b20
locale: en
title: "DS18B20 Waterproof 1-Wire Temperature Sensor"
subtitle: "Digital single-wire temperature probe with 12-bit resolution and CRC-8 integrity"
electrical: "3.0 V–5.5 V supply, single open-drain 1-Wire data pin (DQ) with mandatory external 4.7 kΩ pull-up resistor to VCC"
flowDir: in
flow:
  - "Ambient medium"
  - "Stainless probe tip"
  - "Silicon sensor & 12-bit ADC"
  - "1-Wire bus (4.7 kΩ pull-up)"
  - "MCU"
flowNote: "Open-drain bidirectional single-wire signaling requires an external 4.7 kΩ pull-up resistor."
hardwarePitfalls:
  - id: ds18b20-hw-pullup
    severity: critical
    category: wiring
    text: "A 4.7 kΩ pull-up resistor between DQ and VCC is mandatory; without it the open-drain line floats and communication fails."
  - id: ds18b20-hw-heat-shrink
    severity: warning
    category: physics
    text: "Only the stainless-steel sleeve is rated for immersion in hot liquids; submerging the black heat-shrink tubing melts the adhesive."
---

## Hardware & Physics

The **DS18B20** is a precision digital thermometer sealed inside a stainless-steel probe for measuring liquids, soil, or outdoor air from **-55 °C to +125 °C** (±0.5 °C accuracy across -10 °C to +85 °C). Inside the capsule, a bandgap silicon sensor and an integrated 12-bit ADC convert temperature directly into a signed digital word (0.0625 °C per LSB), eliminating analog cable loss.

Communication uses the **1-Wire** protocol over a single bidirectional open-drain data wire (`DQ`). Both the **MCU** and the sensor pull the line LOW to transmit bits, while an **external 4.7 kΩ pull-up resistor** returns the wire to HIGH between pulses.

### Wiring & Electrical Facts

| Wire Color | Signal | Connection |
| :--- | :--- | :--- |
| Black | `GND` | Ground (0 V) |
| Red | `VCC` | 5 V (or 3.3 V on 3.3 V MCUs) |
| Yellow | `DQ` (Data) | Any digital GPIO pin (e.g. `D12`) + **4.7 kΩ resistor to VCC** |

- **Conversion time (12-bit):** ~750 ms per measurement.
- **Integrity:** Every 9-byte scratchpad read includes a hardware-generated **CRC-8** checksum byte.

## Driver & API

Include `#include <kcomp_ds18b20.h>`. The driver implements the 1-Wire reset, microsecond bit-banging slots, and Dallas CRC-8 internally without any external library dependency. Conversions run **non-blocking** via a two-step request/poll workflow.

### Public Struct & Functions

| Symbol | Phase | Behavior |
| :--- | :--- | :--- |
| `struct DS18B20Data` | Type | Fields: `bool isValid` (true when 750 ms elapsed and CRC-8 passed) and `float temperatureC` (`°C`) |
| `bool initDS18B20(uint8_t pin)` | `init` | Configures `pin` and checks for a 1-Wire presence pulse (~1 ms); returns `false` if missing |
| `void requestDS18B20()` | `act` | Sends `SKIP_ROM (0xCC)` + `CONVERT_T (0x44)` to start a 750 ms conversion (~2.1 ms bus time) |
| `DS18B20Data getDS18B20Data()` | `read` | Returns immediately with `isValid = false` before 750 ms; once ready, reads 9 bytes + CRC-8 (~6.9 ms) |

### Minimal Non-Blocking Example

```c
#include <kcomp_ds18b20.h>

#define DS18B20_PIN 12

void setup() {
  Serial.begin(115200);
  if (!initDS18B20(DS18B20_PIN)) {
    Serial.println("DS18B20 not found! Check 4.7k pull-up resistor.");
    while (1) { delay(100); }
  }
  requestDS18B20();
}

void loop() {
  DS18B20Data reading = getDS18B20Data();
  if (reading.isValid) {
    Serial.print("Temperature: ");
    Serial.print(reading.temperatureC);
    Serial.println(" C");
    requestDS18B20();
  }
}
```

## Pitfalls

- **Missing 4.7 kΩ pull-up resistor:** Without an external pull-up between `DQ` and `VCC`, `initDS18B20()` always returns `false`. Internal MCU pull-ups (~30–50 kΩ) are too weak for 1-Wire rise times.
- **Single sensor only (`SKIP_ROM`):** The driver uses a single static pin variable and sends `0xCC (SKIP_ROM)`. Connecting two DS18B20 probes to the same line corrupts the bus.
- **One-shot `isValid` flag:** After 750 ms, `getDS18B20Data()` returns `isValid = true` once and clears its internal busy flag. Always call `requestDS18B20()` again to start the next sample.
- **Brief interrupt masking:** Each 1-Wire bit slot guards timing with `noInterrupts()` (up to 70 µs per slot, ~6.9 ms total on scratchpad read), which can cause minor jitter on concurrent software-timed servos.

## Lab Tasks

1. **Task 1 — Non-Blocking Thermometer (Basic):** Wire the DS18B20 on `D12` with a 4.7 kΩ pull-up resistor, run the request/poll loop, and prove the main loop stays responsive by blinking an LED every 100 ms using `millis()` while measuring.
2. **Task 2 — Min/Max Temperature Logger (Intermediate):** Track the lowest and highest valid temperatures seen since startup and print `current / min / max` whenever `reading.isValid` becomes `true`.
3. **Task 3 — Fault & Pull-Up Diagnostics (Troubleshooting):** Temporarily unplug the 4.7 kΩ resistor and observe `initDS18B20()` returning `false`. Add runtime fault detection that reports a sensor disconnect if `requestDS18B20()` fails to produce a valid CRC reading within 1500 ms.
