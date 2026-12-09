---
slug: ky039
driverId: ky039
componentId: ky039
icon: "💓"
locale: sq
title: "Sensori Optik i Pulsit (KY-039)"
runningHeader: "K-Comp V2 – Sensori Optik i Pulsit KY-039 dhe kcomp_ky039.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 5V, 1 Pin Analog ADC (S, p.sh. A0 ose A3), LED IR + Fototranzistor (PPG)"
flowDir: in
flow:
  - "LED IR & Gishti"
  - "Fototranzistori"
  - "Tensioni Analog"
  - "ADC"
  - "MCU"
flowNote: "Mesatarizimi me blloqe 20 ms (kundër dridhjes 50 Hz) dhe filtri lëvizës 5-hapësh kryhen me softuer në MCU."
hardwarePitfalls:
  - id: ky039-hw-death-grip
    severity: warning
    category: physics
    text: "Shtypja e fortë e gishtit shtrydh gjakun nga kapilarët e majës së gishtit dhe e zhduk sinjalin e pulsit."
  - id: ky039-hw-ambient-light
    severity: warning
    category: physics
    text: "Fototranzistori i ekspozuar kap dritën e dhomës dhe dridhjen 50 Hz të llambave; mbrojeni sensorin nga drita direkte e tavanit."
ideas:
  - "Valë e pulsit live në Serial Plotter"
  - "Sinjalizues pulsi me LED të kuq"
  - "Lojë biofeedback për frymëmarrje të qetë"
---

## Hardware & Physics

### 💓 Çfarë është?

**KY-039** është një sensor optik shumë i thjeshtë për matjen e rrahjeve të zemrës. Ai përdor një teknikë të quajtur *Fotopletizmografi* (PPG): ndriçon lëkurën dhe mat sa dritë kthehet prapa ose kalon përmes saj.

### ⚡ Shpjegimi Elektrik

Hardueri përbëhet nga saktësisht dy komponentë:

- __LED Infrakuq__: Ndriçon me dritë të fortë e të padukshme brenda gishtit.
- __Fototranzistor__: Një marrës i ndjeshëm ndaj dritës.

Sa herë që rreh zemra, gjaku vërshon në kapilarët e gishtit. Meqë gjaku është i patejdukshëm, ai bllokon përkohësisht një pjesë të dritës infrakuqe. Fototranzistori zbulon këtë rënie mikroskopike të dritës duke ndryshuar tensionin analog në dalje.

### Fakte Kryesore Harduerike

- **Lidhja:** Pin Analog (p.sh. `A0` ose `A3`).
- **Tensioni:** `5V`
- **Rrjedha e Sinjalit:** LED IR ➔ Kapilarët e Gishtit ➔ Fototranzistori ➔ Tensioni Analog ➔ ADC ➔ **MCU** ➔ *Filtri Dixhital (Softuer)*.

## Driver & API

### 📚 `kcomp_ky039.h`

Meqë hardueri është tepër bazik, sinjali i papërpunuar është plot zhurmë elektrike dhe ndërhyrje drite. Kjo bibliotekë vepron si një Procesor Dixhital Sinjalesh (DSP) i thjeshtë: mesatarizon leximet në blloqe `20 ms` (duke shuar dridhjen `50 Hz`), aplikon një filtër 5-hapësh dhe llogarit metrika si Ndryshueshmëria e Rrahjeve të Zemrës (HRV).

**Përdorimi:** `#include <kcomp_ky039.h>`

### 📦 Struktura e të Dhënave

Kur thërrisni `updateKY039()`, merrni një strukturë `KY039Data` që përmban:

| Fusha | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `beatDetected` | `bool` | `true` për saktësisht një cikël të `updateKY039()` në çastin kur zbulohet një puls. |
| `bpm` | `uint8_t` | Rrahjet e vlerësuara për minutë (mesatare e peshuar, stabilizohet pas 4 rrahjeve). |
| `intervalDiffMs` | `uint16_t` | Ndryshueshmëria e Rrahjeve (HRV). Diferenca në milisekonda mes dy rrahjeve të fundit. *(HRV më e lartë zakonisht tregon qetësi!)* |
| `filteredSignal` | `uint16_t` | Forma e pastër e valës, e filtruar matematikisht. |

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initKY039(uint8_t pin)` | **Setup:** Inicializon sensorin. Duhet thirrur në `setup()`.<br />▪ `pin`: Pini Analog (p.sh. `A0` ose `A3`). |
| `KY039Data updateKY039()` | **Punëtori:** KRITIKE! Thirreni në `loop()` sa më shpesh të jetë e mundur (më shpejt se çdo `5 ms`). Pa të, llogaritja ndalon. |

### 📝 Program Shembull

Ky program monitoron sensorin me shpejtësi maksimale dhe printon të dhëna në Serial Monitor vetëm në momentin e saktë kur zbulohet një rrahje zemre!

```c
#include <kcomp_ky039.h>

#define PULSE_PIN A0 // Lidh pinin 'S' te KY-039 me Analog 0

void setup() {
  Serial.begin(115200);
  initKY039(PULSE_PIN);
  Serial.println("K-Comp EKG System Online");
  Serial.println("Please place finger LIGHTLY on the sensor...");
}

void loop() {
  // 1. Ekzekuto filtrin DSP me shpejtesi maksimale
  KY039Data heart = updateKY039();

  // 2. Shfaq te dhena vetem kur zbulohet nje rrahje!
  if (heart.beatDetected) {
    Serial.print("❤️ BEAT! | BPM: ");
    Serial.print(heart.bpm);
    Serial.print(" | HRV: ");
    Serial.print(heart.intervalDiffMs);
    Serial.println(" ms");
  } // Vini re: Nuk ka absolutisht asnje delay() ne kete loop()!
}
```

💡 **Provoje vetë:** Programin e plotë **KY039_PulseDetector** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Kurthi Vdekjeprurës i `delay()`__
  Ky sensor mat ngjarje që ndodhin në milisekonda. Nëse vendosni një `delay(100)` kudo në `loop()`, procesori „fle“ gjatë rrahjes së zemrës, dritaret `20 ms` mbeten prapa dhe biblioteka humbet pulsin plotësisht.
  **Zgjidhja:** Shkruani kod jobllokues duke përdorur `millis()`.
- __Shtrëngimi i Fortë__
  Nëse e shtypni gishtin fort mbi sensor, shtrydhni gjithë gjakun nga kapilarët e majës së gishtit.
  **Zgjidhja:** Mbështetni gishtin *lehtë* mbi LED dhe marrësin. Mos e shtypni poshtë.
- __Drita e Ambientit & Ngrohja Fillestare__
  Llambat e tavanit mund ta mbushin fototranzistorin me dridhje `50 Hz`, dhe `bpm` mbetet `0` derisa 4 rrahjet e para të mbushin mesataren e peshuar. Mbrojeni lehtë sensorin dhe mbajeni gishtin qetë për disa sekonda.

## Lab Tasks

1. **Monitor Pulsi pa Delay:** Ekzekutoni `KY039_PulseDetector` në `115200` baud, mbështetni gishtin lehtë dhe vëzhgoni `BPM` dhe `HRV` pas 4 rrahjeve.
2. **Grafiku i Valës:** Printoni `heart.filteredSignal` çdo `20 ms` me `millis()` (pa `delay()`) për të parë kurbën PPG në Serial Plotter.
3. **Eksperimenti i Shtypjes:** Krahasoni amplitudën e valës me prekje shumë të lehtë kundrejt shtypjes së fortë për të vëzhguar zbrazjen e kapilarëve.
