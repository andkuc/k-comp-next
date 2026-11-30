---
slug: bmp280
driverId: bmp280
componentId: bmp280
locale: sq
title: "Sensori i Presionit Barometrik dhe Temperaturës BMP280"
subtitle: "Matje dixhitale I2C e presionit absolut, temperaturës dhe lartësisë barometrike"
electrical: "3.3 V / 5 V (modul me rregullator), linja I2C (SDA/SCL), adresa 7-bitëshe 0x76 (SDO LOW) ose 0x77 (SDO HIGH)"
flowDir: in
flow:
  - "Ajri i ambientit"
  - "Diafragma piezorezistive"
  - "ADC 20-bitësh"
  - "Linja I2C"
  - "MCU"
flowNote: "Koeficientët e kalibrimit nga fabrika kompensojnë në mënyrë dixhitale temperaturën dhe presionin."
hardwarePitfalls:
  - id: bmp280-hw-address-sdo
    severity: warning
    category: wiring
    text: "Pini SDO zgjedh adresën I2C: LOW vendos 0x76, HIGH vendos 0x77. Mos e lini SDO të palidhur."
  - id: bmp280-hw-weather-drift
    severity: tip
    category: physics
    text: "Ndryshimet e motit zhvendosin lartësinë e llogaritur me rreth 8.5 m për çdo 1 hPa."
  - id: bmp280-hw-chip-id
    severity: critical
    category: wiring
    text: "BMP280 raporton ID-në 0x58, ndërsa BME280 i ngjashëm raporton 0x60."
---

## Hardware & Physics

**BMP280** është një sensor dixhital i saktë për presionin barometrik dhe temperaturën, i ndërtuar rreth një **diafragme mikroskopike piezorezistive prej silici**. Kur presioni atmosferik ndryshon, diafragma përkulet lehtë dhe ndryshon rezistencën e një ure matëse të integruar. Një konvertues i brendshëm ADC 20-bitësh dixhitalizon presionin dhe temperaturën, duke dërguar sinjal pa zhurmë përmes linjës I2C drejt **MCU**.

Meqë dendësia e ajrit dhe karakteristika e silicit varen nga temperatura, çdo matje presioni kompensohet me koeficientët e ruajtur në memorien e brendshme të çipit.

### Specifikimet Kryesore Elektrike

| Parametri | Vlera Tipike | Shënim |
| :--- | :--- | :--- |
| Tensioni i punës | 3.3 V (çip) / 5 V (modul me rregullator) | Kontrolloni përshtatjen e nivelit në linjë 5 V |
| Ndërfaqja | I2C (`SDA`, `SCL`) | Standard 100 kHz ose Fast 400 kHz |
| Adresat I2C | `0x76` (SDO = GND) / `0x77` (SDO = VCC) | Verifikoni lidhjen e SDO në modul |
| Gama e matjes | 300–1100 hPa, -40 °C deri +85 °C | Saktësi relative ±0.12 hPa (~±1 m) |
| Ndjeshmëria e lartësisë | ~8.5 m për 1 hPa | Llogaritet me formulën barometrike |

## Driver & API

Përfshini `#include <kcomp_bmp280.h>` për drejtuesin C pa alokim dinamik memorieje. Gjatë inicializimit ngarkohet tabela e kalibrimit dhe ekspozohen katër funksione të thjeshta C.

### Konstantet dhe Funksionet Publike

| Simboli | Faza | Përshkrimi |
| :--- | :--- | :--- |
| `BMP280_ADDR_DEFAULT` / `BMP280_ADDR_ALT` | Makro | `0x76` (parazgjedhur) dhe `0x77` (adresë alternative I2C) |
| `bool initBMP280(uint8_t address = BMP280_ADDR_DEFAULT)` | `init` | Nis I2C, verifikon ID `0x58`, ngarkon kalibrimin dhe aktivizon modalitetin normal (~5 ms) |
| `float getBMP280Temperature()` | `read` | Kthen temperaturën e kompensuar në `°C` (ose `NAN` në rast gabimi I2C) |
| `float getBMP280Pressure()` | `read` | Rifreskon `tFine` dhe kthen presionin absolut në `Pa` (pjesëtoni me `100.0f` për `hPa`) |
| `float getBMP280Altitude(float seaLevelhPa = 1013.25f)` | `read` | Llogarit lartësinë në metra nga presioni aktual dhe referenca `seaLevelhPa` |

### Shembull Minimal

```c
#include <kcomp_bmp280.h>

void setup() {
  Serial.begin(115200);
  if (!initBMP280(BMP280_ADDR_DEFAULT)) {
    Serial.println("BMP280 nuk u gjet (provoni BMP280_ADDR_ALT)");
    while (1) { delay(100); }
  }
}

void loop() {
  float tempC = getBMP280Temperature();
  float pressureHpa = getBMP280Pressure() / 100.0f;
  float altitudeM = getBMP280Altitude(1013.25f);

  Serial.print("T="); Serial.print(tempC);
  Serial.print(" C  P="); Serial.print(pressureHpa);
  Serial.print(" hPa  Alt="); Serial.print(altitudeM); Serial.println(" m");
  delay(1000);
}
```

## Pitfalls

- **Adresa `0x76` kundrejt `0x77`:** Disa module e lidhin SDO me HIGH (`0x77`). Nëse `initBMP280()` kthen `false`, provoni `initBMP280(BMP280_ADDR_ALT)` dhe kontrolloni `SDA`/`SCL`.
- **ID e çipit BMP280 kundrejt BME280:** Drejtuesi pranon vetëm ID `0x58`. Një BME280 raporton `0x60` dhe refuzohet nga `initBMP280()`.
- **Zhvendosja e lartësisë nga moti:** Një ndryshim moti prej 2 hPa zhvendos lartësinë me ~17 m. Kaloni presionin lokal QNH te `getBMP280Altitude()` ose matni diferenca relative.
- **Gjendje me një instancë (Singleton):** Adresa aktive dhe kalibrimi ruhen në variabla statike. Thirrja e dytë e `initBMP280()` mbishkruan sensorin e parë.

## Lab Tasks

1. **Detyra 1 — Monitor Klimatik (Bazë):** Inicializoni BMP280, printoni temperaturën (`°C`) dhe presionin (`hPa`) çdo sekondë në Serial dhe trajtoni shkëputjen e kabllit me `isnan()`.
2. **Detyra 2 — Lartësimatës Relativ (Ndërmjetëm):** Ruani presionin fillestar në `setup()` (`Pa / 100.0f`) si `seaLevelhPa` për `getBMP280Altitude()` që matja të nisë nga `0.0 m` dhe të tregojë ngritjen prej 1–2 metrash.
3. **Detyra 3 — Diagnostikim i Adresës I2C (Gjetje Gabimesh):** Zbatoni provën automatike fillimisht me `BMP280_ADDR_DEFAULT` e pastaj me `BMP280_ADDR_ALT`, shfaqni adresën aktive dhe shpjegoni rolin e verifikimit të ID-së së çipit.
