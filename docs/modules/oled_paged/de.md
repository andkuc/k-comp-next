---
slug: oled_paged
driverId: oled_paged
componentId: onboard_oled
icon: "🖥️"
locale: de
title: "OLED-Display – Paged Low-RAM-Modus (SSD1306)"
runningHeader: "K-Comp V2 – OLED-Display (Paged) und kcomp_oled_paged.h"
pitfallsHeading: "⚠️ Die Regeln der Seitenschleife (Page Loop)"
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

### 🗂️ `kcomp_oled_paged.h` [nur relevant, wenn dein RAM knapp wird!]{.note-accent}

Wenn deine Programme wachsen, kann `kcomp_oled.h` wegen seines `1024`-Byte-Puffers (halber ATmega328P-RAM) zu Speicherabstürzen führen. `kcomp_oled_paged.h` zerlegt den `128×64`-Bildschirm in **8 horizontale Bänder (Pages)** — je `128` Pixel breit und `8` Pixel hoch — und verkleinert den Puffer auf **`128` Byte** (**`896` Byte RAM gespart!**). **Verwendung:** `#include <kcomp_oled_paged.h>`

### 📉 Veranschaulichung des Paging-Konzepts

So wird das `128×64`-Koordinatensystem in `8` unabhängige, gestapelte Speicherbänder unterteilt:

```text
         X-Koordinate (0 bis 127) ->
       +----------------------------------------------------------+
Page 0 | Y:  0 bis  7 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 1 | Y:  8 bis 15 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 2 | Y: 16 bis 23 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 3 | Y: 24 bis 31 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 4 | Y: 32 bis 39 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 5 | Y: 40 bis 47 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 6 | Y: 48 bis 55 [ Exakt 128 x 8 Bit = 128 Byte ]            |
Page 7 | Y: 56 bis 63 [ Exakt 128 x 8 Bit = 128 Byte ]            |
       +----------------------------------------------------------+
```

### ⚙️ Funktionsreferenz – Paged-Schleifensteuerung

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initDisplay(uint8_t address = OLED_I2C_ADDRESS)` | **Setup:** Konfiguriert den SSD1306 im Page-Addressing-Modus (`0x02`), startet die Ladungspumpe und löscht alle `8` GDDRAM-Seiten. |
| `void firstPage()` | **Schleifenstart:** Setzt den Seitenzeiger auf Page `0` zurück und leert den `128`-Byte-Puffer. Immer direkt vor dem Zeichenblock aufrufen. |
| `bool nextPage()` | **Nächste Seite:** Überträgt das aktuelle `128`-Byte-Band ans Display und wechselt zur nächsten Page.<br />▪ **Rückgabe:** `true` solange weitere Pages folgen, `false` nach allen `8` Pages. |

**Gemeinsame Grafik- & Text-API:** Alle Formen (`drawPixel`, `drawLine`, `drawFastVLine`, `drawFastHLine`, `drawRect`, `fillRect`, `drawCircle`, `fillCircle`, `drawTriangle`, `fillTriangle`), Text- & Bitmap-Funktionen (`setCursor`, `printChar`, `printText`, `drawBitmap`), Effekte (`getDisplayRotation`, `setDisplayRotation`, `invertDisplay`, `dimDisplay`, `startScrollRight`, `startScrollLeft`, `stopScroll`) und alle `OLED_*`-Makros funktionieren in der Seitenschleife exakt gleich. *(Nur `clearDisplay()`, `updateDisplay()` und `getPixel()` entfallen.)*

### 📝 Beispielprogramm (Paged-Architektur)

Dieses Programm zeichnet eine zentrierte Überschrift und einen wachsenden Kreis mit speichersparendem Paging.

```c
#include <kcomp_oled_paged.h> // Paged-Bibliothek einbinden

int radius = 2; // Globale Zustandsvariablen bleiben sicher ausserhalb

void setup() {
  Serial.begin(115200);
  if (!initDisplay()) { // Setup: Display initialisieren
    Serial.println("OLED not found!");
    while (1);
  }
}

void loop() {
  // --- ZEICHENSCHICHT ---
  // Der Controller durchlaeuft diesen Block 8-mal pro Vollbild
  firstPage();
  do {
    // Text oben horizontal zentrieren
    setCursor(OLED_ALIGN_CENTER_X(11, 1), 5);
    printText("HELLO WORLD", OLED_COLOR_WHITE, OLED_TEXT_NORMAL);

    // Wachsenden Kreis in der Mitte zeichnen
    drawCircle(64, 32, radius, OLED_COLOR_WHITE);

    // WICHTIG: Hier KEINE Variablen oder Zaehler aendern!
  } while (nextPage()); // Sendet das aktuelle Band ans Display

  // --- LOGIKSCHICHT (SICHERE ZONE) ---
  // Variablen genau EINMAL pro abgeschlossenem Frame aktualisieren
  radius++;
  if (radius > 20) radius = 2;

  delay(50);
}
```

💡 **Probier es aus:** Das vollständige Beispiel **OLEDPaged_DisplayDiagnostics** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

Da immer nur ein `128`-Byte-Streifen im RAM liegt, zeichnet die **MCU** deinen gesamten Bildschirm **`8`-mal** pro Frame (einmal je Page). __Daraus folgen drei wichtige Regeln:__

- **Die Frame-Schleife:** Alle Zeichen- und Textbefehle *müssen* innerhalb von `firstPage(); do { ... } while (nextPage());` stehen.
- **Reiner Determinismus:** Verändere niemals Variablen und lies keine Sensoren innerhalb der Seitenschleife aus. Weil die Schleife `8`-mal pro Bild läuft, würde `score++` fälschlicherweise `8` Punkte pro Frame addieren! __Trenne Spiellogik immer strikt von der Zeichenschleife.__
- **Entfallene Funktionen & Exklusivität:** `clearDisplay()`, `updateDisplay()` und `getPixel()` gibt es in `kcomp_oled_paged.h` nicht, und `kcomp_oled_paged.h` darf niemals zusammen mit `kcomp_oled.h` eingebunden werden.

## Lab Tasks

1. **Migration auf Paged:** Portiere ein Programm von `kcomp_oled.h` auf `kcomp_oled_paged.h` und vergleiche den SRAM-Verbrauch des Compilers (ca. `896` Byte Ersparnis).
2. **Determinismus-Check:** Zähle einen Frame-Zähler außerhalb von `firstPage()` / `nextPage()` hoch und prüfe, dass er pro Bild um `1` statt `8` steigt.
3. **Sensor-HUD:** Lies Potentiometer und Distanzsensor *vor* `firstPage()` aus und zeichne beide Messwerte sauber innerhalb der `do { ... } while (nextPage());`-Schleife.
