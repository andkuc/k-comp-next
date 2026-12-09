---
slug: ir_transmitter
driverId: ir_transmitter
componentId: ir-tx
icon: "🔦"
locale: sq
title: "Transmetuesi Infrakuq (IR LED)"
runningHeader: "K-Comp V2 – Transmetuesi Infrakuq dhe kcomp_ir_transmitter.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme – A po pulson vërtet LED-i im IR?"
electrical: "Pin dixhital dalës 5V/3.3V për LED IR 940 nm (me rezistor ose transistor), bartës 38/40 kHz me bit-banging"
flowDir: out
flow:
  - "MCU"
  - "Sinjal Bit-Banged 38/40 kHz"
  - "IR LED (940 nm)"
  - "Pajisja e Synuar (TV / Marrës)"
flowNote: "Pulset me micros()/delayMicroseconds() modulojnë një bartës 38 ose 40 kHz pa asnjë konflikt me timer-at harduerikë."
hardwarePitfalls:
  - id: ir-tx-hw-invisible-light
    severity: tip
    category: physics
    text: "Drita infrakuqe 940 nm është e padukshme për syrin; përdorni kamerën e telefonit për të parë LED-in IR duke pulsuar vjollcë."
  - id: ir-tx-hw-resistor-range
    severity: warning
    category: wiring
    text: "Lidhni gjithmonë një rezistor në seri (p.sh. 100 Ω) ose një modul IR me transistor; drejtimi direkt nga GPIO e kufizon rrezen në ~1–2 m."
ideas:
  - "Telekomandë universale për projektorin e klasës"
  - "Lojë laser-tag infra e kuqe (me Marrës IR)"
  - "Dërgues mesazhesh sekrete IR mes dy pllakave"
---

## Hardware & Physics

### 🔦 Çfarë është?

**Transmetuesi Infrakuq** është një **LED IR** i posaçëm (gjatësi vale `940 nm`) që e kthen mikrokontrolluesin tuaj në një telekomandë universale të programueshme. Në vend të dritës së dukshme, ai dërgon impulse të shpejta të padukshme për të kontrolluar televizorë, projektorë ose një **MCU** tjetër me marrës IR.

### ⚡ Shpjegimi Elektrik

Që drita e diellit dhe llambat e dhomës të mos e ngatërrojnë televizorin, çdo protokoll fsheh bitet brenda një vale bartëse me frekuencë të lartë:

- __Bartësi i Moduluar (`38 kHz` / `40 kHz`):__ Gjatë një pulsi „mark“, **MCU** ndez dhe fik LED-in IR `38.000` herë në sekondë (NEC, Samsung, Acer) ose `40.000` herë në sekondë (Sony SIRC). Gjatë pauzës „space“, LED-i rri i fikur.
- __Bit-Banging pa Timer:__ Ndryshe nga bibliotekat klasike IR që zënë `Timer2` dhe prishin PWM ose buzzer-in, ky drejtues gjeneron bartësin vetëm me `micros()` dhe `delayMicroseconds()`. Mund ta lidhni LED-in IR në **çdo pin dixhital dalës**.
- __Dallimet e Protokolleve:__ NEC/Acer përdorin puls nisjeje `9 ms`, Samsung `4.5 ms`, ndërsa Sony dërgon korniza `12-bitëshe` `3` herë radhazi në `40 kHz`.

### Fakte Kryesore Harduerike

- **Lidhja:** Çdo Pin Dixhital Dalës (p.sh. `D2` ose `D3` — nuk kërkohet pin PWM).
- **Protokollet e Mbështetura:** `38 kHz` NEC (`21-butonësh` & Acer), `38 kHz` Samsung, `40 kHz` Sony SIRC (`12-bit`).
- **Gjatësia e Valës & Tensioni:** IR LED `940 nm`, logjikë `3.3V` ose `5V` (me rezistor kufizues ose transistor).
- **Rrjedha e Sinjalit:** **MCU** ➔ Sinjal Bit-Banged `38/40 kHz` ➔ IR LED (`940 nm`) ➔ Pajisja e Synuar (TV / Marrës).

## Driver & API

### 📚 `kcomp_ir_transmitter.h`

Kjo bibliotekë fsheh lakët e saktë në mikrosekonda dhe ofron tabela të gatshme `#define` për telekomanda NEC 21-butonëshe (`IR_BTN_*`), televizorë Sony (`SONY_BTN_*`), televizorë Samsung (`SAMSUNG_BTN_*`) dhe projektorë Acer (`ACER_BTN_*`).

