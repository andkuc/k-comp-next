---
slug: bmp280
driverId: bmp280
componentId: bmp280
icon: "☁️"
locale: sq
title: "Sensori i Presionit & Lartësisë (BMP280)"
runningHeader: "K-Comp V2 – Sensori i Temperaturës & Presionit BMP280 dhe kcomp_bmp280.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme – Lartësia ime është gabim! (Problemi i Motit)"
electrical: "3.3V ose 5V, Linja I2C (SDA/SCL), Adresa parazgjedhur 0x76 (Alt 0x77)"
flowDir: in
flow:
  - "Ajri i Ambientit"
  - "Diafragma BMP280"
  - "ADC"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Vlerat e kalibrimit nga fabrika kompensojnë temperaturën dhe presionin në mënyrë dixhitale."
hardwarePitfalls:
  - id: bmp280-hw-address-sdo
    severity: warning
    category: wiring
    text: "Adresa parazgjedhur I2C është 0x76 (SDO LOW); modulet me SDO HIGH përdorin 0x77."
  - id: bmp280-hw-weather-drift
    severity: tip
    category: physics
    text: "Nëse presioni ndryshon me 1 hPa nga moti, lartësia e llogaritur zhvendoset me ~8.5 m."
  - id: bmp280-hw-chip-id
    severity: critical
    category: wiring
    text: "BMP280 raporton ID 0x58, ndërsa BME280 me pamje të ngjashme raporton 0x60."
ideas:
  - "Stacion meteorologjik i klasës"
  - "Matës i katit të ashensorit / lartësisë"
  - "Alarm i rënies së shtypjes para stuhisë"
---

## Hardware & Physics

### ☁️ Çfarë është?

**BMP280** është një sensor dixhital me saktësi të lartë për matjen e __Presionit Barometrik__ dhe __Temperaturës__. Meqë presioni i ajrit ndryshon me lartësinë, ky sensor përdoret shpesh për të llogaritur __Lartësinë__ (mbi nivelin e detit).

### ⚡ Shpjegimi Elektrik

Brenda çipit ndodhet një diafragmë e vogël „piezorezistive“ që përkulet lehtë nën peshën e atmosferës.

- __Presioni:__ Mat **Presionin Absolut** të ajrit përreth në Paskal (`Pa`).
- __Temperatura:__ Përfshin një sensor temperature për të kompensuar leximet e presionit (ajri i ftohtë është më i dendur se ajri i ngrohtë).
- __Saktësia Dixhitale:__ Ashtu si **AHT10**, përpunon të dhënat brenda dhe dërgon sinjal dixhital, i pandjeshëm ndaj zhurmave elektrike.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x76` (`BMP280_ADDR_DEFAULT`, alt `0x77` me `BMP280_ADDR_ALT` kur `SDO` është HIGH).
- **Tensioni Logjik:** `3.3V` ose `5V`
- **Rrjedha e Sinjalit:** Ajri i Ambientit ➔ Diafragma BMP280 ➔ ADC ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_bmp280.h`

Kjo bibliotekë kryen formulat e kompensimit për t'i kthyer të dhënat e papërpunuara në njësi të lexueshme.

**Përdorimi:** `#include <kcomp_bmp280.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initBMP280(uint8_t address = BMP280_ADDR_DEFAULT)` | **Setup:** Nis I²C, kontrollon ID (`0x58`) dhe lexon të dhënat e kalibrimit.<br />▪ `address`: Opsional `0x76` (`BMP280_ADDR_DEFAULT`) ose `0x77` (`BMP280_ADDR_ALT`).<br />▪ Kthen `true` nëse sensori është i lidhur, `false` nëse mungon. |
| `float getBMP280Temperature()` | **Lexo Temp:** Kthen temperaturën në `°C`. |
| `float getBMP280Pressure()` | **Lexo Presionin:** Kthen presionin absolut në `Pa`. *Pjesëtoni me 100 për `hPa` (hektopaskal).* |
| `float getBMP280Altitude(float seaLevelhPa = 1013.25f)` | **Lexo Lartësinë:** Llogarit lartësinë në `m`.<br />▪ `seaLevelhPa`: Presioni në nivelin e detit (zakonisht `~1013.25 hPa`). |

### 📝 Program Shembull

Ky program inicializon sensorin dhe printon të dhënat e motit në Serial Monitor.

```c
#include <kcomp_bmp280.h>

void setup() {
  Serial.begin(115200);

  // 1. Inicializo sensorin (0x76 parazgjedhur; BMP280_ADDR_ALT per 0x77)
  if (!initBMP280()) {
    Serial.println("Error: BMP280 not found.");
    while(1); // Ndalo ketu
  }
  Serial.println("BMP280 System Online!");
}

void loop() {
  // 2. Lexo Vlerat
  float temp  = getBMP280Temperature();
  float press = getBMP280Pressure();

  // Per lartesi te sakte, perditesoni 1013.25 me presionin aktual lokal
  float alt   = getBMP280Altitude(1013.25);

  // 3. Shfaq rezultatet
  Serial.print("Temp: ");
  Serial.print(temp);
  Serial.println(" *C");

  Serial.print("Pressure: ");
  Serial.print(press / 100.0); // Kthe Pa ne hPa
  Serial.println(" hPa");

  Serial.print("Approx Alt: ");
  Serial.print(alt);
  Serial.println(" m");

  // Prit 2 sekonda
  delay(2000);
}
```

💡 **Provoje vetë:** Programin e plotë **BMP280_PressureAndAltitude** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

Lartësia mund të luhatet edhe kur sensori rri palëvizur në tavolinë.

- __Arsyeja:__ Sensori e llogarit lartësinë nga presioni i ajrit, por edhe moti ndryshon presionin.
  - Ditë me diell (presion i lartë): Sensori mendon se është *më poshtë* (afër detit).
  - Ditë me stuhi (presion i ulët): Sensori mendon se është *më lart* (në mal).
- __Matematika:__ Formula përdor një „Presion në Nivelin e Detit“ rreth `1013.25 hPa`. Nëse presioni ndryshon me `1 hPa`, lartësia ndryshon me `~8.5 m`.
- __Zgjidhja:__ Për lartësi absolute të saktë, kaloni presionin aktual të stacionit lokal meteorologjik te `getBMP280Altitude()`.
- __Adresa `0x76` vs. `0x77`, BME280 & Singleton:__ Nëse `initBMP280()` kthen `false`, provoni `initBMP280(BMP280_ADDR_ALT)` (`0x77`) dhe verifikoni që është BMP280 (ID `0x58`, jo BME280 `0x60`). Vetëm një BMP280 mund të jetë aktiv për program.

## Lab Tasks

1. **Të Dhëna Klimatike Live:** Ekzekutoni `BMP280_PressureAndAltitude` në `115200` baud dhe kontrolloni temperaturën (`°C`) dhe presionin (`hPa`).
2. **Lartësimatës Relativ:** Ruani presionin fillestar (`getBMP280Pressure() / 100.0f`) në `setup()` dhe kalojeni te `getBMP280Altitude()` për matje relative nga `0.0 m`.
3. **Kërkim Automatik Adrese:** Provoni fillimisht `BMP280_ADDR_DEFAULT` dhe kaloni te `BMP280_ADDR_ALT` nëse nuk gjendet.
