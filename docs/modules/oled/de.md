---
slug: oled
driverId: oled
componentId: onboard_oled
icon: "🖥️"
locale: de
title: "OLED-Display (SSD1306)"
runningHeader: "K-Comp V2 – OLED-Display und kcomp_oled.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "0,96\" 128x64 Monochrom-OLED SSD1306 am I2C-Bus (SDA A4, SCL A5, Adresse 0x3C / Alt 0x3D)"
flowDir: out
flow:
  - "MCU"
  - "I2C-Bus (SDA/SCL)"
  - "SSD1306-Controller"
  - "128x64 OLED-Pixel"
flowNote: "Der 2-Draht-I2C-Bus sendet Befehle und 1-Bit-Bilddaten an den SSD1306-Controller, der 8.192 selbstleuchtende Pixel ansteuert."
hardwarePitfalls:
  - id: oled-hw-i2c-addr
    severity: warning
    category: wiring
    text: "Standard-I2C-Adresse ist 0x3C (alternativ 0x3D). Teilt sich A4 (SDA) und A5 (SCL) mit weiteren I2C-Sensoren."
  - id: oled-hw-charge-pump
    severity: tip
    category: power
    text: "Die interne Ladungspumpe des SSD1306 benötigt beim Einschalten ca. 100 ms zum Stabilisieren."
ideas:
  - "Sensor-Dashboard"
  - "Live-Balkendiagramm"
  - "Menü-Oberfläche"
---

## Hardware & Physics

### 🖥️ Was ist das?

Das **OLED**-Display (Organic Light Emitting Diode) ist dein wichtigstes visuelles Ausgabegerät. Anders als herkömmliche LCDs mit Hintergrundbeleuchtung ist jedes einzelne Pixel eine winzige, selbstleuchtende LED.

### ⚡ Elektrische Erklärung

Das Display wird über das Kommunikationsprotokoll **I²C** (Inter-Integrated Circuit) gesteuert. Statt `8.192` einzelner Leitungen schickt die **MCU** tausende Befehle pro Sekunde über nur zwei Leitungen:

- **`SDA` (Daten, `A4`):** Überträgt die eigentlichen `1`en und `0`en der Bilddaten.
- **`SCL` (Takt, `A5`):** Ein Metronom, das Sender und Empfänger perfekt synchron hält.

### Wichtige Hardware-Fakten:

- **Auflösung:** **`128` Pixel breit** mal **`64` Pixel hoch** (`1-Bit` Monochrom: AN Weiß oder AUS Schwarz).
- **I²C-Adresse:** `0x3C` (`OLED_I2C_ADDRESS`, alternativ `0x3D`).
- **Koordinatensystem:** Ursprung **`(0, 0)`** ist **Oben-Links**; **`X`** wächst nach **Rechts** (`0..127`), **`Y`** nach **Unten** (`0..63`).

## Driver & API

### 📚 `kcomp_oled.h`

Statt schwerer Standardbibliotheken nutzen wir eine eigene, Heap-freie Bibliothek speziell für den ATmega328P. **Verwendung:** `#include <kcomp_oled.h>`

### 🧠 Der Framebuffer (Der „Schattenbildschirm“)

Das Beschreiben des Displays kostet Zeit. Um Flackern zu vermeiden, legt der K-Comp im RAM einen „virtuellen Bildschirm“ als **Puffer** (`1024 Byte`) an: Zuerst zeichnest du Formen und Text in den Puffer, dann überträgst du mit `updateDisplay()` alles auf einmal aufs Display. Als Farbwerte dienen `OLED_COLOR_WHITE`, `OLED_COLOR_BLACK` und `OLED_COLOR_INVERT`.

