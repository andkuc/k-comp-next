---
slug: bmi160
driverId: bmi160
componentId: bmi160
icon: "🧭"
locale: sq
title: "Sensori i Lëvizjes me 6 Boshte (BMI160)"
runningHeader: "K-Comp V2 – Sensori i Lëvizjes me 6 Boshte BMI160 dhe kcomp_bmi160.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "5V (rregullator 3.3V në modul), Linja I2C (SDA/SCL), Adresa parazgjedhur 0x69 (Alt 0x68)"
flowDir: in
flow:
  - "Lëvizja"
  - "Çipi BMI160"
  - "Tension Analog / ADC"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Graviteti ankoron Pitch & Roll në mënyrë dixhitale; Yaw integrohet numerikisht nga gyroZ."
hardwarePitfalls:
  - id: bmi160-hw-address-sdo
    severity: warning
    category: wiring
    text: "Adresa parazgjedhur I2C është 0x69 (SDO i lirë/HIGH); modulet me SDO në LOW përdorin 0x68."
  - id: bmi160-hw-yaw-drift
    severity: warning
    category: physics
    text: "Graviteti nuk mat rrotullimin e sheshtë, ndaj Yaw (angleZ) zhvendoset ngadalë dhe kërkon lexim të shpejtë (<= 50 ms)."
ideas:
  - "Labirint me sferë i kontrolluar me anim në OLED"
  - "Nivel dixhital (libelë)"
  - "Numërues hapash / zar që hidhet me tundje"
---

## Hardware & Physics

### 🧭 Çfarë është?

**BMI160** është një njësi matëse inerciale (IMU) me „6 boshte“. Ai përmban dy sensorë në një paketim të vogël: një __Akselerometër me 3 boshte__ (graviteti dhe pjerrësia) dhe një __Xhiroskop me 3 boshte__ (shpejtësia e rrotullimit). Kjo ju lejon të zbuloni nëse pajisja anohet, tundet ose rrotullohet dhe të merrni këndet __X__, __Y__ dhe __Z__.

### ⚡ Shpjegimi Elektrik

- **Akselerometri:** Mat forcën e gravitetit (`9.81 m/s²`). Duke parë drejtimin ku tërheq graviteti, çipi llogarit **Pitch** dhe **Roll**.
- **Xhiroskopi:** Mat sa shpejt rrotullohet pajisja në gradë për sekondë. Ndryshe nga akselerometri, nuk varet nga graviteti; ndjen vetëm lëvizjen rrotulluese.
- **Komunikimi:** Përdor **protokollin I²C** dhe ndan telat `SDA` dhe `SCL` me ekranin.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x69` (`BMI160_ADDR_DEFAULT`, alt `0x68` me `BMI160_ADDR_ALT` kur `SDO` është LOW).
- **Tensioni Logjik:** `5V` (modul me rregullator të brendshëm `3.3V`).
- **Rrjedha e Sinjalit:** Lëvizja ➔ Çipi BMI160 ➔ Tension Analog / ADC ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_bmi160.h`

Kjo bibliotekë kryen trigonometrinë e nevojshme për të kthyer forcat G të papërpunuara në gradë pjerrësie.

**Përdorimi:** `#include <kcomp_bmi160.h>`

### 📦 Struktura e të Dhënave

Kur thirrni `getBMI160Data()`, merrni një strukturë `BMI160Data` që përmban:

