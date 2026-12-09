---
slug: vibration_motor
driverId: vibration_motor
componentId: vib-motor
icon: "〰️"
locale: sq
title: "Moduli i Mini-Motorit të Dridhjes"
runningHeader: "K-Comp V2 – Moduli i Mini-Motorit të Dridhjes dhe kcomp_vibration_motor.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, Pllakë Breakout me Transistor, Pin Harduerik PWM (ATmega328P: D3, D5, D6, D9, D10, D11)"
flowDir: out
flow:
  - "MCU"
  - "Sinjali PWM (Pin Dixhital)"
  - "Pllaka Breakout (Transistor)"
  - "Furnizim 5V i Motorit"
  - "Motori i Dridhjes"
flowNote: "Ndizja dhe fikja e shpejtë e 5V me PWM kontrollon shpejtësinë e motorit ekscentrik përmes transistorit mbrojtës."
hardwarePitfalls:
  - id: vib-hw-stall-threshold
    severity: warning
    category: physics
    text: "Vlerat PWM nën ~80–100 zakonisht vetëm gumëzhijnë sepse çifti rrotullues nuk kapërcen fërkimin e peshës ekscentrike."
  - id: vib-hw-transistor-required
    severity: critical
    category: power
    text: "Kurrë mos lidhni një motor DC dridhjeje direkt në një pin MCU; përdorni gjithmonë pllakën breakout me transistor kundër mbirrymës dhe tensionit të kthimit."
ideas:
  - "Kohëmatës / alarm i heshtur"
  - "Navigator haptik majtas/djathtas (përdor 2!)"
  - "Reagim dridhjeje për goditje në lojë"
---

## Hardware & Physics

### 〰️ Çfarë është?

**Moduli i Dridhjes** është një motor i vogël DC me një peshë të pabalancuar (ekscentrike) të ngjitur në bosht. Kur motori rrotullohet, pesha jo e barabartë bën që i gjithë moduli të dridhet fort. Është pikërisht i njëjti harduer që përdoret në kontrolluesit e lojërave dhe telefonat inteligjentë për reagim haptik.

### ⚡ Shpjegimi Elektrik

- __Pllaka Breakout (Mbrojtja):__ Kur motori rrotullohet, tërheq rrymë të konsiderueshme, dhe kur ndalet, gjeneron një impuls tensioni të kundërt. Nëse do ta lidhnit motorin direkt në mikrokontrollues, do ta digjte menjëherë. Në pllakën breakout ka një **transistor** që vepron si portë elektronike, duke i lejuar **MCU**-së të kontrollojë rrymën në mënyrë të sigurt.
- __PWM (Modulimi i Gjerësisë së Pulsit):__ Për të kontrolluar intensitetin e dridhjes, nuk e ulim tensionin. Në vend të kësaj, e ndezim dhe e fikim furnizimin `5V` qindra herë në sekondë (`~490–980 Hz`). Duke ndryshuar gjerësinë e pulseve ON, kontrollojmë shpejtësinë e motorit.

### Fakte Kryesore Harduerike

- **Lidhja:** Lidhur me një **Pin Dixhital PWM** (p.sh., `D6`; pinet harduerike PWM në ATmega328P: `D3`, `D5`, `D6`, `D9`, `D10`, `D11`).
- **Tensioni:** Punon me `5V`.
- **Rrjedha e Sinjalit:** **MCU** ➔ Sinjali PWM (Pin Dixhital) ➔ Pllaka Breakout (Transistor) ➔ Energji me Rrymë të Lartë ➔ Motori i Dridhjes.

## Driver & API

### 📚 `kcomp_vibration_motor.h`

Kjo bibliotekë ju lejon të vendosni një shpejtësi të vazhdueshme dridhjeje ose të nisni „klikime“ haptike të shkurtra dhe jobllokuese pa ndalur pjesën tjetër të programit.

