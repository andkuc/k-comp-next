---
slug: max30102
driverId: max30102
componentId: max30102
icon: "❤️"
locale: sq
title: "Sensori i Rrahjeve të Zemrës & Oksigjenit (MAX30102)"
runningHeader: "K-Comp V2 – Sensori i Rrahjeve & Oksigjenit MAX30102 dhe kcomp_max30102.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "3.3V ose 5V (Linja I2C SDA/SCL), Adresë Fikse 0x57, LED Kuq + IR & ADC 18-bitësh"
flowDir: in
flow:
  - "LED Kuq & IR"
  - "Indi i Gishtit"
  - "Fotodioda & ADC"
  - "FIFO I2C"
  - "MCU"
flowNote: "Mostrat 18-bitëshe Kuq dhe IR rrjedhin me 100 Hz përmes FIFO-s harduerike 32-mostëshe drejt MCU."
hardwarePitfalls:
  - id: max30102-hw-motion-pressure
    severity: warning
    category: physics
    text: "Lëvizja e gishtit krijon zhurmë optike, ndërsa shtypja e fortë ndërpret qarkullimin kapilar dhe ndal matjen."
  - id: max30102-hw-fixed-address
    severity: tip
    category: wiring
    text: "MAX30102 përdor adresën fikse I2C 0x57 (Part ID 0x15), ndaj vetëm një modul mund të lidhet në linjën I2C pa multiplekser."
ideas:
  - "Matës pulsi për fitnes në OLED"
  - "Lojë reagimi dhe stresi me pulsin"
  - "Demo e detektorit të gënjeshtrës"
---

## Hardware & Physics

### ❤️ Çfarë është?

**MAX30102** është një sensor optik me ndjeshmëri të lartë që mat __Shpeshtësinë e Rrahjeve (BPM)__ dhe __Ngopjen e Oksigjenit në Gjak (SpO2)__. Ai përdoret në orë inteligjente dhe oksimetra spitalorë.

### ⚡ Shpjegimi Elektrik

Sensori përdor dy LED dhe një detektor të ndjeshëm drite (fotodiodë) për të „parë“ përmes lëkurës:

- __LED i Kuq__: Përdoret kryesisht për të llogaritur __Ngopjen e Oksigjenit__.
- __LED Infrakuq (IR)__: Përdoret për __Rrahjet e Zemrës__ dhe për të zbuluar nëse gishti është mbi sensor.

#### 📉 Si Funksionon Matematika

Biblioteka ekzekuton një „Motor Matematikor“ në sfond për të përpunuar të dhënat.

- __Rrahjet e Zemrës__: Sa herë që rreh zemra, një „valë“ gjaku vërshon në gisht. Ky gjak thith më shumë dritë Infrakuqe (IR), duke ulur dritën që reflektohet. Biblioteka mat kohën mes valëve (përmes ritmit `100 Hz` të sensorit) për të llogaritur rrahjet për minutë.
- __Ngopja e Oksigjenit (SpO2)__: Hemoglobina thith ndryshe dritën e Kuqe dhe atë Infrakuqe sipas nivelit të oksigjenit. Biblioteka llogarit raportin mes këtyre sinjaleve dhe jep një përqindje, zakonisht `95% – 100%` për përdorues të shëndetshëm.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x57` (`MAX30102_I2C_ADDR`).
- **Tensioni Logjik:** `3.3V` ose `5V`
- **Rrjedha e Sinjalit:** LED-et ndriçojnë lëkurën ➔ Drita reflektohet ➔ Fotodioda mat intensitetin ➔ ADC e kthen në numra dixhitalë ➔ I²C ➔ **MCU** llogarit parametrat vitalë.

## Driver & API

### 📚 `kcomp_max30102.h`

Për rezultate të sakta, sensori duhet lexuar shumë shpejt dhe pa ndërprerje.

**Përdorimi:** `#include <kcomp_max30102.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initMAX30102(uint8_t address = MAX30102_I2C_ADDR)` | **Setup:** Inicializon sensorin (`0x57`), verifikon Part ID (`0x15`) dhe ndez LED-et në `100 Hz`. Duhet thirrur në `setup()`. |
| `void updateMAX30102()` | **Punëtori:** KRITIKE! Thirreni në `loop()` sa më shpesh (të paktën çdo `50 ms`) për të zbrazur FIFO-n 32-mostëshe. Pa të, matematika ndalon. |
| `uint16_t getMAX30102HeartRate()` | **Lexo BPM:** Kthen rrahjet e zemrës. Kthen `0` nëse nuk zbulohet gisht. |
| `uint8_t getMAX30102SpO2()` | **Lexo Oksigjenin:** Kthen përqindjen e oksigjenit në gjak (stabilizohet pas 5 rrahjeve të para). |
| `void resetMAX30102()` | **Rivendosje:** Kryen rivendosje të butë të çipit dhe pastron buferët e brendshëm. Thirrni sërish `initMAX30102()` më pas për të rindezur LED-et dhe matjen. |

