---
slug: ir_receiver_21_button
driverId: ir_receiver_21_button
componentId: ir-rx
icon: "📺"
locale: sq
title: "Telekomanda & Marrësi IR me 21 Butona"
runningHeader: "K-Comp V2 – Telekomanda & Marrësi IR me 21 Butona dhe kcomp_ir_receiver_21_button.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Logjikë 3.3V ose 5V, demodulator IR NEC 32-bit 38 kHz në pin harduerik ndërprerjeje (D2 ose D3 në ATmega328P)"
flowDir: in
flow:
  - "Dritë IR (38 kHz)"
  - "Marrësi IR"
  - "Ndërprerje Harduerike (D2/D3)"
  - "MCU"
flowNote: "Pulset e demoduluara NEC 38 kHz nxisin ndërprerje në skajin rënës, kështu që komandat dekodohen në sfond."
hardwarePitfalls:
  - id: ir-rx-hw-d2-d3-only
    severity: critical
    category: wiring
    text: "Ndërprerjet e jashtme harduerike në ATmega328P ekzistojnë VETËM në pinet dixhitale D2 (INT0) dhe D3 (INT1); pinet e tjera nuk dekodojnë."
  - id: ir-rx-hw-d3-dip-s1-4
    severity: warning
    category: wiring
    text: "Në K-Comp V2, pini D3 ndahet me butonin Start kur DIP S1-4 është ON — përdorni D2 ose fikni DIP S1-4."
ideas:
  - "Robot ose servo me telekomandë"
  - "Navigim i menusë në OLED pa tela"
  - "Buzzer kuizi me telekomandë"
---

## Hardware & Physics

### 📺 Çfarë është?

**Telekomanda me 21 butona** është një kontrollues klasik pa tel që dërgon komanda përmes dritës së padukshme infrakuqe (IR). **Moduli marrës IR** vepron si „syri“ i **MCU**, duke zbuluar këto impulse të shpejta drite dhe duke i përkthyer në komanda dixhitale.

### ⚡ Shpjegimi Elektrik

Sistemi përdor **Protokollin standard NEC** për komunikim.

- __Vala Bartëse (`38 kHz`):__ Që marrësi të mos ngatërrohet nga drita e diellit ose llambat e dhomës, telekomanda pulson LED-in IR jashtëzakonisht shpejt (`38.000` herë në sekondë). Marrësi është i akorduar të „shohë“ vetëm këtë frekuencë.
- __Kodimi me Distancë Pulsesh:__ Telekomanda transmeton të dhëna duke pritur. Një pauzë e shkurtër midis pulseve (`~1.1 ms`) përfaqëson `0`. Një pauzë e gjatë (`~2.2 ms`) përfaqëson `1`.
- __Ndërprerjet në Sfond:__ Marrësi i dërgon këto pulse në një pin të posaçëm harduerik të mikrokontrolluesit që aktivizon një „ndërprerje“, duke regjistruar të dhënat në sfond pa bllokuar lakun kryesor (dhe pa zënë asnjë timer harduerik).

### Fakte Kryesore Harduerike

- **Lidhja:** Pin Harduerik Ndërprerjeje (Pini Dixhital `D2` ose `D3` në ATmega328P).
- **Protokolli:** NEC `32-bit`.
- **Tensioni Logjik:** `3.3V` ose `5V`
- **Rrjedha e Sinjalit:** Dritë IR ➔ Marrësi IR ➔ Ndërprerje Harduerike ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ir_receiver_21_button.h`

Kjo bibliotekë fsheh llogaritjet në mikrosekonda dhe menaxhon ndërprerjet harduerike në sfond për ju. Përfshin gjithashtu fjalorin e gatshëm për të 21 butonat (p.sh., `IR_BTN_POWER`, `IR_BTN_MODE`).

**Përdorimi:** `#include <kcomp_ir_receiver_21_button.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initIRReceiver(uint8_t interruptPin)` | **Setup:** Nis motorin e dëgjimit në sfond. **DUHET** të lidhet në Pinin `2` ose `3` në ATmega328P. Thirreni një herë në `setup()`. |
| `bool isIRAvailable()` | **Kontroll:** Kthen `true` një herë kur kapet një komandë e re e plotë `32-bitëshe`. |
| `uint32_t getIRCommand()` | **Lexo:** Kthen kodin heksadecimal të butonit të shtypur së fundmi. |

