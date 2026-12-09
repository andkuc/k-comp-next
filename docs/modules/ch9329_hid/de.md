---
slug: ch9329_hid
driverId: ch9329_hid
componentId: ch9329
icon: "⌨️"
locale: de
title: "CH9329 HID-Modul (Maus & Tastatur)"
runningHeader: "K-Comp V2 – CH9329 HID (Maus & Tastatur) und kcomp_ch9329_hid.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung, UART seriell (9600 Baud, Modus 0), USB-HID-Ausgabe an Zielcomputer"
flowDir: out
flow:
  - "MCU"
  - "Serielle Daten (UART)"
  - "CH9329-Chip"
  - "USB-Kabel"
  - "Zielcomputer"
flowNote: "UART-Frames der MCU werden vom CH9329 in Standard-USB-HID-Maus- und Tastatur-Reports übersetzt."
hardwarePitfalls:
  - id: ch9329-hw-mode-baud
    severity: warning
    category: wiring
    text: "Der CH9329 muss in Modus 0 (Maus & Tastatur) bei 9600 Baud laufen; bei 115200 Baud oder anderem Modus ignoriert er Befehle."
  - id: ch9329-hw-uart-crossover
    severity: warning
    category: wiring
    text: "UART-Leitungen zwischen MCU und Modul über Kreuz verbinden (MCU RX an CH9329 TX, MCU TX an CH9329 RX) mit gemeinsamem 5V/GND."
ideas:
  - "Kipp-gesteuerter PC-Gamecontroller (mit GY-BMI160)"
  - "Eigenes Makro-Keypad für Shortcuts"
  - "Joystick-Maus für Barrierefreiheit"
---

## Hardware & Physics

### ⌨️ Was ist das?

Das **CH9329-Modul** ist ein Seriell-zu-HID-Wandler (__Human Interface Device__). Wenn du es per USB an einen Computer anschließt, glaubt der Computer, dass eine ganz normale Maus und Tastatur eingesteckt wurden.

### ⚡ Elektrische Erklärung

- __Simulation:__ Das Modul hat weder echte Tasten noch einen Lasersensor. Stattdessen lauscht es auf serielle Befehle der **MCU** und übersetzt diese in standardisierte USB-HID-Pakete.
- __Der „Unbrick“-Modus:__ Der CH9329-Chip besitzt mehrere Betriebsmodi. Für diese Bibliothek muss er im **Modus 0** (Standard-Maus & Tastatur) laufen.
- __Baudrate:__ Der CH9329 muss auf `9600` Baud eingestellt sein. Wurde dein Modul auf `115200` Baud umgestellt, versteht es die Befehle dieser Bibliothek nicht.

### Wichtige Hardware-Fakten

- **RX-Pin:** Die MCU empfängt Daten z. B. an Digital-Pin `D6` (verbunden mit CH9329 `TX`).
- **TX-Pin:** Die MCU sendet Befehle z. B. an Digital-Pin `D7` (verbunden mit CH9329 `RX`).
- **Baudrate:** `9600`
- **Spannung:** Betrieb an `5V`.
- **Signalfluss:** **MCU** ➔ Serielle Daten ➔ CH9329-Chip ➔ USB-Kabel ➔ Zielcomputer.

## Driver & API

### 📚 `kcomp_ch9329_hid.h`

Rohe USB-HID-Pakete und Prüfsummen von Hand zu bauen ist aufwendig. Diese Bibliothek übernimmt serielles Framing, Tastencodes und Maus-Reports für dich.

**Verwendung:** `#include <kcomp_ch9329_hid.h>`

### 💡 Die versteckte Tastenkarte

