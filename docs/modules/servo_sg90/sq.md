---
slug: servo_sg90
driverId: servo_sg90
componentId: sg90-180
componentIds:
  - sg90-180
  - sg90-360
  - hcsr04-sg90
icon: "⚙️"
locale: sq
title: "Mikro-Servo SG90"
runningHeader: "K-Comp V2 – Mikro-Servo SG90 dhe kcomp_servo_sg90.h"
pitfallsHeading: "⚠️ Gabim i Zakonshëm: „Funksion i Gabuar, Servo e Gabuar“"
electrical: "Furnizim 5V (furnizim i veçantë 5V për 2+ servo / ngarkesë), puls 50 Hz (544–2400 µs) në çdo pin dixhital dalës"
flowDir: out
flow:
  - "MCU"
  - "Teli Portokalli i Sinjalit"
  - "Kontrolluesi i Servos"
  - "Motori DC & Reduktori"
  - "Rrotullimi Fizik"
flowNote: "Gjerësia e pulsit (544–2400 µs çdo 20 ms) i tregon servos këndin ose shpejtësinë e rrotullimit."
hardwarePitfalls:
  - id: servo-hw-brownout
    severity: critical
    category: power
    text: "Servot e bllokuara ose disa servo tërheqin 500–700 mA dhe mund të rinisin MCU në USB; përdorni furnizim 5V me GND të përbashkët."
  - id: servo-hw-mechanical-stop
    severity: warning
    category: physics
    text: "Shtyrja e krahut përtej kufijve mekanikë 0°/180° dëmton dhëmbëzorët plastikë."
ideasByComponent:
  sg90-180:
    - "Krah robotik / kokë lëvizëse (2–3 servo)"
    - "Trarë automatik ose shpërndarës karamelesh"
    - "Tregues analog me akrep"
  sg90-360:
    - "Mini çikrik ose ashensor"
    - "Platformë rrotulluese ekspozimi"
    - "Mini rover kompakt me 2 rrota"
  hcsr04-sg90:
    - "Radar sonar 180° në OLED"
    - "Kullë roboti për shmangien e pengesave"
    - "Gjurmues i këndit të pengesave"
---

## Hardware & Physics

### ⚙️ Çfarë është?

**Mikro-Servo SG90** është një motor i vogël dhe i lehtë për lëvizje të sakta. Ndryshe nga një motor standard DC që rrotullohet lirisht, një servoje mund t'i thuhet saktësisht ku të drejtohet ose sa shpejt të rrotullohet. Përdoren nga krahët robotikë deri te rrotat.

### ⚡ Shpjegimi Elektrik

Servot kontrollohen duke dërguar një puls elektrik çdo `20ms` (`50 Hz`), i ngjashëm me një **sinjal PWM**.

- __Telat:__ Servoja zakonisht ka tre tela: [Kafe (GND/0V)]{.wire-brown}, [E kuqe (Furnizim/5V)]{.wire-red}, dhe [Portokalli (Sinjali)]{.wire-orange}.
- __Sinjali:__ **MCU** dërgon pulse në telin portokalli (`544–2400 µs`). Kohëzgjatja (gjerësia) e pulsit i tregon servos çfarë këndi të mbajë ose me çfarë shpejtësie të rrotullohet.

### Fakte Kryesore Harduerike

- **Lidhja:** Lidhur me **çdo Pin Dixhital Dalës** (p.sh. `D6` — pin harduerik PWM *nuk* kërkohet).
- **ID-të e Servos:** Mbështet deri në 4 servo (`ID 0` deri `3`) njëkohësisht.
- **Tensioni:** `5V` *(për 2+ servo ose ngarkesë përdorni furnizim të veçantë 5V me GND të përbashkët)*.
- **Rrjedha e Sinjalit:** **MCU** ➔ Teli Portokalli i Sinjalit ➔ Kontrolluesi i Servos ➔ Logjika PWM ➔ Motori DC & Reduktori ➔ Rrotullimi Fizik.

### 🔄 Dy Lloje Servosh

Biblioteka mbështet dy sjellje të dallueshme:

1. __Pozicionale Standarde (`180°`):__ Lëviz në një kënd midis `0°` dhe `180°` dhe e mban pozicionin. Përdoret për nyje, mekanizma ose timon.
2. __Rrotullim i Vazhdueshëm (`360°`):__ Rrotullohet vazhdimisht si rrotë. Kontrolloni __shpejtësinë__ dhe __drejtimin__, jo pozicionin.

## Driver & API

### 📚 `kcomp_servo_sg90.h`

Kjo bibliotekë ofron një ndërfaqe funksionale të thjeshtuar për servo pozicionale dhe me rrotullim të vazhdueshëm (pa `Servo.h`).

**Përdorimi:** `#include <kcomp_servo_sg90.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initServo(uint8_t id, uint8_t pin, uint8_t type)` | **Setup:** Lidh një servo me një pin.<br />▪ `id`: ID unike (`0`–`3`).<br />▪ `pin`: Çdo pin dixhital dalës (p.sh., `6`).<br />▪ `type`: Përdorni `SERVO_TYPE_180` ose `SERVO_TYPE_360`. |
| `void setServoAngle(uint8_t id, uint8_t angle)` | **Kontroll (Vetëm 180°):** Vendos pozicionin e synuar.<br />▪ `angle`: Këndi në gradë (`0` deri `180`). |
| `void setServoSpeed(uint8_t id, int8_t speed)` | **Kontroll (Vetëm 360°):** Vendos drejtimin dhe shpejtësinë.<br />▪ `speed`: Përqindja nga `-100` (prapa) në `100` (përpara).<br />▪ `0` = Ndal |
| `void stopServo(uint8_t id)` | **Ndal:** Ndal motorin menjëherë.<br />▪ Për `360°`: Vendos shpejtësinë në `0`.<br />▪ Për `180°`: Pa efekt (motori mban këndin aktual). |

### 📝 Program Shembull

Më poshtë është një program i thjeshtë për të testuar një servo standarde `180°` në ID `0`.

```c
#include <kcomp_servo_sg90.h>

#define MY_SERVO_PIN  6
#define MY_SERVO_ID   0

void setup() {
  Serial.begin(115200);

  // Inicializo servon 0 ne Pinin 6 si tip 180-grade
  initServo(MY_SERVO_ID, MY_SERVO_PIN, SERVO_TYPE_180);
  Serial.println("Servo Ready!");
}

void loop() {
  // Leviz ne 0 grade
  setServoAngle(MY_SERVO_ID, 0);
  delay(1000); // Prit derisa krahu te arrije

  // Leviz ne 90 grade (Mesi)
  setServoAngle(MY_SERVO_ID, 90);
  delay(1000);

  // Leviz ne 180 grade
  setServoAngle(MY_SERVO_ID, 180);
  delay(1000);
}
```

💡 **Provoje vetë:** Programin e plotë **ServoSG90_AngleSweep** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

Biblioteka përfshin kontrolle sigurie. Nëse provoni të vendosni një __kënd__ në një __servo `360°`__, ose një __shpejtësi__ në një __servo `180°`__, komanda injorohet.

**Pse?** Dërgimi i një komande „këndi“ te një servo rrote do ta bënte të rrotullohej me një shpejtësi të çuditshme. Biblioteka e parandalon këtë gabim.

- **Timer1 & Pinet `D9`/`D10` (ATmega328P):** Meqë biblioteka përdor **Timer1** në sfond (që të funksionojë çdo pin dixhital), `analogWrite()` PWM në `D9`/`D10` çaktivizohet dhe bie ndesh me biblioteka të tjera Timer1 (p.sh. RF433).
- **Furnizimi me Energji:** Servot nën ngarkesë ose disa servo tërheqin `500–700 mA` dhe mund të rinisin MCU në USB — përdorni furnizim të jashtëm `5V` me `GND` të përbashkët për 2+ servo.

## Lab Tasks

1. **Lëvizje e Butë:** Lëvizni SG90 në `D6` midis `10°` dhe `170°` me hapa `5°` duke përdorur `millis()`.
2. **Kontroll me Dy Servo:** Drejtoni dy servo (`ID 0` në `D6`, `ID 1` në `D7`) në drejtime të kundërta.
3. **Kontroll Sigurie & Timer1:** Verifikoni që `setServoSpeed()` injorohet në `SERVO_TYPE_180` dhe shpjegoni bllokimin e `D9`/`D10`.
