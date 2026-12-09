---
slug: ld2410
driverId: ld2410
componentId: ld2410c
icon: "📡"
locale: sq
title: "Radari i Pranisë Njerëzore (LD2410C)"
runningHeader: "K-Comp V2 – Radari i Pranisë Njerëzore LD2410C dhe kcomp_ld2410.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V (~80 mA), UART Serial RX/TX (p.sh. D6 & D7, të kryqëzuara), 9600 baud në AVR SoftwareSerial"
flowDir: in
flow:
  - "Valët e Radarit"
  - "Reflektimi"
  - "Çipi LD2410C"
  - "UART Serial"
  - "MCU"
flowNote: "Reflektimet FMCW 24 GHz dekodohen në modul dhe transmetohen vazhdimisht si korniza binare UART."
hardwarePitfalls:
  - id: ld2410-hw-baud-rate
    severity: critical
    category: wiring
    text: "Shpejtësia nga fabrika është 256000 baud (tepër shpejt për AVR SoftwareSerial); kaloni në 9600 baud për AVR ose riktheni 256000 për aplikacionin Bluetooth."
  - id: ld2410-hw-metal-and-power
    severity: warning
    category: physics
    text: "Radari 24 GHz depërton plastikë dhe dru të hollë, por bllokohet nga metali; siguroni furnizim të qëndrueshëm 5V (~80 mA)."
ideas:
  - "Llambë tavoline që qëndron ndezur ndërsa rri ulur"
  - "Numërues i pranisë në dhomë"
  - "Ekran që zgjohet pa prekje"
---

## Hardware & Physics

### 📡 Çfarë është?

**LD2410C** është një sensor „mmWave Radar“. Ndryshe nga sensorët e thjeshtë të lëvizjes (PIR) që shohin vetëm *lëvizjen*, ky radar dërgon valë radio me frekuencë të lartë për të zbuluar __Praninë__.

- Përmban një transmetues dhe marrës radio __24 GHz__.
- Mund të zbulojë njerëz __të palëvizshëm__ duke ndjerë lëvizjet e vogla gjatë frymëmarrjes.

### ⚡ Shpjegimi Elektrik

- **Teknologjia:** Përdor teknologjinë e radarit „FMCW“ (Frequency Modulated Continuous Wave), si në makinat moderne.
- **Këndi i Rrezes:** Sheh një kon prej rreth `60°`. Nuk sheh dot përmes metalit, por __sheh përmes plastikës dhe drurit të hollë__ (ndaj mund ta fshihni brenda një kutie të printuar në 3D!).
- **Energjia:** Kërkon `5V` dhe konsumon rreth `80 mA`.

### Fakte Kryesore Harduerike

- **Lidhja:** UART Serial (`RX` / `TX`), p.sh. Pini `6` dhe Pini `7` (të kryqëzuara: `TX` i sensorit ➔ `RX` i MCU, `RX` i sensorit ➔ `TX` i MCU).
- **Baud Rate i Fabrikës:** `256000` (tepër shpejt për SoftwareSerial në AVR; ndryshojeni në `9600`).
- **Baud Rate i Studentit:** `9600` (i domosdoshëm për SoftwareSerial).
- **Tensioni i Furnizimit:** `5V` (`~80 mA`).
- **Rrjedha e Sinjalit:** Valët e Radarit ➔ Reflektimi ➔ Çipi LD2410C ➔ UART Serial ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ld2410.h`

Kjo bibliotekë menaxhon rrjedhën e vazhdueshme binare të të dhënave dhe thjeshton raportimin e radarit.

**Përdorimi:** `#include <kcomp_ld2410.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initLD2410(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 9600UL)` | **Setup:** Nis lidhjen me radarin dhe pret deri në `1.5 s` për një kornizë të vlefshme.<br />▪ `rxPin` / `txPin`: Pinet e MCU (p.sh. `6` dhe `7`).<br />▪ `baudRate`: Shpejtësia (përdorni `9600` për SoftwareSerial).<br />▪ Kthen `true` nëse sensori është online. |
| `bool updateLD2410()` | **Përpunimi:** DUHET thirrur vazhdimisht në `loop()`. Lexon të dhënat hyrëse.<br />▪ Kthen `true` kur mbërrin një kornizë e re. |
| `bool isLD2410PresenceDetected()` | **Kontrollo:** Kthen `true` nëse ndodhet dikush (Në lëvizje OSE Ulur). |
| `bool isLD2410Moving()` | **Kontrollo:** Kthen `true` nëse zbulohet ecje/vrapim. |
| `bool isLD2410Stationary()` | **Kontrollo:** Kthen `true` nëse zbulohet qëndrim ulur/frymëmarrje. |
| `int16_t getLD2410DistanceCM()` | **Distanca:** Kthen distancën deri te objektivi në `cm`. |
| `uint8_t getLD2410MovingEnergy()` | **Energjia:** Kthen energjinë e radarit për objektiva në lëvizje (`0–100`). |
| `uint8_t getLD2410StationaryEnergy()` | **Energjia:** Kthen energjinë e radarit për objektiva stacionarë (`0–100`). |
| `void setLD2410BaudRate(uint32_t newBaud)` | **Konfigurimi:** Dërgon komandën inxhinierike për të ndryshuar përgjithmonë shpejtësinë e sensorit (p.sh. `9600` ose `256000`) dhe rinis radarin. |

