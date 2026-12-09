---
slug: oled_paged
driverId: oled_paged
componentId: onboard_oled
icon: "🖥️"
locale: sq
title: "Ekran OLED – Modaliteti Paged me Pak RAM (SSD1306)"
runningHeader: "K-Comp V2 – Ekran OLED (Paged) dhe kcomp_oled_paged.h"
pitfallsHeading: "⚠️ Rregullat e Ciklit të Faqeve (Page Loop)"
electrical: "Ekran monokrom 0.96\" 128x64 SSD1306 në linjën I2C (SDA A4, SCL A5, Adresa 0x3C / Alt 0x3D)"
flowDir: out
flow:
  - "MCU"
  - "Linja I2C (SDA/SCL)"
  - "Kontrolluesi SSD1306"
  - "Pikselët OLED 128x64"
flowNote: "Linja me 2 tela I2C dërgon komanda dhe të dhëna 1-bit te SSD1306, i cili ndez 8,192 pikselë vetëndriçues OLED."
hardwarePitfalls:
  - id: oled-hw-i2c-addr
    severity: warning
    category: wiring
    text: "Adresa standarde I2C është 0x3C (alt 0x3D). Ndan A4 (SDA) dhe A5 (SCL) me sensorë të tjerë I2C."
  - id: oled-hw-charge-pump
    severity: tip
    category: power
    text: "Pompa e brendshme e ngarkesës SSD1306 kërkon rreth 100 ms në ndezje për t'u stabilizuar."
ideas:
  - "Panel sensorësh"
  - "Grafik me shtylla live"
  - "Ndërfaqe menuje"
---

## Hardware & Physics

### 🖥️ Çfarë është?

Ekrani **OLED** (Organic Light Emitting Diode) është dalja kryesore vizuale. Ndryshe nga ekranet tradicionale LCD me dritë prapavije, çdo piksel në një ekran OLED është një LED mikroskopik i pavarur që prodhon vetë dritën e tij.

### ⚡ Shpjegimi Elektrik

Ekrani kontrollohet me protokollin **I²C** (Inter-Integrated Circuit). Në vend të `8,192` telave, I²C lejon **MCU**-në të dërgojë mijëra komanda në sekondë vetëm me dy tela:

- **`SDA` (Të dhëna, `A4`):** Transmeton `1`-at dhe `0`-at e figurës.
- **`SCL` (Ora, `A5`):** Një metronom që mban dërguesin dhe marrësin të sinkronizuar.

### Fakte Kryesore Harduerike:

- **Rezolucioni:** **`128` pikselë gjerësi** me **`64` pikselë lartësi** (`1-bit` monokrom: ON e Bardhë ose OFF e Zezë).
- **Adresa I²C:** `0x3C` (`OLED_I2C_ADDRESS`, alternative `0x3D`).
- **Sistemi i Koordinatave:** Origjina **`(0, 0)`** është **Lart-Majtas**; **`X`** rritet **Djathtas** (`0..127`), **`Y`** rritet **Poshtë** (`0..63`).

## Driver & API

### 🗂️ `kcomp_oled_paged.h` [e nevojshme vetëm kur ju mbaron RAM-i!]{.note-accent}

Ndërsa programet tuaja rriten, `kcomp_oled.h` mund të shkaktojë rënie memorieje sepse buferi i saj `1024`-bajtësh merr gjysmën e RAM-it të ATmega328P. `kcomp_oled_paged.h` e ndan ekranin `128×64` në **8 breza horizontalë (faqe)** — secili `128` pikselë i gjerë dhe `8` pikselë i lartë — duke ulur buferin në **`128` bajt** (duke liruar **`896` bajt RAM!**). **Përdorimi:** `#include <kcomp_oled_paged.h>`

### 📉 Ilustrimi i Konceptit Paging

Diagrami më poshtë tregon si ndahet sistemi `128×64` në `8` breza memorieje të pavarur:

```text
         Koordinata X (0 deri 127) ->
       +----------------------------------------------------------+
Faqja 0| Y:  0 deri  7 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 1| Y:  8 deri 15 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 2| Y: 16 deri 23 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 3| Y: 24 deri 31 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 4| Y: 32 deri 39 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 5| Y: 40 deri 47 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 6| Y: 48 deri 55 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
Faqja 7| Y: 56 deri 63 [ Saktesisht 128 x 8 bit = 128 Bajt ]      |
       +----------------------------------------------------------+
```

