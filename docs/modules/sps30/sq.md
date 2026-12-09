---
slug: sps30
driverId: sps30
componentId: sps30
icon: "🌫️"
locale: sq
title: "Sensori i Grimcave & Cilësisë së Ajrit (SPS-30)"
runningHeader: "K-Comp V2 – Sensori i Grimcave & Cilësisë së Ajrit SPS-30 dhe kcomp_sps30.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V (~60 mA ventilator + lazer), Linja I2C (SDA/SCL), Adresë fikse 0x69 (SEL në GND)"
flowDir: in
flow:
  - "Ajri"
  - "Ventilatori i Brendshëm"
  - "Rrezja Lazer"
  - "Fotodioda"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Shpërndarja e dritës lazer numëron dhe mat grimcat në ajër me ~1 Hz përmes I2C."
hardwarePitfalls:
  - id: sps30-hw-sel-gnd
    severity: critical
    category: wiring
    text: "Pini 4 (SEL) në lidhësin e SPS30 DUHET të lidhet me GND për I2C; i palidhur zgjedh modalitetin UART."
  - id: sps30-hw-5v-power
    severity: warning
    category: power
    text: "Kërkon furnizim të qëndrueshëm 5V (~60 mA vazhdimisht, ~80 mA në nisje të ventilatorit); 3.3V nuk mjafton."
  - id: sps30-hw-16bit-cap
    severity: tip
    category: api
    text: "Në modalitetin 16-bitësh, dendësia ekstreme e grimcave (p.sh. tym qiriu) ngop leximet në 65535."
ideas:
  - "Semafor i cilësisë së ajrit në klasë"
  - "Detektor tymi nga printeri 3D / saldimi"
  - "Regjistrues portativ i pluhurit"
---

## Hardware & Physics

### 🌫️ Çfarë është?

**SPS-30** është një numërues optik grimcash i nivelit shkencor. Ai vepron si një *monitor i cilësisë së ajrit*, duke thithur ajrin e ambientit për të __matur grimcat mikroskopike të pluhurit__, __tymit__ dhe __polenit__ që pluskojnë rreth nesh.

### ⚡ Shpjegimi Elektrik

Një ventilator brenda sensorit thith ajrin përmes një dhome matëse. Ndërsa ajri kalon, një __rreze lazer__ ndriçon grimcat.

- **Shpërndarja e Lazerit:** Kur një grimcë kalon përmes lazerit, një fotodiodë kap këtë dritë. Duke matur shkëlqimin, sensori e di sa e madhe ishte grimca!
- **Kategorizimi:** I rendit grimcat sipas madhësisë: `PM1.0` (tym shumë i imët), `PM2.5` (pluhur i imët/tyme shkarkimi), `PM4.0` dhe `PM10.0` (polen i madh/pluhur i trashë).

### Fakte Kryesore Harduerike:

- **Lidhja:** Linja I²C (`SDA`/`SCL`) me pinin e ndërfaqes `SEL` të lidhur në `GND`.
- **Adresa Parazgjedhur:** `0x69` (`SPS30_I2C_ADDR`).
- **Tensioni:** Punon me **5V**.
- **Rrjedha e Sinjalit:** Ajri ➔ Ventilatori i Brendshëm ➔ Rrezja Lazer ➔ Fotodioda ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_sps30.h`

Analizimi i të dhënave të papërpunuara nga sensori është i vështirë. Kjo bibliotekë merret me leximin, analizimin dhe matematikën.

**Përdorimi:** `#include <kcomp_sps30.h>`

### 📦 Struktura e të Dhënave

Ndryshe nga sensorët e tjerë që japin një numër të vetëm (si `int`), biblioteka ju jep një `struct` (paketë variablash). Kur thirrni `getSPS30Data()`, merrni një paketë me të gjitha këto:

| Fusha(t) | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true` nëse të dhënat u shkarkuan me sukses. |
| `pm1_0`, `pm2_5`, `pm4_0`, `pm10_0` | `uint16_t` | **Përqendrimi i Masës:** Pesha e grimcave në `µg/m³`. |
| `nc0_5`, `nc1_0`, `nc2_5`, `nc4_0`, `nc10_0` | `uint16_t` | **Përqendrimi i Numrit:** Numri i grimcave për `cm³`. |
| `typicalParticleSizeUm` | `float` | Madhësia mesatare e grimcave në ajër në `µm`. |

### 🔠 Enums (Kategoritë e Zgjuara)

Para se të lexoni të dhënat, njihuni me kategoritë (`enum`) që biblioteka përdor për të përshkruar ajrin:

- **SPS30AirQuality:** Përfaqëson indeksin zyrtar *US EPA Air Quality Index*. Vlerat e mundshme: `SPS30_AQI_GOOD`, `SPS30_AQI_MODERATE`, `SPS30_AQI_UNHEALTHY_SENSITIVE`, `SPS30_AQI_UNHEALTHY`, `SPS30_AQI_VERY_UNHEALTHY`, `SPS30_AQI_HAZARDOUS`.
- **SPS30PollutionSource:** Vlerëson burimin e ndotjes bazuar në madhësinë e grimcave. Vlerat: `SPS30_SOURCE_CLEAN`, `SPS30_SOURCE_COMBUSTION`, `SPS30_SOURCE_DUST`, `SPS30_SOURCE_MIXED`.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initSPS30(uint8_t address = SPS30_I2C_ADDR)` | **Setup:** Nis I²C dhe ndez ventilatorin e brendshëm të sensorit.<br />▪ `address`: Adresë opsionale 7-bitëshe I²C (parazgjedhur `SPS30_I2C_ADDR` = `0x69`).<br />▪ Kthen `true` nëse është i lidhur, `false` nëse mungon. |
| `SPS30Data getSPS30Data()` | **Lexo të Dhënat:** Kërkon të dhëna të reja nga sensori dhe kthen strukturën `SPS30Data` të përshkruar më lart. |
| `uint8_t getSPS30AirQualityLevel()` | **AQI i Zgjuar:** Kthen një enum që përfaqëson indeksin zyrtar *US EPA* (p.sh. `SPS30_AQI_GOOD`) nga matja e fundit e vlefshme. |
| `uint8_t getSPS30PollutionSource()` | **Detektivi i Zgjuar:** Kthen një enum që vlerëson burimin e ndotjes (p.sh. `SPS30_SOURCE_COMBUSTION`). |
| `uint8_t getSPS30AirQualityScore()` | **Pikëzimi i Pastërtisë:** Kthen një numër të plotë të thjeshtë nga `0` (shumë i ndotur) në `100` (krejtësisht i pastër). |

### 📝 Program Shembull

Ky program inicializon sensorin, merr të dhënat dhe printon cilësinë e ajrit në Serial Monitor.

```c
#include <kcomp_sps30.h>

void setup() {
  Serial.begin(115200); delay(1000);
  Serial.println("K-Comp Smart Air Quality Monitor");
  if (!initSPS30()) { // 1. Inicializo harduerin e sensorit
    Serial.println("Error: SPS30 not found. Check wiring!");
    while(1); // Ndalo ketu
  }
}

void loop() {
  // 2. Lexo Vlerat
  SPS30Data air = getSPS30Data();
  // Perpuno vetem nese te dhenat jane te fresketa dhe te vlefshme
  if (air.isValid) {
    Serial.print("\nPM2.5 Level: "); // 3. Printo vleren PM2.5
    Serial.print(air.pm2_5); Serial.println(" ug/m3");
    Serial.print("Quality Score: "); // 4. Printo piket e pastertise (0-100)
    Serial.print(getSPS30AirQualityScore()); Serial.println(" / 100");
    // 5. Perdor Detektivin e Zgjuar per paralajmerime!
    uint8_t source = getSPS30PollutionSource();
    if (source == SPS30_SOURCE_COMBUSTION) {
      Serial.println("Warning: Smoke or Exhaust detected!");
    } // ... kategori te tjera ne dispozicion
  }
  delay(500); // Prit gjysme sekonde para kontrollit tjeter
}
```

💡 **Provoje vetë:** Programin e plotë **SPS30_ParticulateMonitor** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **„Vija e Drejtë e Qiriut“ (Kufijtë Harduerikë)**
  Nëse shikoni të dhënat e grimcave kur ajri është shumë i ndotur, ato ngjiten shpejt dhe ngrijnë te `65535`. Sensori nuk është i prishur! P.sh. një qiri prodhon sasi gjigante grimcash.
  **Arsyeja:** Për të kursyer memorie (dhe për t'u përshtatur me buferin 32-bajtësh të I²C), kjo bibliotekë e përdor SPS-30 në „Modalitetin 16-bitësh Integer“. Numri më i madh që mund të mbajë një numër 16-bitësh është `65535`.
- **Pini i Modalitetit I²C (`SEL` në `GND`) & Furnizimi 5V**
  SPS-30 mbetet në UART nëse pini 4 (`SEL`) nuk lidhet me `GND`. Kërkon gjithashtu furnizim të qëndrueshëm `5V` për ventilatorin dhe lazerin; lexoni funksionet ndihmëse AQI/burim vetëm pasi `getSPS30Data()` të kthejë `air.isValid == true`.

## Lab Tasks

1. **Spektri i Grimcave:** Ekzekutoni `SPS30_ParticulateMonitor` në `115200` baud dhe krahasoni `pm1_0`, `pm2_5`, `pm10_0` dhe `typicalParticleSizeUm` në ajër normal dhome.
2. **Klasifikimi AQI:** Përdorni `switch` mbi `getSPS30AirQualityLevel()` për të printuar të gjashtë nivelet US EPA nga `GOOD` deri te `HAZARDOUS`.
3. **Detektivi i Burimit:** Krahasoni pluhurin (shkundja e një lecke të thatë) me tymin e një shkrepëseje të shuar dhe vëzhgoni kalimin midis `SPS30_SOURCE_DUST` dhe `SPS30_SOURCE_COMBUSTION`.
