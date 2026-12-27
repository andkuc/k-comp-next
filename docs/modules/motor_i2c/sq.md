---
slug: motor_i2c
driverId: motor_i2c
componentId: tb6612fng
icon: "🚗"
locale: sq
title: "Shield I2C me Dy Motorë DC (TB6612FNG — HW-648 V1.0.1)"
runningHeader: "K-Comp V2 – Shield me Dy Motorë DC (TB6612FNG) dhe kcomp_motor_i2c.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Logjikë 3.3V (+3V3), Linja I2C (0x30 parazgjedhur; 0x2F/0x2E/0x2D alt.), Furnizim i Jashtëm VM 4.5V–13.5V DC"
flowDir: out
flow:
  - "MCU"
  - "Linja I2C (0x30)"
  - "Përkthyesi STM32"
  - "Urat H TB6612FNG"
  - "Furnizimi i Jashtëm (VM)"
  - "Motorët A & B"
flowNote: "Çipi STM32 në shield dekodon paketat I2C dhe drejton urat H TB6612FNG duke përdorur energjinë e jashtme VM."
hardwarePitfalls:
  - id: motor-i2c-hw-external-vm
    severity: critical
    category: power
    text: "Kurrë mos e furnizoni VM nga pini 5V i MCU; rryma e nisjes rinis pllakën. Përdorni gjithmonë bateri 4.5–13.5 V ose burim laboratori me GND të përbashkët, për motorët TT më së shumti 6 V."
  - id: motor-i2c-hw-3v3-logic
    severity: critical
    category: power
    text: "Furnizimi logjik (+3V3) duhet të jetë vetëm 3.3V — mos lidhni kurrë 5V ose VM në pinin 3V3."
  - id: motor-i2c-hw-jumpers
    severity: warning
    category: wiring
    text: "Në anën e pasme të shield-it, kontrolloni që pad-i i mesëm STBY të jetë i lidhur me I2C dhe ura RST të jetë e mbyllur."
ideas:
  - "Makinë robotike autonome 2WD ose 4WD"
  - "Rover me telekomandë"
  - "Mini shirit transportues me motor"
---

## Hardware & Physics

### ⚙️ Çfarë është?

**Shield-i I²C me Dy Motorë DC (HW-648 V1.0.1)** ju lejon të kontrolloni deri në dy motorë DC (ose katër motorë duke lidhur dy shield-e). Mund të vendosni shpejtësinë, drejtimin, mënyrën e frenimit dhe lëvizjet me kohë ose kënd me komanda të thjeshta.

### ⚡ Shpjegimi Elektrik

Një pin mikrokontrolluesi jep vetëm rrymë shumë të vogël — tepër pak për të rrotulluar një motor. Ky shield e zgjidh problemin me dy çipa që punojnë bashkë:

- __Përkthyesi I²C (Çipi STM32):__ Një mikrokontrollues i vogël ndodhet në shield. Ai dëgjon komandat I²C nga **MCU** dhe gjeneron sinjalet e drejtimit dhe shpejtësisë lokalisht.
- __Ura e Dyfishtë H (TB6612FNG):__ Brenda këtij çipi ka dy ura H (**Kanali A** dhe **Kanali B**). Çipi mund të kthejë polaritetin për rrotullim përpara ose prapa dhe pulson energjinë me shpejtësi (`PWM`) për të vendosur shpejtësinë.
- __Si funksionon kontrolli i këndit:__ Ndryshe nga një servo, motori DC nuk ka sensor këndi. Biblioteka vlerëson rrotullimin nga kalibrimi (`setMotorTurnCalibration()` ose `setMotorRPM()`), vë motorin në punë dhe frenon automatikisht brenda `updateMotors()` kur skadon koha.

### Fakte Kryesore Harduerike

- **Lidhjet Logjike & I²C (5 Tela):** Shield `D1` ➔ `SCL` (`A5`), Shield `D2` ➔ `SDA` (`A4`), `GND` ➔ `GND`, `+3V3` ➔ `3.3V`, dhe `RST` ➔ `RESET`.
- **Adresa e Parazgjedhur I²C:** `0x30` (`AD0` dhe `AD1` hapur), e ndryshueshme në `0x2F`, `0x2E` ose `0x2D` për një shield të dytë (4WD).
- **Furnizimi i Motorëve (`VM`):** `4.5V` deri `13.5V` DC nga një burim i jashtëm, për motorët TT më së shumti `6V`. Mbi `15V` çipi i drejtuesit prishet.
- **Rrjedha e Sinjalit:** **MCU** ➔ Linja I²C ➔ Përkthyesi STM32 ➔ Urat H TB6612FNG ➔ Furnizimi i Jashtëm (`VM`) ➔ Motorët A & B.

## Driver & API

### 📚 `kcomp_motor_i2c.h`

