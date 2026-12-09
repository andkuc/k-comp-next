---
slug: hx711
driverId: hx711
componentId: hx711
icon: "⚖️"
locale: sq
title: "Sensori Dixhital i Peshës & Qeliza e Ngarkesës (HX711)"
runningHeader: "K-Comp V2 – Sensori Dixhital i Peshës HX711 dhe kcomp_hx711.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, 2 pine dixhitale GPIO (DT/DOUT & SCK, p.sh. D3 & D8)"
flowDir: in
flow:
  - "Pesha e Objektit"
  - "Trari i Aluminit Përkulet"
  - "Matësit e Shtrirjes"
  - "HX711 ADC 24-Bit"
  - "MCU"
flowNote: "Mikrotensionet e urës Wheatstone përforcohen (Gain 128) dhe dërgohen si të dhëna dixhitale 24-bitëshe."
hardwarePitfalls:
  - id: hx711-hw-z-mounting
    severity: critical
    category: physics
    text: "Montoni shufrën e aluminit me distancues në formë Z (shigjeta poshtë) që qafat e holla të përkulen lirshëm."
  - id: hx711-hw-cell-rating
    severity: warning
    category: physics
    text: "Një qelizë 1 kg përkulet më shumë për gram sesa një 5 kg; përshtatni gjithmonë faktorin e shkallëzimit ose kalibroni me peshë të njohur."
ideas:
  - "Peshore dixhitale me gramë në OLED"
  - "Gjurmues i peshës së shishes së ujit"
  - "Matës i peshës së çantës / pakos"
---

## Hardware & Physics

### ⚖️ Çfarë është?

**Sensori Dixhital i Peshës** kombinon një shufër qelize peshe prej alumini me modulin përforcues 24-bitësh **HX711**. Ai mat forcën fizike dhe e kthen në një lexim të saktë peshe në gramë (`g`).

### ⚡ Shpjegimi Elektrik

Një mikrokontrollues nuk mund ta matë peshën drejtpërdrejt, ndaj sensori shndërron përkuljen mekanike në sinjal elektrik përmes tre pjesëve kryesore:

- __Trari Përkulës:__ Shufra e aluminit ka një prerje në qendër. Kur pesha shtyp skajin e lirë, qafat e holla të aluminit përkulen mikroskopikisht si një sustë e fortë.
- __Matësit e Shtrirjes (Strain Gauges):__ Katër matës janë ngjitur në qafa nën shtresën e bardhë mbrojtëse. Ata lidhen në një *urë Wheatstone* që prodhon një tension shumë të vogël kur metali shtrihet.
- **Përforcuesi 24-Bitësh (HX711):** Meqë sinjali i urës është tepër i vogël për MCU-në, çipi HX711 e përforcon (Gain `128`) dhe e konverton në një numër dixhital 24-bitësh.

**Si llogaritet pesha:** Së pari K-Comp lexon peshoren boshe për të ruajtur pikën zero (*Ofseti i Tarës*). Kur vendosni një objekt mbi platformë, biblioteka zbret ofsetin e tarës dhe e pjesëton diferencën me faktorin e shkallëzimit: `Pesha (g) = (Leximi i Papërpunuar − Ofseti i Tarës) / Faktori i Shkallëzimit`.

### Fakte Kryesore Harduerike

- **Pini DT:** Lidhet me një **Pin Dixhital** (p.sh. `D3`).
- **Pini SCK:** Lidhet me një **Pin Dixhital** (p.sh. `D8`).
- **Tensioni:** Punon në **5V**.
- **Rrjedha e Sinjalit:** Pesha e Objektit ➔ Trari i Aluminit Përkulet ➔ Matësit e Shtrirjes ➔ HX711 ADC 24-Bit ➔ **MCU**.

## Driver & API

### 📚 `kcomp_hx711.h`

Kjo bibliotekë menaxhon komunikimin, kalibrimin dhe konvertimin e të dhënave.

