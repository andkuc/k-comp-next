---
slug: aht10
driverId: aht10
componentId: aht10
icon: "💧"
locale: sq
title: "Sensori i Temperaturës & Lagështisë (AHT10)"
runningHeader: "K-Comp V2 – Sensori i Temperaturës & Lagështisë AHT10 dhe kcomp_aht10.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "3.3V ose 5V, Linja I2C (SDA/SCL), Adresa parazgjedhur 0x38 (Alt 0x39)"
flowDir: in
flow:
  - "Ajri i Ambientit"
  - "Sensori AHT10"
  - "ADC"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Konvertimi i brendshëm 20-bitësh jep lexime dixhitale të kalibruara përmes I2C."
hardwarePitfalls:
  - id: aht10-hw-conversion-wait
    severity: warning
    category: timing
    text: "AHT10 kërkon të paktën 75 ms për çdo matje të brendshme (drejtuesi pret 80 ms për lexim)."
  - id: aht10-hw-self-heating
    severity: warning
    category: physics
    text: "Leximi i pandërprerë pa pauza ngroh çipin; matni vetëm një herë çdo 2 deri 5 sekonda."
  - id: aht10-hw-i2c-address
    severity: tip
    category: wiring
    text: "Adresa parazgjedhur I2C është 0x38 (AHT10_ADDR_DEFAULT); adresa alternative 0x39 është e disponueshme me AHT10_ADDR_ALT."
ideas:
  - "Monitor inteligjent i komoditetit të ajrit"
  - "Kontrollues lagështie për serrë"
  - "Testues i lagështisë së frymëmarrjes"
---

## Hardware & Physics

### 💧 Çfarë është?

**AHT10** është një sensor dixhital me saktësi të lartë që mat dy faktorë mjedisorë: __Temperaturën e Ambientit__ (nxehtësinë) dhe __Lagështinë Relative__ (lagështinë në ajër). Ai është më i saktë dhe më i besueshëm se sensorët e vjetër analogë, sepse i përpunon të dhënat brenda vetes përpara se t'ia dërgojë mikrokontrolluesit.

### ⚡ Shpjegimi Elektrik

Sensori përdor një element të posaçëm kapacitiv për të zbuluar lagështinë dhe një gjysmëpërçues për të matur nxehtësinë.

- __Lagështia Relative (RH):__ Mat sa avull uji gjendet në ajër krahasuar me sasinë maksimale që ajri mund të mbajë në atë temperaturë (`0%` deri `100%`).
- __Saktësia Dixhitale:__ *AHT10* i konverton matjet brenda në vlera dixhitale 20-bitëshe të paketuara në një kornizë 6-bajtëshe I²C. Kështu, leximi mbetet i saktë edhe nëse telat janë të gjatë ose pranë elektronikës tjetër.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x38` (`AHT10_ADDR_DEFAULT`, alt `0x39` me `AHT10_ADDR_ALT`).
- **Tensioni Logjik:** `3.3V` ose `5V`
- **Rrjedha e Sinjalit:** Ajri i Ambientit ➔ Sensori AHT10 ➔ ADC ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_aht10.h`

Kjo bibliotekë thjeshton matematikën 20-bitëshe dhe komandat I²C në funksione të lehta për t'u përdorur.

**Përdorimi:** `#include <kcomp_aht10.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initAHT10(uint8_t address = AHT10_ADDR_DEFAULT)` | **Setup:** Nis linjën I²C dhe dërgon komandën e kalibrimit. **Duhet** të thirret një herë në `setup()`.<br />▪ `address`: Opsionale `0x38` (`AHT10_ADDR_DEFAULT`) ose `0x39` (`AHT10_ADDR_ALT`).<br />▪ Kthen `true` nëse është i lidhur, `false` nëse mungon. |
| `float getAHT10Temperature()` | **Lexo Temp:** Kthen temperaturën aktuale në `°C` si numër dhjetor (ose `NAN` në gabim I²C). |
| `float getAHT10Humidity()` | **Lexo Lagështinë:** Kthen lagështinë relative aktuale në `%` (ose `NAN` në gabim I²C). |
| `bool resetAHT10()` | **Reset:** Kryen një „Soft Reset“ për të rinisur sensorin. |

### 📝 Program Shembull

Ky program inicializon sensorin dhe printon temperaturën dhe lagështinë në Serial Monitor çdo dy sekonda.

```c
#include <kcomp_aht10.h>

void setup() {
    Serial.begin(115200);

    // 1. Inicializo harduerin e sensorit
    if (!initAHT10()) {
        Serial.println("Error: AHT10 not found on I2C bus.");
        while (1);
    }

    Serial.println("AHT10 System Online!");
}

void loop() {
    // 2. Lexo Temperature
    float temp = getAHT10Temperature();

    // 3. Lexo Lageshtine
    float hum = getAHT10Humidity();

    // 4. Shfaq rezultatet
    Serial.print("Room Temp: ");
    Serial.print(temp);
    Serial.println(" *C");

    Serial.print("Humidity:  ");
    Serial.print(hum);
    Serial.println(" %");
    Serial.println("--------------------");

    // Prit 2 sekonda per te shmangur vete-ngrohjen
    delay(2000);
}
```

💡 **Provoje vetë:** Programin e plotë **AHT10_ReadClimate** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Prit për Matjen__
  AHT10 është një pajisje me saktësi të lartë që ka nevojë për kohë për të „menduar“. Sa herë kërkoni një lexim, sensori kërkon të paktën `75ms` për të përfunduar llogaritjet e brendshme para se të dërgojë të dhënat.
  **Zgjidhja:** Biblioteka e menaxhon këtë me një `delay(80)` për çdo lexim (`~160ms` kur lexoni si temperaturën ashtu edhe lagështinë), ndaj shmangni thirrjen e këtyre funksioneve në laqe shumë të shpejta ose krahas callbacks të butonave pa hapësirë kohore.
- __Vetë-Ngrohja__
  Nëse e lexoni sensorin vazhdimisht pa pauza, rryma elektrike që kalon nëpër të mund ta ngrohë lehtë çipin.
  **Zgjidhja:** Për matjen më të saktë, bëni lexim vetëm një herë çdo 2 deri 5 sekonda.
- __Gjendja Singleton e Adresës__
  Thirrja e dytë e `initAHT10()` mbishkruan adresën statike I²C (`0x38` ose `0x39`), ndaj vetëm një sensor AHT10 mund të jetë aktiv për program.

## Lab Tasks

1. **Monitor Live i Klimës:** Ekzekutoni `AHT10_ReadClimate` në `115200` baud dhe vëzhgoni rritjen e lagështisë kur fryni lehtë pranë sensorit.
2. **Interval Jobllokues:** Zëvendësoni `delay(2000)` me një kohëmatës `millis()` (çdo `3000 ms`) që detyrat e tjera të vazhdojnë pa u ndalur.
3. **Sinjalizim Ajrosjeje:** Printoni `"Ventilate!"` kur lagështia relative kalon `65%` dhe testoni kontrollin `isnan()` kur shkëputni `SDA`.