Kjo bibliotekë menaxhon komunikimin I²C, ofron rutina për kontrollin e motorëve dhe shasisë dhe mban kohëmatës të pavarur jobllokues për deri në katër motorë.

**Përdorimi:** `#include <kcomp_motor_i2c.h>`

*Shënim: Të gjitha funksionet specifike për Motorin A (p.sh., `setMotorASpeed()`, `getMotorASpeed()`) ekzistojnë edhe për Motorët B, C dhe D (`setMotorBSpeed()`–`setMotorDSpeed()`, `getMotorBSpeed()`–`getMotorDSpeed()`) dhe janë përmbledhur më poshtë për qartësi.*

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initMotorI2C(uint8_t addr1 = MOTOR_ADDR_0x30, uint8_t addr2 = 0x00U)` | **Setup:** Inicializon deri në dy shield-e (`addr1` parazgjedhur `0x30` për A & B; `addr2` parazgjedhur `0x00` për 2 motorë, ose p.sh. `0x2D` për C & D). Kthen `true` në sukses. |
| `void updateMotors()` | **Heartbeat:** Duhet thirrur vazhdimisht në `loop()`. Monitoron kohëmatësit jobllokues dhe dërgon paketën keep-alive çdo 2 s. |
| `void setMotorASpeed(int16_t speed, uint16_t timeMs = 0U)` | **Motori A (Pa fund / Me kohë):** Vendos shpejtësinë nga `-100` në `+100` (`0` = Frenim elektronik). Opsionalisht `timeMs > 0` punon për `timeMs` ms pa bllokuar (edhe për `B`, `C`, `D`). |
| `void driveMotorForward(int16_t speed, uint16_t timeMs = 0U)` | **Ecje Përpara:** Lëviz të gjitha rrotat përpara me `speed` (`0` në `100`), opsionalisht për `timeMs` ms pa bllokuar. |
| `void driveMotorBackward(int16_t speed, uint16_t timeMs = 0U)` | **Ecje Prapa:** Lëviz të gjitha rrotat prapa me `speed` (`0` në `100`), opsionalisht për `timeMs` ms pa bllokuar. |
| `void turnMotorLeft(int16_t speed, uint16_t timeMs = 0U)` | **Kthesë Majtas:** Ndal anën e majtë (`A`/`C`) dhe lëviz anën e djathtë (`B`/`D`) përpara me `speed` (opsionalisht `timeMs`). |
| `void turnMotorRight(int16_t speed, uint16_t timeMs = 0U)` | **Kthesë Djathtas:** Lëviz anën e majtë (`A`/`C`) përpara me `speed` dhe ndal anën e djathtë (`B`/`D`) (opsionalisht `timeMs`). |
| `void pivotMotorLeft(int16_t speed, uint16_t timeMs = 0U)` | **Rrotullim në Vend Majtas:** Rrotullon shasinë kundër akrepave të orës me `speed` (opsionalisht `timeMs`). |
| `void pivotMotorRight(int16_t speed, uint16_t timeMs = 0U)` | **Rrotullim në Vend Djathtas:** Rrotullon shasinë në drejtim të akrepave të orës me `speed` (opsionalisht `timeMs`). |
| `void setMotorTurnCalibration(uint16_t msFor90Deg, int16_t refSpeed = 60)` | **Kalibrimi i Kthesës:** Vendos sa milisekonda duhen për rrotullim `90°` me `refSpeed` (parazgjedhur: `450 ms` me shpejtësi `60`). |
| `void turnMotorChassisAngle(int16_t degrees, int16_t speed = 60)` | **Këndi i Shasisë:** Rrotullon shasinë me `degrees` (`+` djathtas, `-` majtas) me `speed` (parazgjedhur `60`). |
| `void setMotorRPM(uint16_t rpmAtFullSpeed)` | **Kalibrimi i Boshtit:** Vendos RPM nominale në `100%` fuqi (p.sh., `200` për motorë të verdhë TT). |
| `void turnMotorShaftAngle(uint8_t motorId, int16_t degrees, int16_t speed = 60)` | **Këndi i Boshtit:** Rrotullon një motor të vetëm (`MOTOR_A`..`MOTOR_D`) me `degrees` të vlerësuar me `speed` (parazgjedhur `60`). |
| `void setMotorInvert(bool invA, bool invB, bool invC = false, bool invD = false)` | **Invertim Softuerik:** Inverton drejtimin logjik të motorëve në kod për të kompensuar montimin pasqyrë pa ndryshuar telat. |
| `void setMotorTrim(int8_t trim)` | **Kompensim Devijimi:** Rregullon balancën majtas (`A`/`C`) ndaj djathtas (`B`/`D`) nga `-100` në `+100`; negativ ul majtas, pozitiv ul djathtas. |
| `void stopMotors()` | **Ndal të Gjithë:** Ndal menjëherë të gjithë motorët (`A` deri `D`) me frenim elektronik. |
| `void brakeMotors()` | **Frenim Elektronik:** Aplikon frenim me qark të shkurtër për ndalesë të menjëhershme. |
| `void coastMotors()` | **Ndalesë e Lirë:** Shkëput energjinë në mënyrë që motorët të ndalen butësisht. |
| `bool isMotorBusy()` | **Kontroll Gjendjeje:** Kthen `true` ndërsa një komandë me kohë ose kënd është ende aktive; e dobishme për makina gjendjesh. |
| `int16_t getMotorASpeed()` | **Leximi i Shpejtësisë (A):** Kthen shpejtësinë aktuale të synuar të Motorit A (`-100` në `+100`; ekziston edhe për `B`, `C`, `D`). |

### 📝 Program Shembull

Ky program inicializon një shield motori në `0x30` dhe ekzekuton katër lëvizje bazë (përpara, prapa, rrotullim djathtas dhe ndalje).

```c
#include <kcomp_motor_i2c.h>

