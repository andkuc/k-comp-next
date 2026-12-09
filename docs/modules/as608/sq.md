---
slug: as608
driverId: as608
componentId: as608
icon: "👆"
locale: sq
title: "Sensori Optik i Gjurmëve të Gishtave (AS608)"
runningHeader: "K-Comp V2 – Sensori Optik i Gjurmëve AS608 dhe kcomp_as608.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Rreptësisht 3.3V (deri ~120 mA kulmore), UART 57600 baud (RX/TX të kryqëzuara në portën 3.3V)"
flowDir: in
flow:
  - "Blici LED"
  - "Kapja e Imazhit"
  - "Matematika DSP"
  - "Paketa UART"
  - "MCU"
flowNote: "DSP-ja e brendshme e kthen gjurmën e gishtit në një shabllon 512-bajtësh të ruajtur në flash-in e sensorit."
hardwarePitfalls:
  - id: as608-hw-3v3-only
    severity: critical
    category: power
    text: "Çipi AS608 punon rreptësisht në 3.3V; lidhja e VCC ose linjave UART me 5V e djeg sensorin menjëherë."
  - id: as608-hw-rx-tx-crossed
    severity: critical
    category: wiring
    text: "Komunikimi serial kryqëzohet: lidhni RX e MCU me TX e sensorit dhe TX e MCU me RX e sensorit në portën 3.3V."
  - id: as608-hw-current-draw
    severity: warning
    category: power
    text: "Gjatë ndriçimit LED dhe krahasimit DSP, moduli tërheq deri në ~120 mA rrymë kulmore."
ideas:
  - "Kuti thesari ose dollap biometrik"
  - "Çkyçje sekrete për PC (me CH9329)"
  - "Alarm aksesi me shumë përdorues"
---

## Hardware & Physics

### 👆 Çfarë është?

**AS608** është një skaner biometrik optik. Ai ka një Procesor Dixhital Sinjalesh (DSP) të brendshëm që analizon gjurmën e gishtit, e shndërron gjeometrinë e saj në një model matematikor 512-bajtësh dhe e ruan në memorien e vet flash.

### ⚡ Shpjegimi Elektrik

Moduli komunikon përmes linjës serike (UART). Kur merr komandë, një LED i ndritshëm ndriçon prizmin prej qelqi. Procesori i brendshëm kap imazhin, hartëzon matematikisht veçoritë (skajet dhe degëzimet e vijave) dhe i krahason me bazën e brendshme të të dhënave.

- **Furnizimi me Energji:** Çipi i silicit punon rreptësisht në __3.3V__, që do të thotë se lidhja e `VCC` në një burim `5V` e djeg menjëherë.
- **Konsumi i Rrymës:** Kur ndizet LED-i dhe procesori kryen llogaritjet, sensori tërheq deri në `~120 mA`.

### Fakte Kryesore Harduerike

- **Pini TX:** K-Comp dërgon komanda te pini `RX` 3.3V i sensorit përmes portës së zgjerimit 3.3V (p.sh. `D7`).
- **Pini RX:** K-Comp merr të dhëna nga pini `TX` 3.3V i sensorit përmes portës së zgjerimit 3.3V (p.sh. `D6`).
- **Shpejtësia (Baud Rate):** Zakonisht parazgjedhur **57600** (disa modele të vjetra përdorin `9600`).
- **Tensioni:** Punon në **3.3V**. __Përdorni vetëm pinet 3.3V!__
- **Rrjedha e Sinjalit:** Blici LED ➔ Kapja e Imazhit ➔ Matematika DSP ➔ Lidhja Serike ➔ **MCU**.

## Driver & API

### 📚 `kcomp_as608.h`

Kjo bibliotekë është një parser „Bare-Metal Flat C“. Ajo llogarit dhe zbërthen vetë paketat heksadecimale që udhëtojnë në linjë.

**Përdorimi:** `#include <kcomp_as608.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initAS608(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 57600UL)` | **Setup:** Inicializon lexuesin e gjurmëve.<br />▪ `rxPin` / `txPin`: Pinet UART të kryqëzuara (p.sh. Pini `6` dhe Pini `7`).<br />▪ `baudRate`: Shpejtësia (parazgjedhur `57600UL`). Kthen `true` me sukses. |
| `bool isAS608Connected()` | **Kontrolli:** Verifikon nëse sensori përgjigjet ende ndaj fjalëkalimit të lidhjes. |
| `int16_t scanAS608Fingerprint()` | **Skanimi:** Aktivizon lexuesin. Kthen ID-në e gjetur (`0–199`, zakonisht `0–127`), ose kode negative `AS608_*` nëse nuk gjendet përputhje. |
| `int8_t enrollAS608Fingerprint(uint8_t targetId)` | **Regjistrimi:** Funksion bllokues (deri `15 s` për hap). Kërkon vendosjen e gishtit dy herë për të krijuar një model të fortë dhe e ruan në vendin `targetId`. |
| `int16_t getAS608FingerprintCount()` | Pyet sensorin se sa gjurmë gishtash janë ruajtur aktualisht në memorie (ose `-1` në gabim). |
| `bool isAS608SlotOccupied(uint16_t id)` | Kontrollon nëse një vend ID është i zënë para se ta mbishkruani aksidentalisht. |
| `int8_t deleteAS608Fingerprint(uint16_t id)` | Fshin një ID të vetme të gjurmës së gishtit nga memoria. |
| `bool clearAS608Fingerprints()` | Kryen rivendosje fabrike, duke fshirë menjëherë të gjitha gjurmët e ruajtura. |
| `void setAS608Led(uint8_t mode, uint8_t color, uint8_t speed, uint8_t cycles)` | **Hardueri:** Kontrollon unazën LED (në variantet R503). Modalitetet: `AS608_LED_BREATHING`, `AS608_LED_FLASHING`, `AS608_LED_ALWAYS_ON`. Ngjyrat: `AS608_LED_RED`, `AS608_LED_BLUE`, `AS608_LED_PURPLE`. |
| `bool getAS608Template(uint16_t id, uint8_t* buffer)` | **Rezervë:** Shkarkon shabllonin 512-bajtësh të vendit `id` në `buffer` (duhet të jetë të paktën `512` bajte). |

