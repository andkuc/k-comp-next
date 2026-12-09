---
slug: as7331
driverId: as7331
componentId: as7331
icon: "☀️"
locale: sq
title: "Sensori i Rrezatimit UV (AS7331)"
runningHeader: "K-Comp V2 – Sensori i Rrezatimit UV AS7331 dhe kcomp_as7331.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "3.3V deri 5V, Linja I2C (SDA/SCL), Adresa parazgjedhur 0x74"
flowDir: in
flow:
  - "Drita UV"
  - "Filtri Optik"
  - "Fotodioda"
  - "ADC"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Tre filtra optikë të dedikuar ndajnë UV-A, UV-B dhe UV-C në lexime dixhitale të kalibruara."
hardwarePitfalls:
  - id: as7331-hw-window-glass
    severity: tip
    category: physics
    text: "Xhami i dritareve vepron si mur tullash për rrezatimin UV, duke bllokuar pothuajse 100% të UV-B dhe UV-C brenda."
  - id: as7331-hw-spectral-leakage
    severity: warning
    category: physics
    text: "Në diell direkt, drita e fortë e dukshme rrjedh lehtë përmes filtrit të xhamit duke dhënë ~10 µW/cm² në UV-C."
ideas:
  - "Testues i kremit të diellit / syzeve UV"
  - "Stema paralajmëruese e indeksit UV"
  - "Detektor i elektrikut UV"
---

## Hardware & Physics

### ☀️ Çfarë është?

**AS7331** është një sensor dixhital me saktësi të lartë për matjen e __rrezatimit ultravjollcë (UV)__. Ai ndan dritën që kap në tri bandat kryesore UV: **UV-A** (dritë e zezë/plakje), **UV-B** (djegie nga dielli) dhe **UV-C** (sterilizim), duke dhënë matje të nivelit shkencor të intensitetit të dritës.

### ⚡ Shpjegimi Elektrik

Brenda çipit ndodhen filtra optikë mikroskopikë prej xhami të ngjyrosur posaçërisht. Këta filtra bllokojnë dritën e dukshme dhe lejojnë vetëm gjatësi vale specifike UV të arrijnë te fotodioda e vogël.

- __Rrezatimi (Irradiance):__ Mat **intensitetin absolut** të dritës UV në mikrovat për centimetër katror (`µW/cm²`).
- __Saktësia Dixhitale:__ Përpunon ngarkesat e vogla elektrike të fotodiodave brenda çipit me një ADC me rezolucion të lartë dhe i kthen në sinjal dixhital të qëndrueshëm.

### Fakte Kryesore Harduerike:

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x74` (`AS7331_I2C_ADDR`).
- **Tensioni:** Punon në `3.3V` deri `5V`.
- **Rrjedha e Sinjalit:** Drita UV ➔ Filtri Optik ➔ Fotodioda ➔ ADC ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as7331.h`

Kjo bibliotekë menaxhon makinën e brendshme të gjendjeve të sensorit dhe zbaton automatikisht formulat matematikore për t'i kthyer vlerat e papërpunuara në numra dhjetorë `µW/cm²`.

**Përdorimi:** `#include <kcomp_as7331.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initAS7331(uint8_t address = AS7331_I2C_ADDR)` | **Setup:** Nis I²C dhe konfiguron matjen e vazhdueshme parazgjedhur (`AS7331_GAIN_64X`, integrim `64 ms`).<br />▪ `address`: Adresa opsionale 7-bitëshe I²C (parazgjedhur `0x74`).<br />▪ Kthen `true` nëse sensori është i lidhur, `false` nëse mungon. |
| `void setAS7331Gain(uint8_t gainReg)` | **Ndjeshmëria:** Ndryshon amplifikimin harduerik të sensorit (~`30 ms` vonesë rikonfigurimi).<br />▪ `gainReg`: Përdorni njërën nga konstantet `AS7331Gain`:<br />`AS7331_GAIN_2048X` (Ndjeshmëria më e lartë – dhomë e errët)<br />`AS7331_GAIN_256X` (Ndjeshmëri e lartë – ndriçim i brendshëm)<br />`AS7331_GAIN_64X` (Parazgjedhur – dritë e përzier)<br />`AS7331_GAIN_16X` (Ndjeshmëri e ulët – diell direkt)<br />`AS7331_GAIN_1X` (Ndjeshmëria më e ulët) |
| `float getAS7331_UVA()` | **Lexo UV-A:** Intensiteti UV-A në `µW/cm²`. *(Kalon përmes xhamit).* |
| `float getAS7331_UVB()` | **Lexo UV-B:** Intensiteti UV-B në `µW/cm²`. *(Bllokohet kryesisht nga xhami).* |
| `float getAS7331_UVC()` | **Lexo UV-C:** Intensiteti UV-C në `µW/cm²`. *(Bllokohet nga shtresa e ozonit).* |
| `uint16_t getAS7331RawUVA()` | **UV-A i Papërpunuar:** Kthen vlerën e pakompensuar 16-bitëshe ADC për UV-A. |
| `uint16_t getAS7331RawUVB()` | **UV-B i Papërpunuar:** Kthen vlerën e pakompensuar 16-bitëshe ADC për UV-B. |
| `uint16_t getAS7331RawUVC()` | **UV-C i Papërpunuar:** Kthen vlerën e pakompensuar 16-bitëshe ADC për UV-C. |

