---
slug: servo_sg90
driverId: servo_sg90
componentId: sg90-180
locale: sq
title: "Mikro-Servo SG90 (180° Pozicional)"
subtitle: "Aktuator rrotullues me kontroll pulsi 50 Hz dhe rregullim të mbyllur të pozicionit"
electrical: "Furnizim 4.8 V–6.0 V (100–250 mA punë, deri 500–700 mA në bllokim), puls kontrolli 50 Hz (gjerësi 544–2400 µs, kornizë 20 ms)"
flowDir: out
flow:
  - "MCU"
  - "Puls kontrolli 50 Hz (544–2400 µs)"
  - "Kontrolluesi i brendshëm i servos"
  - "Motori DC & reduktori"
  - "Këndi i boshtit (0°–180°)"
flowNote: "Potenciometri i brendshëm e mban boshtin në këndin e komanduar nga gjerësia e pulsit."
hardwarePitfalls:
  - id: servo-hw-brownout
    severity: critical
    category: power
    text: "Rryma e bllokimit e SG90 arrin 500–700 mA; disa servo në portën USB 5 V shkaktojnë rinisje (brown-out) të MCU. Përdorni furnizim të veçantë 5 V me GND të përbashkët."
  - id: servo-hw-mechanical-stop
    severity: warning
    category: physics
    text: "Shtyrja e krahut përtej kufijve mekanikë 0°/180° dëmton dhëmbëzorët plastikë dhe rrit vazhdimisht rrymën."
---

## Hardware & Physics

**Mikro-Servo SG90** është një aktuator kompakt me rregullim të mbyllur që kombinon motor DC, reduktor me dhëmbëzorë, potenciometër pozicioni dhe qark krahasues. Ndryshe nga zbehja e LED-ve me 0–100% cikël pune, servot standarde dekodojnë **gjerësinë e saktë të pulsit HIGH** që dërgohet çdo **20 ms (50 Hz)**:

- **~544 µs puls:** pozicioni 0°
- **1500 µs puls:** qendra neutrale 90° (ose ndalim në variantet 360°)
- **~2400 µs puls:** pozicioni 180°

### Lidhja & Buxheti i Rrymës

| Ngjyra e Telit | Sinjali | Lidhja |
| :--- | :--- | :--- |
| Kafe | `GND` | Tokëzim i përbashkët (0 V) — lidhni gjithmonë GND e furnizimit me GND të MCU |
| E kuqe | `VCC` | Linja 5 V (përdorni furnizim të jashtëm 5 V për ≥ 2 servo ose ngarkesë) |
| Portokalli | `SIG` | Dalja e pulsit të kontrollit nga **MCU** |

## Driver & API

Përfshini `#include <kcomp_servo_sg90.h>`. Drejtuesi pa varësi kontrollon deri në **4 kanale servo (`id = 0..3`)** njëkohësisht pa `Servo.h`:
- **ATmega328P:** Përdor një **Timer1 compare ISR (`TIMER1_COMPA`)** me shkrim të drejtpërdrejtë në regjistrat e portit, ndaj **funksionon çdo pin dixhital dalës** (NUK kërkohet pin harduerik PWM). Meqë Timer1 merret ekskluzivisht, `analogWrite()` PWM në **`D9` dhe `D10` çaktivizohet** dhe ka konflikt me drejtues të tjerë Timer1 (p.sh. RF433).
- **ESP32-S3:** Gjeneron sinjal harduerik LEDC 14-bit 50 Hz në çdo GPIO dalës.

### Makrot dhe Funksionet Publike

| Simboli | Faza | Përshkrimi |
| :--- | :--- | :--- |
| `SERVO_TYPE_180` / `SERVO_TYPE_360` / `SERVO_MAX_COUNT` | Makro | Konstantet e tipit (`0`, `1`) dhe numri maks. i kanaleve (`4`) |
| `bool initServo(uint8_t id, uint8_t pin, uint8_t type)` | `init` | Lidh kanalin `0..3` me çdo pin dixhital dalës dhe vendos 1500 µs neutral |
| `void setServoAngle(uint8_t id, uint8_t angle)` | `act` | Lëviz kanalin `SERVO_TYPE_180` në `0..180°` (544–2400 µs); injorohet në 360° |
| `void setServoSpeed(uint8_t id, int8_t speed)` | `act` | Vendos shpejtësinë `-100..+100 %` në `SERVO_TYPE_360`; injorohet në 180° |
| `void stopServo(uint8_t id)` | `act` | Ndal servon `SERVO_TYPE_360` (1500 µs); `SERVO_TYPE_180` ruan këndin aktual |

### Shembull Minimal Pozicional

```c
#include <kcomp_servo_sg90.h>

#define SERVO0_ID  0
#define SERVO0_PIN 6

void setup() {
  initServo(SERVO0_ID, SERVO0_PIN, SERVO_TYPE_180);
  setServoAngle(SERVO0_ID, 90);
}

void loop() {
  setServoAngle(SERVO0_ID, 0);
  delay(1000);
  setServoAngle(SERVO0_ID, 90);
  delay(1000);
  setServoAngle(SERVO0_ID, 180);
  delay(1000);
}
```

## Pitfalls

- **Timer1 çaktivizon PWM në `D9`/`D10` (ATmega328P):** Mos e kombinoni `kcomp_servo_sg90` me `analogWrite()` në `D9`/`D10` ose me drejtues RF433 që përdorin Timer1.
- **Nuk kërkohet pin PWM:** Ndryshe nga `analogWrite()`, `initServo()` punon në çdo pin dixhital dalës (shmangni `D0`/`D1` të Serial).
- **Rënie tensioni (Brown-out):** Ndryshimet e shpejta ose bllokimi tërheqin deri 700 mA. Përdorni furnizim 5 V të ndarë (me GND të përbashkët) dhe kondensator 470 µF nëse MCU riniset.
- **Mospërputhja e tipit injorohet:** Thirrja e `setServoAngle()` në kanal `SERVO_TYPE_360` (ose `setServoSpeed()` në `SERVO_TYPE_180`) injorohet me siguri nga drejtuesi.

## Lab Tasks

1. **Detyra 1 — Lëvizje e Kalibruar (Bazë):** Lidhni SG90 në `D6`, lëvizeni butësisht nga `10°` në `170°` me hapa `5°` duke përdorur `millis()` (pa `delay()`) dhe verifikoni që nuk dridhet në skaje.
2. **Detyra 2 — Sinkronizim me Dy Kanale (Ndërmjetëm):** Lidhni dy servo (`id = 0` në `D6`, `id = 1` në `D7`) me lëvizje pasqyrë (`angle` kundrejt `180 - angle`) duke mbajtur `D9`/`D10` të lira nga `analogWrite()`.
3. **Detyra 3 — Audit i Timer1 dhe Sigurisë së Tipit (Gjetje Gabimesh):** Provoni qëllimisht `setServoSpeed()` në një kanal `SERVO_TYPE_180` dhe shpjegoni pse `analogWrite()` në `D9` ndalon sapo `initServo()` aktivizon Timer1.
