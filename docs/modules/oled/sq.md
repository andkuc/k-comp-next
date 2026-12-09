---
slug: oled
driverId: oled
componentId: onboard_oled
icon: "🖥️"
locale: sq
title: "Ekran OLED (SSD1306)"
runningHeader: "K-Comp V2 – Ekran OLED dhe kcomp_oled.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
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

### 📚 `kcomp_oled.h`

Në vend të bibliotekave të rënda, përdorim një bibliotekë të lehtë pa alokim dinamik të projektuar për ATmega328P. **Përdorimi:** `#include <kcomp_oled.h>`

### 🧠 Framebuffer-i („Ekrani Hije“)

Shkrimi në ekran merr kohë. Për të shmangur dridhjen, K-Comp krijon një „ekran virtual“ në RAM të quajtur **Bufer** (`1024 bajt`): vizatoni format dhe tekstin në bufer, pastaj thirrni `updateDisplay()` për t'i **dërguar** menjëherë në ekranin fizik. Përdorni `OLED_COLOR_WHITE`, `OLED_COLOR_BLACK` ose `OLED_COLOR_INVERT` për ngjyrën.

### ⚙️ Referenca e Funksioneve – Kontrolli & Lëvizja

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initDisplay(uint8_t address = OLED_I2C_ADDRESS)` | **Setup:** Zgjon ekranin (`0x3C`), nis pompën e ngarkesës dhe pastron memorien. Kthen `true` kur gjendet. |
| `void clearDisplay()` | **Pastrim:** Fshin buferin `1024`-bajtësh (e gjitha e zezë). Thirreni para çdo kuadri të ri. |
| `void updateDisplay()` | **Shfaqje:** Dërgon buferin në ekranin fizik me I²C. Asgjë nuk duket pa e thirrur! |
| `uint8_t getDisplayRotation()` / `void setDisplayRotation(uint8_t rotation)` | **Orientimi:** Lexon ose vendos rrotullimin (`OLED_ROTATION_0`, `90`, `180`, `270`). |
| `void invertDisplay(bool invert)` / `void dimDisplay(bool dim)` | **Efekte Harduerike:** Shkëmben Bardhë/Zi menjëherë (`invert`) ose ul kontrastin për kursim energjie (`dim`). |
| `void startScrollRight(uint8_t startPage, uint8_t endPage)` / `startScrollLeft(...)` / `stopScroll()` | **Lëvizje:** Lëviz harduerikisht faqet `startPage..endPage` (`0–7`) djathtas/majtas ose ndalon. |

### 🛠️ Referenca e Funksioneve – Gjeometria, Teksti & Bitmap

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void drawPixel(int16_t x, int16_t y, uint8_t color)` / `bool getPixel(int16_t x, int16_t y)` | **Piksel:** Ndez një piksel ose lexon nëse `(x, y)` është ON *(vetëm në buferin e plotë)*. |
| `void drawLine(int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t color)` | **Vijë:** Vizaton një vijë të drejtë midis `(x0, y0)` dhe `(x1, y1)`. |
| `void drawFastVLine(int16_t x, int16_t y, int16_t h, uint8_t color)` / `drawFastHLine(..., int16_t w, ...)` | **Vija të Shpejta:** Vija vertikale (lartësi `h`) dhe horizontale (gjerësi `w`). |
| `void drawRect(int16_t x, int16_t y, int16_t w, int16_t h, uint8_t color)` / `fillRect(...)` | **Kuti:** Drejtkëndësh bosh ose i mbushur nga këndi lart-majtas `(x, y)`. |
| `void drawCircle(int16_t x0, int16_t y0, int16_t r, uint8_t color)` / `fillCircle(...)` | **Rreth:** Rreth bosh ose i mbushur me qendër `(x0, y0)` dhe rreze `r`. |
| `void drawTriangle(int16_t x0, int16_t y0, int16_t x1, int16_t y1, int16_t x2, int16_t y2, uint8_t color)` / `fillTriangle(...)` | **Trekëndësh:** Kontur ose trekëndësh i mbushur që lidh tri pika. |
| `void setCursor(int16_t x, int16_t y)` | **Kursori:** Vendos pikën fillestare lart-majtas për tekstin. |
| `void printChar(char c, uint8_t color, uint8_t size)` / `void printText(const char* text, uint8_t color, uint8_t size)` | **Teksti:** Shkruan një karakter ose varg (`size`: `OLED_TEXT_NORMAL`, `OLED_TEXT_LARGE`, `OLED_TEXT_HUGE`). |
| `void drawBitmap(int16_t x, int16_t y, const uint8_t* bitmap, int16_t w, int16_t h, uint8_t color)` | **Imazh:** Vizaton një varg 1-bit nga `PROGMEM` (`w × h` pikselë) në `(x, y)`. |

