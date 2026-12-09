---
slug: paj7620
driverId: paj7620
componentId: paj7620u2
icon: "👋"
locale: sq
title: "Sensori i Njohjes së 9 Gjesteve (PAJ7620U2)"
runningHeader: "K-Comp V2 – Sensori i 9 Gjesteve PAJ7620U2 dhe kcomp_paj7620.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, Linja I2C (SDA/SCL), Adresa fikse 0x73"
flowDir: in
flow:
  - "Lëvizja e Dorës"
  - "LED IR & Matrica Optike"
  - "DSP i Gjesteve"
  - "Linja I2C"
  - "MCU"
flowNote: "Një LED IR i integruar dhe matrica CMOS ndjekin 9 gjeste të dorës deri në 240 fps."
hardwarePitfalls:
  - id: paj7620-hw-range
    severity: tip
    category: physics
    text: "Kryeni gjestet e dorës 5 deri 15 cm mbi lenten brenda fushës së shikimit 60° për njohje të saktë."
  - id: paj7620-hw-ir-interference
    severity: warning
    category: physics
    text: "Drita direkte e diellit ose llambat e forta infra të kuqe mund ta ngopin matricën CMOS dhe të humbasin gjestet."
ideas:
  - "Kontrollues pa prekje për Snake ose Pong"
  - "Kontrollues muzike / prezantimesh me dorë"
  - "Kyç magjik dere me gjeste"
---

## Hardware & Physics

### 👋 Çfarë është?

**PAJ7620U2** është një sensor optik që njeh __nëntë gjeste 3D të dorës__ përmes linjës I²C të K-Comp. Ai zbulon lëvizjet **Lart**, **Poshtë**, **Majtas**, **Djathtas**, **Përpara**, **Mbrapa**, **Orare**, **Kundërorare** dhe **Valëvitje** pa kontakt fizik.

### ⚡ Shpjegimi Elektrik

Moduli kombinon një **LED infra të kuq** të integruar me një **matricë optike CMOS** për të ndjekur lëvizjen e dorës. Një **Procesor Dixhital Sinjali (DSP)** i brendshëm analizon dritën infra të kuqe të reflektuar deri në `240 fps`.

### Fakte Kryesore Harduerike:

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x73` (`PAJ7620_I2C_ADDR`).
- **Tensioni:** Punon në `5V`.
- **Rrezja e Zbulimit:** `5 cm` deri `15 cm` mbi lenten e sensorit brenda një fushe shikimi `60°`.
- **Rrjedha e Sinjalit:** Lëvizja e Dorës ➔ LED IR & Matrica Optike ➔ DSP i Gjesteve ➔ Linja I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_paj7620.h`

Kjo bibliotekë menaxhon komunikimin I²C dhe kontrollon flamujt e gjesteve.

Kur pyesni bibliotekën për llojin e gjestit të njohur, ajo nuk ju jep një fjalë, por një numër të lidhur me një `#define` në bibliotekë. Janë përcaktuar këto konstante:

`PAJ7620_GESTURE_NONE`, `PAJ7620_GESTURE_UP`, `PAJ7620_GESTURE_DOWN`, `PAJ7620_GESTURE_LEFT`, `PAJ7620_GESTURE_RIGHT`, `PAJ7620_GESTURE_FORWARD`, `PAJ7620_GESTURE_BACKWARD`, `PAJ7620_GESTURE_CLOCKWISE`, `PAJ7620_GESTURE_COUNTER_CLOCKWISE`, `PAJ7620_GESTURE_WAVE`