### 📝 Program Shembull

Ky program e kthen Serial Monitor në një konsolë komandash interaktive, ku mund të menaxhoni bazën e të dhënave dhe të skanoni gishta.

```c
#include <kcomp_as608.h>

#define RX_PIN 6   // Lidh me TX te Sensorit
#define TX_PIN 7   // Lidh me RX te Sensorit
#define BAUD 57600 // Ndrysho ne 9600 nese nuk lidhet!

void setup() {
  Serial.begin(115200);
  while (!Serial);

  Serial.println("Connecting to Sensor...");
  if (initAS608(RX_PIN, TX_PIN, BAUD)) {
    Serial.println("[SUCCESS] Sensor Ready!");
  } else {
    Serial.println("[ERROR] Sensor not found. Check RX/TX crossover.");
    while (1); // Ndalo
  }
}

void loop() {
  Serial.println("\n--- MAIN MENU ---");
  Serial.println("1: Scan Finger");
  Serial.println("2: Enroll New User");
  Serial.println("3: Check Capacity");
  Serial.println("Type your choice and press Enter:");

  // Prit hyrjen e perdoruesit
  while (!Serial.available());
  int choice = Serial.parseInt();

  // Pastro tastin 'Enter' nga buferi
  delay(10);
  while (Serial.available()) Serial.read();

  if (choice == 1) {
    Serial.println("\n[SCAN MODE] Place finger on glass...");
    int16_t id = -1;
    while (id == -1) { id = scanAS608Fingerprint(); } // Prit skanimin
    if (id >= 0) {
      Serial.print("ACCESS GRANTED! ID: ");
      Serial.println(id);
    } else {
      Serial.println("ACCESS DENIED.");
    }
  } else if (choice == 2) {
    Serial.println("\n[ENROLL MODE] Enter a User ID (1-127):");
    while (!Serial.available());
    int target = Serial.parseInt();
    if (enrollAS608Fingerprint(target) == AS608_OK) {
      Serial.println("Successfully Enrolled!");
    } else {
      Serial.println("Enrollment Failed.");
    }
  } else if (choice == 3) {
    Serial.print("\nTotal Users Stored: ");
    Serial.println(getAS608FingerprintCount());
  }

  delay(2000); // Koha per lexim para menuse tjeter
}
```

💡 **Provoje vetë:** Programin e plotë **AS608_ScanFingerprint** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **„Sensor not found!“**
  Komunikimi serial kryqëzohet: `RX` i K-Comp lidhet me `TX` të sensorit dhe anasjelltas. Lidheni vetëm në `3.3V`! Nëse `57600` dështon, provoni `9600` baud.
- **A mund ta shkarkoj foton reale të gjurmës së gishtit?**
  Një imazh 8-bitësh bardh e zi zë `~36 KB`. K-Comp ka vetëm `2 KB` RAM, ndaj bllokohet menjëherë.
  **Zgjidhja:** Nuk mund të përdorni variabla standarde; duhet një program kalimtar që i dërgon bajtet serike direkt në PC pa i ruajtur—dhe madje `getAS608Template()` kërkon një bufer `512`-bajtësh (një çerek i AVR SRAM).
- **Regjistrimi Bllokues & SoftwareSerial**
  `enrollAS608Fingerprint()` pret deri në `15 s` për çdo hap (vendosje, ngritje, vendosje e dytë) duke ndalur `loop()`. Mos e përdorni në cikle të ndjeshme ndaj kohës.

## Lab Tasks

1. **Regjistro & Verifiko:** Lidhni AS608 në portën `3.3V` (`RX=6`, `TX=7`), regjistroni gishtin në vendin `1` dhe verifikoni që `scanAS608Fingerprint()` kthen `1`.
2. **Mbrojtje Mbishkrimi:** Përdorni `isAS608SlotOccupied(target)` para `enrollAS608Fingerprint(target)` për të shmangur mbishkrimin aksidental.
3. **Pastrim i Bazës:** Printoni `getAS608FingerprintCount()`, fshini një vend testi me `deleteAS608Fingerprint()` dhe verifikoni që numëruesi ulet me `1`.
