---
slug: mq_sensors
driverId: mq_sensors
componentId: mq2
componentIds:
  - mq2
  - mq3
  - mq7
  - mq135
icon: "💨"
locale: en
title: "Gas & Air Quality Sensors (MQ-2, MQ-3, MQ-135)"
runningHeader: "K-Comp V2 – Gas & Air Quality Sensors MQ-2, MQ-3, MQ-135 and kcomp_mq_sensors.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "5V (~800 mW heater per sensor), Analog Pin (e.g. A3), up to 4 channels"
flowDir: in
flow:
  - "Polluted Air"
  - "Chemical Layer"
  - "Resistance Drop"
  - "ADC"
  - "MCU"
flowNote: "Heated tin-dioxide sensing layer lowers its resistance when target gases are present."
hardwarePitfalls:
  - id: mq-hw-heater-warmup
    severity: critical
    category: physics
    text: "The internal 5V heater reaches up to 200 °C and needs at least 20 minutes to stabilize before trusting readings."
  - id: mq-hw-power-draw
    severity: warning
    category: power
    text: "Each MQ sensor draws ~800 mW (~160 mA at 5V) for heating; power multiple sensors from an adequate 5V rail."
  - id: mq-hw-fresh-air-zero
    severity: warning
    category: api
    text: "Calibrating in stale or smoky air sets 'bad air' as 0% — always calibrate in fresh outdoor air."
ideasByComponent:
  mq2:
    - "Kitchen gas-leak alarm demo"
    - "Smoke detector with buzzer & red LED"
    - "Gas level bar graph on OLED"
  mq3:
    - "Hand-sanitizer vapor tester"
    - "Mini breathalyzer demo on OLED"
    - "Chemical-lab ventilation monitor"
  mq7:
    - "Air-safety warning dashboard"
    - "Multi-sensor environmental monitor"
    - "Threshold alarm with buzzer"
  mq135:
    - "Classroom \"open the window!\" alert"
    - "Air-quality traffic light on OLED"
    - "Perfume / deodorant detector"
---

## Hardware & Physics

### 💨 What are they?

The **MQ series** are chemical sensors designed to detect __specific types of gases__ and airborne pollution. They all share the same hardware design and are grouped together in one unified library (supporting up to 4 simultaneous sensors, including MQ-2, MQ-3, MQ-7, and MQ-135).

- __MQ-2 (Smoke & Flammables):__ Detects smoke, butane, and propane. Build an alarm.
- __MQ-3 (Alcohol Vapor):__ Detects ethanol and alcohol vapors. Build a "breathalyzer".
- __MQ-135 (Air Quality):__ Detects general Volatile Organic Compounds (VOCs) and stale breath. It answers the simple question: *"Is the air fresh, or do we need to open a window?"*

### ⚡ Electrical Explanation

Inside the metal cap of an MQ sensor is a small heating element and a chemical coating. When target gases hit the hot coating, the electrical resistance of the sensor drops.

__These sensors must get HOT to work properly.__ When you first plug them in, the readings will drift until the heater reaches operating temperature (up to `200°C`).

### Key Hardware Facts

- **Connection:** Analog Pin (e.g., `A3`; up to 4 independent analog channels).
- **Voltage:** `5V` (consumes significant power `~800mW` for heating)
- **Signal Flow:** Polluted Air ➔ Chemical Layer ➔ Resistance Drop ➔ ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_mq_sensors.h`

This library handles the math required to read these sensors and converts the data into a simple, universal __0 to 100% Intensity Score__.

**Usage:** `#include <kcomp_mq_sensors.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initMQSensor(uint8_t pin, uint8_t sensorType)` | **Setup:** Prepares the pin and loads the math for the sensor (up to 4 slots).<br />▪ `pin`: Analog pin the sensor is connected to (e.g. `A3`).<br />▪ `sensorType`: Use `MQ_SENSOR_MQ2`, `MQ_SENSOR_MQ3`, `MQ_SENSOR_MQ7`, or `MQ_SENSOR_MQ135`. |
| `void setMQSensorRatio(uint8_t pin, float customRatio)` | **Optional Tuning:** Changes how easily the sensor triggers (call before calibration).<br />▪ `pin`: Analog pin the sensor is connected to (e.g., `A3`).<br />▪ `customRatio`: A low number (e.g., `2.0`) means high sensitivity; a high number (e.g., `10.0`) means low sensitivity (clamped `>= 1.01`). |
| `void calibrateMQSensor(uint8_t pin)` | **Calibration:** Averages 50 samples (`~500ms`) to define the `0%` baseline.<br />⚠️ *Must be run in clean, fresh air!*<br />▪ `pin`: Analog pin the sensor is connected to (e.g. `A3`). |
| `uint8_t getMQSensorScore(uint8_t pin)` | **Read Data:** Returns a percentage from `0%` (perfectly clean) to `100%` (heavily saturated). |
| `uint8_t getMQSensorStatus(uint8_t pin)` | **Status:** Returns a simple category perfect for warning LEDs:<br />▪ `MQ_STATUS_CLEAN` (`0–32%`)<br />▪ `MQ_STATUS_MODERATE` (`33–65%`)<br />▪ `MQ_STATUS_HIGH` (`66–100%`) |

