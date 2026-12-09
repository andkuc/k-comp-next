---
slug: as7343
driverId: as7343
componentId: as7343
icon: "🌈"
locale: sq
title: "Sensori Spektral AS7343"
runningHeader: "K-Comp V2 – Sensori Spektral AS7343 dhe kcomp_as7343.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "3.3V deri 5V, Linja I2C (SDA/SCL), Adresa fikse 0x39"
flowDir: in
flow:
  - "Drita"
  - "Filtrat Optikë"
  - "Fotodiodat"
  - "Linja I2C"
  - "MCU"
flowNote: "Auto-SMUX 18-kanalësh lexon 11 banda të dukshme (405–745 nm), dritën Clear dhe NIR 855 nm."
hardwarePitfalls:
  - id: as7343-hw-glare
    severity: warning
    category: physics
    text: "Mbajtja e një objekti me shkëlqim ngjitur me lenten reflekton LED-in e bardhë drejt sensorit dhe e verbëron; mbajeni në kënd të lehtë 2–3 cm larg."
  - id: as7343-hw-fixed-addr
    severity: warning
    category: wiring
    text: "AS7343 ka adresën fikse I2C 0x39; vetëm një modul mund të lidhet drejtpërdrejt në të njëjtën linjë I2C."
ideas:
  - "Analizues i shëndetit të bimëve / gjetheve"
  - "Klasifikues ngjyrash për pije ose karamele"
  - "Testues i spektrit të llambave LED"
---

## Hardware & Physics

### 🌈 Çfarë është?

**Sensori Spektral AS7343** është një sensor drite dhe ngjyrash. Ndryshe nga një kamerë që sheh vetëm të Kuqe, të Gjelbër dhe Blu, ai zbulon __14 gjatësi vale specifike të dritës__, nga Ultravjollca e padukshme (UV) deri te Infra e Kuqja e Afërt (NIR). Përdoret për të analizuar „gjurmën e gishtit“ fizike të dritës që reflektohet nga një objekt.

### ⚡ Shpjegimi Elektrik

Sensori përmban një rrjet fotodiodash. Mbi këto dioda ndodhen filtra optikë (si dritare të vogla xhami) që lejojnë të kalojnë vetëm ngjyra shumë specifike drite.

- __Auto-Multipleksimi:__ Meqë ka shumë „dritare“, çipi duhet ta ndërrojë shpejt lidhjen e tij të brendshme para-mbrapa për t'i lexuar të gjitha ngjyrat.
- __Elektriku i Dorës:__ Pllaka përfshin gjithashtu një LED të bardhë të ndritshëm. Duke ndriçuar objektin me këtë dritë të bardhë të pastër dhe duke matur çfarë reflektohet, mund të gjeni ngjyrën e objektit.

### Fakte Kryesore Harduerike:

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x39` (`AS7343_I2C_ADDR`).
- **Tensioni:** Punon në `3.3V` deri `5V`.
- **Rrjedha e Sinjalit:** Drita ➔ Filtrat Optikë ➔ Fotodiodat ➔ Linja I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as7343.h`

Meqë sensorit i duhen mbi `100 milisekonda` për të ndërruar lidhjet e brendshme dhe për të lexuar të 14 kanalet, leximi manual është mjaft i ndërlikuar. Kjo bibliotekë merret me gjithë kohëzgjatjen dhe komunikimin I²C.

**Përdorimi:** `#include <kcomp_as7343.h>`

### 📦 Struktura e të Dhënave

Ndryshe nga sensorët e tjerë që japin një numër të vetëm (si `int`), AS7343 ju jep një `struct` (një paketë variablash). Kur thirrni `getAS7343Data()`, merrni një paketë me të gjitha këto fusha:

