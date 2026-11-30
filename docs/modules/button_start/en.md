---
slug: button_start
driverId: button_start
componentId: onboard_start
locale: en
title: "Onboard START Tactile Button"
subtitle: "Active-HIGH tactile switch with external pull-down, software debounce, and gesture callbacks"
electrical: "5 V active-HIGH tactile switch with 10 kΩ external pull-down resistor and 220 Ω series protection resistor"
flowDir: in
flow:
  - "5 V supply"
  - "Tactile switch"
  - "220 Ω series & 10 kΩ pull-down"
  - "Digital input"
  - "MCU"
flowNote: "External 10 kΩ pull-down keeps the idle input firmly at 0 V (LOW); pressing connects +5 V (HIGH)."
hardwarePitfalls:
  - id: button-hw-bounce
    severity: warning
    category: physics
    text: "Mechanical switch contacts vibrate for 5–20 ms on each press and release, creating multiple false edges unless debounced."
  - id: button-hw-pulldown
    severity: critical
    category: wiring
    text: "An active-HIGH button requires a pull-down resistor to GND so the input never floats when released."
---

## Hardware & Physics

A **tactile pushbutton** is a momentary single-pole switch that closes an electrical contact only while held down. Because a disconnected digital input would pick up ambient electromagnetic noise (floating state), this circuit uses an **active-HIGH topology with an external 10 kΩ pull-down resistor** to GND and a **220 Ω series protection resistor** in the signal path to the **MCU**.

- **Released (idle):** Switch open — the 10 kΩ pull-down holds the signal at **0 V (`LOW`)**.
- **Pressed:** Switch closed — the signal rises to **5 V (`HIGH`)**.

### Mechanical Contact Bounce

When metal contacts snap together, they physically bounce open and closed several times within **5–20 ms**. A fast digital input can read a single human press as 5–15 transitions unless filtered in hardware or software.

| State | Electrical Level | Logical Value |
| :--- | :--- | :--- |
| Idle (released) | 0 V via 10 kΩ pull-down | `LOW` (`false`) |
| Pressed | 5 V via 220 Ω series resistor | `HIGH` (`true`) |

## Driver & API

Include `#include <kcomp_button_start.h>` (which also includes shared timing constants and `ButtonCallback` from `kcomp_button.h`). On the K-Comp V2 board, the START button connects to **`D3`** (`BUTTON_START_PIN`) when **DIP switch S1-4 is ON**.

The driver supports two operating styles:
1. **Direct polling (`isButtonStartPressed()`):** Immediate raw state, useful for hold-to-act controls.
2. **Non-blocking gesture callbacks (`updateButtonStart()`):** 25 ms software debounce (`BUTTON_DEBOUNCE_MS`), 200 ms double-click window (`BUTTON_CLICK_MS`), and 600 ms long-press threshold (`BUTTON_LONG_PRESS_MS`). **Call `updateButtonStart()` at least every 20 ms (≥ 50 Hz) in `loop()`.**

### Public Symbols & Functions

| Symbol | Phase | Behavior |
| :--- | :--- | :--- |
| `BUTTON_START_PIN` | Macro | Fixed pin `3` (`D3`, DIP S1-4 ON) |
| `typedef void (*ButtonCallback)(void)` | Type | Callback function pointer signature (from `kcomp_button.h`) |
| `void initButtonStart()` | `init` | Configures `D3` as `INPUT` and resets debounce & gesture FSM |
| `bool isButtonStartPressed()` | `read` | Returns immediate raw contact state (`true` while `HIGH`, no debounce) |
| `void updateButtonStart()` | `update` | Advances 25 ms debouncer and gesture FSM; call every ≤ 20 ms |
| `void attachButtonStartClick(ButtonCallback callback)` | `callback` | Registers single-click handler (pass `NULL` to detach) |
| `void attachButtonStartDoubleClick(ButtonCallback callback)` | `callback` | Registers double-click handler (within 200 ms) |
| `void attachButtonStartLongPressed(ButtonCallback callback)` | `callback` | Registers handler fired after holding ≥ 600 ms |
| `void attachButtonStartLongReleased(ButtonCallback callback)` | `callback` | Registers handler fired when releasing after a long press |

### Minimal Event-Driven Example

```c
#include <kcomp_button_start.h>

void onStartClick()       { Serial.println("Single click"); }
void onStartDoubleClick() { Serial.println("Double click"); }
void onStartLongPress()   { Serial.println("Long press"); }

void setup() {
  Serial.begin(115200);
  initButtonStart();
  attachButtonStartClick(onStartClick);
  attachButtonStartDoubleClick(onStartDoubleClick);
  attachButtonStartLongPressed(onStartLongPress);
}

void loop() {
  updateButtonStart(); // Keep loop period <= 20 ms
}
```

## Pitfalls

- **DIP switch S1-4 OFF:** On K-Comp V2, the START button is isolated from `D3` unless DIP S1-4 is switched ON.
- **Blocking `delay()` starves gesture detection:** Calls like `delay(200)` prevent `updateButtonStart()` from sampling the 25 ms debounce and 200 ms double-click windows. Keep `loop()` non-blocking (≤ 20 ms per iteration).
- **Writing `()` when attaching callbacks:** Use `attachButtonStartClick(onStartClick)`, never `attachButtonStartClick(onStartClick())`.
- **Contact bounce in raw polling:** `isButtonStartPressed()` is intentionally unfiltered; count events via `attachButtonStartClick()` instead of polling raw edges.

## Lab Tasks

1. **Task 1 — Gesture Console (Basic):** Verify DIP S1-4 is ON, attach all four callbacks (`Click`, `DoubleClick`, `LongPressed`, `LongReleased`), and confirm each gesture prints cleanly on Serial.
2. **Task 2 — Mode Switcher with Counter (Intermediate):** Build a state counter where a single click increments a mode (`0..3`), a double click resets to `0`, and a long press toggles an active/paused flag without using `delay()`.
3. **Task 3 — Bounce & Timing Analysis (Troubleshooting):** Add a temporary `delay(250)` inside `loop()` and observe why short clicks and double clicks drop; then compare raw edge counting via `isButtonStartPressed()` against debounced `attachButtonStartClick()`.
