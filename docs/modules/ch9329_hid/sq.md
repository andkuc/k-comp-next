---
slug: ch9329_hid
driverId: ch9329_hid
componentId: ch9329
icon: "⌨️"
locale: sq
title: "Moduli CH9329 HID (Maus & Tastierë)"
runningHeader: "K-Comp V2 – CH9329 HID (Maus & Tastierë) dhe kcomp_ch9329_hid.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, UART serial (9600 baud, Modaliteti 0), dalje USB HID te kompjuteri"
flowDir: out
flow:
  - "MCU"
  - "Të dhëna Seriale (UART)"
  - "Çipi CH9329"
  - "Kabllo USB"
  - "Kompjuteri i Synuar"
flowNote: "Kornizat UART nga MCU përkthehen nga CH9329 në raporte standarde USB HID të mausit dhe tastierës."
hardwarePitfalls:
  - id: ch9329-hw-mode-baud
    severity: warning
    category: wiring
    text: "CH9329 duhet të jetë në Modalitetin 0 (Maus & Tastierë) në 9600 baud; nëse ndryshohet në 115200 baud ose modalitet tjetër, i injoron komandat."
  - id: ch9329-hw-uart-crossover
    severity: warning
    category: wiring
    text: "Lidhni linjat UART kryq midis MCU dhe modulit (MCU RX me CH9329 TX, MCU TX me CH9329 RX) me 5V/GND të përbashkët."
ideas:
  - "Kontrollues lojërash PC me anim (me GY-BMI160)"
  - "Tastierë makro për shkurtore"
  - "Maus me Joystick për aksesueshmëri"
---

## Hardware & Physics

### ⌨️ Çfarë është?

**Moduli CH9329** është një konvertues serial-në-HID (__Human Interface Device__). Kur e lidhni në një kompjuter përmes USB-së, kompjuteri mendon se keni lidhur një maus dhe tastierë standarde.

### ⚡ Shpjegimi Elektrik

- __Simulimi:__ Moduli nuk ka taste fizike apo sensor lazer. Në vend të kësaj, ai dëgjon komandat seriale nga **MCU** dhe i përkthen ato në paketa standarde USB HID.
- __Modaliteti „Unbrick“:__ Çipi CH9329 ka disa modalitete. Ai duhet të jetë në **Modalitetin 0** (Maus & Tastierë Standarde) për të punuar me këtë bibliotekë.
- __Baud-Rate:__ CH9329 duhet të konfigurohet në `9600` baud. Nëse moduli juaj është ndryshuar në `115200` baud, nuk do t'i kuptojë komandat e kësaj biblioteke.

### Fakte Kryesore Harduerike

- **Pini RX:** MCU merr të dhëna p.sh. në Pinin Dixhital `D6` (lidhur me CH9329 `TX`).
- **Pini TX:** MCU dërgon komanda p.sh. në Pinin Dixhital `D7` (lidhur me CH9329 `RX`).
- **Baud-Rate:** `9600`
- **Tensioni:** Funksionon në `5V`.
- **Rrjedha e Sinjalit:** **MCU** ➔ Të dhëna Seriale ➔ Çipi CH9329 ➔ Kabllo USB ➔ Kompjuteri i Synuar.

## Driver & API

### 📚 `kcomp_ch9329_hid.h`

Ndërtimi manual i paketave USB HID dhe shumave të kontrollit është kompleks. Kjo bibliotekë menaxhon kornizat seriale, kodet e tasteve dhe raportet e mausit për ju.

**Përdorimi:** `#include <kcomp_ch9329_hid.h>`

### 💡 Harta e Fshehur e Tasteve

