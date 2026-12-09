---
slug: potentiometer
driverId: potentiometer
componentId: onboard_pot
icon: "🎛️"
locale: sq
title: "Potenciometri"
runningHeader: "K-Comp V2 – Potenciometri dhe kcomp_potentiometer.h"
pitfallsHeading: "⚠️ Gabim i Zakonshëm: „Dridhja e Sinjalit“ (Jitter)"
electrical: "Ndarës rrotullues tensioni (0–5V) në Pinin Analog A0 (DIP S1-3 ON, ADC 10-bit)"
flowDir: in
flow:
  - "Rrotullimi"
  - "Ndarës Tensioni (0-5V)"
  - "ADC (A0, DIP S1-3)"
  - "MCU"
flowNote: "Rrëshqitësi përgjatë shiritit rezistiv krijon një ndarës tensioni 0–5 V që dixhitalizohet në 1024 hapa (0–1023) nga MCU."
hardwarePitfalls:
  - id: pot-hw-dip-s1-3
    severity: critical
    category: wiring
    text: "Çelësi DIP S1-3 duhet të jetë ON që rrëshqitësi të lidhet me A0; kur është OFF, A0 jep zhurmë të rastësishme."
  - id: pot-hw-jitter
    severity: tip
    category: physics
    text: "Leximet analoge ADC lëkunden natyrshëm me ±1–2 hapa edhe kur rrotulla nuk preket."
ideas:
  - "Zbehës LED"
  - "Rregullues këndi servoje"
  - "Rregullues pragu"
---

## Hardware & Physics

### 🎛️ Çfarë është?

**Potenciometri** është një çelës rrotullues, si rregulluesi i volumit. Është një pajisje **Hyrje Analoge**. Në K-Comp mund ta përdorni për të vendosur një vlerë të saktë, si shpejtësia e një loje ose frekuenca e një tingulli.

### ⚡ Shpjegimi Elektrik

Brenda kutisë metalike ndodhet një shirit rezistiv. Rrotulla lëviz një **Rrëshqitës (Wiper)** përgjatë këtij shiriti.

- Rrotullimi ndryshon gjatësinë e shiritit ku kalon rryma.
- Kjo krijon një **Ndarës Tensioni** të ndryshueshëm.
- Tensioni dalës ndryshon nga **`0V`** në **`5V`** në varësi të këndit të rrotullës.

### Fakte Kryesore Harduerike:

- **Lidhja:** Rrëshqitësi lidhet me **Pinin Analog `A0`** të **MCU** (kërkon **çelësin DIP `S1-3` = ON**).
- **Funksioni:** Shndërron rrotullimin fizik (këndin) në tension elektrik.
- **Rrjedha e Sinjalit:** **Rrotullim ➔ Ndryshim Rezistence ➔ Ndryshim Tensioni (`0-5V`) ➔ ADC ➔ Numër (MCU)**

| Pozicioni i Rrotullës | Tensioni | Vlera Dixhitale |
| :--- | :--- | :--- |
| Skaji i majtë | `0V` | `0` |
| Mesi | `2.5V` | `~512` |
| Skaji i djathtë | `5V` | `1023` |

### 📉 Si Funksionon: Analog në Dixhital (ADC)

**MCU** nuk kupton „Tension“, por vetëm numra. **ADC (Konvertuesi Analog-në-Dixhital)** e ndan sinjalin `0-5V` në **`1024` hapa** (`0` deri `1023`). Në pllakën K-Comp V2, biblioteka e orienton automatikisht leximin që rrotullimi në **drejtim orar** ta rrisë vlerën, dhe e shkallëzon në përqindje `0` deri `100`.

## Driver & API

### 📚 `kcomp_potentiometer.h`

Për të përdorur rrotullën, përfshini bibliotekën në krye të programit: `#include <kcomp_potentiometer.h>`.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initPotentiometer()` | **Setup:** Inicializon lidhjen harduerike në Pinin `A0`. Duhet thirrur një herë në **`setup()`**. |
| `uint16_t getPotentiometerRaw()` | **Lexo Vlerën e Papërpunuar:** Kthen pozicionin e saktë të rrotullës (rritet në drejtim orar).<br />▪ **Kthen:** Një numër të plotë nga `0` (Min) deri `1023` (Max). |
| `uint8_t getPotentiometerValue()` | **Lexo Përqindjen:** Kthen pozicionin si përqindje të thjeshtë.<br />▪ **Kthen:** Një numër të plotë nga `0` deri `100` *(i dobishëm për ndriçim ose volum)*. |

### 📝 Program Shembull

Ky program lexon vlerën e papërpunuar dhe përqindjen e potenciometrit dhe i shfaq në Serial Monitor.

```c
#include <kcomp_potentiometer.h> // 1. Perfshi biblioteken

void setup() {
  Serial.begin(115200);
  initPotentiometer();      // 2. Inicializo harduerin (DIP S1-3 ne ON!)
  Serial.println("Potentiometer Ready!");
}

void loop() {
  // 3. Lexo vleren e sakte te paperpunuar (0-1023)
  uint16_t raw = getPotentiometerRaw();

  // 4. Lexo vleren e thjeshte ne perqindje (0-100)
  uint8_t percent = getPotentiometerValue();

  Serial.print("Raw: ");
  Serial.print(raw);
  Serial.print(" | Percent: ");
  Serial.println(percent);

  delay(500); // Prit 0.5s qe ekrani te mos levize shume shpejt
}
```

💡 **Provoje vetë:** Shembullin e plotë **Potentiometer_ReadPosition** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

Sensorët analogë nuk janë kurrë plotësisht të qetë. Edhe pa e prekur rrotullën, vlera mund të lëkundet lehtë (p.sh., midis `500`, `501` dhe `499`).

- **Zgjidhja:** Nëse ju duhet një numër i qëndrueshëm, injoroni ndryshimet e vogla në kod (p.sh., „përditëso vetëm kur vlera ndryshon me më shumë se `2`“).
- **Çelësi DIP `S1-3`:** Kontrolloni gjithmonë që **DIP `S1-3` = ON**. Kur `S1-3` është OFF, pini `A0` mbetet pezull dhe lexon zhurmë të rastësishme.

## Lab Tasks

1. **Verifikimi i Diapazonit:** Rrotulloni ngadalë nga e majta në të djathtë dhe verifikoni `0..1023` për `getPotentiometerRaw()` dhe `0..100` për `getPotentiometerValue()`.
2. **Filtër kundër Jitter:** Printoni rresht të ri në Serial vetëm kur `abs((int)raw - lastRaw) > 3` që leximet në qetësi të mbeten të pastra.
3. **Shirit Progresi në OLED:** Vizatoni një shirit horizontal (`fillRect()`) në OLED, gjerësia e të cilit ndjek `getPotentiometerValue()` drejtpërdrejt.