### ⚙️ Referenca e Funksioneve – Kontrolli i Ciklit Paged

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initDisplay(uint8_t address = OLED_I2C_ADDRESS)` | **Setup:** Konfiguron SSD1306 në Page Addressing Mode (`0x02`), nis pompën e ngarkesës dhe pastron të `8` faqet e GDDRAM. |
| `void firstPage()` | **Fillimi i Ciklit:** Rivendos treguesin në faqen `0` dhe pastron buferin `128`-bajtësh. Thirreni gjithmonë para bllokut të vizatimit. |
| `bool nextPage()` | **Faqja Tjetër:** Dërgon brezin aktual `128`-bajtësh në ekran dhe kalon te faqja pasuese.<br />▪ **Kthen:** `true` derisa mbeten faqe, `false` pasi të `8` faqet janë vizatuar. |

**API e Përbashkët e Grafikës & Tekstit:** Të gjitha format (`drawPixel`, `drawLine`, `drawFastVLine`, `drawFastHLine`, `drawRect`, `fillRect`, `drawCircle`, `fillCircle`, `drawTriangle`, `fillTriangle`), teksti & bitmap (`setCursor`, `printChar`, `printText`, `drawBitmap`), efektet (`getDisplayRotation`, `setDisplayRotation`, `invertDisplay`, `dimDisplay`, `startScrollRight`, `startScrollLeft`, `stopScroll`) dhe makrot `OLED_*` punojnë njësoj brenda ciklit. *(Vetëm `clearDisplay()`, `updateDisplay()` dhe `getPixel()` nuk ekzistojnë.)*

### 📝 Program Shembull (Arkitektura Paged)

Ky program vizaton një titull të qendërzuar dhe një rreth që zgjerohet duke kursyer RAM.

```c
#include <kcomp_oled_paged.h> // Perfshi header-in paged

int radius = 2; // Variablat globale qendrojne te sigurta jashte ciklit

void setup() {
  Serial.begin(115200);
  if (!initDisplay()) { // Setup: Inicializon ekranin
    Serial.println("OLED not found!");
    while (1);
  }
}

void loop() {
  // --- SHTRESA E VIZATIMIT ---
  // Kontrolluesi ekzekuton kete bllok 8 here per kuadrin e plote
  firstPage();
  do {
    // Vizato tekstin te qenderzuar lart
    setCursor(OLED_ALIGN_CENTER_X(11, 1), 5);
    printText("HELLO WORLD", OLED_COLOR_WHITE, OLED_TEXT_NORMAL);

    // Vizato rrethin ne rritje ne qender
    drawCircle(64, 32, radius, OLED_COLOR_WHITE);

    // KRITIKE: MOS ndryshoni variabla ose numerues ketu!
  } while (nextPage()); // Dergon brezin aktual ne ekranin fizik

  // --- SHTRESA E LOGJIKES (ZONA E SIGURT) ---
  // Ndryshoni variablat saktesisht NJE HERE per kuader
  radius++;
  if (radius > 20) radius = 2;

  delay(50);
}
```

💡 **Provoje vetë:** Shembullin e plotë **OLEDPaged_DisplayDiagnostics** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

Meqë në RAM ndodhet vetëm një brez `128`-bajtësh në të njëjtën kohë, **MCU** e vizaton ekranin **`8`** herë për kuadër (nga një herë për çdo faqe). __Kjo sjell tri rregulla kritike:__

- **Cikli i Kuadrit:** Të gjitha funksionet e vizatimit dhe tekstit *duhet* të jenë brenda `firstPage(); do { ... } while (nextPage());`.
- **Determinizëm i Pastër:** Mos ndryshoni kurrë variabla dhe mos lexoni sensorë brenda ciklit të faqeve. Meqë cikli përsëritet `8` herë për kuadër, një komandë si `score++` brenda ciklit do të shtonte `8` pikë çdo kuadër! __Mbajeni logjikën gjithmonë jashtë ciklit të vizatimit.__
- **Funksionet e Hequra & Ekskluziviteti:** `clearDisplay()`, `updateDisplay()` dhe `getPixel()` nuk ekzistojnë në `kcomp_oled_paged.h`, dhe nuk duhet të përfshini kurrë të dyja `kcomp_oled_paged.h` dhe `kcomp_oled.h` së bashku.

## Lab Tasks

1. **Migrimi në Paged:** Kaloni një program nga `kcomp_oled.h` në `kcomp_oled_paged.h` dhe krahasoni përdorimin e SRAM nga kompiluesi (rreth `896` bajt më pak).
2. **Kontrolli i Determinizmit:** Vendosni një numërues jashtë ciklit `firstPage()` / `nextPage()` dhe verifikoni që rritet me `1` për kuadër, jo me `8`.
3. **HUD me Sensorë:** Lexoni potenciometrin dhe sensorin e distancës *para* `firstPage()`, pastaj shfaqini brenda ciklit `do { ... } while (nextPage());`.
