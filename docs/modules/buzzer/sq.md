---
slug: buzzer
driverId: buzzer
componentId: onboard_buzzer
icon: "🔊"
locale: sq
title: "Buzzer Pasiv"
runningHeader: "K-Comp V2 – Buzzer dhe kcomp_buzzer.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Buzzer pasiv piezo i drejtuar nga tranzistori NPN T1_Z me diodë mbrojtëse (D9, DIP S1-6 ON, AVR Timer2)"
flowDir: out
flow:
  - "MCU"
  - "Transistori (T1_Z)"
  - "Buzzer Pasiv"
  - "Valë Zanore"
flowNote: "Tranzistori NPN T1_Z amplifikon sinjalin nga D9 sepse buzzer-i kërkon më shumë rrymë sesa mund të japë drejtpërdrejt pini i MCU."
hardwarePitfalls:
  - id: buzzer-hw-dip-s1-6
    severity: critical
    category: wiring
    text: "Çelësi DIP S1-6 duhet të jetë ON që faza e tranzistorit (T1_Z) të lidhet me pinin D9."
  - id: buzzer-hw-timer2-pwm
    severity: critical
    category: timing
    text: "AVR tone() përdor Timer2, gjë që çaktivizon analogWrite() PWM në pinet D3 dhe D11."
ideas:
  - "Sirenë alarmi"
  - "Sinjal akustik parkimi"
  - "Melodi loje retro"
---

## Hardware & Physics

### 🔊 Çfarë është?

**Buzzer-i Pasiv** është një komponent i vogël që prodhon tingull. Ai vepron si një altoparlant miniaturë. Ju mund të kontrolloni **lartësinë e tonit** (frekuencën) për të luajtur nota të ndryshme muzikore.

### ⚡ Shpjegimi Elektrik

Brenda kutisë ndodhet një **element piezoelektrik**. Kur i jepni rrymë elektrike, ai deformohet lehtë.

- Nëse e ndizni dhe e fikni rrymën shumë shpejt, elementi dridhet.
- Këto dridhje shtyjnë ajrin dhe krijojnë valë zanore.
- **Frekuenca:** Sa më shpejt të ndizni/fikni, aq më i lartë është toni (p.sh., `440Hz` = Nota `A4`).

### Fakte Kryesore Harduerike:

- **Lidhja:** Buzzer-i lidhet me **Pinin Dixhital `D9`** (kërkon **çelësin DIP `S1-6` = ON**).
- **Rrjedha e Sinjalit:** **MCU (`Pini D9`) ➔ Tranzistori (`T1_Z` Amplifikator) ➔ Buzzer ➔ 0V**
- *(Shënim: Skema përdor një tranzistor NPN (`T1_Z`) me diodë mbrojtëse sepse buzzer-i kërkon më shumë rrymë sesa mund të furnizojë drejtpërdrejt mikrokontrolluesi.)*

## Driver & API

### 📚 `kcomp_buzzer.h`

Kjo bibliotekë e bën të lehtë luajtjen e notave të vetme ose melodive. **Përdorimi:** `#include <kcomp_buzzer.h>`.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initBuzzer()` | **Setup:** Konfiguron Pinin `D9`. Duhet thirrur në **`setup()`**. |
| `void playBuzzerTone(uint16_t frequency)` | **Ton Manual:** Nis një ton me `frequency` (Hz) dhe vazhdon derisa ta ndalni (`NOTE_REST` / `0` e hesht). |
| `void stopBuzzer()` | **Heshtje:** Ndalon menjëherë çdo ton ose melodi aktive. |
| `void playBuzzerBeep(uint16_t frequency, uint16_t durationMs)` | **Sinjal i Kohëzuar:** Luan një ton për `durationMs` milisekonda në sfond dhe kthehet menjëherë. |
| `void playBuzzerBeepBlocking(uint16_t frequency, uint16_t durationMs)` | **Sinjal (Pritje):** Luan një ton për `durationMs` milisekonda dhe pret derisa të mbarojë. |
| `void playBuzzerMelodyBlocking(const uint16_t* notes, const uint16_t* durations, uint8_t length)` | **Luaj Këngë (Pritje):** Luan një melodi të plotë (`notes` në Hz, `durations` si pjesëtues: `4` = çerek, `8` = tetëshe). Procesori pret derisa të mbarojë. |
| `void playBuzzerMelody(const uint16_t* notes, const uint16_t* durations, uint8_t length)` | **Luaj Këngë (Sfond):** Luan melodinë ndërsa kodi tjetër vazhdon punën. *(Kërkon `updateBuzzer()` në `loop()` dhe vargje globale/static.)* |
| `void updateBuzzer()` | **Menaxheri:** Kontrollon nëse është koha për notën tjetër. **Duhet thirrur vazhdimisht në `loop()` për melodi jobllokuese.** |
| `bool isBuzzerPlaying()` | **Statusi:** Kthen `true` ndërsa një ton, sinjal ose melodi është aktive. |

### 🎵 Notat Muzikore

Biblioteka përfshin tabelën e plotë të notave standarde — p.sh. `NOTE_C4`, `NOTE_A4` (`440 Hz`), `NOTE_FS5` dhe `NOTE_REST` (`0` = pauzë). Shihni `kcomp_buzzer.h` për listën e plotë!

### 📝 Program Shembull

Ky program tregon një ton manual, një sinjal jobllokues dhe një melodi në sfond.

```c
#include <kcomp_buzzer.h>