**Përdorimi:** `#include <kcomp_ir_transmitter.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initIRTransmitter(uint8_t pin)` | **Setup:** Konfiguron `pin` si `OUTPUT` dhe e vendos në `LOW` që LED-i IR të nisë i fikur.<br />▪ `pin`: Çdo pin dixhital dalës (p.sh. `2`). |
| `void sendIR21Button(uint32_t hexCode)` | **NEC (`38 kHz`):** Dërgon një kornizë `32-bitëshe` NEC (`9 ms` / `4.5 ms` header, MSB i pari).<br />▪ `hexCode`: p.sh. `IR_BTN_POWER`, `IR_BTN_VOL_UP`. |
| `void sendIRSonyTV(uint32_t hexCode)` | **Sony SIRC (`40 kHz`):** Dërgon një kornizë `12-bitëshe` (LSB i pari) të përsëritur `3` herë (`45 ms` pauzë).<br />▪ `hexCode`: p.sh. `SONY_BTN_POWER`, `SONY_BTN_MUTE`. |
| `void sendIRSamsungTV(uint32_t hexCode)` | **Samsung (`38 kHz`):** Dërgon një kornizë `32-bitëshe` Samsung TV (`4.5 ms` / `4.5 ms` header).<br />▪ `hexCode`: p.sh. `SAMSUNG_BTN_POWER`, `SAMSUNG_BTN_VOL_UP`. |
| `void sendIRAcerBeamer(uint32_t hexCode)` | **Acer (`38 kHz`):** Dërgon një kornizë të zgjeruar `32-bitëshe` NEC për projektorë Acer.<br />▪ `hexCode`: p.sh. `ACER_BTN_POWER`, `ACER_BTN_SOURCE`, `ACER_BTN_HIDE`. |

### 📝 Program Shembull

Ky program kompakt ju lejon të dërgoni komanda IR për Samsung, Sony ose një marrës 21-butonësh direkt nga Serial Monitor.

```c
#include <kcomp_ir_transmitter.h>

#define IR_TX_PIN 2 // Cdo pin dixhital dales funksionon!

void setup() {
  Serial.begin(115200);
  initIRTransmitter(IR_TX_PIN);
  Serial.println("--- IR Transmitter Ready ---");
  Serial.println("Send '1'=Samsung Power, '2'=Sony Mute, '3'=NEC Power");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == '1') {
      Serial.println("Sending Samsung TV POWER...");
      sendIRSamsungTV(SAMSUNG_BTN_POWER);
    } else if (cmd == '2') {
      Serial.println("Sending Sony TV MUTE...");
      sendIRSonyTV(SONY_BTN_MUTE);
    } else if (cmd == '3') {
      Serial.println("Sending 21-Button NEC POWER...");
      sendIR21Button(IR_BTN_POWER);
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë të telekomandës me menu OLED **IRTransmitter_SendCodes** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __„Asgjë nuk ndodhi — a është i prishur?“ (Triku i Kamerës):__ Sytë e njeriut nuk e shohin dritën infrakuqe `940 nm`.
  - __Zgjidhja:__ Hapni kamerën e telefonit (kamerat e përparme zakonisht kanë filtër IR më të dobët) dhe drejtojeni te LED-i IR ndërsa thirrni `sendIR21Button()` — do të shihni drita vjollcë në ekran!
- __Rreze e Shkurtër & Pamje e Drejtpërdrejtë:__ Një LED i thjeshtë IR direkt në një pin `20 mA` të MCU arrin vetëm `~1–2 m` dhe duhet drejtuar saktë nga marrësi. Përdorni një modul IR me transistor për rreze të plotë dhome.
- __Kohë Transmetimi Bllokuese:__ Çdo kornizë bllokon CPU-në për `~65–70 ms` (NEC/Samsung/Acer) ose `~180 ms` (Sony `3x`). Kjo është normale dhe nuk preket asnjë timer harduerik (`Timer1`/`Timer2`).

## Lab Tasks

1. **Testi me Kamerën e Telefonit:** Lidhni LED-in IR në `D2`, dërgoni `IR_BTN_POWER` çdo sekondë dhe verifikoni pulsin vjollcë me kamerën e telefonit.
2. **Lidhje IR Midis Dy Pllakave:** Çiftoni një pllakë me `sendIR21Button()` dhe një të dytë me `IRReceiver_DecodeRemote` për të dërguar `IR_BTN_1`..`IR_BTN_3`.
3. **Telekomandë TV me OLED:** Ekzekutoni `IRTransmitter_SendCodes` dhe shtoni `ACER_BTN_HIDE` në menunë OLED me `sendIRAcerBeamer()`.
