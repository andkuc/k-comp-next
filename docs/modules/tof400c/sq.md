---
slug: tof400c
driverId: tof400c
componentId: vl53l1x
icon: "🎯"
locale: sq
title: "Sensori i Distancës me Lazer Time-of-Flight (TOF400C/VL53L1X)"
runningHeader: "K-Comp V2 – Sensori i Distancës me Lazer TOF400C/VL53L1X dhe kcomp_tof400c.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, Linja I2C (SDA/SCL), Adresa parazgjedhur 0x29, Lazer IR 940 nm Klasa 1"
flowDir: in
flow:
  - "Lazer Infra i Kuq"
  - "Objekti i Synuar"
  - "Marrësi SPAD"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Koha e vajtje-ardhjes së lazerit 940 nm Klasa 1 (~10 ns në 1.5 m) kthehet në mm me Përzgjedhje Dinamike SPAD."
hardwarePitfalls:
  - id: tof400c-hw-crosstalk-cap
    severity: critical
    category: physics
    text: "Hiqni çdo film mbrojtës ose kapak të zi mbi optikë; nëse lazeri prek plastikën shfaqet interferenca optike („muri 20 cm“)."
  - id: tof400c-hw-sunlight-and-min
    severity: warning
    category: physics
    text: "Drita direkte e diellit verbon marrësin SPAD 940 nm (jashtë përdorni TOF400C_MODE_SHORT), dhe objektet nën 40 mm janë në zonën e verbër."
ideas:
  - "Metër lazer në OLED"
  - "Numërues njerëzish në hyrje"
  - "Shmangie pengesash për robot"
---

## Hardware & Physics

### 🎯 Çfarë është?

**TOF400C** është një modul matjeje për distanca të gjata i ndërtuar rreth çipit **VL53L1X**. Ai funksionon si një sistem *LIDAR (Light Detection and Ranging)*, duke matur distanca deri në `400 cm` me rezolucion `mm`.

### ⚡ Shpjegimi Elektrik

Ndryshe nga sensorët me ultratinguj (p.sh. *HC-SR04*) që përdorin zërin, ky është një sensor optik *Time-of-Flight (ToF)*.

- **Lazeri:** Lëshon pulse të shpejta drite lazer infra të kuqe `940 nm`, të padukshme dhe të sigurta për sytë (Klasa 1).
- **Kronometri:** Përdor një matricë shumë të ndjeshme *SPAD (Single Photon Avalanche Diode)* për të zbuluar dritën që kthehet nga objekti. Duke matur nanosekondat e kthimit të dritës, llogarit distancën!
- __Shembull:__ Nëse vendosni dorën `1.5 m` larg sensorit, pulsi i lazerit udhëton `3.0 m` gjithsej. Koha e vajtje-ardhjes është rreth `10 ns`.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x29` (`TOF400C_I2C_ADDR`).
- **Tensioni:** Punon në **5V**.
- **Rrjedha e Sinjalit:** Lazer Infra i Kuq ➔ Objekti i Synuar ➔ Marrësi SPAD ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_tof400c.h`

Kjo bibliotekë menaxhon parametrat e rregullimit dhe përshtatjen dinamike të ndjeshmërisë (DSS) që kërkon çipi VL53L1X. Ajo drejton lazerin në sfond (periodë `50 ms`, parazgjedhur `TOF400C_MODE_LONG`) dhe kthen rezultatet.

**Përdorimi:** `#include <kcomp_tof400c.h>`

### 📦 Struktura e të Dhënave

Ndryshe nga sensorët që japin një numër të vetëm (si `int`), kjo bibliotekë kthen një `struct` (paketë variablash). Kur thirrni `getTOF400CData()`, merrni:

| Fusha | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true` nëse pulsi i lazerit u reflektua me sukses dhe vlera në `distanceMM` është e vlefshme. |
| `distanceMM` | `uint16_t` | Distanca deri te objektivi në milimetra (`mm`). |

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initTOF400C(uint8_t address = TOF400C_I2C_ADDR)` | **Setup:** Nis I²C, kontrollon ID-në e pajisjes (`0xEACC`), nis firmware-in dhe zbaton parametrat.<br />▪ Kthen `true` nëse është lidhur, `false` nëse mungon. |
| `void setTOF400CMode(TOF400CMode mode)` | **Konfigurimi:** Ndryshon rrezen maksimale të lazerit.<br />▪ `mode`: Përdorni `TOF400C_MODE_SHORT` (`~1.3 m`), `TOF400C_MODE_MEDIUM` (`~3.0 m`) ose `TOF400C_MODE_LONG` (`~4.0 m`). |
| `TOF400CData getTOF400CData()` | **Lexo të Dhënat:** Kontrollon nëse është kthyer një puls i ri dhe jep strukturën `TOF400CData`. |

### 📝 Program Shembull

Ky program inicializon sensorin dhe printon vazhdimisht distancën e objektit më të afërt në Serial Monitor.

```c
#include <kcomp_tof400c.h>

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("K-Comp Laser LIDAR System");

  if (!initTOF400C()) { // 1. Inicializo harduerin e sensorit
    Serial.println("Error: TOF400C not found. Check I2C wiring!");
    while(1); // Ndalo ketu
  }
  // setTOF400CMode(TOF400C_MODE_SHORT); // Opsional: vendos short/medium
}

void loop() {
  // 2. Lexo sensorin; matja ne sfond ecen automatikisht
  TOF400CData laser = getTOF400CData();

  // 3. Printo vetem kur nje puls i ri kthehet me sukses
  if (laser.isValid) {
    Serial.print("Distance: "); Serial.print(laser.distanceMM);
    Serial.println(" mm");
  }
  // Nuk duhet delay()! Kontrolli isValid menaxhon kohen natyrshem.
}
```

💡 **Provoje vetë:** Programin e plotë **TOF400C_LaserRanging** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **„Muri 20cm“ (Interferenca Optike):**
  Nëse sensori punon saktë vetëm nga `0–20 cm`, keni *Interferencë Optike (Optical Crosstalk)*.
  **Zgjidhja:** Hiqni kapakun e zi (ose filmin mbrojtës) mbi sensor. Lazeri po prek skajin e plastikës.
- **Problemi i „Verbërisë nga Dielli“:**
  Nëse e nxirrni sensorin jashtë në një ditë me diell, mund të tregojë `0 mm` ose të ngrijë.
  **Arsyeja:** Dielli prodhon sasi të mëdha rrezatimi infra të kuq. Jashtë, sensori mbingarkohet nga drita infra e kuqe e ambientit dhe verbohet.
  **Zgjidhja:** Sensorët ToF punojnë më mirë brenda. Nëse duhet ta përdorni jashtë, ulni ndjeshmërinë duke thirrur `setTOF400CMode(TOF400C_MODE_SHORT)` në `setup()`.
- **Zona e Verbër e Distancës Minimale:**
  Sensori kërkon të paktën `40 mm` hapësirë fizike që të funksionojë saktë.

## Lab Tasks

1. **Metër me Lazer:** Ekzekutoni `TOF400C_LaserRanging` në `115200` baud dhe krahasoni `distanceMM` me një vizore në `100 mm`, `500 mm` dhe `1500 mm`.
2. **Krahasimi i Rrezeve:** Ndërroni midis `TOF400C_MODE_SHORT`, `TOF400C_MODE_MEDIUM` dhe `TOF400C_MODE_LONG` pranë një dritareje të ndritshme për të krahasuar qëndrueshmërinë.
3. **Alarm Parkimi:** Lidhni `distanceMM` (`40–500 mm`) me zona LED (`Gjelbër > 300 mm`, `Verdhë 150–300 mm`, `Kuqe < 150 mm`) ose sinjale zanore më të shpeshta.