Si t'i tregoni kompjuterit të shtypë `F12`, tastin Windows ose `Enter`? Këto nuk janë shkronja normale, por numra heksadecimalë. Hapni `kcomp_ch9329_hid.h`! Do të gjeni një listë me makro `#define` për çdo tast special (p.sh., `#define KEY_RETURN 0xB0U`).

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initCH9329(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = CH9329_BAUD_DEFAULT)` | **Setup:** Nis modulin.<br />▪ `rxPin` / `txPin`: Pinet e lidhura me modulin.<br />▪ `baudRate`: Shpejtësia opsionale UART (parazgjedhur `9600`). |
| `void resetCH9329Mode()` | **Riparim:** E detyron çipin në modalitetin e duhur (Modaliteti 0). Përdoreni vetëm nëse kompjuteri nuk e njeh më si tastierë. Prisni `3` sekonda pas thirrjes që çipi të riniset. |
| `void typeCH9329Text(const char* text)` | **Veprim:** Shkruan automatikisht një varg të plotë (shkronja, shifra, hapësira, tab, Enter).<br />▪ Shembull: `typeCH9329Text("Hello from K Comp");` |
| `size_t writeCH9329Key(uint8_t key)` | **Veprim:** Shtyp dhe lëshon një tast të vetëm.<br />▪ Shembull: `writeCH9329Key('a');` |
| `size_t pressCH9329Key(uint8_t key)` | **Veprim:** Shtyp dhe mban një tast poshtë. E dobishme për modifikues (Shift, Ctrl, Alt, Win/GUI). |
| `size_t releaseCH9329Key(uint8_t key)` | **Veprim:** Lëshon një tast që mbahej i shtypur. |
| `void releaseCH9329AllKeys()` | **Veprim:** Ngre të gjithë gishtat nga tastiera virtuale (dhe lëshon butonat e mausit). Thirreni gjithmonë pas `pressCH9329Key()`. |
| `void moveCH9329Mouse(int8_t dx, int8_t dy)` | **Veprim:** Lëviz mausin relativisht nga pozicioni i tij.<br />▪ `dx`, `dy`: Vlera nga `-128` në `+127`. Negative = Majtas/Lart, Pozitive = Djathtas/Poshtë. |
| `void moveCH9329MouseAbsolute(uint16_t x, uint16_t y)` | **Veprim:** Lëviz mausin në një koordinatë specifike.<br />▪ `x`, `y`: Vlera nga `0` në `4096`. |
| `void clickCH9329Mouse(uint8_t buttons)` | **Veprim:** Shtyp butonat e mausit.<br />▪ `1` (`CH9329_MOUSE_LEFT`) = Majtas, `2` (`CH9329_MOUSE_RIGHT`) = Djathtas, `4` (`CH9329_MOUSE_MIDDLE`) = Mes, `0` = Lësho. |
| `void scrollCH9329Mouse(int8_t wheel)` | **Veprim:** Rrotullon rrotën e mausit.<br />▪ `1` = Lart, `-1` = Poshtë. |

### 📝 Program Shembull

Ky program pret që ju të shkruani një numër në Serial Monitor dhe pastaj ekzekuton një lëvizje mausi ose tekst në kompjuterin e synuar.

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
    while (Serial.available()) Serial.read(); // Pastro buferin

    if (cmd == '1') {
      Serial.println("Moving Mouse...");
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(10, 0); delay(20); }  // Djathtas
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(0, 10); delay(20); }  // Poshte
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(-10, 0); delay(20); } // Majtas
      for (int i = 0; i < 10; i++) { moveCH9329Mouse(0, -10); delay(20); } // Lart
    }
    else if (cmd == '2') {
      Serial.println("Make sure a text window is active!");
      delay(2000); // 2 sekonda per te klikuar ne nje fushe teksti
      typeCH9329Text("Hello from the K Comp");
      writeCH9329Key(KEY_RETURN); // Shtyp Enter
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **CH9329HID_MouseAndKeyboard** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Gracka e „Tastit të Ngecur“:__ Nëse përdorni `pressCH9329Key(KEY_LEFT_CTRL)` por harroni të thirrni `releaseCH9329AllKeys()`, kompjuteri i synuar do të mendojë se tasti Control është i shtypur përgjithmonë!
  - __Zgjidhja:__ Thirrni gjithmonë, pa përjashtim, `releaseCH9329AllKeys()` pas çdo kombinimi makro.
- __Pajisja Nuk Njihet:__ Nëse kompjuteri shfaq `"USB Device Not Recognized"`, çipi mund të jetë në një modalitet tjetër komunikimi.
  - __Zgjidhja:__ Thirrni `resetCH9329Mode()` një herë në `setup()`, prisni `3` sekonda dhe hiqni/rilidhni kabllon USB.
- __Karakteret e Mbështetura:__ Tabela e brendshme përkthen shkronja (`A–Z`, `a–z`), shifra (`0–9`), hapësira, tab, Enter dhe makrot `KEY_*` (shigjeta, F1–F12); shenjat e pikësimit si `!` ose `.` anashkalohen.

## Lab Tasks

1. **Katrori i Mausit & Klikimi:** Ekzekutoni `CH9329HID_MouseAndKeyboard` dhe provoni lëvizjen relative si dhe klikimin e majtë + lëshimin.
2. **Makro e Sigurt:** Dërgoni `Ctrl+A` të ndjekur nga `releaseCH9329AllKeys()` dhe verifikoni që asnjë modifikues nuk mbetet i ngecur.
3. **Kursor Absolut:** Kërceni kursorin në qendër të ekranit me `moveCH9329MouseAbsolute(2048, 2048)` dhe rrotulloni 5 hapa poshtë.
