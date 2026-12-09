---
slug: ina219
driverId: ina219
componentId: ina219
icon: "⚡"
locale: sq
title: "Sensori i Rrymës DC & Fuqisë (INA219)"
runningHeader: "K-Comp V2 – Sensori i Rrymës dhe Fuqisë INA219 dhe kcomp_ina219.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Logjikë 5V, Linja I2C (SDA/SCL), Adresa parazgjedhur 0x40 (Alt 0x41/0x44/0x45), High-Side deri 32V / 3200mA"
flowDir: in
flow:
  - "Burimi i Energjisë"
  - "Shunt 0.1 Ω"
  - "INA219"
  - "Të dhëna I2C"
  - "MCU"
flowNote: "Rënia e tensionit mbi shuntin High-Side 0.1 Ω dhe tensioni i linjës VIN- dixhitalizohen me mesatarim harduerik 128x."
hardwarePitfalls:
  - id: ina219-hw-high-side
    severity: critical
    category: wiring
    text: "Lidhni gjithmonë INA219 në High-Side ([Furnizim +] -> [VIN+ | INA219 | VIN-] -> [Ngarkesë] -> [GND]); lidhja Low-Side jep 0.00 V dhe 0.0 mW."
  - id: ina219-hw-common-gnd
    severity: critical
    category: wiring
    text: "Furnizimi i ngarkesës së matur duhet të ndajë tokëzim të përbashkët (GND) me MCU-në dhe INA219."
ideas:
  - "Matës i fuqisë së panelit diellor"
  - "Testues i kapacitetit USB / baterisë"
  - "Monitor i ngarkesës së motorit"
---

## Hardware & Physics

### ⚡ Çfarë është?

**INA219** sillet si një multimetër dixhital i integruar drejtpërdrejt në qarkun tuaj. Ai mat __tensionin__, __rrymën__ dhe konsumin e energjisë (__fuqinë__) në të njëjtën kohë përmes linjës I²C.

### ⚡ Shpjegimi Elektrik

Një mikrokontrollues mund të matë vetëm tensionin, jo rrymën. INA219 e zgjidh këtë me dy pjesë kryesore:

- __Rezistori Shunt:__ Një rezistor `0.1 Ω` (me shënimin `R100`) ndodhet midis terminaleve `VIN+` dhe `VIN-`. E gjithë rryma që shkon te komponenti juaj kalon përmes këtij rezistori.
- __Çipi Voltmetër (INA219):__ Çipi mat tensionin para dhe pas rezistorit për të parë sa presion elektrik bie mbi të.

**Si mat tensionin, rrymën dhe fuqinë:**

- __Tensioni i Linjës (V):__ Sensori mat tensionin e furnizimit midis `VIN-` dhe `GND` për të kontrolluar sa Volt arrijnë te konsumatori.
- __Rryma (mA):__ Kur rryma kalon nëpër rezistorin `0.1 Ω`, shkakton një rënie të vogël tensioni (tensioni shunt). Meqë rezistenca është fikse `0.1 Ω`, çipi përdor Ligjin e Omit për të llogaritur rrymën: `Rryma = Tensioni Shunt / 0.1 Ω`.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x40` (`INA219_ADDR_DEFAULT`; opsionet me ura `0x41`, `0x44`, `0x45`).
- **Tensioni:** Punon në **5V** (logjikë/VCC).
- **Diapazoni:** Deri në `32 V` dhe `3200 mA` në *Modalitetin Standard*, ose deri në `16 V` dhe `400 mA` në *Modalitetin me Saktësi të Lartë*.
- **Rrjedha e Sinjalit:** Burimi i Energjisë ➔ Rryma nëpër Shunt `0.1 Ω` ➔ INA219 ➔ Të dhëna I²C ➔ **MCU**.

## Driver & API

### 📚 `kcomp_ina219.h`

Kalibrimi i regjistrave, numrat 16-bitësh me shenjë dhe komunikimi I²C janë komplekse, ndaj kjo bibliotekë kryen konvertimin dhe zbutjen `128x` të sinjalit për ju.

**Përdorimi:** `#include <kcomp_ina219.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initINA219(uint8_t address = INA219_ADDR_DEFAULT)` | **Setup:** Inicializon INA219 në Modalitetin Standard (`32V / 3200mA`). Kthen `true` nëse është lidhur. |
| `float getINA219BusVoltage_V()` | **Mat Tensionin e Furnizimit:** Lexon tensionin midis `VIN-` dhe `GND` në Volt (`V`). |
| `float getINA219ShuntVoltage_mV()` | **Mat Rënien Shunt:** Lexon rënien e tensionit mbi rezistorin `0.1 Ω` në Milivolt (`mV`). |
| `float getINA219Current_mA()` | **Mat Rrymën:** Llogarit rrymën nga `VIN+` te `VIN-` në Miliamper (`mA`). |
| `float getINA219Power_mW()` | **Mat Fuqinë:** Kthen fuqinë e konsumuar në milivat (`mW`). |
| `void setINA219HighPrecision(bool enable)` | **Ndrysho Ndjeshmërinë:** Kaloni `true` për Saktësi të Lartë (`16V / 400 mA`) ose `false` për Modalitetin Standard (`32V / 3200 mA`). |
| `bool isINA219Overflow()` | **Kontrollo Kufirin:** Kthen `true` nëse rryma ose fuqia tejkalon diapazonin aktiv të matjes. |