| Fusha | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `accelX` / `Y` / `Z` | `float` | Nxitimi i papërpunuar në `m/s²`. |
| `gyroX` / `Y` / `Z` | `float` | Shpejtësia këndore e papërpunuar në `°/s`. |
| `angleX` | `float` | Pitch: Pjerrësia para/prapa në gradë. |
| `angleY` | `float` | Roll: Pjerrësia majtas/djathtas në gradë. |
| `angleZ` | `float` | Yaw: Rrotullimi majtas/djathtas (drejtimi) në gradë. |
| `temperature` | `float` | Temperatura e brendshme e çipit në `°C`. |

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initBMI160(uint8_t address = BMI160_ADDR_DEFAULT)` | **Setup:** Inicializon sensorin (`0x69` parazgjedhur ose `0x68` me `BMI160_ADDR_ALT`). Duhet thirrur në `setup()`.<br />▪ Kthen `true` nëse sensori u inicializua me sukses (ID e çipit `0xD1`). |
| `BMI160Data getBMI160Data()` | **Lexo:** Kthen të dhënat më të fundit të lëvizjes, këndeve dhe temperaturës. |
| `void resetBMI160Yaw()` | **Reset:** Kthen këndin Z (Yaw) përsëri në zero. |

### 📝 Program Shembull

Ky program lexon këndet e pjerrësisë nga BMI160 dhe i printon në Serial Monitor.

```c
#include <kcomp_bmi160.h>

void setup() {
  Serial.begin(115200);

  // --- KONTROLLI I INICIALIZIMIT ---
  // initBMI160() kthen 'true' nese gjendet Chip ID (0xD1).
  // Ndalojme programin nese sensori mungon.
  if (!initBMI160()) {
    Serial.println("CRITICAL ERROR: BMI160 sensor not found!");
    Serial.println("1. Check SDA/SCL wiring.");
    Serial.println("2. Check if the module has power (VCC/GND).");
    // Ndalo programin ketu (cikel i pafundem).
    while(1);
  }
  Serial.println("Motion Sensor Ready!");
}

void loop() {
  // 1. Merr te dhenat me te fundit
  BMI160Data data = getBMI160Data();

  // 2. Printo kendet
  Serial.print("Pitch: "); Serial.print(data.angleX);
  Serial.print(" | Roll: "); Serial.println(data.angleY);

  // 3. Shembull logjike: Pjerrtesia ne veprim
  if (data.angleX > 30) { Serial.println("Action: MOVING FORWARD"); }
  else if (data.angleX < -30) { Serial.println("Action: BRAKING"); }

  // E RENDESISHME: Per kend te sakte Z (Yaw), mbajeni loop() te shpejte!
  delay(50);
}
```

💡 **Provoje vetë:** Programin e plotë **BMI160_TiltAndYaw** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

Ekziston një ndryshim i madh në mënyrën se si biblioteka llogarit këndet X/Y dhe këndin Z:

- __Pitch & Roll (X dhe Y):__ Përdorin gravitetin si „spirancë“. Janë shumë të qëndrueshme dhe nuk zhvendosen kurrë.
- __Yaw (Z):__ Graviteti nuk ndryshon kur e rrotulloni sensorin sheshtas mbi tavolinë. Prandaj biblioteka duhet ta vlerësojë këndin Z duke mbledhur shpejtësitë e xhiroskopit me kohën (integrim numerik me zonë të vdekur `1.0 °/s`).
- **Pasojet:** Për shkak të gabimeve të vogla matematikore që mblidhen, këndi Z do të „zhvendoset“ ngadalë edhe kur sensori rri palëvizur. Vendosni një buton në kod për të thirrur herë pas here `resetBMI160Yaw()`. Për më tepër, duhet ta thirrni `getBMI160Data()` të paktën çdo __50ms__ për lexime të pranueshme të këndit Z.
- **Adresa `0x69` vs. `0x68`:** Nëse `initBMI160()` kthen `false`, kontrolloni lidhjet `SDA`/`SCL` dhe provoni `initBMI160(BMI160_ADDR_ALT)` (`0x68`) në rast se `SDO` është në LOW.

## Lab Tasks

1. **Nivelues Dixhital:** Printoni `angleX` dhe `angleY` në `115200` baud dhe ndizni një LED sa herë që të dy këndet mbeten brenda `±3°`.
2. **Drejtimi Yaw & Reset:** Printoni `angleZ` çdo `20 ms` dhe lidhni një buton që thërret `resetBMI160Yaw()` për të zeruar drejtimin para një rrotullimi `90°`.
3. **Detektor Tundjeje:** Llogarisni madhësinë e nxitimit nga `accelX`, `accelY` dhe `accelZ` dhe jepni një paralajmërim në Serial kur tundja tejkalon `18 m/s²`.