**Përdorimi:** `#include <kcomp_vibration_motor.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initVibrationMotor(uint8_t pin)` | **Setup:** Inicializon motorin në pinin PWM të specifikuar.<br />▪ `pin`: Pin dalës harduerik PWM (p.sh., `6`). |
| `void setVibrationMotor(uint8_t intensity)` | **Veprim:** Ndez motorin në një shpejtësi të caktuar (dhe anulon çdo puls aktiv).<br />▪ `intensity`: `0` (fikur) në `255` (fuqia maksimale). |
| `void stopVibrationMotor()` | **Veprim:** Ndërpret menjëherë energjinë dhe anulon çdo puls aktiv. |
| `void pulseVibrationMotor(uint8_t intensity, uint16_t durationMs)` | **Veprim:** Nis një puls haptik të përkohshëm jobllokues.<br />▪ `intensity`: `0` në `255`.<br />▪ `durationMs`: Koha në ms (p.sh., `200` për një klik të shkurtër). |
| `void updateVibrationMotor()` | **Punëtori:** Nëse përdorni funksionin e pulsit, **DUHET** ta thirrni vazhdimisht në `loop()`. Ai kontrollon orën dhe fik motorin kur mbaron koha. |

### 📝 Program Shembull

Ky program demonstron kontrollin e vazhdueshëm dhe pulset haptike jobllokuese përmes Monitorit Serial.

```c
#include <kcomp_vibration_motor.h>

#define VIB_PIN 6 // Duhet te jete nje pin me aftesi PWM

void setup() {
  Serial.begin(115200);
  initVibrationMotor(VIB_PIN);
  Serial.println("Send '1' for a short click.");
  Serial.println("Send '2' for a long, heavy rumble.");
  Serial.println("Send '3' to turn ON permanently at 50% power.");
  Serial.println("Send '0' to stop all vibration.");
}

void loop() {
  // KRITIKE: Duhet thirrur ne loop NESE perdorni pulseVibrationMotor!
  updateVibrationMotor();

  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while(Serial.available()) Serial.read(); // Pastro buferin serial

    if (cmd == '1') {
      Serial.println("Short Click (Max Power, 100ms)");
      pulseVibrationMotor(255, 100);
    } else if (cmd == '2') {
      Serial.println("Heavy Rumble (Power 150, 800ms)");
      pulseVibrationMotor(150, 800);
    } else if (cmd == '3') {
      Serial.println("Permanent ON (Power 127)");
      setVibrationMotor(127); // 127 eshte saktesisht gjysma e 255
    } else if (cmd == '0') {
      Serial.println("Emergency Stop.");
      stopVibrationMotor();
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **VibrationMotor_HapticPulses** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Tensioni i „Bllokimit“ (Gumëzhin, por nuk dridhet):__ Nëse përdorni `setVibrationMotor(20)`, motori nuk rrotullohet. Forca magnetike është tepër e dobët për të kapërcyer fërkimin e peshës së pabalancuar.
  - **Zgjidhja:** Duhet të jepni një intensitet prej të paktën `80` deri `100` që pesha të fillojë të lëvizë.
- __Dridhja pa Fund:__ Nëse thirrni `pulseVibrationMotor(255, 500)` por motori ndizet dhe nuk ndalet kurrë, keni harruar funksionin punëtor (ose e keni bllokuar me `delay()`).
  - **Zgjidhja:** Sigurohuni që `updateVibrationMotor();` të jetë brenda `loop()`. Nëse MCU nuk kontrollon vazhdimisht orën, nuk do ta dijë kurrë kur ta fikë motorin.
- __Pini PWM & Përputhshmëria me Timer1:__ Lidheni gjithmonë në një pin harduerik PWM (`D3`, `D5`, `D6`, `D9`, `D10`, `D11` në ATmega328P) dhe shmangni `D9`/`D10` kur kombinoni drejtues Timer1 si `kcomp_servo_sg90.h`.

## Lab Tasks

1. **Pragu i Nisjes:** Rrisni `setVibrationMotor()` nga `40` në `140` me hapa prej `10` për të gjetur intensitetin e saktë të nisjes së modulit tuaj.
2. **Alarm me Dy Klikime:** Nisni dy pulse `100 ms` në `255` me pushim `150 ms` duke përdorur `millis()` dhe `updateVibrationMotor()` pa `delay()`.
3. **Haptikë Interaktive:** Kombinoni motorin në `D6` me një buton që klikimet e shkurtra të nisin `pulseVibrationMotor(255, 100)` dhe mbajtja e gjatë `setVibrationMotor(150)`.
