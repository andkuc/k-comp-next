---
slug: tcs34725
driverId: tcs34725
componentId: tcs34725
icon: "🎨"
locale: sq
title: "Sensori i Ngjyrave RGB TCS34725"
runningHeader: "K-Comp V2 – Sensori i Ngjyrave RGB TCS34725 dhe kcomp_tcs34725.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "3.3V deri 5V, Linja I2C (SDA/SCL), Adresa fikse 0x29"
flowDir: in
flow:
  - "Objekti"
  - "Drita e Reflektuar"
  - "Filtrat RGB"
  - "ADC"
  - "Linja I2C"
  - "MCU"
flowNote: "Fotodiodat RGBC me filtër bllokues IR matin dritën e reflektuar nga LED-i i bardhë në bord."
hardwarePitfalls:
  - id: tcs34725-hw-distance
    severity: warning
    category: physics
    text: "Nëse vlerat e ngjyrës janë të rastësishme ose afër zeros, objekti është shumë larg; mbajeni 5 deri 15 mm mbi lenten e zezë."
  - id: tcs34725-hw-fixed-addr
    severity: warning
    category: wiring
    text: "TCS34725 përdor adresën fikse I2C 0x29; kujdes nga përplasjet e adresës me sensorët lazer ToF në të njëjtën linjë."
ideas:
  - "Ndarës ngjyrash për karamele"
  - "Lojë kuizi me ngjyra"
  - "Robot ndjekës i zonave me ngjyra"
---

## Hardware & Physics

### 🎨 Çfarë është?

**Moduli TCS34725** është një sensor optik që mat përbërjen e dritës. Ndryshe nga një sensor i thjeshtë drite (që mat vetëm errësirë vs. dritë), ky çip përmban një rrjet fotodiodash mikroskopike të mbuluara me **filtra fizikë xhami të kuq, të gjelbër dhe blu**.

### ⚡ Shpjegimi Elektrik

- __„Grila e Kamerës“ (Koha e Integrimit):__ Sensori punon si një kamerë dixhitale. Për të matur ngjyrën, ai hap një „grilë“ elektronike të brendshme, mbledh dritë për një kohë të caktuar (p.sh. `100 milisekonda`) dhe pastaj e mbyll.
- __Skanimi Aktiv (LED-i i Bardhë):__ Për të lexuar ngjyrën e një objekti të ngurtë (si një kub Lego), sensori e ndriçon objektin me dritë të bardhë të pastër dhe mat cilat ngjyra reflektohen në lente.

### Fakte Kryesore Harduerike:

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x29` (`TCS34725_I2C_ADDR`).
- **Tensioni:** Punon në `3.3V` deri `5V`.
- **Rrjedha e Sinjalit:** Objekti ➔ Drita e Reflektuar ➔ Filtrat RGB ➔ Konvertuesi Analog-Dixhital ➔ Linja I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_tcs34725.h`

Kjo bibliotekë menaxhon komunikimin I²C si dhe një algoritëm perceptues HSV për njohjen e ngjyrave.

Kur i kërkoni bibliotekës të vlerësojë një ngjyrë, ajo nuk ju jep një fjalë, por një numër të lidhur me një konstante `ColorCode` në bibliotekë. Janë përcaktuar këto konstante:

`COLOR_UNKNOWN`, `COLOR_BLACK`, `COLOR_WHITE`, `COLOR_GREY`, `COLOR_RED`, `COLOR_DARK_RED`, `COLOR_GREEN`, `COLOR_FOREST_GREEN`, `COLOR_LIME_GREEN`, `COLOR_BLUE`, `COLOR_NAVY_BLUE`, `COLOR_LIGHT_BLUE`, `COLOR_YELLOW`, `COLOR_LIGHT_YELLOW`, `COLOR_ORANGE`, `COLOR_PINK`, `COLOR_BROWN`, `COLOR_PURPLE`, `COLOR_CYAN`

