---
slug: ds18b20
driverId: ds18b20
componentId: ds18b20
icon: "🌡️"
locale: sq
title: "Sensori i Temperaturës Rezistent ndaj Ujit (DS18B20)"
runningHeader: "K-Comp V2 – DS18B20 Sensori i Temperaturës dhe kcomp_ds18b20.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, pin dixhital 1-Wire (p.sh. D12) + rezistor i detyrueshëm pull-up 4.7kΩ drejt 5V"
flowDir: in
flow:
  - "Nxehtësia e Ambientit"
  - "Kapsula e Papërshkueshme"
  - "Sensori i Silicit"
  - "ADC & Të dhëna 1-Wire"
  - "MCU"
flowNote: "Linja dydrejtimëshe 1-Wire kërkon një rezistor të jashtëm pull-up 4.7 kΩ drejt 5 V."
hardwarePitfalls:
  - id: ds18b20-hw-pullup
    severity: critical
    category: wiring
    text: "DUHET të lidhni një rezistor 4.7 kΩ midis telit të të dhënave dhe 5V, përndryshe sensori nuk komunikon kurrë."
  - id: ds18b20-hw-heat-shrink
    severity: warning
    category: physics
    text: "Vetëm maja metalike e argjendtë është e papërshkueshme nga uji; tubi i zi tkurrës shkrin në ujë të valë."
ideas:
  - "Alarm i temperaturës së çajit / çokollatës"
  - "Termometër akuariumi me alarm"
  - "Regjistrues me 2 sonda (brenda vs. jashtë)"
---

## Hardware & Physics

### 🌡️ Çfarë është?

**DS18B20** është një sensor temperature shumë i saktë brenda një sonde të papërshkueshme nga uji. Ai mat temperaturën e lëngjeve, tokës ose mjediseve të vështira nga `-55°C` deri `+125°C`.

### ⚡ Shpjegimi Elektrik

Ky sensor përdor protokollin *1-Wire*. Ndryshe nga I²C (që kërkon dy linja), 1-Wire komunikon duke përdorur vetëm *një pin dixhital*.

- __Telat:__ Sensori ka 3 tela: [E zezë (GND/0V)]{.wire-black}, [E kuqe (Furnizim/5V)]{.wire-red}, dhe [E verdhë (të dhëna, p.sh. D12)]{.wire-yellow} + rezistor `4.7kΩ` i lidhur me `5V`.

⚠️ **Rezistori Pull-up** Meqë teli i vetëm dërgon të dhëna në të dy drejtimet, i duhet „ndihmë“ për t'u kthyer në „High“. __DUHET të vendosni një rezistor `4.7kΩ` midis telit të të dhënave dhe `5V`.__ Nëse e harroni, sensori nuk komunikon kurrë!

### Fakte Kryesore Harduerike:

- **Lidhja:** Lidhur me një Pin Dixhital (p.sh. `D12`).
- **Tensioni:** Punon me `5V`.
- **Rrjedha e Sinjalit:** Nxehtësia e Ambientit ➔ Kapsula e Papërshkueshme ➔ Sensori i Silicit ➔ ADC ➔ Të dhëna 1-Wire ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ds18b20.h`

Kjo bibliotekë fsheh kohëzgjatjet e linjës *1-Wire*, duke ju lejuar të kërkoni dhe lexoni temperaturën lehtësisht.

**Përdorimi:** `#include <kcomp_ds18b20.h>`

### 📦 Struktura e të Dhënave

Ndryshe nga sensorët që kthejnë një numër të vetëm (si `int`), DS18B20 kthen një `struct` (një paketë variablash). Kur thirrni `getDS18B20Data()`, merrni këtë paketë:

| Fusha | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `isValid` | `bool` | `true` nëse temperatura u lexua dhe u verifikua me sukses. |
| `temperatureC` | `float` | Temperatura e sondës në `°C`. |

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initDS18B20(uint8_t pin)` | **Setup:** Nis linjën *1-Wire* në një pin dixhital.<br />▪ Kthen `true` nëse është i lidhur, `false` nëse mungon. |
| `void requestDS18B20()` | **Nisja:** Zgjon sensorin dhe kërkon matjen e temperaturës. |
| `DS18B20Data getDS18B20Data()` | **Lexo të Dhënat:** Merr rezultatin pas `750ms`. Nëse `isValid` është `false`, është ende duke llogaritur. |

### 📝 Program Shembull

Sensorit i duhen rreth `750ms` për të llogaritur temperaturën. Përdorimi i `delay()` do ta bllokonte programin. Mund të bëjmë më mirë: ky kod tregon një cikël **jobllokues**!

```c
#include <kcomp_ds18b20.h>

// Lidhim telin e verdhe te te dhenave me Pinin Dixhital 12
#define TEMP_PIN 12

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("K-Comp Thermometer Online");

  if (!initDS18B20(TEMP_PIN)) {
    Serial.println("DS18B20 not found! 4.7k resistor betw. 5V and DQ?");
    while(1);
  }

  requestDS18B20(); // Kerko matjen
}

void loop() {
  // Kontrollo nese sensori ka mbaruar llogaritjen 750ms
  DS18B20Data temp_sensor = getDS18B20Data();

  if (temp_sensor.isValid) {
    Serial.print("Temperature: ");
    Serial.print(temp_sensor.temperatureC); Serial.println(" *C");
    // Kerko menjehere matjen e RADHES
    requestDS18B20();
  }
  // K-Comp juaj eshte i lire te ekzekutoje kod tjeter pa u bllokuar!
}
```

💡 **Provoje vetë:** Programin e plotë **DS18B20_ReadTemperature** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Rezistori i Harruar**
  Nëse harroni rezistorin `4.7kΩ`, sensori nuk do të punojë.
  **Zgjidhja:** Thjesht mos e harroni rezistorin `4.7kΩ`!
- **Rregulli „Highlander“ (Mund të ketë vetëm një!)**
  Për ta mbajtur bibliotekën të lehtë, ajo është „Singleton“ dhe mbështet vetëm një sensor.
  **Problemi:** Biblioteka dërgon `SKIP_ROM (0xCC)`, që u thotë të gjithë sensorëve: *„Nuk më intereson ID-ja, matni të gjithë!“* Shumë sensorë prishin të dhënat e njëri-tjetrit.
  **Zgjidhja:** Përdorni vetëm një termometër DS18B20 për projekt!
- **I papërshkueshëm kundrejt zhytjes**
  Maja metalike është e papërshkueshme, por tubi i zi tkurrës është vetëm *rezistent ndaj spërkatjeve*. Në ujë të valë ngjitësi shkrin dhe sensori shkatërrohet.
  **Zgjidhja:** Zhytni vetëm pjesën e argjendtë metalike në ujë të nxehtë!

## Lab Tasks

1. **Provë Jobllokuese:** Ekzekutoni `DS18B20_ReadTemperature` në `D12` dhe pulsoni një LED çdo `100 ms` me `millis()`.
2. **Regjistrues Min/Max:** Ruani temperaturën minimale dhe maksimale të vlefshme që nga nisja.
3. **Test Pull-up:** Hiqni shkurt rezistorin `4.7 kΩ` për të parë `initDS18B20()` të kthejë `false`.
