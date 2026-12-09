---
slug: neo6m_gps
driverId: neo6m_gps
componentId: gy-neo6m
icon: "🛰️"
locale: en
title: "NEO-6M GPS Module"
runningHeader: "K-Comp V2 – NEO-6M GPS Module and kcomp_neo6m_gps.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V to 5V power, UART Serial (9600 baud, NMEA 0183), ceramic patch antenna"
flowDir: in
flow:
  - "Satellites"
  - "Ceramic Antenna"
  - "GPS Chip (NEO-6M)"
  - "Serial Data (NMEA)"
  - "MCU"
flowNote: "Satellite timestamps are trilaterated by the NEO-6M and streamed continuously as NMEA sentences at 9600 baud."
hardwarePitfalls:
  - id: gps-hw-cold-start
    severity: warning
    category: physics
    text: "Cold-start satellite acquisition takes 1 to 5 minutes and requires clear sky visibility (place the ceramic antenna near a window or outdoors)."
  - id: gps-hw-uart-crossover
    severity: warning
    category: wiring
    text: "Cross UART lines: GPS TX connects to MCU RX (e.g. D6) and GPS RX connects to MCU TX (e.g. D7)."
ideas:
  - "Bike speedometer & distance tracker"
  - "Treasure-hunt / geocaching compass"
  - "Exact atomic-time digital clock"
---

## Hardware & Physics

### 🛰️ What is it?

The **NEO-6M GPS Module** is a GPS receiver that picks up radio signals from satellites orbiting the Earth. It gives you the exact __Location__ (Latitude/Longitude), __Altitude__, __Speed__, and __Time__.

### ⚡ Electrical Explanation

The module contains a tiny ceramic antenna and a high-sensitivity radio receiver.

- __Triangulation:__ It listens for timestamps sent by satellites. By calculating how long the signal took to reach the antenna (time of flight) from at least 3 satellites, it calculates your position.
- __Communication:__ It sends data to the microcontroller using **Serial Communication**. It "speaks" a language called **NMEA**, which the library translates into numbers.

### Key Hardware Facts

- **RX Pin:** The MCU receives data on e.g. Digital Pin `D6` (connected to GPS `TX`).
- **TX Pin:** The MCU sends commands on e.g. Digital Pin `D7` (connected to GPS `RX`).
- **Baud-Rate:** `9600` (default).
- **Voltage:** Operates at `3.3V` to `5V`.
- **Signal Flow:** Satellites ➔ Antenna ➔ GPS Chip ➔ Serial Data ➔ **MCU**.

## Driver & API

### 📚 `kcomp_neo6m_gps.h`

Parsing the raw text from a GPS device is difficult. This library handles reading, parsing, and math.

**Usage:** `#include <kcomp_neo6m_gps.h>`

### 📦 The Data Structure

Unlike other sensors that give you a single number (like `int`), the GPS gives you a `struct` (a package of variables). When you call `getGPSData()`, you get a `GPSData` package containing all of this:

| Field | Type | Description |
| :--- | :--- | :--- |
| `valid` | `bool` | `true` if the GPS has a "fix" (locked onto satellites). |
| `latitude` | `double` | Your N/S position (e.g., `48.2082`). |
| `longitude` | `double` | Your E/W position (e.g., `16.3738`). |
| `speedKmh` | `float` | Current speed in `km/h`. |
| `altitude` | `float` | Current height in `m`. |
| `year`, `month`, `day` | `uint16_t` / `uint8_t` | Current date (automatically adjusted for timezone). |
| `hour`, `minute`, `second` | `uint8_t` | Current time (automatically adjusted for timezone). |
| `satellites`, `hdop` | `uint8_t` / `float` | Visible satellite count and horizontal accuracy factor. |

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initGPS(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 9600UL)` | **Setup:** Starts the module and verifies one checksum-valid NMEA sentence (works indoors too!).<br />▪ `rxPin` / `txPin`: UART pins (usually `6` and `7`).<br />▪ `baudRate`: Speed (usually `9600`).<br />▪ Returns `true` if successful. |
| `bool updateGPS()` | **The Worker:** Reads incoming data from the serial port.<br />▪ **Important:** Must be called constantly in `loop()` to keep the data fresh. |
| `GPSData getGPSData()` | **Read:** Returns the `GPSData` struct described above. |
| `void setGPSTimezoneOffset(int8_t hours)` | **Config:** Sets your time zone offset (e.g., `1` for Central Europe). Call *after* `initGPS()`. |
| `void setGPSDST(bool enabled)` | **Config:** Set to `true` if summer time is active. |
| `void setGPSAutoTimezone(bool enable)` | **Config:** Enables automatic timezone estimation from GPS longitude. |
| `double getGPSDistanceMeters(double lat1, double lon1, double lat2, double lon2)` | **Math:** Calculates distance in meters between two coordinates (`lat1`/`lon1` and `lat2`/`lon2`). |
| `double getGPSCourseDeg(double lat1, double lon1, double lat2, double lon2)` | **Math:** Calculates bearing in degrees (`0–360°`) from point 1 to point 2. |
| `GPSCardinal getGPSCardinal(double courseDeg)` | **Math:** Converts a heading (`0–360`) into a direction (e.g., `CARDINAL_N`, `CARDINAL_SW`). |

### 📝 Sample Program

This program displays your location.

```c
#include <kcomp_neo6m_gps.h>

void setup() {
  Serial.begin(115200);
  if (!initGPS(6, 7, 9600)) { // 1. Init GPS on Pins 6 (RX) and 7 (TX)
                              // GPS RX connects to Pin D7 on K-Comp
                              // GPS TX connects to Pin D6 on K-Comp
    Serial.println("GPS Error: Check wiring!");
    while (1);
  }
  setGPSTimezoneOffset(1);    // 2. Configure Timezone (e.g., UTC+1 for Vienna/Berlin)
  setGPSDST(false);           // Set true in Summer
  Serial.println("Waiting for Satellite Fix (Go Outside!)...");
}

void loop() {
  // --- Step 1: Keep the GPS "Fed" ---
  // We want to print every 1 second, but we cannot sleep!
  // We loop for 1000ms, constantly calling updateGPS().
  unsigned long start = millis();
  while (millis() - start < 1000) {
    updateGPS();
  }

  // --- Step 2: Read Data ---
  GPSData gps = getGPSData();
  if (gps.valid) {
    // Print Location
    Serial.print("Lat: "); Serial.print(gps.latitude, 6);
    Serial.print(" | Lon: "); Serial.println(gps.longitude, 6);
  } else {
    Serial.print("Searching... Satellites visible: ");
    Serial.println(gps.satellites);
  }
}
```

💡 **Try it out:** You can find the full sample program **NEO6MGPS_ReadPositionAndTime** in the K-Comp examples folder!

## Pitfalls

- __The "Cold Start" (Patience!):__ After power-up the module might need `1` to `5` minutes to get its first "fix" on the position (`gps.valid == true`).
  - __The Fix:__ Go close to a window or outdoors! GPS signals cannot penetrate buildings well.
- __Blocking Code Kills GPS:__ The GPS sends data constantly at `9600` baud. If your code stops (e.g., using `delay(2000)`), the 64-byte serial buffer overflows in `~66 ms` and you will lose data.
  - __The Fix:__ Never use `delay()` in your `loop()`. Always keep calling `updateGPS()` inside a `millis()` loop, as shown in the example.
- __Configure Timezone After `initGPS()`:__ `initGPS()` resets timezone offset and DST flags to `0`/`false`, so always call `setGPSTimezoneOffset()` and `setGPSDST()` afterwards.

## Lab Tasks

1. **Indoor NMEA & Outdoor Fix:** Run `NEO6MGPS_ReadPositionAndTime` and verify `initGPS()` passes indoors, then acquire a fix near a window or outdoors.
2. **Local Clock Display:** Configure `setGPSTimezoneOffset(1)` and `setGPSDST()` and print formatted local time (`HH:MM:SS`) and date.
3. **Waypoint Compass:** Compute distance and cardinal direction to a custom destination using `getGPSDistanceMeters()`, `getGPSCourseDeg()`, and `getGPSCardinal()`.