### ✨ Makro Paraqitjeje me Kosto Zero

Llogariten në kompilim: `CURRENT_WIDTH`, `CURRENT_HEIGHT`, `OLED_PCT_X(percent)`, `OLED_PCT_Y(percent)`, `OLED_TEXT_WIDTH(charCount, size)`, `OLED_TEXT_HEIGHT(size)`, `OLED_ALIGN_CENTER_X(charCount, size)`, `OLED_ALIGN_RIGHT_X(charCount, size)`, `OLED_ALIGN_CENTER_Y(size)` dhe `OLED_ALIGN_BOTTOM_Y(size)`.

### 📝 Program Shembull

Ky program vizaton një titull të qendërzuar dhe një rreth që zgjerohet.

```c
#include <kcomp_oled.h>

int radius = 2;

void setup() {
  Serial.begin(115200);
  if (!initDisplay()) {
    Serial.println("OLED not found!");
    while (1);
  }
}

void loop() {
  clearDisplay(); // 1. Pastro buferin virtual

  // 2. Shkruaj tekst te qenderzuar lart (11 karaktere)
  setCursor(OLED_ALIGN_CENTER_X(11, 1), 5);
  printText("HELLO WORLD", OLED_COLOR_WHITE, OLED_TEXT_NORMAL);

  // 3. Vizato nje rreth qe rritet ne qender te ekranit
  drawCircle(64, 32, radius, OLED_COLOR_WHITE);
  radius++;
  if (radius > 20) radius = 2;

  updateDisplay(); // 4. Dergo gjithcka ne ekranin fizik!
  delay(50);
}
```

💡 **Provoje vetë:** Shembullin e plotë **OLED_DisplayDiagnostics** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

- **Vizatimi i Padukshëm:** Nëse ekrani është plotësisht i zi, kontrolloni nëse thirrët `updateDisplay()` në fund të ciklit. Vizatimi në bufer nuk shfaqet në ekranin fizik derisa ta dërgoni!
- **Rënia e Memories (Kufiri RAM):** Buferi `1024`-bajtësh merr gjysmën e RAM-it `2048`-bajtësh të ATmega328P para se të shkruani logjikën tuaj. __Nëse programi sillet çuditshëm ose riniset rastësisht, keni arritur kufirin e RAM-it.__ **Zgjidhja:** Kaloni te **Biblioteka Paged** (`#include <kcomp_oled_paged.h>`), që ul buferin nga `1024` në `128` bajt duke liruar `896` bajt RAM!
- **Mos Përzieni Header-at:** Mos përfshini kurrë `kcomp_oled.h` dhe `kcomp_oled_paged.h` së bashku — të dyja ndajnë të njëjtët emra funksionesh.

## Lab Tasks

1. **Panel Informacioni:** Përdorni `OLED_ALIGN_CENTER_X`, `OLED_ALIGN_RIGHT_X` dhe `OLED_ALIGN_BOTTOM_Y` për të shfaqur titullin, përqindjen e potenciometrit dhe një shirit progresi.
2. **Topi që Kërcen:** Animoni një `fillCircle()` që përplaset te të katër skajet (`0..127`, `0..63`) me `clearDisplay()` dhe `updateDisplay()`.
3. **Rrotullimi & Përmbysja:** Ndërroni `invertDisplay()` me klik të START dhe rrotulloni `setDisplayRotation(0..3)` me klik të SELECT.