### 📝 Program Shembull

Ky program inicializon sensorin, rregullon ndjeshmërinë dhe printon të dhënat e rrezatimit UV në Serial Monitor.

```c
#include <kcomp_as7331.h>

void setup() {
  Serial.begin(115200);
  delay(1000);

  // 1. Inicializo harduerin e sensorit
  if (!initAS7331()) {
    Serial.println("Error: AS7331 not found. Check I2C wiring!");
    while(1);  // Ndalo ketu
  }
  Serial.println("AS7331 Online!");

  // Opsionale: Vendos fitimin (ndjeshmerine)
  setAS7331Gain(AS7331_GAIN_64X);
}

void loop() {
  // 2. Lexo Vlerat
  float uva = getAS7331_UVA();
  float uvb = getAS7331_UVB();
  float uvc = getAS7331_UVC();

  // 3. Shfaq rezultatet
  Serial.print("UVA: "); Serial.print(uva); Serial.print(" uW/cm2  |  ");
  Serial.print("UVB: "); Serial.print(uvb); Serial.print(" uW/cm2  |  ");
  Serial.print("UVC: "); Serial.print(uvc); Serial.println(" uW/cm2");

  // Prit 1 sekonde para leximit tjeter
  delay(1000);
}
```

💡 **Provoje vetë:** Programin e plotë **AS7331_ReadUvIndex** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Pse leximet e mia duken të çuditshme? (Fizika e Dritës)**
  Drita UV ndërvepron me mjedisin krejt ndryshe nga drita e dukshme!
  - __Lexime afër Zeros:__ Mund të lexoni `0.05 µW/cm²` edhe në një dhomë të ndritshme. Xhami i dritareve vepron si mur tullash për rrezatimin UV dhe bllokon pothuajse 100% të UV-B dhe UV-C.
  - __Jashtë në Diell (UV-C > 0):__ Shtresa e ozonit e bllokon UV-C natyror nga dielli, ndaj UV-C duhet të jetë `0.00`. Por kur e drejtoni sensorin nga dielli, mund të shihni `~10.00 µW/cm²`. Kjo quhet *"Spectral Leakage"* (rrjedhje spektrale): dielli është aq i fortë sa një pjesë e vogël e dritës së dukshme depërton përmes filtrit të xhamit dhe mashtron sensorin.
- **Vonesa e Ndërrimit të Fitimit & Vlerat e Përmbysura**
  `setAS7331Gain()` ndalon matjen për rreth `30 ms` gjatë rikonfigurimit të çipit, ndaj thirreni në `setup()` ose vetëm kur ndryshon ndriçimi. Përdorni gjithmonë konstantet `AS7331_GAIN_*` (`0x00` është `2048X` më e larta, `0x0B` është `1X` më e ulëta).

## Lab Tasks

1. **Krahasimi i Bandave UV:** Ekzekutoni `AS7331_ReadUvIndex` në `115200` baud brenda pas dritares dhe krahasoni UV-A, UV-B dhe UV-C me dritën e ditës jashtë.
2. **Testi i Fitimit (Gain):** Ndërroni midis `AS7331_GAIN_256X`, `AS7331_GAIN_64X` dhe `AS7331_GAIN_16X` dhe krahasoni `getAS7331RawUVA()` me `getAS7331_UVA()`.
3. **Filtri i Syzeve UV:** Mbani syze dielli ose plastikë transparente mbi sensor nën një elektrik UV dhe llogaritni përqindjen e UV-A të bllokuar.