Wie sagst du einem Computer, dass er `F12`, die Windows-Taste oder `Enter` drücken soll? Das sind keine normalen Buchstaben, sondern hexadezimale Codes. Öffne `kcomp_ch9329_hid.h`! Dort findest du eine Liste aus `#define`-Makros für alle Sondertasten (z. B. `#define KEY_RETURN 0xB0U`).

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initCH9329(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = CH9329_BAUD_DEFAULT)` | **Setup:** Startet das Modul.<br />▪ `rxPin` / `txPin`: Die mit dem Modul verbundenen Pins.<br />▪ `baudRate`: Optionale UART-Baudrate (Standard `9600`). |
| `void resetCH9329Mode()` | **Reparatur:** Zwingt den Chip in den richtigen Modus (Modus 0). Nur verwenden, wenn der Computer den Chip nicht mehr als Tastatur erkennt. Danach `3` Sekunden auf den Neustart warten. |
| `void typeCH9329Text(const char* text)` | **Aktion:** Tippt automatisch eine ganze Zeichenkette (Buchstaben, Ziffern, Leerzeichen, Tab, Enter).<br />▪ Beispiel: `typeCH9329Text("Hallo von K Comp");` |
| `size_t writeCH9329Key(uint8_t key)` | **Aktion:** Drückt eine einzelne Taste und lässt sie wieder los.<br />▪ Beispiel: `writeCH9329Key('a');` |
| `size_t pressCH9329Key(uint8_t key)` | **Aktion:** Drückt eine Taste und hält sie fest. Praktisch für Modifier (Shift, Strg, Alt, Win/GUI). |
| `size_t releaseCH9329Key(uint8_t key)` | **Aktion:** Lässt eine zuvor gehaltene Taste wieder los. |
| `void releaseCH9329AllKeys()` | **Aktion:** Hebt alle Finger von der virtuellen Tastatur (und löst Maustasten). Nach `pressCH9329Key()` immer aufrufen. |
| `void moveCH9329Mouse(int8_t dx, int8_t dy)` | **Aktion:** Bewegt die Maus relativ zur aktuellen Position.<br />▪ `dx`, `dy`: Werte von `-128` bis `+127`. Negativ = Links/Oben, Positiv = Rechts/Unten. |
| `void moveCH9329MouseAbsolute(uint16_t x, uint16_t y)` | **Aktion:** Bewegt die Maus zu einer absoluten Koordinate.<br />▪ `x`, `y`: Wertebereich `0` bis `4096`. |
| `void clickCH9329Mouse(uint8_t buttons)` | **Aktion:** Drückt Maustasten.<br />▪ `1` (`CH9329_MOUSE_LEFT`) = Links, `2` (`CH9329_MOUSE_RIGHT`) = Rechts, `4` (`CH9329_MOUSE_MIDDLE`) = Mitte, `0` = Loslassen. |
| `void scrollCH9329Mouse(int8_t wheel)` | **Aktion:** Dreht das Mausrad.<br />▪ `1` = Hoch, `-1` = Runter. |

### 📝 Beispielprogramm

Dieses Programm wartet auf eine Ziffer im Seriellen Monitor und führt dann eine Mausbewegung oder Texteingabe auf dem Zielcomputer aus.

```c
#include <kcomp_ch9329_hid.h>

#define RX_PIN 6
#define TX_PIN 7

void setup() {
  Serial.begin(115200);
  initCH9329(RX_PIN, TX_PIN);

  Serial.println("--- CH9329 HID Controller ---");
  Serial.println("Type '1' to draw a square with the mouse.");
  Serial.println("Type '2' to type a message.");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while (Serial.available()) Serial.read(); // Puffer leeren

    if (cmd == '1') {
      Serial.println("Moving Mouse...");
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(10, 0); delay(20); }  // Rechts
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(0, 10); delay(20); }  // Runter
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(-10, 0); delay(20); } // Links
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(0, -10); delay(20); } // Hoch
    }
    else if (cmd == '2') {
      Serial.println("Make sure a text window is active!");
      delay(2000); // 2 Sekunden Zeit zum Klicken in ein Textfeld
      typeCH9329Text("Hello from the K Comp");
      writeCH9329Key(KEY_RETURN); // Enter druecken
    }
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **CH9329HID_MouseAndKeyboard** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Die „Klemmende Taste“-Falle:__ Wenn du `pressCH9329Key(KEY_LEFT_CTRL)` verwendest und vergisst, `releaseCH9329AllKeys()` aufzurufen, glaubt der Zielcomputer, dass die Strg-Taste dauerhaft gedrückt bleibt!
  - __Die Lösung:__ Nach jeder Makro-Kombination immer, wirklich immer `releaseCH9329AllKeys()` aufrufen.
- __Gerät wird nicht erkannt:__ Meldet der Computer „USB-Gerät nicht erkannt“, steckt der Chip eventuell im falschen Kommunikationsmodus.
  - __Die Lösung:__ Einmalig `resetCH9329Mode()` in `setup()` aufrufen, `3` Sekunden warten und das USB-Kabel kurz ab- und wieder anstecken.
- __Unterstützte Zeichen:__ Die interne Tastentabelle übersetzt Buchstaben (`A–Z`, `a–z`), Ziffern (`0–9`), Leerzeichen, Tab, Enter sowie `KEY_*`-Navigations-/F1–F12-Makros; Satzzeichen wie `!` oder `.` werden übersprungen.

## Lab Tasks

1. **Maus-Quadrat & Klick:** Starte `CH9329HID_MouseAndKeyboard` und teste sowohl relative Mausbewegungen als auch Linksklick + Loslassen.
2. **Sicheres Tastenkürzel:** Sende `Strg+A` gefolgt von `releaseCH9329AllKeys()` auf Knopfdruck und prüfe, dass keine Taste hängen bleibt.
3. **Absoluter Zeiger:** Springe mit `moveCH9329MouseAbsolute(2048, 2048)` in die Bildschirmmitte und scrolle 5 Schritte nach unten.
