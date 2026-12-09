---
slug: distance
driverId: distance
componentId: onboard_distance
icon: "📏"
locale: en
title: "Distance Sensor (HC-SR04)"
runningHeader: "K-Comp V2 – Distance Sensor and kcomp_distance.h"
pitfallsHeading: "⚠️ Pitfall: \"Ghost Echoes\""
electrical: "5V Ultrasonic Time-of-Flight transceiver (TRIG D11, ECHO D10, 25 ms echo timeout, range 2–400 cm)"
flowDir: bi
flow:
  - "Target Object"
  - "Ultrasonic Wave (40 kHz)"
  - "HC-SR04 (Trig / Echo)"
  - "MCU"
flowNote: "MCU sends a 10 µs trigger pulse on D11 and measures the returning HIGH echo width on D10 (343 m/s round-trip)."
hardwarePitfalls:
  - id: distance-hw-ghost-echo
    severity: warning
    category: physics
    text: "Sound lingers in the room — always wait at least 50–60 ms between pings so old echoes fade out."
  - id: distance-hw-soft-angled
    severity: tip
    category: physics
    text: "Soft fabric absorbs ultrasound and angled surfaces reflect echoes away from the receiver."
ideas:
  - "Parking aid"
  - "Water tank level"
  - "Obstacle-avoiding robot"
---

## Hardware & Physics

### 📏 What is it?

The **Ultrasonic Sensor** (model **HC-SR04**) emits a sound pulse that is too high for humans to hear (ultrasound) and listens for the echo.

### ⚡ Electrical Explanation

The sensor has two main parts that look like eyes:

- **Transmitter (`Trig`):** Acts like a speaker. It sends a short burst of ultrasonic sound.
- **Receiver (`Echo`):** It registers the sound bouncing back.
- **How it measures distance:** K-Comp measures the **Time of Flight** — how long it takes for the sound to travel to the object and return. Since we know the speed of sound in air (approx. `343 m/s`), we can calculate the distance: **Distance = (Time × Speed of Sound) / 2**.

### Key Hardware Facts:

- **Trigger Pin:** Connected to **Digital Pin `D11`**.
- **Echo Pin:** Connected to **Digital Pin `D10`**.
- **Range:** It works best between **`2 cm`** and **`400 cm`** (`20 mm` to `4000 mm`).
- **Signal Flow:** **MCU ➔ Sensor sends sound ➔ Sound hits object ➔ Echo returns ➔ Sensor signals MCU**

## Driver & API

### 📚 `kcomp_distance.h`

Handling the microsecond timing manually is tricky, so we use a library to do the math for us.

**Usage:** `#include <kcomp_distance.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initDistanceSensor()` | **Setup:** Configures the Trigger pin (`D11`) as Output and Echo pin (`D10`) as Input. This must be called once inside **`setup()`**. |
| `int16_t getDistanceMM()` | **Measure:** Triggers a `10 µs` pulse, waits up to `25 ms` for the echo, and calculates the distance.<br />▪ **Returns:** The distance to the object in millimeters (`mm`) as an integer, or `-1` if no echo returned in time. |

### 📝 Sample Program

This program measures the distance and prints it to the Serial Monitor in millimeters.

```c
#include <kcomp_distance.h> // 1. Include the library

void setup() {
  Serial.begin(115200);
  initDistanceSensor();   // 2. Initialize the sensor hardware
  Serial.println("Sensor Ready!");
}

void loop() {
  // 3. Get the distance in millimeters (-1 if out of range)
  int16_t distMM = getDistanceMM();

  // 4. Print the result
  if (distMM >= 0) {
    Serial.print("Object is ");
    Serial.print(distMM);
    Serial.println(" mm away.");
  } else {
    Serial.println("Out of range (no echo).");
  }

  // 5. Wait a bit (important for sound waves to clear!)
  delay(500);
}
```

💡 **Try it out:** You can find the full sample program **Distance_MeasureMM** in the K-Comp examples folder!

## Pitfalls

Ultrasonic sensors are not perfect.

- **Soft Objects:** Fabric or fur might absorb the sound, returning no echo (`-1`).
- **Angled Surfaces:** If the object is at a steep angle, the sound might bounce *away* from the sensor instead of back to it.
- **Delays:** Sound is slow! If you try to measure 1000 times a second, the old echoes might confuse the new measurement. Always wait at least `50–60 ms` between readings.
- **Timeout (`-1`) & Blocking:** `getDistanceMM()` waits up to `25 ms` for an echo and returns `-1` if nothing is in range — always check `distMM >= 0` before using the value!

## Lab Tasks

1. **Ruler Calibration:** Place a flat notebook at `100 mm`, `250 mm`, and `500 mm` and compare `getDistanceMM()` against a real ruler.
2. **Parking Sensor:** Combine `kcomp_distance.h` with `kcomp_buzzer.h` so beeps get faster as an object approaches below `300 mm` (ignoring `-1`).
3. **Surface Material Test:** Compare readings against cardboard, a tilted book (`45°`), and a jacket to observe absorption and deflection.