### 📝 Sample Program

This universal program initializes the sensor, waits for a button press to calibrate it in fresh air, and prints the 0-100% score to the Serial Monitor.

```c
#include <kcomp_mq_sensors.h>
#include <kcomp_button_start.h>

// Choose your sensor type here: MQ_SENSOR_MQ2, MQ_SENSOR_MQ3, or MQ_SENSOR_MQ135
const uint8_t ACTIVE_SENSOR = MQ_SENSOR_MQ135;
#define MQ_PIN A3

void onStartClicked() {
    Serial.println("\n[!] CALIBRATION STARTED...");
    calibrateMQSensor(MQ_PIN);
    Serial.println("    Baseline Reset to 0% (Fresh Air).");
}

void setup() {
    Serial.begin(115200);
    initMQSensor(MQ_PIN, ACTIVE_SENSOR);
    initButtonStart();

    // Optional: Make the sensor more reactive
    // setMQSensorRatio(MQ_PIN, 2.5);

    // Start the calibration process when the start button was clicked
    attachButtonStartClick(onStartClicked);
    Serial.println("Press the START button in FRESH AIR to calibrate!");
}

void loop() {
    updateButtonStart();

    // Print every second
    static unsigned long lastPrint = 0;
    if (millis() - lastPrint > 1000) {
        lastPrint = millis();

        uint8_t score = getMQSensorScore(MQ_PIN);
        uint8_t status = getMQSensorStatus(MQ_PIN);

        Serial.print("Intensity Score: ");
        Serial.print(score);
        Serial.print("%  |  Status: ");

        if (status == MQ_STATUS_CLEAN) Serial.println("CLEAN");
        if (status == MQ_STATUS_MODERATE) Serial.println("MODERATE");
        if (status == MQ_STATUS_HIGH) Serial.println("HIGH WARNING");
    }
}
```

💡 **Try it out:** You can find the full sample program **MQSensor_GasLevelMonitor** in the K-Comp examples folder!

## Pitfalls

- **"The Numbers are erratic!"**
  - **The Cause:** The heater needs time to stabilize.
  - **The Fix:** Leave the sensor on for at least **20 minutes** before trusting the data.
- **"It says the air is perfect (0%) even when it is definitely not perfect!"**
  - **The Cause:** Maybe the sensor was calibrated in bad air, making "bad air" the new "zero."
  - **The Fix:** Take the board outside and calibrate the sensor in fresh air (remember `calibrateMQSensor()` pauses for `~500ms` to average 50 clean-air readings).
- **Heater Power & 10-Bit ADC Range**
  - Each MQ heater draws `~800mW` at `5V`, so avoid running several MQ sensors off a weak USB port. The internal ratio math also assumes a 10-bit (`0..1023`) ADC range.

## Lab Tasks

1. **Fresh-Air Baseline:** Let the MQ sensor warm up, press START in fresh air to run `calibrateMQSensor(MQ_PIN)`, and confirm `score` settles near `0%`.
2. **Traffic-Light Indicator:** Map `MQ_STATUS_CLEAN`, `MQ_STATUS_MODERATE`, and `MQ_STATUS_HIGH` to green, yellow, and red status outputs.
3. **Sensitivity Tuning:** Call `setMQSensorRatio(MQ_PIN, 2.5f)` before calibration and compare how quickly the score rises near a safe odor source (e.g., hand sanitizer vapor).
