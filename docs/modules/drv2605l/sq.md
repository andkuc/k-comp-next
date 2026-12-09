---
slug: drv2605l
driverId: drv2605l
componentId: drv2605l
icon: "📳"
locale: sq
title: "Drejtuesi Haptik DRV2605L dhe Motori Audio-to-Vibe"
runningHeader: "K-Comp V2 – Drejtuesi Haptik DRV2605L dhe kcomp_drv2605l.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Logjikë 3.3V ose 5V, Linja I2C (SDA/SCL), Adresa Fikse 0x5A, Dalje ERM/LRA + Hyrje Audio Analoge IN"
flowDir: out
flow:
  - "MCU"
  - "Linja I2C (0x5A)"
  - "Kontrolluesi DRV2605L & ROM"
  - "Amplifikatori"
  - "Motori (OUT)"
  - "Dridhja Fizike"
flowNote: "Impulsi aktiv i nisjes dhe frenimi me polaritet të kundërt shndërrojnë profilet ROM ose audion (pini IN) në efekte të qarta."
hardwarePitfalls:
  - id: drv2605l-hw-common-ground
    severity: critical
    category: wiring
    text: "Në modalitetin Audio-to-Vibe, burimi i audios duhet të ketë masë të përbashkët (GND) me MCU, përndryshe motori nuk reagon."
  - id: drv2605l-hw-fixed-address
    severity: warning
    category: wiring
    text: "DRV2605L ka adresë fikse I2C 0x5A, ndaj vetëm një modul mund të lidhet në një linjë I2C pa multiplekser."
ideas:
  - "Kontrollues lojërash me dridhje"
  - "Kohëmatës i heshtur / sinjalizues Morse"
  - "Navigator taktil për aksesueshmëri"
---

## Hardware & Physics

### ⌨️ Çfarë është?

**Moduli DRV2605L** është një **Koprocesor Harduerik**. Detyra e tij është të menaxhojë fizikën e motorit. Ai përmban një memorie të brendshme (**ROM**) plot me profile të paraprogramuara — si kurba e saktë e tensionit për të simuluar një „klik“ mekanik, një „goditje të dyfishtë“ ose një „rrahje zemre“.

### ⚡ Shpjegimi Elektrik: PWM kundrejt Drejtimit Aktiv

- __PWM i thjeshtë (Mënyra e vjetër):__ Me një transistor bazik, **MCU** pulson energjinë manualisht (`PWM`). Kur fiket, pesha e motorit ngadalësohet avash, duke krijuar një dridhje të „butë“ e të paqartë.
- __Drejtimi Aktiv:__ **DRV2605L** zëvendëson transistorin me një qark amplifikatori aktiv. Për një „Klik“ të mprehtë, ai jep një impuls të shkurtër tensioni (overdrive) për ta lëvizur motorin menjëherë dhe më pas kthen polaritetin elektrik për ta frenuar pastër.

### 🧠 Koncepti Bazë: Modalitetet e Memories ROM

Për të përdorur këtë çip, e konfiguroni në një nga tre modalitetet e punës:

- __Modaliteti ROM:__ Çipi luan profile të paraprogramuara nga memoria (Biblioteka ERM 1). Mund të lidhni disa efekte (si `VIBE_RAMP_UP_SHORT`) radhazi në deri në 8 vende sekuence (`0`–`7`).
- __Modaliteti Audio:__ Çipi përdor një algoritëm filtri të brendshëm për të kthyer një sinjal audio analog nga pini `IN` në dridhje taktile.
- __Modaliteti në Kohë Reale (RTP):__ Anashkalon memorien ROM, duke ju lejuar të dërgoni nivele të drejtpërdrejta fuqie për dridhje me kohëzgjatje të lirë.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa e Parazgjedhur:** `0x5A` *(adresë fikse harduerike)*.
- **Tensioni Logjik:** `3.3V` ose `5V` *(5V në K-Comp)*.
- **Rrjedha e Sinjalit:** **MCU** ➔ Linja I²C ➔ Kontrolluesi DRV2605L ➔ ROM i Brendshëm ➔ Amplifikatori ➔ Motori (`OUT`) ➔ Dridhja Fizike.
- **Rrjedha e Sinjalit (Audio-Mode):** Pini `IN` ➔ Kontrolluesi DRV2605L ➔ ADC i Brendshëm ➔ Algoritmi i Filtrit ➔ Amplifikatori ➔ Motori (`OUT`) ➔ Dridhja Fizike.

