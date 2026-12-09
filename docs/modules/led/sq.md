---
slug: led
driverId: led
componentId: onboard_led
icon: "💡"
locale: sq
title: "LED e Kuqe e Statusit"
runningHeader: "K-Comp V2 – LED dhe kcomp_led.h"
pitfallsHeading: "⚠️ Gabim i Zakonshëm: Kodi „Bllokues“"
electrical: "LED e kuqe me rezistor kufizues rryme në Pinin PWM D5 (DIP S1-2 ON, AVR Timer0)"
flowDir: out
flow:
  - "MCU"
  - "DIP S1-2"
  - "Rezistori"
  - "LED e Kuqe"
  - "0V (GND)"
flowNote: "PWM harduerike në D5 (Timer0) ndez e fik LED-in shumë shpejt midis 0 V dhe 5 V, duke krijuar perceptimin e ndriçimit të butë."
hardwarePitfalls:
  - id: led-hw-dip-s1-2
    severity: critical
    category: wiring
    text: "Çelësi DIP S1-2 duhet të jetë ON që LED-i i kuq i integruar të lidhet me D5."
  - id: led-hw-polarity
    severity: tip
    category: physics
    text: "LED-i është diodë njëkahëshe — rryma kalon nga Anoda (+) përmes rezistorit kufizues te Katoda (GND)."
ideas:
  - "Semafor"
  - "Tregues statusi"
  - "Dritë pulsuese me PWM"
---

## Hardware & Physics

### 💡 Çfarë është?

**LED-i i Kuq** (Light Emitting Diode) është një pajisje e thjeshtë dalëse për sinjalizim vizual. Në pllakën K-Comp mund ta përdorni për të treguar gabime ose për të pulsuar në një lojë.

### ⚡ Shpjegimi Elektrik

LED-i është një lloj i veçantë **diode**, që vepron si rrugë me një drejtim për rrymën. Rryma kalon nga **Anoda (`+`)** drejt **Katodës (`-`)**, duke lëshuar dritë.

### Fakte Kryesore Harduerike:

- **Lidhja:** LED-i lidhet me **Pinin Dixhital `D5`** të **MCU** (kërkon **çelësin DIP `S1-2` = ON**).
- **Kontrolli PWM:** Meqë Pini `D5` mbështet **Modulimin e Gjerësisë së Pulsit (PWM)** (Timer0), mund të bëjmë më shumë se thjesht **ON** ose **OFF** — mund ta zbehim ndriçimin me softuer.
- **Rrjedha e Sinjalit:** **MCU (`Pini D5`) ➔ DIP `S1-2` ➔ Rezistori ➔ LED ➔ 0V**

### 📉 Si Funksionon Zbehja: PWM (Pulse Width Modulation)

Pinet dixhitale kanë zakonisht vetëm dy gjendje: **`HIGH` (`5V`)** ose **`LOW` (`0V`)**. Si ta zbehim LED-in në `50%`? E ndizim dhe e fikim shumë shpejt! Kjo teknikë quhet **PWM**.

- **„Duty Cycle“** është përqindja e kohës kur sinjali është **ON**.
- Sytë tuaj janë tepër të ngadaltë për të parë dridhjen; në vend të saj shihni ndriçimin *mesatar*.

| Ndriçimi | Duty Cycle | Paraqitja Grafike |
| :--- | :--- | :--- |
| `0%` (FIKUR) | `0%` | `____________________` (Gjithmonë Low) |
| `25%` (I zbehtë) | `25%` | `_█____█____█____█___` (Kryesisht Low, pulse të shkurtra) |
| `50%` (Mesatar) | `50%` | `_██___██___██___██__` (Gjysmë ON, Gjysmë OFF) |
| `100%` (I fortë) | `100%` | `████████████████████` (Gjithmonë High) |

## Driver & API

### 📚 `kcomp_led.h`

Për ta bërë kontrollin më të lehtë, përdorim një bibliotekë të dedikuar. **Përdorimi:** Shtoni gjithmonë `#include <kcomp_led.h>` në krye të kodit.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initLed()` | **Setup:** Përgatit Pinin `D5` si dalje. Thirret një herë në **`setup()`**. |
| `void setLed(uint8_t brightness)` | **Ndiz:** Vendos ndriçimin.<br />▪ `brightness`: Numër nga `0` (FIKUR) deri `100` (ndriçim maksimal). *(Hartohet automatikisht në `0–255` PWM.)* |
| `void setLedOff()` | **Fik:** Fik LED-in. Është njësoj si `setLed(0)`. |
| `void fadeLedInBlocking(uint8_t brightness, uint16_t durationMs)` | **Animacion:** Ndriçon butësisht LED-in (kurbë kuadratike).<br />▪ `brightness`: Ndriçimi i synuar (`0–100`).<br />▪ `durationMs`: Koha në milisekonda (p.sh., `1000` = `1s`). |
| `void fadeLedOutBlocking(uint8_t brightness, uint16_t durationMs)` | **Animacion:** Zbeh butësisht LED-in deri në errësirë (kurbë kuadratike).<br />▪ `brightness`: Ndriçimi fillestar (`0–100`).<br />▪ `durationMs`: Koha në `ms`. |

### 📝 Program Shembull

Më poshtë është një program i thjeshtë për të testuar LED-in.

```c
#include <kcomp_led.h> // 1. Perfshi biblioteken

void setup() {
  Serial.begin(115200);
  initLed();         // 2. Inicializo pinin e LED-it (DIP S1-2 ne ON!)
  Serial.println("LED Ready!");
}

void loop() {
  // Ndiz LED-in me 50% ndricim
  setLed(50);
  delay(1000);       // Prit 1 sekonde

  // Zbeh butesisht ne 0 per 1 sekonde (Bllokues!)
  fadeLedOutBlocking(50, 1000);
  delay(1000);       // Prit para se te filloje perseri
}
```

💡 **Provoje vetë:** Shembullin e plotë **LED_BrightnessAndFade** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

Funksionet e animacionit (`fadeLedInBlocking` dhe `fadeLedOutBlocking`) janë **Bllokuese**.

- **Çfarë do të thotë kjo:** Kur thirrni `fadeLedInBlocking(100, 2000)`, **MCU** mbetet brenda atij funksioni për plot `2` sekonda.
- **Pasojet:** Gjatë atyre `2` sekondave, **MCU** **nuk mund** të lexojë butonat, të përditësojë ekranin ose të kontrollojë sensorët.
- **Çelësi DIP `S1-2`:** Sigurohuni që **DIP `S1-2` = ON**, përndryshe LED-i mbetet plotësisht i fikur.

## Lab Tasks

1. **Rrahje Zemre:** Pulsoni LED-in butësisht me `fadeLedInBlocking(100, 800)` dhe `fadeLedOutBlocking(100, 800)`.
2. **Dimmer me Potenciometër:** Kaloni `getPotentiometerValue()` (`0..100`) direkt te `setLed()` për ndriçim manual pa dridhje.
3. **Pulsim Jobllokues:** Zëvendësoni `delay()` me `millis()` për ta pulsuar LED-in në `2 Hz` ndërsa butoni START vazhdon të reagojë.
