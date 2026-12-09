---
slug: as608
driverId: as608
componentId: as608
icon: "👆"
locale: en
title: "Optical Fingerprint Sensor (AS608)"
runningHeader: "K-Comp V2 – Optical Fingerprint Sensor AS608 and kcomp_as608.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V STRICT (up to ~120 mA peak), UART 57600 baud (crossed RX/TX on 3.3V Expansion Slot)"
flowDir: in
flow:
  - "LED Flash"
  - "Image Capture"
  - "DSP Math"
  - "UART Packets"
  - "MCU"
flowNote: "The onboard DSP converts the fingerprint into a 512-byte template stored in sensor flash."
hardwarePitfalls:
  - id: as608-hw-3v3-only
    severity: critical
    category: power
    text: "The AS608 silicon operates strictly at 3.3V; plugging VCC or UART pins into 5V will instantly destroy the sensor."
  - id: as608-hw-rx-tx-crossed
    severity: critical
    category: wiring
    text: "Serial communication is crossed: connect MCU RX to sensor TX and MCU TX to sensor RX on the 3.3V Expansion Slot."
  - id: as608-hw-current-draw
    severity: warning
    category: power
    text: "During LED illumination and DSP matching, the module draws up to ~120 mA peak."
ideas:
  - "Biometric treasure box or locker"
  - "Secret login unlock for PC (with CH9329)"
  - "Multi-user access alarm"
---

## Hardware & Physics

### 👆 What is it?

The **AS608** is a biometric optical scanner. It has an internal Digital Signal Processor (DSP) that analyzes a fingerprint, converts that geometry into a 512-byte mathematical model, and stores it in its own onboard flash memory.

### ⚡ Electrical Explanation

The module operates using Serial communication. When instructed, a bright LED illuminates the glass prism. The internal processor captures the image, mathematically maps the minutiae (ridge endings and bifurcations), and compares it against its internal database.

- **The Power Supply:** The raw silicon chip operates strictly at __3.3V__, meaning if you plug `VCC` into a `5V` source, the chip will instantly fry.
- **Current Draw:** When the LED flashes and the onboard processor crunches the math, the sensor pulls up to `~120 mA`.

### Key Hardware Facts

- **TX Pin:** The K-Comp sends commands to the 3.3V `RX` pin of the sensor via the 3.3V Expansion Slot (e.g. `D7`).
- **RX Pin:** The K-Comp receives data from the 3.3V `TX` pin of the sensor via the 3.3V Expansion Slot (e.g. `D6`).
- **Baud Rate:** Usually defaults to **57600** (some older units use `9600`).
- **Voltage:** Operates at **3.3V**. __Only use the 3.3V Pins!__
- **Signal Flow:** LED Flash ➔ Image Capture ➔ DSP Math ➔ Serial Connection ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as608.h`

This library is a "Bare-Metal Flat C" parser. It manually calculates and unpacks the raw hexadecimal packets traveling across the wire.

**Usage:** `#include <kcomp_as608.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initAS608(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 57600UL)` | **Setup:** Initializes the Fingerprint Reader.<br />▪ `rxPin` / `txPin`: Crossed UART pins (e.g. Pin `6` and Pin `7`).<br />▪ `baudRate`: Speed (default `57600UL`). Returns `true` if successful. |
| `bool isAS608Connected()` | **Check:** Verifies whether the sensor still responds to its handshake password. |
| `int16_t scanAS608Fingerprint()` | **Scan:** Triggers the reader. Returns the matched User ID (`0–199`, commonly `0–127`), or negative `AS608_*` error codes if no match is found. |
| `int8_t enrollAS608Fingerprint(uint8_t targetId)` | **Enroll:** Blocking function (up to `15 s` per step). Prompts the user to place their finger twice to create a robust mathematical model, saving it to slot `targetId`. |
| `int16_t getAS608FingerprintCount()` | Queries the sensor to see exactly how many fingerprints are currently stored in memory (or `-1` on error). |
| `bool isAS608SlotOccupied(uint16_t id)` | Checks if a specific ID slot is already taken before you accidentally overwrite it. |
| `int8_t deleteAS608Fingerprint(uint16_t id)` | Deletes a single fingerprint ID from the memory. |
| `bool clearAS608Fingerprints()` | Performs a factory reset, instantly wiping all stored fingerprints. |
| `void setAS608Led(uint8_t mode, uint8_t color, uint8_t speed, uint8_t cycles)` | **Hardware:** Controls the LED ring (on R503 variants). Modes include `AS608_LED_BREATHING`, `AS608_LED_FLASHING`, `AS608_LED_ALWAYS_ON`. Colors include `AS608_LED_RED`, `AS608_LED_BLUE`, `AS608_LED_PURPLE`. |
| `bool getAS608Template(uint16_t id, uint8_t* buffer)` | **Backup:** Downloads the raw 512-byte fingerprint template for slot `id` into `buffer` (must be at least `512` bytes). |