## Driver & API

### 📚 `kcomp_drv2605l.h`

Kjo bibliotekë shërben si urë që i lejon **MCU**-së të nisë dridhje të paraprogramuara, të kthejë audion live në dridhje ose të kontrollojë manualisht intensitetin.

**Përdorimi:** `#include <kcomp_drv2605l.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initDRV2605L(uint8_t address = DRV2605L_I2C_ADDR)` | **Setup:** Nis modulin përmes I²C dhe zgjedh Bibliotekën ERM 1.<br />▪ `address`: Adresa opsionale 7-bitëshe (parazgjedhja `0x5A`).<br />▪ Kthen `true` nëse hardueri gjendet, `false` nëse mungon. |
| `void setDRV2605LRomMode()` | **Konfigurim:** Aktivizon modalitetin ROM për efektet haptike të paraprogramuara. |
| `void playDRV2605LEffect(uint8_t effectId)` | **Veprim:** Luan menjëherë një efekt të vetëm nga lista e efekteve.<br />▪ `effectId`: Makroja e paracaktuar e efektit (p.sh., `VIBE_HEARTBEAT`). |
| `void setDRV2605LSequenceSlot(uint8_t slotNumber, uint8_t effectId)` | **Konfigurim:** Vendos një efekt në një vend të brendshëm të memories.<br />▪ `slotNumber`: Vendi i sekuencës (`0` deri `7`).<br />▪ `effectId`: Makroja që do të ngarkohet (ose `VIBE_STOP`). |
| `void playDRV2605LSequence()` | **Veprim:** Luan sekuencën duke filluar nga vendi `0`. **Rregull:** Sigurohuni që vendi pas efektit të fundit të jetë `VIBE_STOP` (`0`)! |
| `void stopDRV2605L()` | **Veprim:** Pastron bitin e nisjes dhe ndal menjëherë efektin aktiv ROM. |
| `void setDRV2605LAudioMode()` | **Konfigurim:** Ia kalon kontrollin pinit fizik `IN`. Lidhni një burim audio dhe motori do të dridhet me ritmin. |
| `void setDRV2605LRealTimeMode()` | **Konfigurim:** Anashkalon ROM-in. Çipi ruan çdo intensitet që i dërgoni derisa ta ndryshoni. |
| `void setDRV2605LIntensity(uint8_t intensity)` | **Veprim:** Vendos fuqinë e papërpunuar të motorit në modalitetin RTP.<br />▪ `intensity`: Nga `0` (fikur) në `255` (fuqia maksimale). |

### Makrot e Paracaktuara (`effectId`)

- **Klikime & Goditje:** `VIBE_STRONG_CLICK_100` / `60` / `30`, `VIBE_SHARP_CLICK_100` / `60` / `30`, `VIBE_SHARP_TICK_100` / `60` / `30`, `VIBE_SOFT_BUMP_100` / `60` / `30`, `VIBE_DOUBLE_CLICK_100` / `60`, `VIBE_TRIPLE_CLICK_100`, `VIBE_SOFT_FUZZ_60`
- **Alarme & Pulse:** `VIBE_STRONG_BUZZ_100` / `80` / `60` / `40` / `20`, `VIBE_PULSE_ALERT_100` / `80` / `60` / `40` / `20`
- **Tranzicione & Speciale:** `VIBE_TRANSITION_UP`, `VIBE_TRANSITION_DOWN`, `VIBE_RAMP_UP_LONG`, `VIBE_RAMP_DOWN_LONG`, `VIBE_RAMP_UP_SHORT`, `VIBE_RAMP_DOWN_SHORT`, `VIBE_HEARTBEAT`, `VIBE_HEARTBEAT_FAST`, `VIBE_HEARTBEAT_SLOW`

### 📝 Program Shembull

Ky program kalon midis një sekuence autonome, modalitetit Audio-to-Vibe (zëvendësim ndijor) dhe një pulsi në kohë reale me kohëzgjatje manuale.

