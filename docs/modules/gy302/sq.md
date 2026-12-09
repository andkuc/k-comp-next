---
slug: gy302
driverId: gy302
componentId: gy302
icon: "🔆"
locale: sq
title: "Sensori i Intensitetit të Dritës GY-302"
runningHeader: "K-Comp V2 – Sensori i Intensitetit të Dritës GY-302 dhe kcomp_gy302.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "3.3V ose 5V, Linja I2C (SDA/SCL), Adresa parazgjedhur 0x23 (Alt 0x5C)"
flowDir: in
flow:
  - "Drita e Ambientit"
  - "Sensori BH1750"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Një fotodiodë e integruar dhe ADC 16-bitësh e kthejnë dritën e ambientit drejtpërdrejt në Lux."
hardwarePitfalls:
  - id: gy302-hw-addr-pin
    severity: warning
    category: wiring
    text: "Adresa parazgjedhur I2C është 0x23 (ADDR LOW/i palidhur); lidhja e ADDR në HIGH e ndryshon në 0x5C."
  - id: gy302-hw-high-mode-range
    severity: tip
    category: physics
    text: "GY302_MODE_HIGH rrit rezolucionin në 0.5 lx për vende të errëta, por përgjysmon kufirin maksimal (~27,306 lx)."
ideas:
  - "Dritë nate automatike"
  - "Demo e ndriçimit automatik të ekranit"
  - "Alarm me rreze lazer"
---

## Hardware & Physics

### 🔆 Çfarë është?

**GY-302** (me çipin **BH1750**) është një sensor dixhital i dritës së ambientit që mat intensitetin e dritës në __Lux__. Ai mbështet ndërrimin e rezolucionit, duke ju lejuar të zgjidhni midis matjes standarde, skanimit me saktësi të lartë për vende të errëta ose leximeve të shpejta me rezolucion më të ulët.

### ⚡ Shpjegimi Elektrik

Imagjinoni GY-302 si një panel diellor mikroskopik të kombinuar me një kovë dhe një kronometër.

- __Fotodioda (Kapja e Dritës):__ Brenda çipit ndodhet një gjysmëpërçues i quajtur fotodiodë. Kur fotonet godasin diodën, ajo e shndërron energjinë e dritës në një rrymë të vogël elektrike. Sa më e ndritshme dhoma, aq më e fortë rryma.
- __ADC (Numërimi i Dritës):__ Sensori përdor një konvertues analog-dixhital (ADC) të brendshëm për të mbledhur këtë rrymë për një kohë të caktuar dhe e kthen në një numër të papërpunuar 16-bitësh.
- __Matematika (Konvertimi në Lux):__ Për ta kthyer këtë numër në vlerë reale Lux, faktori standard i konvertimit kërkon ta pjesëtojmë numrin me `1.2` (dhe me `2` në `GY302_MODE_HIGH`).

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x23` (`GY302_ADDR_DEFAULT`, alt `0x5C` me `GY302_ADDR_HIGH` kur `ADDR` është HIGH).
- **Tensioni Logjik:** `3.3V` ose `5V`
- **Rrjedha e Sinjalit:** Drita e Ambientit ➔ Sensori BH1750 ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_gy302.h`

Kjo bibliotekë menaxhon komunikimin I²C, ndërrimin e rezolucionit dhe faktorin matematikor të konvertimit.

**Përdorimi:** `#include <kcomp_gy302.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initGY302(uint8_t address = GY302_ADDR_DEFAULT)` | **Setup:** Nis sensorin, dërgon komandën reset dhe vendos modalitetin parazgjedhur Normal.<br />▪ `address`: Opsional `0x23` (`GY302_ADDR_DEFAULT`) ose `0x5C` (`GY302_ADDR_HIGH`).<br />▪ Kthen `true` nëse sensori u përgjigj saktë. |
| `float getGY302Lux()` | **Lexo Lux:** Kthen nivelin aktual të dritës në Lux si numër dhjetor. Kthen `-1.0` nëse leximi dështon. |
| `void setGY302Mode(GY302Mode mode)` | **Ndrysho Rezolucionin/Shpejtësinë:** Ndryshon modalitetin aktiv të matjes. Pranon:<br />▪ `GY302_MODE_NORMAL`: saktësi `1 Lux`, kohë matjeje `~120ms`.<br />▪ `GY302_MODE_HIGH`: saktësi `0.5 Lux` për vende të errëta, kohë matjeje `~120ms`.<br />▪ `GY302_MODE_FAST`: saktësi `4 Lux`, kohë matjeje `~16ms` për përditësime të shpejta. |

### 📝 Program Shembull

Ky program inicializon sensorin GY-302 dhe printon nivelin e dritës së ambientit në Lux në Serial Monitor.

```c
#include <kcomp_gy302.h>

void setup() {
  Serial.begin(115200);

  // 1. Inicializo sensorin me adresen parazgjedhur
  if (initGY302()) {
    Serial.println("GY-302 System Online!");
  } else {
    Serial.println("Failed to connect to GY-302.");
  }
}

void loop() {
  // 2. Lexo intensitetin e drites
  float lux = getGY302Lux();

  // 3. Shfaq rezultatet
  Serial.print("Ambient Light: ");
  Serial.print(lux);
  Serial.println(" Lux");
  Serial.println("--------------------");

  // Prit 1 sekonde para leximit tjeter
  delay(1000);
}
```

💡 **Provoje vetë:** Programin e plotë **GY302_ReadLux** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Pritja për Matjen**
  Kur ndryshoni modalitetin e rezolucionit të sensorit, atij i duhet kohë të përfundojë ciklin e brendshëm të matjes para se leximi tjetër të jetë i vlefshëm.
  **Zgjidhja:** Biblioteka e bën këtë automatikisht kur thirrni `setGY302Mode()`. Ajo zbaton `delay(20)` për modalitetin Fast (që kërkon `~16ms`) dhe `delay(180)` për modalitetet Normal/High (që kërkojnë `~120ms`). Shmangni ndërrimin e vazhdueshëm në cikle të shpejta.
- **Adresa `0x23` vs. `0x5C` & Kontrolli i Gabimeve**
  Nëse `initGY302()` dështon, kontrolloni nëse pini `ADDR` është në HIGH (`initGY302(GY302_ADDR_HIGH)` për `0x5C`). Kontrolloni gjithmonë `lux >= 0` sepse `getGY302Lux()` kthen `-1.0f` në gabime I²C.

## Lab Tasks

1. **Matja e Dritës në Dhomë:** Ekzekutoni `GY302_ReadLux` në `115200` baud dhe shënoni vlerat Lux nën llambë tavoline, pranë dritares dhe të mbuluar me dorë.
2. **Saktësia vs. Shpejtësia:** Krahasoni leximet në një cep të errët me `GY302_MODE_HIGH` (`0.5 lx`) kundrejt `GY302_MODE_FAST` (`4 lx`).
3. **Dritë Nate Automatike:** Ndizni një LED kur `getGY302Lux()` bie nën `50.0f` Lux (duke injoruar `-1.0f`) dhe fikeni kur kalon `70.0f` Lux.