### 📝 Sample Program

This program turns the Serial Monitor into an interactive command console, allowing students to manage the database and scan fingers.

```c
#include <kcomp_as608.h>

#define RX_PIN 6   // Connect to Sensor TX
#define TX_PIN 7   // Connect to Sensor RX
#define BAUD 57600 // Change to 9600 if it fails to connect!

void setup() {
  Serial.begin(115200);
  while (!Serial);

  Serial.println("Connecting to Sensor...");
  if (initAS608(RX_PIN, TX_PIN, BAUD)) {
    Serial.println("[SUCCESS] Sensor Ready!");
  } else {
    Serial.println("[ERROR] Sensor not found. Check RX/TX crossover.");
    while (1); // Halt
  }
}

void loop() {
  Serial.println("\n--- MAIN MENU ---");
  Serial.println("1: Scan Finger");
  Serial.println("2: Enroll New User");
  Serial.println("3: Check Capacity");
  Serial.println("Type your choice and press Enter:");

  // Wait for user input
  while (!Serial.available());
  int choice = Serial.parseInt();

  // Clean up the 'Enter' key press from the buffer
  delay(10);
  while (Serial.available()) Serial.read();

  if (choice == 1) {
    Serial.println("\n[SCAN MODE] Place finger on glass...");
    int16_t id = -1;
    while (id == -1) { id = scanAS608Fingerprint(); } // Wait for scan
    if (id >= 0) {
      Serial.print("ACCESS GRANTED! ID: ");
      Serial.println(id);
    } else {
      Serial.println("ACCESS DENIED.");
    }
  } else if (choice == 2) {
    Serial.println("\n[ENROLL MODE] Enter a User ID (1-127):");
    while (!Serial.available());
    int target = Serial.parseInt();
    if (enrollAS608Fingerprint(target) == AS608_OK) {
      Serial.println("Successfully Enrolled!");
    } else {
      Serial.println("Enrollment Failed.");
    }
  } else if (choice == 3) {
    Serial.print("\nTotal Users Stored: ");
    Serial.println(getAS608FingerprintCount());
  }

  delay(2000); // Give user time to read output before showing menu again
}
```

💡 **Try it out:** You can find the full sample program **AS608_ScanFingerprint** in the K-Comp examples folder!

## Pitfalls

- **"Sensor not found!"**
  Serial communication is crossed. The K-Comp's `RX` must connect to the sensor's `TX` and vice versa. Only connect to `3.3V`! If `57600` fails to connect, try `9600` baud.
- **Can I download the actual picture of the fingerprint?**
  An 8-bit grayscale image is `~36 KB`. K-Comp only has `2 KB` of RAM. It will instantly crash.
  **The Fix:** You cannot use standard variables for this. You must write a dedicated pass-through sketch that immediately forwards incoming serial bytes directly to the PC without storing them—and even `getAS608Template()` needs a `512`-byte buffer (a quarter of AVR SRAM).
- **Blocking Enrollment & SoftwareSerial**
  `enrollAS608Fingerprint()` waits up to `15 s` for each step (first press, lift, second press), pausing `loop()` while running. Keep it out of time-critical control loops.

## Lab Tasks

1. **Enroll & Verify:** Wire the AS608 to the `3.3V` slot (`RX=6`, `TX=7`), enroll your thumb into slot `1`, and confirm `scanAS608Fingerprint()` returns `1`.
2. **Slot Guard:** Before calling `enrollAS608Fingerprint(target)`, call `isAS608SlotOccupied(target)` to prevent accidentally overwriting an existing user.
3. **Database Cleanup:** Print `getAS608FingerprintCount()`, delete a test slot with `deleteAS608Fingerprint()`, and verify the count drops by `1`.
