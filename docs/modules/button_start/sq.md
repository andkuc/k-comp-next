---
slug: button_start
driverId: button_start
componentId: onboard_start
locale: sq
title: "Butoni i Integruar START"
subtitle: "Buton taktil aktiv-HIGH me pull-down të jashtëm, debounce softuerik dhe callbacks për gjeste"
electrical: "Buton taktil 5 V aktiv-HIGH me rezistor të jashtëm pull-down 10 kΩ dhe rezistor mbrojtës në seri 220 Ω"
flowDir: in
flow:
  - "Furnizimi 5 V"
  - "Çelësi taktil"
  - "220 Ω seri & 10 kΩ pull-down"
  - "Hyrja dixhitale"
  - "MCU"
flowNote: "Rezistori i jashtëm pull-down 10 kΩ mban hyrjen në 0 V (LOW) në qetësi; shtypja lidh +5 V (HIGH)."
hardwarePitfalls:
  - id: button-hw-bounce
    severity: warning
    category: physics
    text: "Kontaktet mekanike dridhen për 5–20 ms gjatë shtypjes dhe lëshimit, duke krijuar sinjale të rreme pa filtrim debounce."
  - id: button-hw-pulldown
    severity: critical
    category: wiring
    text: "Një buton aktiv-HIGH kërkon rezistor pull-down drejt GND që hyrja të mos mbetet e lëkundur kur lëshohet."
---

## Hardware & Physics

Një **buton taktil** është një çelës i çastit që mbyll kontaktin elektrik vetëm ndërsa mbahet i shtypur. Që hyrja dixhitale të mos kapë zhurmë elektromagnetike në gjendje të hapur, qarku përdor **topologji aktiv-HIGH me rezistor të jashtëm pull-down 10 kΩ** drejt GND dhe një **rezistor mbrojtës 220 Ω në seri** drejt **MCU**.

- **I lëshuar (qetësi):** Kontakti i hapur — pull-down 10 kΩ e mban sinjalin në **0 V (`LOW`)**.
- **I shtypur:** Kontakti i mbyllur — sinjali ngrihet në **5 V (`HIGH`)**.

### Dridhja Mekanike e Kontaktit (Bounce)

Kur kontaktet metalike takohen, ato kërcejnë fizikisht disa herë brenda **5–20 ms**. Një hyrje e shpejtë mund ta lexojë një shtypje të vetme si 5–15 klikime pa filtrim.

| Gjendja | Niveli Elektrik | Vlera Logjike |
| :--- | :--- | :--- |
| Qetësi (i hapur) | 0 V përmes pull-down 10 kΩ | `LOW` (`false`) |
| I shtypur | 5 V përmes rezistorit 220 Ω | `HIGH` (`true`) |

## Driver & API

Përfshini `#include <kcomp_button_start.h>` (që përfshin edhe konstantet kohore dhe `ButtonCallback` nga `kcomp_button.h`). Në K-Comp V2 butoni START lidhet me **`D3`** (`BUTTON_START_PIN`) kur **çelësi DIP S1-4 është ON**.

Drejtuesi ofron dy mënyra përdorimi:
1. **Lexim i drejtpërdrejtë (`isButtonStartPressed()`):** Gjendja e papërpunuar në çast.
2. **Callbacks jobllokuese për gjeste (`updateButtonStart()`):** Debounce 25 ms (`BUTTON_DEBOUNCE_MS`), dritare kliki të dyfishtë 200 ms (`BUTTON_CLICK_MS`) dhe prag shtypjeje të gjatë 600 ms (`BUTTON_LONG_PRESS_MS`). **Thirrni `updateButtonStart()` të paktën çdo 20 ms (≥ 50 Hz) në `loop()`.**

### Simbolet dhe Funksionet Publike

| Simboli | Faza | Përshkrimi |
| :--- | :--- | :--- |
| `BUTTON_START_PIN` | Makro | Pini fiks `3` (`D3`, DIP S1-4 ON) |
| `typedef void (*ButtonCallback)(void)` | Tip | Nënshkrimi i treguesit të funksionit callback (nga `kcomp_button.h`) |
| `void initButtonStart()` | `init` | Konfiguron `D3` si `INPUT` dhe rivendos debounce & FSM |
| `bool isButtonStartPressed()` | `read` | Kthen gjendjen e papërpunuar (`true` kur `HIGH`, pa debounce) |
| `void updateButtonStart()` | `update` | Avancon filtrin 25 ms dhe makinën e gjesteve; thirrni çdo ≤ 20 ms |
| `void attachButtonStartClick(ButtonCallback callback)` | `callback` | Regjistron trajtuesin e klikut të vetëm (`NULL` për heqje) |
| `void attachButtonStartDoubleClick(ButtonCallback callback)` | `callback` | Regjistron trajtuesin e klikut të dyfishtë (brenda 200 ms) |
| `void attachButtonStartLongPressed(ButtonCallback callback)` | `callback` | Regjistron trajtuesin pas mbajtjes ≥ 600 ms |
| `void attachButtonStartLongReleased(ButtonCallback callback)` | `callback` | Regjistron trajtuesin pas lëshimit të shtypjes së gjatë |

### Shembull Minimal me Ngjarje

```c
#include <kcomp_button_start.h>

void onStartClick()       { Serial.println("Klik i vetem"); }
void onStartDoubleClick() { Serial.println("Klik i dyfishte"); }
void onStartLongPress()   { Serial.println("Shtypje e gjate"); }

void setup() {
  Serial.begin(115200);
  initButtonStart();
  attachButtonStartClick(onStartClick);
  attachButtonStartDoubleClick(onStartDoubleClick);
  attachButtonStartLongPressed(onStartLongPress);
}

void loop() {
  updateButtonStart(); // Mbani perioden e loop <= 20 ms
}
```

## Pitfalls

- **Çelësi DIP S1-4 në OFF:** Në K-Comp V2 butoni START nuk lidhet me `D3` nëse S1-4 është OFF.
- **`delay()` bllokues prish zbulimin e gjesteve:** Thirrje si `delay(200)` pengojnë `updateButtonStart()` të kapë dritaret 25 ms dhe 200 ms. Mbani `loop()` jobllokues (≤ 20 ms).
- **Kllapat `()` gjatë regjistrimit:** Shkruani `attachButtonStartClick(onStartClick)`, kurrë `attachButtonStartClick(onStartClick())`.
- **Dridhja në leximin e papërpunuar:** `isButtonStartPressed()` nuk filtron; për numërim klikimesh përdorni `attachButtonStartClick()`.

## Lab Tasks

1. **Detyra 1 — Konsola e Gjesteve (Bazë):** Verifikoni DIP S1-4 = ON, lidhni të katër callbacks (`Click`, `DoubleClick`, `LongPressed`, `LongReleased`) dhe kontrolloni daljen në Serial.
2. **Detyra 2 — Ndërrues Modalitetesh me Numërues (Ndërmjetëm):** Krijoni një numërues ku kliki i vetëm rrit modalitetin (`0..3`), kliki i dyfishtë e kthen në `0` dhe shtypja e gjatë ndryshon gjendjen aktiv/pauzë pa `delay()`.
3. **Detyra 3 — Analizë e Bounce & Kohëzgjatjes (Gjetje Gabimesh):** Shtoni përkohësisht `delay(250)` në `loop()` dhe vëzhgoni humbjen e klikimeve; pastaj krahasoni numërimin e papërpunuar me `isButtonStartPressed()` kundrejt `attachButtonStartClick()`.
