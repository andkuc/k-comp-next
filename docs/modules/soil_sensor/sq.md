---
slug: soil_sensor
driverId: soil_sensor
componentId: soil-moisture
icon: "🌱"
locale: sq
title: "Sensori Kapacitiv i Lagështisë së Tokës (v1.2)"
runningHeader: "K-Comp V2 – Sensori Kapacitiv i Lagështisë së Tokës v1.2 dhe kcomp_soil_sensor.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, Pin Analog (p.sh. A0 ose A3), dalje tensioni analog e anasjelltë"
flowDir: in
flow:
  - "Lagështia e Tokës"
  - "Gjurmët PCB (Kondensator)"
  - "Qarku 555 Timer"
  - "Tensioni Analog"
  - "ADC"
  - "MCU"
flowNote: "Më shumë ujë në tokë rrit kapacitetin dhe ul tensionin analog në dalje."
hardwarePitfalls:
  - id: soil-hw-inverted-output
    severity: warning
    category: physics
    text: "Ajri i thatë jep tension të LARTË analog, ndërsa uji jep tension të ULËT (kurbë e anasjelltë)."
  - id: soil-hw-tolerance-calibration
    severity: warning
    category: api
    text: "Modulet ekonomike v1.2 ndryshojnë shumë nga njëri-tjetri; matni sondën tuaj të thatë dhe në ujë para kalibrimit."
  - id: soil-hw-submerge-limit
    severity: critical
    category: wiring
    text: "Futni vetëm majat e poshtme të veshura deri te vija e bardhë — mos zhytni elektronikën e sipërme ose lidhësin."
ideas:
  - "Monitor inteligjent bime „Më ujit!“"
  - "Krahasim lagështie për dy bimë (deri 2 sonda)"
  - "Ujitje automatike me servo"
---

## Hardware & Physics

### 🌱 Çfarë është?

Ky **Sensor Kapacitiv i Lagështisë së Tokës** është një sensor i fortë dhe rezistent ndaj korrozionit që mat sa ujë ka në tokë ose dhe. Ndryshe nga sensorët më të vjetër e më të lirë që kalojnë rrymë direkt nëpër tokë (gjë që i bën të ndryshken e të treten brenda pak ditësh), ky sensor vepron si një kondensator i madh, duke e bërë praktikisht të pashkatërrueshëm në përdorim normal.

### ⚡ Shpjegimi Elektrik

Sensori përdor një qark me frekuencë të lartë për të zbuluar lagështinë pa i ekspozuar kurrë pjesët metalike direkt në ujë.

- __Kapaciteti:__ Dy majat e zeza që futen në dhe krijojnë një fushë elektromagnetike të padukshme. Uji ka konstantë dielektrike shumë të lartë, ndaj e ndryshon fort këtë fushë.
- __Konvertimi analog:__ Një mikroçip në pllakë (tajmer `555`) mat këtë ndryshim dhe e kthen në tension analog. Sa më shumë ujë të ketë, aq më i ulët është tensioni në dalje!

### Fakte Kryesore Harduerike

- **Lidhja:** Pin Analog (p.sh. `A0` ose `A3`).
- **Tensioni:** `5V`
- **Rrjedha e Sinjalit:** Lagështia e Tokës ➔ Gjurmët PCB (Kondensator) ➔ Qarku 555 Timer ➔ Tensioni Analog ➔ ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_soil_sensor.h`

Kjo bibliotekë thjeshton leximin analog, zbut zhurmën elektrike (duke mesataruar 5 lexime) dhe kryen llogaritjen e anasjelltë për një vlerë të pastër `0-100%`. Gjithashtu mbështet kalibrimin softuerik.

**Përdorimi:** `#include <kcomp_soil_sensor.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initSoilSensor(uint8_t pin)` | **Setup:** Inicializon pinin analog të caktuar (p.sh. `A0` ose `A3`) si hyrje. **Duhet** të thirret një herë në `setup()`. |
| `void setSoilSensorCalibration(uint16_t dryRaw, uint16_t wetRaw)` | **Kalibro:** Harton vlerat e papërpunuara unike të sensorit në `0%` dhe `100%`. Kaloni vlerën kur është i thatë (`dryRaw`, parazgjedhur `800`) dhe kur është në ujë (`wetRaw`, parazgjedhur `300`). Thirrja `setSoilSensorCalibration(560, 220);` jep rezultate të pranueshme për sondat tipike v1.2. |
| `uint16_t getSoilSensorRaw()` | **Lexo të Papërpunuar:** Mesataron 5 lexime (`~8ms`) dhe kthen vlerën 10-bitëshe analoge (`0-1023`) nga konvertuesi Analog-Dixhital (ADC) i mikrokontrolluesit. |
| `uint8_t getSoilSensorMoisture()` | **Lexo Lagështinë:** Llogarit dhe kthen nivelin e kalibruar të lagështisë në përqindje (`0%` deri `100%`). |

