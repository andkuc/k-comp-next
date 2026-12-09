---
slug: pn532
driverId: pn532
componentId: pn532
icon: "💳"
locale: en
title: "PN532 NFC Controller"
runningHeader: "K-Comp V2 – PN532 NFC Controller and kcomp_pn532.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "3.3V to 5V power, I2C Bus (SDA/SCL, Address 0x24), DIP Switch 1=ON / 2=OFF, 13.56 MHz NFC"
flowDir: bi
flow:
  - "NFC Tag (Passive)"
  - "13.56 MHz Magnetic Field"
  - "PN532 Antenna & Chip"
  - "I2C Bus (0x24)"
  - "MCU"
flowNote: "The PN532 energizes passive NFC tags via a 13.56 MHz field and exchanges 16-byte slots over I2C."
hardwarePitfalls:
  - id: pn532-hw-dip-switches
    severity: critical
    category: wiring
    text: "Onboard mode DIP switches MUST be set to I2C (Switch 1 = ON, Switch 2 = OFF); otherwise the MCU cannot detect the PN532."
  - id: pn532-hw-mifare-trailers
    severity: critical
    category: api
    text: "Never write to MIFARE Classic Slot 0 (UID) or sector trailers 3, 7, 11, 15, ... — overwriting keys can permanently lock the sector."
ideas:
  - "Electronic locker / door access system"
  - "Classroom attendance scanner"
  - "NFC-triggered jukebox or game character"
---

## Hardware & Physics

### 💳 What is it?

The **PN532 Controller** is an **NFC** (__Near Field Communication__) reader and writer. It allows you to store and retrieve data—like text, numbers, or unique Serial Numbers (`UID`s)—on plastic tags or cards.

### ⚡ Electrical Explanation

The module contains a processor and a built-in copper antenna.

- __Magnetic Field:__ When powered, it emits a `13.56 MHz` magnetic field.
- __Passive Power:__ The tags have no batteries. When a tag enters the field, it harvests energy from the magnetic field, powers up its internal microchip, and responds to the module.

### Key Hardware Facts

- **Connection:** I²C Bus (`SDA`/`SCL`).
- **Default Address:** `0x24` (`PN532_I2C_ADDR`).
- **Voltage:** Operates at `3.3V` to `5V`.
- **DIP Switches:** The physical switches on the board must be set to **I²C mode**: `Switch 1 = ON (1)`, `Switch 2 = OFF (0)`.
- **Signal Flow:** NFC Tag ⇄ `13.56 MHz` Magnetic Field ⇄ PN532 Antenna & Chip ⇄ I²C ⇄ **MCU**.

## Driver & API

### 📚 `kcomp_pn532.h`

NFC communication involves complex cryptography, hardware dialects, and memory protocols. This library handles the I²C polling, reading, parsing, and formatting behind the scenes.

**Usage:** `#include <kcomp_pn532.h>`

### 📦 Tag Types & The "Slot" Architecture

Unlike sensors that give you a single number (like temperature), NFC tags contain an EEPROM. This library uses the concept of a **Slot** — an abstract container that holds exactly `16` Bytes of data. How that slot physically maps to the silicon depends on the type of tag you are holding:

- __Type A: MIFARE Classic 1K__ (`PN532_CARD_MIFARE_CLASSIC`): Contains `1024` bytes divided into locked blocks.
  - **Danger:** Do **not** write to Slot `0` (permanent UID) or Slots `3, 7, 11, 15, ...` (sector passwords — overwriting them bricks the sector!).
  - **Safe Slots:** `1, 2, 4, 5, 6, 8, 9, 10, ...`
