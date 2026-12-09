---
slug: buzzer
driverId: buzzer
componentId: onboard_buzzer
icon: "🔊"
locale: en
title: "Passive Buzzer"
runningHeader: "K-Comp V2 – Buzzer and kcomp_buzzer.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting"
electrical: "Passive piezo buzzer driven by NPN transistor T1_Z with flyback diode (D9, DIP S1-6 ON, AVR Timer2)"
flowDir: out
flow:
  - "MCU"
  - "Transistor (T1_Z)"
  - "Passive Buzzer"
  - "Sound Waves"
flowNote: "NPN transistor T1_Z amplifies the D9 square-wave signal because the buzzer draws more current than an MCU pin can supply directly."
hardwarePitfalls:
  - id: buzzer-hw-dip-s1-6
    severity: critical
    category: wiring
    text: "DIP switch S1-6 must be switched ON to connect the passive buzzer transistor stage (T1_Z) to D9."
  - id: buzzer-hw-timer2-pwm
    severity: critical
    category: timing
    text: "AVR tone() uses Timer2, which disables analogWrite() PWM on pins D3 and D11 while the buzzer library is active."
ideas:
  - "Alarm siren"
  - "Parking distance beep"
  - "Retro game melody"
---

## Hardware & Physics

### 🔊 What is it?

The **Passive Buzzer** is a small sound-making component. It acts like a tiny speaker. You can control the **pitch** (frequency) to play different musical notes.

### ⚡ Electrical Explanation

Inside the housing is a **Piezoelectric element**. When you apply electricity to it, it deforms slightly.

- If you turn the electricity ON and OFF very fast, the element vibrates.
- These vibrations push air, creating sound waves.
- **Frequency:** The faster you switch ON/OFF, the higher the pitch (e.g., `440Hz` = Note `A4`).

### Key Hardware Facts:

- **Connection:** The buzzer is connected to **Digital Pin `D9`** (requires **DIP switch `S1-6` = ON**).
- **Signal Flow:** **MCU (`Pin D9`) ➔ Transistor (`T1_Z` Amplifier) ➔ Buzzer ➔ 0V**
- *(Note: The schematic uses an NPN transistor (`T1_Z`) with flyback diode because the buzzer needs more current than the microcontroller pin can provide directly.)*

## Driver & API

### 📚 `kcomp_buzzer.h`

This library makes it easy to play single notes or melodies. **Usage:** `#include <kcomp_buzzer.h>`.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initBuzzer()` | **Setup:** Configures Pin `D9`. Must be called in **`setup()`**. |
| `void playBuzzerTone(uint16_t frequency)` | **Manual Tone:** Starts playing a tone at `frequency` (Hz) and keeps playing it forever until you turn it off (`NOTE_REST` / `0` silences it). |
| `void stopBuzzer()` | **Silence:** Stops any currently playing tone or melody immediately. |
| `void playBuzzerBeep(uint16_t frequency, uint16_t durationMs)` | **Timed Beep:** Plays a tone for `durationMs` milliseconds in the background and returns immediately. |
| `void playBuzzerBeepBlocking(uint16_t frequency, uint16_t durationMs)` | **Timed Beep (Wait):** Plays a tone for `durationMs` milliseconds and waits until it finishes. |
| `void playBuzzerMelodyBlocking(const uint16_t* notes, const uint16_t* durations, uint8_t length)` | **Play Song (Wait):** Plays a full melody (`notes` in Hz, `durations` as note divisors like `4` = quarter, `8` = eighth). The processor freezes until the song is done. |
| `void playBuzzerMelody(const uint16_t* notes, const uint16_t* durations, uint8_t length)` | **Play Song (Background):** Plays a melody while your other code keeps running. *(Requires `updateBuzzer()` in `loop()` and global/static arrays.)* |
| `void updateBuzzer()` | **The Manager:** Checks if it's time to play the next note. **Must be called continuously in `loop()` when using non-blocking melodies.** |
| `bool isBuzzerPlaying()` | **Status:** Returns `true` while a continuous tone, non-blocking beep, or melody is active. |

### 🎵 Musical Notes

The library includes a full list of standard musical notes — e.g., `NOTE_C4` (Middle C), `NOTE_A4` (`440 Hz`), `NOTE_FS5` (F# High), and `NOTE_REST` (`0` = silence). See `kcomp_buzzer.h` for the complete table!

### 📝 Sample Program

This program demonstrates a manual tone, a non-blocking beep, and a background melody.

```c
#include <kcomp_buzzer.h>

// --- Global Variables (Melody Data) ---
// We must define these outside setup/loop so they aren't deleted!
uint16_t melody[] = { NOTE_C4, NOTE_E4, NOTE_G4, NOTE_C5 };
uint16_t durations[] = { 8, 8, 8, 4 }; // 8=eighth note, 4=quarter note

void setup() {
  Serial.begin(115200);
  initBuzzer(); // Initialize Hardware (make sure DIP S1-6 is ON!)

  // --- Demo 1: Manual Blocking Tone ---
  Serial.println("Test 1: Manual Beep (1 second)");
  playBuzzerTone(NOTE_A4); // Turn sound ON (440Hz)
  delay(1000);             // Wait 1s (Processor is blocked)
  stopBuzzer();            // Turn sound OFF manually
  delay(500);

  // --- Demo 2: Non-Blocking Sound Effect ---
  Serial.println("Test 2: Coin Sound (Non-Blocking)");
  // Play a high pitch for 200ms. Code continues IMMEDIATELY.
  playBuzzerBeep(NOTE_E6, 200);
  delay(1000); // We wait just so you can hear it clearly

  // --- Demo 3: Background Melody ---
  Serial.println("Test 3: Playing Melody in Background...");
  // Start the global melody (4 notes long)
  playBuzzerMelody(melody, durations, 4);
}

void loop() {
  // --- Essential: Keep the Music Playing ---
  // This function checks the clock and advances the melody if needed.
  updateBuzzer();

  // You can do other work here (like checking buttons or sensors)
  // and the music will keep playing automatically!
  delay(10);
}
```

💡 **Try it out:** You can find the full sample program **Buzzer_TonesAndMelody** in the K-Comp examples folder!

## Pitfalls

- __DIP Switch `S1-6`:__ Make sure **DIP `S1-6` = ON**, otherwise pin `D9` is disconnected from the buzzer driver transistor (`T1_Z`) and you will hear nothing.
- __Timer2 & PWM on `D3` / `D11`:__ On the ATmega328P, `tone()` claims **Timer2** exclusively. This disables `analogWrite()` PWM on pins **`D3`** and **`D11`** and conflicts with other Timer2 libraries.
- __Global Melody Arrays:__ `playBuzzerMelody()` keeps a pointer to your `notes` and `durations` arrays without copying them. Always declare them **globally** or `static` — local arrays inside a function vanish as soon as the function returns!
- __Blocking vs. Background:__ `playBuzzerBeepBlocking()` and `playBuzzerMelodyBlocking()` freeze the **MCU** until finished. Use `playBuzzerMelody()` + `updateBuzzer()` whenever buttons or games must stay responsive.

## Lab Tasks

1. **Coin & Alarm SFX:** Trigger two distinct non-blocking sound effects with the START and SELECT buttons while keeping `updateBuzzer()` responsive.
2. **Custom Jingle:** Compose an 8-note melody with `NOTE_REST` pauses in global arrays and replay it automatically whenever `isBuzzerPlaying()` turns `false`.
3. **Potentiometer Synthesizer:** Map `getPotentiometerRaw()` to `200..2000 Hz` and drive `playBuzzerTone()` continuously, silencing when the knob is at `0%`.