### 📝 Program Shembull

Ky program inicializon sensorin me vlera personale kalibrimi dhe printon vlerën e papërpunuar krahas përqindjes së lexueshme çdo sekondë.

```c
#include <kcomp_soil_sensor.h>

void setup() {
    Serial.begin(115200);

    // 1. Inicializo sensorin ne Pinin Analog 0
    initSoilSensor(A0);

    // 2. Vendos vlerat tuaja te kalibrimit!
    // Vlera shembull: Ajer i thate = 560, Gote me uje = 220
    setSoilSensorCalibration(560, 220);

    Serial.println("K-Comp Soil Monitor Online!");
}

void loop() {
    // 3. Lexo Vleren e Paperpunuar Harduerike
    uint16_t raw_val = getSoilSensorRaw();

    // 4. Lexo Perqindjen e Llogaritur
    uint8_t moisture = getSoilSensorMoisture();

    // 5. Shfaq rezultatet
    Serial.print("Raw Analog: ");
    Serial.print(raw_val);
    Serial.print("  |  Moisture: ");
    Serial.print(moisture);
    Serial.println(" %");

    // Prit 1 sekonde para kontrollit tjeter
    delay(1000);
}
```

💡 **Provoje vetë:** Programin e plotë **SoilSensor_ReadMoisture** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Gracka e „Logjikës së Anasjelltë“__
  Natyrshëm mendohet se më shumë ujë do të thotë numër më i madh. Ky sensor bën krejt të kundërtën.
  **Zgjidhja:** Për shkak të qarkut të brendshëm tajmer, ajri i thatë jep tension të lartë, ndërsa zhytja në ujë jep tension të ulët. Biblioteka e bën automatikisht këtë llogaritje të anasjelltë me vlerat e kalibrimit që jepni!
- __Zhvendosja e Kalibrimit__
  Meqë këto janë module harduerike ekonomike, tolerancat e prodhimit ndryshojnë shumë. Dy sensorë identikë mund të japin vlera bazë krejt të ndryshme (parazgjedhjet e bibliotekës janë `800` i thatë / `300` i lagur).
  **Zgjidhja:** Mos u besoni numrave „të librit“. Testoni fizikisht sensorin tuaj në ajër të thatë dhe në një gotë me ujë (vetëm deri te vija e bardhë — mbani elektronikën e sipërme të thatë!) për të gjetur vlerat unike, pastaj futini te `setSoilSensorCalibration()`.
- __Gjendja Singleton__
  Ky drejtues ruan një pin statik dhe një çift kalibrimi, ndaj vetëm një sondë lagështie mund të jetë aktive për program.

## Lab Tasks

1. **Kalibrimi me Dy Pika:** Ekzekutoni `SoilSensor_ReadMoisture`, shënoni `getSoilSensorRaw()` në ajër të thatë dhe në gotë me ujë (deri te vija e bardhë), dhe përditësoni `setSoilSensorCalibration(dryRaw, wetRaw)`.
2. **Alarm për Bimë të Etur:** Printoni `"Water me!"` kur `getSoilSensorMoisture()` bie nën `30%` dhe `"Soil OK"` vetëm kur ngjitet mbi `40%` (histerezë).
3. **Testi Tokë kundrejt Ujit:** Krahasoni vlerën e papërpunuar në dhe të lagur me ujin e rubinetit dhe shënoni pse xhepat e ajrit ulin kapacitetin.
