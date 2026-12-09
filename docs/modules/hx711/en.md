---
slug: hx711
driverId: hx711
componentId: hx711
icon: "⚖️"
locale: en
title: "Digital Weight Sensor & Load Cell (HX711)"
runningHeader: "K-Comp V2 – Digital Weight Sensor & Load Cell HX711 and kcomp_hx711.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V supply, 2 digital GPIO pins (DT/DOUT & SCK, e.g. D3 & D8)"
flowDir: in
flow:
  - "Object Weight"
  - "Aluminum Beam Flexes"
  - "Strain Gauges"
  - "HX711 24-Bit ADC"
  - "MCU"
flowNote: "Wheatstone bridge micro-voltages are amplified (Gain 128) and shifted out as 24-bit digital data."
hardwarePitfalls:
  - id: hx711-hw-z-mounting
    severity: critical
    category: physics
    text: "Mount the aluminum beam with spacers in a Z-shape (arrow pointing down) so the center necks flex freely without rubbing."
  - id: hx711-hw-cell-rating
    severity: warning
    category: physics
    text: "A 1 kg load cell bends further per gram than a 5 kg load cell; always match the scale factor or calibrate with a known weight."
ideas:
  - "Digital gram scale on OLED"
  - "Smart snack / water-bottle weight tracker"
  - "Postage / backpack weight meter"
---

## Hardware & Physics

### ⚖️ What is it?

The **Digital Weight Sensor** combines an aluminum load cell bar with the **HX711** 24-bit amplifier module. It measures physical force and translates it into an accurate weight reading in grams (`g`).

### ⚡ Electrical Explanation

A microcontroller cannot measure weight directly, so the sensor converts mechanical bending into an electrical signal using three main parts:

- __The Bending Beam:__ The aluminum bar has a cutout in the center. When weight pushes down on the free end, the thin aluminum necks flex microscopically like a stiff spring.
- __The Strain Gauges:__ Four gauges are glued to the necks under the white seal. They are wired together into a *Wheatstone bridge* that produces a tiny voltage when the metal stretches.
- **The 24-Bit Amplifier (HX711):** Because the bridge signal is too small for the controller to read directly, the HX711 chip amplifies it (Gain `128`) and converts it into a 24-bit digital number.

**How it calculates weight:** First, the K-Comp reads the empty scale to save the zero point (*Tare Offset*). When you place an object on the platform, the library subtracts the Tare Offset and divides the net change by a scale factor: `Weight (g) = (Raw Reading − Tare Offset) / Scale Factor`.

### Key Hardware Facts

- **DT Pin:** Connected to a **Digital Pin** (e.g. `D3`).
- **SCK Pin:** Connected to a **Digital Pin** (e.g. `D8`).
- **Voltage:** Operates at **5V**.
- **Signal Flow:** Object Weight ➔ Aluminum Beam Flexes ➔ Strain Gauges ➔ HX711 24-Bit ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_hx711.h`

This library handles the communication, calibration, and data conversion.

**Usage:** `#include <kcomp_hx711.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initHX711(uint8_t doutPin, uint8_t sckPin)` | **Setup:** Configures the `DT` and `SCK` pins, resets the chip, and selects Channel A (Gain `128`). |
| `bool isHX711Ready()` | **Check Ready:** Returns `true` when the HX711 has finished a new measurement (`DT` pin is LOW). |
| `int32_t getHX711Raw(uint8_t samples = 1U)` | **Read Raw ADC:** Reads and averages `samples` (default `1`) before tare or scale math. |
| `void tareHX711(uint8_t samples = 10U)` | **Zero the Scale:** Measures the empty platform over `samples` readings (default `10`) and saves the zero offset. |
| `void setHX711Scale(float scaleFactor)` | **Set Calibration:** Sets the division factor that converts raw sensor steps into grams:<br />▪ `HX711_SCALE_1KG`, `HX711_SCALE_5KG`, `HX711_SCALE_10KG`, `HX711_SCALE_20KG` |
| `void calibrateHX711(float knownWeightGrams, uint8_t samples = 10U)` | **Auto-Calibrate:** Calculates the scale factor automatically using a known weight in grams on a tared scale. |
| `float getHX711Weight_g(uint8_t samples = 1U)` | **Measure Weight:** Averages `samples` readings (default `1`) and returns the net weight in grams. |

### 📝 Sample Program

This program initializes a 1 kg load cell on pins `D3` and `D8`, zeros the scale at startup, and prints the weight in grams to the Serial Monitor.

```c
#include <kcomp_hx711.h> // 1. Include the library

#define HX711_DT_PIN  3
#define HX711_SCK_PIN 8

void setup() {
  Serial.begin(115200);

  // 2. Initialize the sensor hardware on Digital Pins D3 and D8
  initHX711(HX711_DT_PIN, HX711_SCK_PIN);

  // 3. Set the calibration for the 1kg load cell
  setHX711Scale(HX711_SCALE_1KG);

  // 4. Zero the scale (keep the platform empty during startup!)
  tareHX711(10);
  Serial.println("Scale Ready!");
}

void loop() {
  // 5. Measure the weight in grams (averaged over 5 readings)
  float weight_g = getHX711Weight_g(5);

  // 6. Print the result to the Serial Monitor
  Serial.print(weight_g, 1); Serial.println(" g");

  // 7. Wait 250ms before the next reading
  delay(250);
}
```

💡 **Try it out:** You can find the full sample program **HX711_DigitalScale** in the K-Comp examples folder!

## Pitfalls

- **Wrong Weight Readings:** A `1 kg` load cell bends further per gram than a `5 kg` load cell (and the library defaults to `HX711_SCALE_5KG`).
  **The Fix:** Match `setHX711Scale()` to your cell or run `calibrateHX711(...)` with a known reference mass to calibrate your specific bar.
- **Blocking Multi-Sample Reads:** At `10 Hz` default output rate, each sample takes `~100 ms` (`getHX711Weight_g(5)` blocks `~500 ms`).
  **The Fix:** For responsive projects, check `if (isHX711Ready())` before calling `getHX711Weight_g(1)`.
- **Mechanical Z-Mounting (Off-Center Inaccuracy):** If your scale only measures accurately in the dead center, check your screws and spacers.
  **The Fix:**
  ```text
           [======= Top Weighing Plate =======]
                        ||  ||      <-- 2x M4 Screws + Spacers
           +--------------------------+
  Cable==|  O   O   ( () )   o   o  |  (Arrow Points DOWN)
           +--------------------------+
            ||  ||                  <-- 2x M4 Screws + Spacers
  [========= Bottom Base Plate ======]
  ```

## Lab Tasks

1. **Digital Kitchen Scale:** Run `HX711_DigitalScale` on `D3`/`D8`, tare the empty plate, and verify readings with coins or a phone of known mass.
2. **Two-Point Auto-Calibration:** Add a Serial command (`'t'` to tare, `'c'` to call `calibrateHX711(100.0f)`) to fine-tune your load cell without reflashing.
3. **Non-Blocking Readout:** Replace `getHX711Weight_g(5)` + `delay(250)` with `if (isHX711Ready())` and `getHX711Weight_g(1)` while blinking an LED cleanly.