**Përdorimi:** `#include <kcomp_tcs34725.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initColorSensor(uint8_t address = TCS34725_I2C_ADDR)` | **Setup:** Inicializon sensorin (`101 ms`, fitim `4×`). Kthen `true` nëse ka sukses, `false` nëse nuk gjendet.<br />▪ `address`: Adresa opsionale 7-bitëshe I²C (parazgjedhur `0x29`). |
| `void setColorIntegrationTime(uint8_t timeSetting)` | **Setup:** Ndryshon shpejtësinë e ekspozimit. Pranon një makro `COLOR_TIME_...`: `COLOR_TIME_2_4MS`, `COLOR_TIME_24MS`, `COLOR_TIME_50MS`, `COLOR_TIME_101MS` (më e mira për skanim të përgjithshëm), `COLOR_TIME_154MS`, `COLOR_TIME_700MS`. |
| `void setColorGain(uint8_t gainSetting)` | **Setup:** Ndryshon amplifikimin e sensorit (`COLOR_GAIN_1X`, `4X`, `16X`, `60X`). |
| `void calibrateColorEngine(uint16_t blackThreshold, uint16_t whiteThreshold)` | **Setup:** Vendos kufijtë e kanalit për zhurmën dhe shkëlqimin. `250` dhe `10000` janë pikënisje e mirë. |
| `void calibrateWhiteBalance()` | **Setup:** Skanon një sipërfaqe të bardhë për të balancuar kanalet RGB ndaj dritës së ambientit. |
| `void calibrateBlackLevel()` | **Setup:** Skanon një sipërfaqe të zezë për të vendosur pragun e errësirës. |
| `void updateColorSensor()` | **Punëtori:** Duhet thirrur në `loop()`. Kontrollon harduerin dhe përditëson memorien. |
| `uint16_t getColorRed()` | Kthen vlerën e papërpunuar të kuqes. |
| `uint16_t getColorGreen()` | Kthen vlerën e papërpunuar të gjelbrës. |
| `uint16_t getColorBlue()` | Kthen vlerën e papërpunuar të blusë. |
| `uint16_t getColorClear()` | Kthen ndriçimin total të pafiltruar. Përdoret për kalibrim. |
| `uint16_t getColorLux()` | Llogarit ndriçimin e perceptuar nga syri (`Lux`). |
| `uint16_t getColorTemperature()` | Llogarit temperaturën e dritës në Kelvin (`K`). |
| `uint16_t getColorHue()` | **HSV:** Kthen këndin e tonit të ngjyrës në gradë (`0` deri `359`). |
| `uint8_t getColorSaturation()` | **HSV:** Kthen ngopjen e ngjyrës nga `0` në `100%`. |
| `uint8_t getColorBrightness()` | **HSV:** Kthen ndriçimin e perceptuar (Value) nga `0` në `100%`. |
| `uint8_t estimateColor()` | Ekzekuton algoritmin e vlerësimit. Kthen një konstante `ColorCode` (p.sh., `COLOR_RED = 4`). |
| `const char* getColorName(uint8_t colorCode)` | Përkthen kodin `ColorCode` në tekst anglisht. |

### 📝 Program Shembull

Ky program inicializon sensorin dhe printon të dhënat e matura.

```c
#include <kcomp_tcs34725.h>

void setup() {
  Serial.begin(115200);
  if (!initColorSensor()) {
    Serial.println("Hardware Error: Sensor not found. Check wiring!");
    while(1); // Ndalo procesorin
  }
  setColorIntegrationTime(COLOR_TIME_101MS);
  // KALIBRIM STANDARD: Pragu i se Zezes: 250 | Pragu i se Bardhes: 10000
  calibrateColorEngine(250, 10000);
  Serial.println("--- Sensor Initialized & Calibrated ---");
}

void loop() {
  // 1. Mbaj makinen e brendshme te gjendjeve vazhdimisht ne pune
  updateColorSensor();

  // 2. Shfaq nje skanim cdo 2000 milisekonda (2 sekonda)
  static unsigned long lastScan = 0;
  if (millis() - lastScan >= 2000) {
    lastScan = millis();
    // Merr dhe printo gjithe telemetrine ne nje rresht
    Serial.print("RGB: ");
    Serial.print(getColorRed()); Serial.print(", ");
    Serial.print(getColorGreen()); Serial.print(", ");
    Serial.print(getColorBlue());
    Serial.print(" | Clear: "); Serial.print(getColorClear());
    Serial.print(" | Lux: "); Serial.print(getColorLux());
    Serial.print(" | Temp [K]: "); Serial.print(getColorTemperature());
    Serial.print(" Est.: "); Serial.println(getColorName(estimateColor()));
  }
}
```

💡 **Provoje vetë:** Programin e plotë **TCS34725_ColorRecognition** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Sensori „i Verbër“ (Distanca)**
  Nëse vlerat e ngjyrës janë të rastësishme ose afër zeros, objekti është shumë larg.
  **Zgjidhja:** Objekti duhet mbajtur rreth `5` deri `15 mm` mbi lenten e zezë të sensorit.
- **Ndriçimi i Ambientit & Leximi i Parë**
  Drita e dhomës zhvendos vlerësimin e ngjyrave — thirrni `calibrateBlackLevel()` dhe `calibrateWhiteBalance()` në kushtet tuaja reale. Thirrja e parë e `updateColorSensor()` pas init ose ndryshimit të konfigurimit pret deri `160 ms`, ndaj me `COLOR_TIME_700MS` shpërfillni leximin e parë.

## Lab Tasks

1. **Klasifikuesi i Ngjyrave:** Ekzekutoni `TCS34725_ColorRecognition` në `115200` baud dhe testoni objekte të kuqe, të gjelbra, blu, të verdha, të zeza dhe të bardha `5–15 mm` mbi lenten.
2. **Kalibrimi me Dy Pika:** Thirrni `calibrateBlackLevel()` mbi letër të zezë mat dhe `calibrateWhiteBalance()` mbi letër të bardhë në `setup()` dhe krahasoni saktësinë e `estimateColor()`.
3. **Inspektuesi HSV:** Printoni `getColorHue()`, `getColorSaturation()` dhe `getColorBrightness()` krah `getColorName(estimateColor())` për të parë kufijtë e tonit të ngjyrave.