### ⚙️ Funktionsreferenz – OLED-Steuerung & Scrolling

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initDisplay(uint8_t address = OLED_I2C_ADDRESS)` | **Setup:** Weckt das Display (`0x3C`), startet die Ladungspumpe und löscht den Speicher. Gibt `true` zurück, wenn gefunden. |
| `void clearDisplay()` | **Löschen:** Leert den `1024`-Byte-Puffer (alles schwarz). Vor jedem neuen Frame aufrufen. |
| `void updateDisplay()` | **Anzeigen:** Sendet den Puffer per I²C ans Display. Ohne diesen Aufruf bleibt der Bildschirm dunkel! |
| `uint8_t getDisplayRotation()` / `void setDisplayRotation(uint8_t rotation)` | **Ausrichtung:** Liest oder setzt die Drehung (`OLED_ROTATION_0`, `90`, `180`, `270`). |
| `void invertDisplay(bool invert)` / `void dimDisplay(bool dim)` | **Hardware-Effekte:** Tauscht Schwarz/Weiß sofort (`invert`) oder dimmt die Helligkeit zum Stromsparen (`dim`). |
| `void startScrollRight(uint8_t startPage, uint8_t endPage)` / `startScrollLeft(...)` / `stopScroll()` | **Scrollen:** Hardware-Scroll für Pages `startPage..endPage` (`0–7`) nach rechts/links oder Stopp. |

### 🛠️ Funktionsreferenz – Geometrie, Text & Bitmaps

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void drawPixel(int16_t x, int16_t y, uint8_t color)` / `bool getPixel(int16_t x, int16_t y)` | **Pixel:** Setzt ein Pixel oder fragt ab, ob `(x, y)` AN ist *(nur Vollbild-Framebuffer)*. |
| `void drawLine(int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t color)` | **Linie:** Zeichnet eine gerade Linie zwischen `(x0, y0)` und `(x1, y1)`. |
| `void drawFastVLine(int16_t x, int16_t y, int16_t h, uint8_t color)` / `drawFastHLine(..., int16_t w, ...)` | **Schnelle Linien:** Optimierte vertikale (Höhe `h`) und horizontale (Breite `w`) Linien. |
| `void drawRect(int16_t x, int16_t y, int16_t w, int16_t h, uint8_t color)` / `fillRect(...)` | **Rechteck:** Rahmen oder ausgefülltes Rechteck ab linker oberer Ecke `(x, y)`. |
| `void drawCircle(int16_t x0, int16_t y0, int16_t r, uint8_t color)` / `fillCircle(...)` | **Kreis:** Kreislinie oder gefüllter Kreis um `(x0, y0)` mit Radius `r`. |
| `void drawTriangle(int16_t x0, int16_t y0, int16_t x1, int16_t y1, int16_t x2, int16_t y2, uint8_t color)` / `fillTriangle(...)` | **Dreieck:** Umriss oder ausgefülltes Dreieck durch drei Eckpunkte. |
| `void setCursor(int16_t x, int16_t y)` | **Cursor:** Setzt die linke obere Startkoordinate für Text. |
| `void printChar(char c, uint8_t color, uint8_t size)` / `void printText(const char* text, uint8_t color, uint8_t size)` | **Text:** Zeichnet ein Zeichen oder eine Zeichenkette (`size`: `OLED_TEXT_NORMAL`, `OLED_TEXT_LARGE`, `OLED_TEXT_HUGE`). |
| `void drawBitmap(int16_t x, int16_t y, const uint8_t* bitmap, int16_t w, int16_t h, uint8_t color)` | **Grafik:** Zeichnet ein 1-Bit-`PROGMEM`-Array (`w × h` Pixel) an `(x, y)`. |

### ✨ Zero-Cost Layout-Makros

Werden bereits beim Kompilieren berechnet: `CURRENT_WIDTH`, `CURRENT_HEIGHT`, `OLED_PCT_X(percent)`, `OLED_PCT_Y(percent)`, `OLED_TEXT_WIDTH(charCount, size)`, `OLED_TEXT_HEIGHT(size)`, `OLED_ALIGN_CENTER_X(charCount, size)`, `OLED_ALIGN_RIGHT_X(charCount, size)`, `OLED_ALIGN_CENTER_Y(size)` und `OLED_ALIGN_BOTTOM_Y(size)`.

### 📝 Beispielprogramm

Dieses Programm zeichnet eine zentrierte Überschrift und einen wachsenden Kreis.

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
  clearDisplay(); // 1. Virtuellen Puffer loeschen

  // 2. Text oben zentriert ausgeben (11 Zeichen)
  setCursor(OLED_ALIGN_CENTER_X(11, 1), 5);
  printText("HELLO WORLD", OLED_COLOR_WHITE, OLED_TEXT_NORMAL);

  // 3. Wachsenden Kreis in der Bildschirmmitte zeichnen
  drawCircle(64, 32, radius, OLED_COLOR_WHITE);
  radius++;
  if (radius > 20) radius = 2;

  updateDisplay(); // 4. Alles ans echte Display senden!
  delay(50);
}
```

💡 **Probier es aus:** Das vollständige Beispiel **OLED_DisplayDiagnostics** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Die unsichtbare Zeichnung:** Bleibt dein Bildschirm schwarz, prüfe ob du `updateDisplay()` am Ende deiner Zeichenroutine aufrufst. Zeichnen in den Puffer ändert das physische Display erst beim Übertragen!
- **Der Speicher-Absturz (RAM-Limit):** Der `1024`-Byte-Puffer verbraucht die Hälfte des `2048`-Byte-RAMs am ATmega328P, noch bevor du eigene Variablen anlegst. __Wenn dein Programm sich seltsam verhält, zufällig neu startet oder abstürzt, hast du vermutlich die RAM-Grenze erreicht.__ **Die Lösung:** Wechsle zur **Paged-Bibliothek** (`#include <kcomp_oled_paged.h>`) — sie schrumpft den Puffer von `1024` auf `128` Byte und gibt `896` Byte RAM frei!
- **Header nicht mischen:** Binde niemals `kcomp_oled.h` und `kcomp_oled_paged.h` gleichzeitig ein — beide nutzen dieselben Funktionsnamen.

## Lab Tasks

1. **Layout-Dashboard:** Platziere mit `OLED_ALIGN_CENTER_X`, `OLED_ALIGN_RIGHT_X` und `OLED_ALIGN_BOTTOM_Y` Titel, Potentiometer-Prozentwert und Fortschrittsbalken.
2. **Springender Ball:** Animiere einen `fillCircle()`, der an allen vier Wänden (`0..127`, `0..63`) mit `clearDisplay()` und `updateDisplay()` abprallt.
3. **Drehen & Invertieren:** Schalte `invertDisplay()` per START-Klick um und rotiere `setDisplayRotation(0..3)` per SELECT-Klick.