void setup() {
    Serial.begin(115200);
    // 1. Inicializo shield-in e motorit ne adresen 0x30
    if (!initMotorI2C(MOTOR_ADDR_0x30)) {
        Serial.println("Hardware Error: Motor Shield not found at 0x30!");
        while (1); // Ndalo nese lidhja eshte e gabuar
    }
    // Opsionale: inverto Motorin B nese eshte montuar pasqyre
    // setMotorInvert(false, true);
    Serial.println("Motor Shield Ready!");
}

void loop() {
    updateMotors(); // Mbaje shield-in zgjuar (parandalon bllokimin standby)
    Serial.println("Driving forward...");
    driveMotorForward(60); // 2. Ec perpara me 60% per 1.5 s
    delay(1500);
    stopMotors(); // 3. Ndalo shkurt
    delay(500);
    Serial.println("Driving backward...");
    driveMotorBackward(60); // 4. Ec prapa me 60% per 1.5 s
    delay(1500);
    Serial.println("Pivoting right...");
    pivotMotorRight(60); // 5. Rrotullohu djathtas ne vend per 1 s
    delay(1000);
    Serial.println("Stopped.");
    stopMotors(); // 6. Ndalo dhe prit 2 s para perseritjes
    delay(2000);
}
```

💡 **Provoje vetë:** Programin e plotë **MotorI2C_ChassisControl** e gjen në dosjen e shembujve K-Comp!

💡 **Shënim:** Kur ju duhen programe jobllokuese (p.sh., lexim sensorësh gjatë ecjes), kaloni te variantet me kohë si `driveMotorForward(60, 1500)` të kombinuara me `isMotorBusy()` dhe thirrni `updateMotors()` në çdo cikël të `loop()`.

## Pitfalls

- __Kurrë mos i Furnizoni Motorët (`VM`) nga `5V` i Pllakës:__ Motorët DC tërheqin rrymë të lartë në nisje. Lidhja e `VM` me pinin `5V` ul tensionin dhe e fut MCU-në në cikël rinisjeje. Lidhni gjithmonë `VM` dhe `GND` me bateri të veçantë ose burim laboratori: 4× AA ose më së shumti `6V` për motorët TT, deri `13.5V` për motorët e ndërtuar për këtë.
- __`3V3` Furnizon Logjikën — Jo `5V`:__ Lidhni gjithmonë `3.3V` të MCU me `+3V3` të shield-it — dhe kurrë mos lidhni `5V` ose `9V` në pinin `3V3`!
- __Kontrolloni Urat `STBY` & `RST` në Anën e Pasme:__ Ktheni shield-in mbrapsht dhe sigurohuni që pad-i i mesëm i `STBY` të jetë lidhur me `I2C` dhe ura `RST` të jetë e mbyllur.
- __Mbani `updateMotors()` Aktiv në `loop()`:__ Komandat jobllokuese me kohë ose kënd frenojnë automatikisht vetëm brenda `updateMotors()`, i cili dërgon gjithashtu paketën keep-alive çdo `2 s`.

## Lab Tasks

1. **Test në Tavolinë:** Ekzekutoni `MotorI2C_ChassisControl` me furnizim të jashtëm `VM` dhe verifikoni drejtimet A/B, `brakeMotors()` dhe `coastMotors()`.
2. **Katror Jobllokues:** Ecni përpara `1500 ms` pastaj rrotullohuni `90°` (`turnMotorChassisAngle(90, 60)`) katër herë duke përdorur `updateMotors()` dhe `isMotorBusy()` pa asnjë `delay()`.
3. **Kalibrim i Vijës së Drejtë:** Rregulloni `setMotorInvert()` dhe `setMotorTrim()` derisa shasia të ecë drejt për 1 metër.