### 📝 Program Shembull

Ky program tregon nëse ka dikush në dhomë dhe, nëse po, shkruan informacionin në Serial Monitor (ulur, në lëvizje, distanca).

```c
#include <kcomp_ld2410.h>

#define RX_PIN 6 // Kujdes: TX lidhet me RX,
#define TX_PIN 7 //         RX lidhet me TX!

void setup() {
  Serial.begin(115200);
  if (!initLD2410(RX_PIN, TX_PIN, 9600)) { // Inicializo ne 9600 baud
    Serial.println("CRITICAL ERROR: Sensor not found!");
    while(1); // Ndalo
  }
  Serial.println("Radar System Online.");
}

void loop() {
  // 1. Lexo te dhenat (duhet thirrur shpejt!)
  if (updateLD2410()) {
    // 2. Logjika - Printo distancen dhe gjendjen
    if (isLD2410PresenceDetected()) {
      Serial.print("Target at: ");
      Serial.print(getLD2410DistanceCM());
      Serial.print(" cm");
      if (isLD2410Stationary()) Serial.println(" [Sitting]");
      else Serial.println(" [Moving]");
    } else {
      // 3. Printo mesazhin per dhome bosh
      Serial.println("Room Empty.");
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **LD2410_PresenceRadar** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __„Aplikacioni im nuk lidhet më!“__
  - **Shkaku:** Ndryshuat baud rate në `9600` për K-Comp. Aplikacioni Bluetooth *HLKRadarTool* pret `256,000`.
  - **Zgjidhja:** Nuk mund t'i përdorni të dyja njëkohësisht. Nëse ju duhet aplikacioni, përdorni programin e rikthimit për ta kthyer sensorin në `256,000` baud.
- __Korniza të Humbura & `delay()` në `loop()`:__
  - **Shkaku:** Në ATmega328P, SoftwareSerial ka vetëm një bufer marrjeje `64` bajtësh. Shtimi i `delay()` bën që kornizat e radarit të tejmbushen dhe të humbasin.
  - **Zgjidhja:** Mos e bllokoni kurrë `loop()` — thirrni `updateLD2410()` në çdo cikël dhe verifikoni lidhjen e kryqëzuar `TX`/`RX`.

## Lab Tasks

1. **Llambë Inteligjente Tavoline:** Ekzekutoni `LD2410_PresenceRadar` në `D6`/`D7` (`9600` baud) dhe mbani një LED të ndezur sa kohë `isLD2410PresenceDetected()` është `true` edhe kur rrini pa lëvizur.
2. **Filtër i Pragut të Energjisë:** Printoni `getLD2410MovingEnergy()` dhe `getLD2410StationaryEnergy()` (`0–100`) dhe aktivizoni daljen vetëm kur energjia stacionare kalon `40`.
3. **Testi i Kutisë së Fshehur:** Vendosni një kuti plastike ose dërrasë të hollë druri para radarit për të provuar depërtimin e valëve `24 GHz`, pastaj provoni me një kapak metalik për të parë bllokimin.