**Përdorimi:** `#include <kcomp_paj7620.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initPAJ7620(uint8_t address = PAJ7620_I2C_ADDR)` | **Setup:** Inicializon sensorin dhe ngarkon tabelën e regjistrave nga Flash.<br />▪ `address`: Adresa opsionale 7-bitëshe I²C (parazgjedhur `0x73`).<br />▪ Kthen `true` nëse ka sukses, `false` nëse nuk gjendet. |
| `bool updatePAJ7620()` | **Kontroll:** Lexon sensorin përmes I²C dhe kthen `true` kur zbulohet një gjest i ri. |
| `uint8_t getPAJ7620Gesture()` | **Lexo:** Kthen gjestin e njohur (p.sh., `PAJ7620_GESTURE_LEFT`). |
| `void setPAJ7620FastMode(bool enable)` | **Konfig:** Kaloni `true` për zbulim të shpejtë `240fps`, ose `false` për gjurmim standard `120fps`. |
| `void setPAJ7620CooldownMs(uint16_t cooldownMs)` | **Konfig:** Injoron aktivizime të reja për `cooldownMs` milisekonda pas një leximi të vlefshëm për të shmangur kthime të rreme. Parazgjedhur `250ms`. |

### 📝 Program Shembull

Ky program inicializon sensorin dhe dërgon gjestin e njohur në Serial Monitor.

```c
#include <kcomp_paj7620.h>

void setup() {
  Serial.begin(115200);

  if (!initPAJ7620()) {
    Serial.println("Error: PAJ7620U2 not found! Check I2C wiring.");
    while (1);
  }
  Serial.println("PAJ7620U2 Online! Swipe your hand over the sensor...");
}

void loop() {
  if (updatePAJ7620()) { // Kontrollo sensorin per gjest te ri
    uint8_t gesture = getPAJ7620Gesture();

    switch (gesture) {
      case PAJ7620_GESTURE_UP: Serial.println("Gesture: UP");
        break;
      case PAJ7620_GESTURE_DOWN: Serial.println("Gesture: DOWN");
        break;
      case PAJ7620_GESTURE_LEFT: Serial.println("Gesture: LEFT");
        break;
      case PAJ7620_GESTURE_RIGHT: Serial.println("Gesture: RIGHT");
        break;
      case PAJ7620_GESTURE_FORWARD: Serial.println("Gesture: FORWARD");
        break;
      case PAJ7620_GESTURE_BACKWARD: Serial.println("Gesture: BACKWARD");
        break;
      case PAJ7620_GESTURE_CLOCKWISE: Serial.println("Gesture: C-WISE");
        break;
      case PAJ7620_GESTURE_COUNTER_CLOCKWISE:
        Serial.println("Gesture: COUNTER-CLOCKWISE");
        break;
      case PAJ7620_GESTURE_WAVE: Serial.println("Gesture: WAVE");
        break;
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **PAJ7620_GestureDetection** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Vonesat Bllokuese:**
  Përdorimi i `delay(...)` ngrin `loop()` dhe vonon kontrollin e gjesteve.
  **Zgjidhja:** Përdorni kohëmatës jobllokues `millis()` dhe thirrni `updatePAJ7620()` në çdo cikël që sistemi të reagojë menjëherë.
- **Lëvizjet e Kthimit & Rivendosja në çdo Poll:**
  Tërheqja e dorës pas një lëvizjeje mund të aktivizojë drejtimin e kundërt; rritni `setPAJ7620CooldownMs()` (parazgjedhur `250ms`) nëse nevojitet. Lexoni `getPAJ7620Gesture()` gjithmonë brenda `if (updatePAJ7620())`, pasi çdo kontroll pastron gjestin e mëparshëm.

## Lab Tasks

1. **Testi i 9 Gjesteve:** Ekzekutoni `PAJ7620_GestureDetection` në `115200` baud dhe provoni të nëntë gjestet në distancë `5–15 cm`.
2. **Numërues pa Prekje:** Rritni një numërues me `PAJ7620_GESTURE_RIGHT`, uleni me `PAJ7620_GESTURE_LEFT` dhe rivendoseni në `0` me `PAJ7620_GESTURE_WAVE`.
3. **Rregullimi i Cooldown & Shpejtësisë:** Aktivizoni `setPAJ7620FastMode(true)` dhe krahasoni `setPAJ7620CooldownMs(0)` me `setPAJ7620CooldownMs(400)`.