### 📝 Program Shembull

Ky program inicializon sensorin dhe printon parametrat tuaj vitalë çdo sekondë.

```c
#include <kcomp_max30102.h>

// Mban gjurmen e kohes se fundit kur u printuan te dhenat
unsigned long last_print = 0;

void setup() {
  // Inicializo komunikimin serial ne 115200 baud
  Serial.begin(115200);

  // Inicializo sensorin MAX30102; ndalo nese deshton
  if (!initMAX30102()) {
    Serial.println("Sensor Error!");
    while (1);
  }
  Serial.println("Place finger on sensor...");
}

void loop() {
  // Perditeso vazhdimisht te dhenat vitale nga FIFO e sensorit
  updateMAX30102();

  // Printo te dhenat ne Serial Monitor nje here ne sekonde
  if (millis() - last_print > 1000) {
    // Perditeso kohen e printimit te fundit
    last_print = millis();

    // Merr vlerat aktuale te BPM dhe SpO2
    int bpm = getMAX30102HeartRate();
    int spo2 = getMAX30102SpO2();

    // Nese zbulohen rrahje te vlefshme, printo BPM dhe SpO2
    if (bpm > 0) {
      Serial.print("BPM: "); Serial.print(bpm);
      Serial.print(" | SpO2: "); Serial.print(spo2);
      Serial.println("%");
    } else {
      // Nese nuk ka lexim te vlefshem, njofto perdoruesin
      Serial.println("Reading... (Keep Still)");
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **MAX30102_HeartRateAndSpO2** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Lëvizja dhe Zhurma__
  Sensori mat ndryshime tepër të vogla të dritës. Lëvizja e gishtit krijon „zhurmë“.
  **Zgjidhja:** Mbajeni gishtin krejtësisht të qetë dhe ushtroni presion të butë e të qëndrueshëm. Shtypja e fortë ndërpret qarkullimin e gjakut dhe ndal matjen.
- __Kodi Bllokues__
  Kur përdorni `delay(1000)` ose funksione të gjata `ledFade`, `updateMAX30102()` nuk mund të ekzekutohet dhe FIFO-ja me 32 mostra mbushet pas `320 ms`. Kjo bën që vlerat vitale të ngrijnë ose të dalin gabim.
  **Zgjidhja:** Përdorni kohëmatës __Jobllokues__ (si metoda `millis()` e treguar).
- __Rinisja pas `resetMAX30102()` & Stabilizimi i SpO2__
  `resetMAX30102()` kryen rivendosje të butë dhe fik LED-et—thirrni gjithmonë `initMAX30102()` pas saj. Prisni gjithashtu 5 rrahje zemre pasi vendosni gishtin që mesatarja 5-vendëshe e SpO2 të arrijë vlerën reale.

## Lab Tasks

1. **Monitor Vital Live:** Ekzekutoni `MAX30102_HeartRateAndSpO2` në `115200` baud, mbështetni gishtin butë mbi dritaren optike dhe prisni 5 rrahje derisa `BPM` dhe `SpO2` të stabilizohen.
2. **Zbulimi i Heqjes së Gishtit:** Ngrini gishtin shkurtimisht për të verifikuar që `getMAX30102HeartRate()` dhe `getMAX30102SpO2()` kthehen automatikisht në `0`.
3. **Sekuenca Reset & Re-Init:** Aktivizoni `resetMAX30102()` ndjekur nga `initMAX30102()` me një komandë serike (p.sh. `'r'`) për të rifilluar filtrat pa fikur ushqimin.