// --- Variabla Globale (Te Dhenat e Melodise) ---
// Duhet t'i percaktojme jashte setup/loop qe te mos fshihen!
uint16_t melody[] = { NOTE_C4, NOTE_E4, NOTE_G4, NOTE_C5 };
uint16_t durations[] = { 8, 8, 8, 4 }; // 8=teteshe, 4=cerek note

void setup() {
  Serial.begin(115200);
  initBuzzer(); // Inicializo Harduerin (DIP S1-6 ne ON!)

  // --- Demo 1: Ton Manual Bllokues ---
  Serial.println("Test 1: Manual Beep (1 second)");
  playBuzzerTone(NOTE_A4); // Ndiz tingullin (440Hz)
  delay(1000);             // Prit 1s (Procesori eshte i bllokuar)
  stopBuzzer();            // Fik tingullin manualisht
  delay(500);

  // --- Demo 2: Efekt Zanor Jobllokues ---
  Serial.println("Test 2: Coin Sound (Non-Blocking)");
  // Luan ton te larte per 200ms. Kodi vazhdon MENJEHERE.
  playBuzzerBeep(NOTE_E6, 200);
  delay(1000); // Presim pak qe ta degjoni qarte

  // --- Demo 3: Melodi ne Sfond ---
  Serial.println("Test 3: Playing Melody in Background...");
  // Nis melodine globale (4 nota)
  playBuzzerMelody(melody, durations, 4);
}

void loop() {
  // --- Thelbesore: Mbaj Muziken Aktiv ---
  // Kontrollon oren dhe kalon te nota tjeter kur duhet.
  updateBuzzer();

  // Mund te kryeni pune tjeter ketu (butona, sensore)
  // dhe muzika do te vazhdoje automatikisht!
  delay(10);
}
```

💡 **Provoje vetë:** Shembullin e plotë **Buzzer_TonesAndMelody** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

- __Çelësi DIP `S1-6`:__ Sigurohuni që **DIP `S1-6` = ON**, përndryshe `D9` shkëputet nga tranzistori (`T1_Z`) dhe nuk dëgjohet asgjë.
- __Timer2 & PWM në `D3` / `D11`:__ Në ATmega328P, `tone()` zë ekskluzivisht **Timer2**, duke çaktivizuar `analogWrite()` PWM në **`D3`** dhe **`D11`** dhe duke rënë ndesh me biblioteka të tjera Timer2.
- __Vargje Globale për Melodinë:__ `playBuzzerMelody()` ruan vetëm tregues drejt `notes` dhe `durations` pa i kopjuar. Deklarojini gjithmonë **globale** ose `static` — vargjet lokale zhduken sapo kthehet funksioni!
- __Bllokuese kundrejt Sfondit:__ `playBuzzerBeepBlocking()` dhe `playBuzzerMelodyBlocking()` ngrijnë **MCU**-në deri në fund. Përdorni `playBuzzerMelody()` + `updateBuzzer()` kur butonat ose lojërat duhet të mbeten reaktive.

## Lab Tasks

1. **Efekte Monedhe & Alarmi:** Aktivizoni dy efekte të ndryshme jobllokuese me butonat START dhe SELECT duke mbajtur `updateBuzzer()` aktiv.
2. **Melodi Personale:** Krijoni një melodi me 8 nota dhe pauza `NOTE_REST` në vargje globale dhe riniseni sa herë `isBuzzerPlaying()` bëhet `false`.
3. **Sintetizator me Potenciometër:** Hartoni `getPotentiometerRaw()` në `200..2000 Hz` për `playBuzzerTone()` dhe heshteni kur rrotulla është në `0%`.
