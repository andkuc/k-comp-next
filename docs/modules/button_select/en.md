---
slug: button_select
driverId: button_select
componentId: onboard_select
icon: "🔘"
locale: en
title: "Select & Start Buttons"
runningHeader: "K-Comp V2 – Buttons and kcomp_button_select.h / kcomp_button_start.h"
pitfallsHeading: "⚠️ Pitfall: \"Bouncing\""
electrical: "Active HIGH tactile switch with external 10kΩ pull-down & 220Ω series resistor (D4, DIP S1-5 ON)"
flowDir: in
flow:
  - "5V"
  - "Switch"
  - "10kΩ Pull-down & 220Ω"
  - "MCU"
flowNote: "External 10 kΩ pull-down keeps the idle input firmly at 0 V (LOW); pressing connects +5 V (HIGH)."
hardwarePitfalls:
  - id: button-select-hw-bounce
    severity: warning
    category: physics
    text: "When pressing a button, contacts vibrate — a single press might look like 10 clicks unless debounced."
  - id: button-select-hw-pulldown
    severity: critical
    category: wiring
    text: "External 10 kΩ pull-down keeps the Active-HIGH input firmly at 0 V (LOW) when released."
ideas:
  - "Mode selector"
  - "Reaction game"
  - "Emergency stop"
---

## Hardware & Physics

### 🔘 What are they?

The **SELECT (`S3_B`)** and **START (`S2_B`)** buttons are simple tactile switches. They are __Digital Inputs__.

[(Note: These two buttons work exactly the same way. In this documentation, we focus on the **Select Button**, but everything applies to the **Start Button** too - just replace the word 'select' with 'start' in your code!)]{.note-accent}

### ⚡ Electrical Explanation

Buttons seem simple, but electrically they need help to be reliable. On the K-Comp, these buttons are wired as **`Active HIGH`** (with an external `10kΩ` pull-down resistor and `220Ω` series resistor).

1. **Idle (Not Pressed):** The button is open. The **MCU** reads **`0V` (`LOW`)**.
2. **Pressed:** The switch closes. The **MCU** reads **`5V` (`HIGH`)**.

### Key Hardware Facts:

- **Select Connection:** Wired to **Digital Pin `D4`** (requires **DIP switch `S1-5` = ON**).
- **Signal Flow:** **5V ➔ Switch ➔ 10kΩ Pull-down & 220Ω Resistor ➔ MCU**

## Driver & API

### 📚 `kcomp_button_select.h` [(for the Start button, use `kcomp_button_start.h`)]{.note-accent}

#### Method A: "Polling" (The Simple Check)

This is the easiest way. You simply ask the K-Comp: *'Is the button pressed right now?'*

- **Best for:** checking if a button is held down (like an accelerator pedal).
- **Downside:** It might miss fast clicks or count one click as many (bouncing).

#### Method B: "Event-Driven" (The Advanced Manager)

Instead of checking constantly, you say: __*'Here is a function. Run it ONLY when you detect a click.'*__

- **Best for:** Menu navigation, shooting, or toggles.

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `void initButtonSelect()` | **Setup:** Configures Pin `D4`. Call once in **`setup()`**. |
| `bool isButtonSelectPressed()` | **Polling Method:** Returns `true` if the button is currently held down, `false` otherwise. |
| `void updateButtonSelect()` | **The Manager:** Checks hardware, filters noise (`25ms`), and triggers events. **Must be called continuously in `loop()` (every `<= 20ms`) for Method B to work.** |
| `void attachButtonSelectClick(ButtonCallback callback)` | **Event Setup:** Registers `callback` to run on a Single Click. |
| `void attachButtonSelectDoubleClick(ButtonCallback callback)` | **Event Setup:** Registers `callback` to run on a Double Click (`200ms` window). |
| `void attachButtonSelectLongPressed(ButtonCallback callback)` | **Event Setup:** Registers `callback` to run when the button is held down (`>= 600ms`). |
| `void attachButtonSelectLongReleased(ButtonCallback callback)` | **Event Setup:** Registers `callback` to run when a long press is released. |

### 🚀 Implementation Guide: Using Events

Method B (Events) requires 3 steps. Then your code can react to inputs without freezing.

- __Step 1 (Define the Action):__ Create a `void` function that contains the code you want to run.
  ```c
  void myJumpAction() { Serial.println("JUMP!"); }
  ```
- __Step 2 (Attach the Action):__ In `setup()`, tell the button manager to use your function.
  ```c
  void setup() {
    initButtonSelect();
    // Connect the "myJumpAction" function to the Click event
    attachButtonSelectClick(myJumpAction);
  }
  ```
- __Step 3 (Run the Manager):__ In `loop()`, keep the manager running so it can watch the hardware. __Make sure that `updateButtonSelect()` is called at least every `20ms` (no long `delay()`).__
  ```c
  void loop() { updateButtonSelect(); }
  ```

### 📝 Sample Program

This program demonstrates the Event-Driven approach. It handles Single Clicks.

```c
#include <kcomp_button_select.h>

// --- Step 1: Define Your Action Functions ---
void onSingleClick() { Serial.println("Action: Single Click!"); }

void setup() {
  Serial.begin(115200);
  initButtonSelect(); // Initialize Hardware (make sure DIP S1-5 is ON!)

  // --- Step 2: Attach Functions to Events ---
  // Note: Write the function name WITHOUT "()" brackets here!
  attachButtonSelectClick(onSingleClick);

  Serial.println("System Ready. Click the button!");
}

void loop() {
  // --- Step 3: Run the Manager ---
  // You must call this frequently (at least every 20ms)!
  updateButtonSelect();

  // You can do other work here, and the button will still respond.
  delay(10);
}
```

💡 **Try it out:** You can find the full sample programs **ButtonSelect_Polling**, **ButtonSelect_EventCallbacks**, **ButtonStart_Polling**, and **ButtonStart_EventCallbacks** in the K-Comp examples folder!

## Pitfalls

When pressing a button, contacts vibrate. A single press might look like 10 clicks to the **MCU**.

- **Method A (Polling)** sees all the noise — **Method B (Events)** filters it ("Debouncing", `25ms`).
- **DIP Switch `S1-5` & `delay()`:** Make sure DIP `S1-5` is ON, avoid `delay()` longer than `20ms` in `loop()`, and write callback names *without* `()`.

## Lab Tasks

1. **Gesture Console:** Attach Click, DoubleClick, LongPressed, and LongReleased callbacks on SELECT and verify each event over Serial.
2. **Menu Selector:** Cycle menu items `0..3` on Click, go back on DoubleClick, and confirm with a LongPress without blocking `delay()`.
3. **Dual-Button Control:** Combine `kcomp_button_select.h` (D4, DIP `S1-5`) and `kcomp_button_start.h` (D3, DIP `S1-4`) in one non-blocking loop.