**Përdorimi:** `#include <kcomp_hx711.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initHX711(uint8_t doutPin, uint8_t sckPin)` | **Setup:** Konfiguron pinet `DT` dhe `SCK`, rivendos çipin dhe zgjedh Kanalin A (Gain `128`). |
| `bool isHX711Ready()` | **Kontrollo Gatishmërinë:** Kthen `true` kur HX711 ka përfunduar një matje të re (pini `DT` është LOW). |
| `int32_t getHX711Raw(uint8_t samples = 1U)` | **Lexo ADC të Papërpunuar:** Lexon dhe mesataron `samples` (parazgjedhur `1`) para tarimit ose shkallëzimit. |
| `void tareHX711(uint8_t samples = 10U)` | **Zero Peshoren:** Mat platformën boshe mbi `samples` lexime (parazgjedhur `10`) dhe ruan ofsetin zero. |
| `void setHX711Scale(float scaleFactor)` | **Vendos Kalibrimin:** Cakton faktorin pjesëtues që kthen hapat e papërpunuar në gramë:<br />▪ `HX711_SCALE_1KG`, `HX711_SCALE_5KG`, `HX711_SCALE_10KG`, `HX711_SCALE_20KG` |
| `void calibrateHX711(float knownWeightGrams, uint8_t samples = 10U)` | **Auto-Kalibrim:** Llogarit automatikisht faktorin e shkallëzimit me një peshë të njohur në gramë mbi peshoren e taruar. |
| `float getHX711Weight_g(uint8_t samples = 1U)` | **Mat Peshën:** Mesataron `samples` lexime (parazgjedhur `1`) dhe kthen peshën neto në gramë. |

### 📝 Program Shembull

Ky program inicializon një qelizë peshe 1 kg në pinet `D3` dhe `D8`, zeron peshoren në nisje dhe printon peshën në gramë në Serial Monitor.

```c
#include <kcomp_hx711.h> // 1. Perfshi biblioteken

#define HX711_DT_PIN  3
#define HX711_SCK_PIN 8

void setup() {
  Serial.begin(115200);

  // 2. Inicializo harduerin ne pinet dixhitale D3 dhe D8
  initHX711(HX711_DT_PIN, HX711_SCK_PIN);

  // 3. Vendos kalibrimin per qelizen 1kg
  setHX711Scale(HX711_SCALE_1KG);

  // 4. Zero peshoren (mbaje platformen bosh gjate nisjes!)
  tareHX711(10);
  Serial.println("Scale Ready!");
}

void loop() {
  // 5. Mat peshen ne grame (mesatare e 5 leximeve)
  float weight_g = getHX711Weight_g(5);

  // 6. Printo rezultatin ne Serial Monitor
  Serial.print(weight_g, 1); Serial.println(" g");

  // 7. Prit 250ms para leximit tjeter
  delay(250);
}
```

💡 **Provoje vetë:** Programin e plotë **HX711_DigitalScale** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **Lexime të Gabuara të Peshës:** Një qelizë `1 kg` përkulet më shumë për gram sesa një qelizë `5 kg` (dhe drejtuesi nis si parazgjedhje me `HX711_SCALE_5KG`).
  **Zgjidhja:** Përshtatni `setHX711Scale()` me qelizën tuaj ose ekzekutoni `calibrateHX711(...)` me një masë referuese të njohur.
- **Lexime Bllokuese me Shumë Kampione:** Me ritmin standard `10 Hz`, çdo lexim zgjat `~100 ms` (`getHX711Weight_g(5)` bllokon `~500 ms`).
  **Zgjidhja:** Për programe reaguese, kontrolloni `if (isHX711Ready())` para se të thirrni `getHX711Weight_g(1)`.
- **Montimi Mekanik në Formë Z (Pasaktësi Jashtë Qendrës):** Nëse peshorja mat saktë vetëm në qendër, kontrolloni vidat dhe distancuesit.
  **Zgjidhja:**
  ```text
           [======= Pllaka e Siperme =======]
                        ||  ||      <-- 2x Vida M4 + Distancues
           +--------------------------+
  Kabllo=|  O   O   ( () )   o   o  |  (Shigjeta POSHTE)
           +--------------------------+
            ||  ||                  <-- 2x Vida M4 + Distancues
  [========= Pllaka Baze Poshte =====]
  ```

## Lab Tasks

1. **Peshore Dixhitale:** Ekzekutoni `HX711_DigitalScale` në `D3`/`D8`, taroni pllakën boshe dhe verifikoni matjet me monedha ose objekte me peshë të njohur.
2. **Auto-Kalibrim me Dy Pika:** Shtoni komanda Serial (`'t'` për tare, `'c'` për `calibrateHX711(100.0f)`) për rregullim pa ringarkuar kodin.
3. **Lexim Jobllokues:** Zëvendësoni `getHX711Weight_g(5)` + `delay(250)` me `if (isHX711Ready())` dhe `getHX711Weight_g(1)` duke pulsuar një LED paralelisht.