| Fusha | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `valid` | `bool` | `true` nëse sensori lexoi të dhënat me sukses. |
| `updated` | `bool` | `true` kur thirrja e fundit `updateAS7343()` kapi një skanim të ri. |
| `clear` | `uint16_t` | Ndriçimi total i pafiltruar i dritës. |
| `f1_405nm`, `f2_425nm`, `fz_450nm` | `uint16_t` | Bandat e dritës Vjollcë e thellë dhe Blu. |
| `f3_475nm`, `f4_515nm`, `f5_550nm` | `uint16_t` | Bandat e dritës Cian dhe Gjelbër. |
| `fy_555nm`, `fxl_600nm`, `f6_640nm` | `uint16_t` | Bandat e dritës Verdhë, Portokalli dhe Kuqe. |
| `f7_690nm`, `f8_745nm` | `uint16_t` | Bandat e Kuqes së thellë dhe kufirit infra të kuq. |
| `nir` | `uint16_t` | Infra e Kuqe e Afërt (`855 nm`, dritë/nxehtësi e padukshme). |

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initAS7343(uint8_t address = AS7343_I2C_ADDR)` | **Setup:** Zgjon sensorin dhe e konfiguron.<br />▪ `address`: Adresa opsionale 7-bitëshe I²C (parazgjedhur `0x39`).<br />▪ Kthen `true` nëse ka sukses. |
| `bool updateAS7343()` | **Punëtori:** Urdhëron sensorin të skanojë dritën. Zgjat rreth `~150ms` (maksimumi `800ms` timeout). Kthen `true` kur të dhënat janë gati. |
| `AS7343Data getAS7343Data()` | Kthen paketën e të dhënave spektrale të përshkruar më sipër. |
| `void setAS7343LED(bool enable, uint8_t current_mA = 10U)` | **Konfig:** Ndez ose fik LED-in e bardhë në bord.<br />▪ `enable`: `true` ose `false`.<br />▪ `current_mA`: Rryma e LED-it në mA (`4..255`, parazgjedhur `10`; `4..12 mA` është diapazon i sigurt për skanime afër). |
| `void setAS7343Gain(uint8_t gain_level)` | **Konfig:** Ndryshon ndjeshmërinë e sensorit ndaj dritës.<br />▪ `gain_level`: `0` deri `12` (`6` = 32× është vlerë e mirë parazgjedhur). |

### 📝 Program Shembull

Ky program ndez LED-in dhe printon disa të dhëna spektrale.

```c
#include <kcomp_as7343.h>

void setup() {
  Serial.begin(115200);
  if (!initAS7343()) {
    Serial.println("❌ ERROR: Sensor not found. Are the wires plugged in?");
    while (1) { delay(100); }
  }
  setAS7343Gain(6);
  setAS7343LED(true, 12);
}

void loop() {
  if (updateAS7343()) {
    AS7343Data lightData = getAS7343Data();

    // Leximi i ndricimit total
    Serial.print("☀️ Total Brightness: "); Serial.println(lightData.clear);
    Serial.println("\n🔬 Raw Spectral Data (Yellow, Orange, & Red)");

    // E verdhe, Portokalli & E kuqe
    Serial.print("555nm: "); Serial.print(lightData.fy_555nm); Serial.print("\t");
    Serial.print("600nm: "); Serial.print(lightData.fxl_600nm); Serial.print("\t");
    Serial.print("640nm: "); Serial.print(lightData.f6_640nm); Serial.println();
  } else {
    Serial.println("⚠️ Oops! Couldn't read the sensor. Is a wire loose?");
  }
  delay(1000);
}
```

💡 **Provoje vetë:** Programin e plotë **AS7343_SpectralChannels** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Verbërimi nga „Shkëlqimi“**
  Nëse mbani një objekt plastik me shkëlqim ngjitur me sensorin, LED-i i bardhë reflektohet drejt e në lente. Kjo e verbëron sensorin dhe i zbeh ngjyrat.
  **Zgjidhja:** Mbajini objektet në një kënd të lehtë, rreth `2` deri `3 centimetra` mbi sensor!
- **Koha Bllokuese e Skanimit & Rryma e LED-it**
  Çdo thirrje `updateAS7343()` pret rreth `150 ms` (deri `800 ms` timeout) derisa të përfundojë cikli 18-kanalësh Auto-SMUX, ndaj shmangni thirrjen e shpeshtë bashkë me butona ose sensorë gjestesh. Mbani `current_mA` të ulët (`4–20 mA`) për të shmangur verbimin dhe nxehjen.

## Lab Tasks

1. **Gjurma e Burimeve të Dritës:** Ekzekutoni `AS7343_SpectralChannels` në `115200` baud me LED të fikur dhe krahasoni dritën e ditës, një LED të bardhë dhe një ekran në `405–855 nm`.
2. **Gjetësi i Gjatësisë së Valës Kryesore:** Skanoni të 11 kanalet e dukshme në `AS7343Data` dhe printoni cila bandë ka vlerën më të lartë për letra me ngjyra.
3. **Testi i Shkëlqimit vs. Distancës:** Matni një kartë me shkëlqim ngjitur me lenten dhe të anuar në `2–3 cm` me `setAS7343LED(true, 10)` për të parë efektin te `clear` dhe kanalet RGB.