### 📝 Program Shembull

Ky program inicializon sensorin dhe printon tensionin e linjës, tensionin shunt, rrymën dhe fuqinë në Serial Monitor.

```c
#include <kcomp_ina219.h>

void setup() {
  Serial.begin(115200);
  if (!initINA219()) {
    Serial.println("Error: INA219 not found! Check I2C wiring.");
    while (1);
  }
  Serial.println("INA219 Power Monitor Online!");
}

void loop() {
  float busVoltage_V = getINA219BusVoltage_V();
  float shuntVolt_mV = getINA219ShuntVoltage_mV();
  float current_mA   = getINA219Current_mA();
  float power_mW     = getINA219Power_mW();

  Serial.print("Bus: "); Serial.print(busVoltage_V, 2);
  Serial.print(" V | Shunt: "); Serial.print(shuntVolt_mV, 2);
  Serial.print(" mV | Current: "); Serial.print(current_mA, 1);
  Serial.print(" mA | Power: "); Serial.print(power_mW, 1);
  Serial.println(" mW");
  delay(500);
}
```

💡 **Provoje vetë:** Programin e plotë **INA219_PowerMonitor** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Gracka e Lidhjes Low-Side (`0.00 V` Bus & `0.0 mW` Fuqi):**
  INA219 duhet të lidhet në anën e lartë (High-Side, midis `5V` dhe komponentit tuaj). Meqë çipi mat tensionin midis `VIN-` dhe `GND`, vendosja e sensorit *pas* komponentit bën që të gjitha `5V` të konsumohen nga ngarkesa para se të arrijnë te `VIN-`. Kjo jep `0.00 V` tension dhe `0.0 mW` fuqi.
  **Zgjidhja:** Lidhni INA219 në High-Side dhe siguroni `GND` të përbashkët me MCU-në:
  ```text
  [5V] --> [VIN+ | INA219 | VIN-] --> [Ngarkese] --> [GND]
  ```
- **Tejkalimi në Saktësi të Lartë:** Thirrja `setINA219HighPrecision(true)` ul kufirin në `16 V` dhe `±400 mA` (dhe pret `70 ms` për mesataren e re `128x`).
  **Zgjidhja:** Kontrolloni `isINA219Overflow()` dhe kthehuni në Modalitetin Standard (`false`) nëse ngarkesa kalon `400 mA`.

## Lab Tasks

1. **Profili i Ngarkesës:** Ekzekutoni `INA219_PowerMonitor` me një LED ose motor DC dhe krahasoni rrymën (`mA`) dhe fuqinë (`mW`) në qetësi dhe në punë.
2. **Monitor me Auto-Diapazon:** Nisni në Saktësi të Lartë (`true`) dhe kaloni automatikisht në Modalitetin Standard (`false`) kur `isINA219Overflow()` kthen `true`.
3. **Matës Energjie (mWh):** Integroni `getINA219Power_mW()` mbi sekondat e kaluara me `millis()` për të shfaqur energjinë totale në `mWh`.
