---
slug: ds18b20
driverId: ds18b20
componentId: ds18b20
locale: sq
title: "Sensori i Temperaturës Rezistent ndaj Ujit DS18B20"
subtitle: "Sondë dixhitale 1-Wire me rezolucion 12-bitësh dhe verifikim CRC-8"
electrical: "Furnizim 3.0 V–5.5 V, një pin dixhital open-drain 1-Wire (DQ) me rezistor të detyrueshëm të jashtëm pull-up 4.7 kΩ drejt VCC"
flowDir: in
flow:
  - "Mjedisi matës"
  - "Maja metalike inoks"
  - "Sensor silici & ADC 12-bitësh"
  - "Linja 1-Wire (pull-up 4.7 kΩ)"
  - "MCU"
flowNote: "Sinjalizimi dydrejtimësh open-drain me një tel kërkon rezistor të jashtëm pull-up 4.7 kΩ."
hardwarePitfalls:
  - id: ds18b20-hw-pullup
    severity: critical
    category: wiring
    text: "Rezistori pull-up 4.7 kΩ midis DQ dhe VCC është i detyrueshëm; pa të, linja mbetet e papërcaktuar dhe komunikimi dështon."
  - id: ds18b20-hw-heat-shrink
    severity: warning
    category: physics
    text: "Vetëm koka metalike inoks mund të zhytet në lëngje të nxehta; tubi i zi tkurrës shkrin ngjitësin dhe lejon hyrjen e ujit."
---

## Hardware & Physics

**DS18B20** është një termometër dixhital i mbyllur në një sondë çeliku inoks për matjen e lëngjeve, tokës ose ajrit nga **-55 °C deri +125 °C** (saktësi ±0.5 °C nga -10 °C deri +85 °C). Një konvertues i brendshëm ADC 12-bitësh e kthen temperaturën direkt në vlerë dixhitale (0.0625 °C për hap), duke shmangur humbjet analoge në kabllo.

Komunikimi përdor protokollin **1-Wire** përmes një teli të vetëm open-drain (`DQ`). Si **MCU** ashtu edhe sensori e tërheqin linjën në LOW për transmetim, ndërsa një **rezistor i jashtëm pull-up 4.7 kΩ** e rikthen sinjalin në HIGH.

### Lidhja & Të Dhënat Elektrike

| Ngjyra e Telit | Sinjali | Lidhja |
| :--- | :--- | :--- |
| E zezë | `GND` | Tokëzim (0 V) |
| E kuqe | `VCC` | 5 V (ose 3.3 V për MCU 3.3 V) |
| E verdhë | `DQ` (Të dhëna) | Çdo pin dixhital GPIO (p.sh. `D12`) + **rezistor 4.7 kΩ drejt VCC** |

- **Koha e konvertimit (12-bit):** ~750 ms për matje.
- **Integriteti:** Çdo lexim 9-bajtësh përfshin një bajt kontrolli **CRC-8**.

## Driver & API

Përfshini `#include <kcomp_ds18b20.h>`. Drejtuesi zbaton brenda vetes reset-in 1-Wire, slotet me mikrosekonda dhe CRC-8 pa asnjë bibliotekë të jashtme. Matja 750 ms kryhet në mënyrë **jobllokuese**.

### Struktura dhe Funksionet Publike

| Simboli | Faza | Përshkrimi |
| :--- | :--- | :--- |
| `struct DS18B20Data` | Tip | Fushat: `bool isValid` (`true` pas 750 ms me CRC-8 të saktë) dhe `float temperatureC` (`°C`) |
| `bool initDS18B20(uint8_t pin)` | `init` | Konfiguron `pin` dhe kontrollon pulsin e pranisë 1-Wire (~1 ms); kthen `false` nëse mungon |
| `void requestDS18B20()` | `act` | Dërgon `SKIP_ROM (0xCC)` + `CONVERT_T (0x44)` për të nisur konvertimin 750 ms (~2.1 ms në linjë) |
| `DS18B20Data getDS18B20Data()` | `read` | Kthen menjëherë `isValid = false` para 750 ms; kur është gati lexon 9 bajtë + CRC-8 (~6.9 ms) |

### Shembull Minimal Jobllokues

```c
#include <kcomp_ds18b20.h>

#define DS18B20_PIN 12

void setup() {
  Serial.begin(115200);
  if (!initDS18B20(DS18B20_PIN)) {
    Serial.println("DS18B20 nuk u gjet! Kontrolloni rezistorin 4.7k.");
    while (1) { delay(100); }
  }
  requestDS18B20();
}

void loop() {
  DS18B20Data reading = getDS18B20Data();
  if (reading.isValid) {
    Serial.print("Temperatura: ");
    Serial.print(reading.temperatureC);
    Serial.println(" C");
    requestDS18B20();
  }
}
```

## Pitfalls

- **Mungesa e rezistorit pull-up 4.7 kΩ:** Pa të midis `DQ` dhe `VCC`, `initDS18B20()` kthen gjithmonë `false`. Pull-up-et e brendshme të MCU (~30–50 kΩ) janë shumë të dobëta.
- **Vetëm një sensor në linjë (`SKIP_ROM`):** Drejtuesi përdor një pin statik dhe dërgon `0xCC (SKIP_ROM)`. Dy sensorë në të njëjtën linjë prishin të dhënat.
- **Flamuri `isValid` njëpërdorimësh:** Pas 750 ms, `getDS18B20Data()` kthen `isValid = true` vetëm një herë. Thirrni sërish `requestDS18B20()` për matjen e radhës.
- **Çaktivizim i shkurtër i ndërprerjeve:** Çdo slot biti 1-Wire bllokon ndërprerjet deri në 70 µs (~6.9 ms gjithsej gjatë leximit), gjë që mund të shkaktojë dridhje të lehtë te servot Timer1.

## Lab Tasks

1. **Detyra 1 — Termometër Jobllokues (Bazë):** Lidhni DS18B20 në `D12` me rezistor 4.7 kΩ, lexoni temperaturën pa `delay()` dhe pulsoni një LED çdo 100 ms me `millis()` në të njëjtin `loop()`.
2. **Detyra 2 — Regjistrues Min/Max (Ndërmjetëm):** Ruani temperaturën minimale dhe maksimale që nga nisja dhe shfaqni `aktuale / min / max` sa herë `reading.isValid` bëhet `true`.
3. **Detyra 3 — Diagnostikim i Pull-up dhe Shkëputjes (Gjetje Gabimesh):** Hiqni përkohësisht rezistorin 4.7 kΩ dhe verifikoni `initDS18B20() == false`. Shtoni kontroll kohor që sinjalizon gabim nëse brenda 1500 ms nuk merret vlerë me CRC-8 të vlefshme.