```c
#include <kcomp_drv2605l.h>

void setup() {
  Serial.begin(115200);
  if (!initDRV2605L()) {
    Serial.println("Hardware Error: DRV2605L not found. Check wiring!");
    while(1);
  }
  Serial.println("--- Tactile Interface Ready ---");
  Serial.println("1: Play 8-Slot Complex Sequence (Fire and Forget)");
  Serial.println("2: Enter Audio-to-Vibe Mode (Sensory Substitution)");
  Serial.println("4: Real-Time Playback (3-Second Custom Vibe)");
  Serial.println("0: Exit Audio Mode / Stop Motor");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while(Serial.available()) Serial.read(); // Pastro buferin

    if (cmd == '1') {
      Serial.println(">> Playing 8-Slot Complex Sequence...");
      setDRV2605LRomMode(); // Sigurohu qe jemi ne modalitetin ROM
      // Nderto nje sekuence
      setDRV2605LSequenceSlot(0, VIBE_SOFT_BUMP_100);   // 1. Fillim i bute
      setDRV2605LSequenceSlot(1, VIBE_SHARP_TICK_100);  // 2. Tik i shpejte
      setDRV2605LSequenceSlot(2, VIBE_RAMP_UP_SHORT);   // 3. Rritje e fuqise
      setDRV2605LSequenceSlot(3, VIBE_RAMP_DOWN_SHORT); // 4. Zbehje
      setDRV2605LSequenceSlot(4, VIBE_STOP);            // 5. Shenuesi i fundit
      playDRV2605LSequence();
    }
    else if (cmd == '2') {
      Serial.println(">> AUDIO MODE. Send audio into the 'IN' pin.");
      setDRV2605LAudioMode();
    }
    else if (cmd == '4') {
      Serial.println(">> Bypassing ROM: Starting 3-second vibration...");
      setDRV2605LRealTimeMode(); // 1. Kalo ne modalitetin ne kohe reale
      setDRV2605LIntensity(127); // 2. Ndiz motorin ne 50% fuqi
      delay(3000);               // 3. Ti je pergjegjes per kohen!
      setDRV2605LIntensity(0);   // 4. Fik motorin
      setDRV2605LRomMode();      // 5. Kthehu ne ROM qe '1' te punoje perseri
      Serial.println(">> Done.");
    }
    else if (cmd == '0') {
      Serial.println(">> Stopped. Returned to standard mode.");
      setDRV2605LRomMode();
      stopDRV2605L();
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **DRV2605L_HapticEffects** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __„Gumëzhima e Pafund“ (Sekuenca pa Fund):__ Programuat një sekuencë, por pas përfundimit efektet e mbetura vazhdojnë të luhen.
  - **Zgjidhja:** Përfundoni gjithmonë çdo sekuencë duke vendosur `VIBE_STOP` (ose thjesht `0`) në vendin menjëherë pas efektit të fundit.
- __Kurthi i „Audios së Heshtur“ (Mungesa e Masës së Përbashkët):__ Kaluat në modalitetin Audio me sinjal muzike në pinin `IN`, por motori nuk lëviz.
  - **Zgjidhja:** Lidhni telin e masës nga burimi i audios me pinin `GND` të pllakës. Kjo quhet **„Masë e Përbashkët“ (Common Ground)**.
- __Ndalimi i Modalitetit në Kohë Reale (RTP):__ Thirrja e `stopDRV2605L()` pastron vetëm bitin e nisjes ROM. Kur dilni nga RTP, vendosni gjithmonë `setDRV2605LIntensity(0)` dhe pastaj `setDRV2605LRomMode()`.

## Lab Tasks

1. **Eksplorimi i Efekteve:** Ekzekutoni `DRV2605L_HapticEffects` dhe krahasoni `VIBE_STRONG_CLICK_100`, `VIBE_DOUBLE_CLICK_100` dhe `VIBE_HEARTBEAT`.
2. **Sekuencë me 5 Vende:** Lidhni pesë efekte ROM në vendet `0`–`4`, mbylleni vendin `5` me `VIBE_STOP` dhe niseni përmes Serial.
3. **Rampë në Kohë Reale:** Në modalitetin RTP, rrisni `setDRV2605LIntensity()` butësisht nga `30` në `127` dhe prapë në `0` me `millis()`, pastaj kthehuni në ROM.