- __Type B: NTAG / Ultralight__ (`PN532_CARD_NTAG`): Contains smaller memory (e.g., `144` bytes) laid out in `4-byte` pages. The library stitches `4` pages together to make a `16-byte` Slot.
  - **Danger:** Do **not** write to Slots `0, 1, 2, or 3` (system formatting).
  - **Safe Slots:** Begin at Slot `4`, jumping by `4` (`Slot 4, Slot 8, Slot 12, ...`) so slots do not overlap.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool initPN532(uint8_t address = PN532_I2C_ADDR)` | **Setup:** Initializes the controller at I²C address `0x24`.<br />▪ Returns `true` if successful. |
| `int8_t scanPN532Tag()` | **The Worker:** Polls the physical environment for a tag.<br />▪ Returns `PN532_OK` if found, `PN532_NO_CARD` if empty. |
| `uint8_t getPN532TagType()` | **Read:** Returns the architecture (`PN532_CARD_MIFARE_CLASSIC`, `PN532_CARD_NTAG`, or `PN532_CARD_UNKNOWN`). |
| `uint8_t getPN532UidLength()` | **Read:** Returns the byte length of the scanned tag UID (typically `4` or `7` bytes). |
| `void getPN532Uid(uint8_t* uidArray, uint8_t maxLen = 7U)` | **Read:** Copies the tag's Serial Number into `uidArray` (at least `7` bytes recommended). |
| `int8_t readPN532TagMemory(uint8_t slot, uint8_t* bufferArray)` | **Action:** Reads exactly `16` bytes from `slot` into `bufferArray` (must be at least `16` bytes long). |
| `int8_t writePN532TagMemory(uint8_t slot, const uint8_t* dataArray)` | **Action:** Burns exactly `16` bytes from `dataArray` permanently into `slot` (must be at least `16` bytes long). |
| `void setPN532MifareKey(const uint8_t* keyArray)` | **Config:** Sets a custom `6-byte` MIFARE Classic authentication key (default: `0xFF` × 6). |

### 📝 Sample Program

This program allows you to read from or write to a tag using the Serial Monitor menu.

```c
#include <kcomp_pn532.h>

#define TARGET_SLOT 4 // Safe user memory page

// Gets written to the EEPROM. MUST be at least 16 bytes.
uint8_t globalData[16] = "Hello, K-Comp!!";
// Buffer for reading a Slot. MUST be at least 16 bytes.
uint8_t dataBuffer[16];

void setup() {
  Serial.begin(115200);
  while (!Serial);

  if (!initPN532()) {
    Serial.println("PN532 Error: Check wiring or 5V power!");
    while (1);
  }
  Serial.println("\n--- MAIN MENU ---");
  Serial.println("[ r ] Read data from tag");
  Serial.println("[ w ] Write global data to tag");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    while (Serial.available() > 0) { Serial.read(); delay(2); } // Purge buffer

    if (command == 'r' || command == 'R') {
      Serial.println("\n>> READ MODE: Place tag on sensor...");
      while (scanPN532Tag() != PN532_OK) { delay(100); }
      if (readPN532TagMemory(TARGET_SLOT, dataBuffer) == PN532_OK) {
        Serial.print(">> Data in Slot 4: [ ");
        for (int i = 0; i < 16; i++) Serial.print((char)dataBuffer[i]);
        Serial.println(" ]");
      } else {
        Serial.println(">> [!] Read Failed.");
      }
      delay(2000);
    }
    else if (command == 'w' || command == 'W') {
      Serial.println("\n>> WRITE MODE: Place tag on sensor...");
      while (scanPN532Tag() != PN532_OK) { delay(100); }
      if (writePN532TagMemory(TARGET_SLOT, globalData) == PN532_OK) {
        Serial.println(">> [SUCCESS] Data burned to tag.");
      } else {
        Serial.println(">> [!] Write Failed.");
      }
      delay(2000);
    }
  }
}
```

💡 **Try it out:** You can find the full sample program **PN532_ReadWriteTag** in the K-Comp examples folder!

## Pitfalls

- __The Wrong Dialect (DIP Switches):__ If the code stops at `initPN532()`, the **MCU** cannot physically see the sensor.
  - __The Fix:__ Check the tiny switches on the module. They must be set to **I²C** (`1: ON`, `2: OFF`).
- __MIFARE Sector Trailers & NTAG Page Overlap:__ Never write MIFARE slots `0, 3, 7, 11, 15, ...` (passwords/UID) or NTAG pages `0–3`; on NTAG always step slots by `4` (`4, 8, 12, ...`).
- __Scan First & Hold Steady:__ Always wait for `scanPN532Tag() == PN532_OK` before reading or writing memory, and keep the tag still on the copper antenna until the operation completes.

## Lab Tasks

1. **Tag UID Inspector:** Scan a tag with `scanPN532Tag()` and print its type (`getPN532TagType()`) and hex UID (`getPN532UidLength()` / `getPN532Uid()`).
2. **Read & Write Slot 4:** Run `PN532_ReadWriteTag` to write a custom 16-character message to Slot `4` and verify reading it back after power cycling.
3. **UID Access Control:** Compare the scanned UID against an authorized byte array to flash the onboard LED and play an access-granted or denied tone.