### 📝 Program Shembull

Ky program inicializon marrësin IR dhe përdor një `switch` për t'i lidhur shtypjet e butonave me reagime harduerike K-Comp.

```c
#include <kcomp_ir_receiver_21_button.h>
#include <kcomp_buzzer.h>
#include <kcomp_led.h>

#define IR_PIN 2 // Marresi IR DUHET te jete ne Pinin 2 ose 3

void setup() {
  Serial.begin(115200);
  initBuzzer();
  initLed();              // 1. Inicializo harduerin K-Comp
  initIRReceiver(IR_PIN); // 2. Nis motorin IR ne sfond
  Serial.println("IR System Online! Press a button...");
}

void loop() {
  updateBuzzer(); // Mbaj aktiv motorin audio ne sfond

  // 3. Kontrollo nese u shtyp nje buton i ri
  if (isIRAvailable()) {
    // 4. Merr kodin e butonit
    uint32_t irCommand = getIRCommand();

    // 5. Vlereso komanden me fjalorin e integruar
    switch (irCommand) {
      case IR_BTN_POWER:
        Serial.println("POWER Pressed!");
        setLedOff();
        playBuzzerBeep(200, 500); // Ton i ulet, i gjate
        break;
      case IR_BTN_VOL_UP:
        Serial.println("VOLUME UP Pressed!");
        setLed(100);
        playBuzzerBeep(1200, 100); // Ton i larte, i shkurter
        break;
      case IR_BTN_VOL_DOWN:
        Serial.println("VOLUME DOWN Pressed!");
        setLed(10);
        playBuzzerBeep(400, 100); // Ton mesatar, i shkurter
        break;
      default: // Injoro butonat e panjohur ose te mbajtur
        setLedOff();
        break;
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **IRReceiver_DecodeRemote** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Kufiri i Ndërprerjeve:__ Biblioteka mbështetet në një veçori fizike specifike të çipit ATmega328P për të lexuar pulset në sfond.
  - __Zgjidhja:__ Ndërprerjet harduerike ekzistojnë vetëm në Pinet Dixhitale `2` dhe `3`. Nëse lidhni marrësin në Pinin `4`, LED-i i kuq në modul do të pulsojë, por kodi do të jetë plotësisht i verbër!
- __Mbani `loop()` të Shpejtë:__ Mbajtja shtypur e butonit dërgon korniza përsëritjeje NEC që rivendosin grumbulluesin, ndaj shmangni `delay()` të gjata dhe kontrolloni shpesh `isIRAvailable()`.
- __Pa Konflikt Timer-ash:__ Meqë matja e kohës përdor `micros()` brenda ndërprerjes së pinit, ky drejtues nuk bie kurrë ndesh me timer-at PWM apo buzzer.

## Lab Tasks

1. **Inspektuesi i Kodeve Hex:** Ekzekutoni `IRReceiver_DecodeRemote` në `D2` dhe shënoni kodet hex nga `IR_BTN_0` deri te `IR_BTN_9`.
2. **Rregullues Ndriçimi LED:** Lidhni `IR_BTN_VOL_UP` dhe `IR_BTN_VOL_DOWN` për të ndryshuar ndriçimin e LED-it nga `0%` në `100%`.
3. **Testi i Pinit të Ndërprerjes:** Zhvendosni shkurtimisht telin e sinjalit në `D4`, vëzhgoni LED-in që pulson pa dalje në Serial dhe kthejeni në `D2`.
