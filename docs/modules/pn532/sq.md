---
slug: pn532
driverId: pn532
componentId: pn532
icon: "💳"
locale: sq
title: "Kontrolluesi NFC PN532"
runningHeader: "K-Comp V2 – Kontrolluesi NFC PN532 dhe kcomp_pn532.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 3.3V deri 5V, Linja I2C (SDA/SCL, Adresa 0x24), DIP Çelësi 1=ON / 2=OFF, NFC 13.56 MHz"
flowDir: bi
flow:
  - "Etiketë NFC (Pasive)"
  - "Fushë Magnetike 13.56 MHz"
  - "Antena & Çipi PN532"
  - "Linja I2C (0x24)"
  - "MCU"
flowNote: "PN532 furnizon etiketat pasive NFC me fushë 13.56 MHz dhe shkëmben slote 16-bajtëshe përmes I2C."
hardwarePitfalls:
  - id: pn532-hw-dip-switches
    severity: critical
    category: wiring
    text: "Çelësat e vegjël DIP në modulin PN532 DUHET të jenë në modalitetin I2C (Çelësi 1 = ON, Çelësi 2 = OFF); përndryshe MCU nuk e sheh sensorin."
  - id: pn532-hw-mifare-trailers
    severity: critical
    category: api
    text: "Mos shkruani kurrë në Slotin 0 (UID) të MIFARE Classic ose në trailer-at 3, 7, 11, 15, ... — mbishkrimi i çelësave mund ta bllokojë përgjithmonë sektorin."
ideas:
  - "Sistem aksesi elektronik për dollap / derë"
  - "Skaner prezence në klasë"
  - "Jukebox ose figurina lojërash me NFC"
---

## Hardware & Physics

### 💳 Çfarë është?

**Kontrolluesi PN532** është një lexues dhe shkrues **NFC** (__Near Field Communication__). Ai ju lejon të ruani dhe lexoni të dhëna—si tekst, numra ose numra serialë unikë (`UID`)—në etiketa ose karta plastike.

### ⚡ Shpjegimi Elektrik

Moduli përmban një procesor dhe një antenë bakri të integruar.

- __Fusha Magnetike:__ Kur furnizohet me energji, ai lëshon një fushë magnetike `13.56 MHz`.
- __Energji Pasive:__ Etiketat nuk kanë bateri. Kur një etiketë hyn në fushë, ajo mbledh energji nga fusha magnetike, ndez mikroçipin e saj dhe i përgjigjet modulit.

### Fakte Kryesore Harduerike

- **Lidhja:** Linja I²C (`SDA`/`SCL`).
- **Adresa Parazgjedhur:** `0x24` (`PN532_I2C_ADDR`).
- **Tensioni:** Funksionon nga `3.3V` deri `5V`.
- **Çelësat DIP:** Çelësat fizikë në pllakë duhet të vendosen në **modalitetin I²C**: `Çelësi 1 = ON (1)`, `Çelësi 2 = OFF (0)`.
- **Rrjedha e Sinjalit:** Etiketë NFC ⇄ Fushë Magnetike `13.56 MHz` ⇄ Antena & Çipi PN532 ⇄ I²C ⇄ **MCU**.

## Driver & API

### 📚 `kcomp_pn532.h`

Komunikimi NFC përfshin kriptografi, dialekte harduerike dhe protokolle memorieje. Kjo bibliotekë menaxhon skanimin I²C, leximin, analizimin dhe formatimin në prapaskenë.

**Përdorimi:** `#include <kcomp_pn532.h>`

### 📦 Tipet e Etiketave & Arkitektura „Slot“

Ndryshe nga sensorët që japin një numër të vetëm (si temperatura), etiketat NFC përmbajnë një memorie EEPROM. Kjo bibliotekë përdor konceptin e një **Slot**-i — një kontejner abstrakt që mban saktësisht `16` bajt të dhëna. Mënyra si hartohet ai në çip varet nga tipi i etiketës:

- __Tipi A: MIFARE Classic 1K__ (`PN532_CARD_MIFARE_CLASSIC`): Përmban `1024` bajt të ndarë në blloqe të kyçura.
  - **Rrezik:** **Mos** shkruani në Slotin `0` (UID e përhershme) ose në Slotet `3, 7, 11, 15, ...` (fjalëkalimet e sektorit — mbishkrimi i tyre e bllokon kartën!).
  - **Slote të Sigurta:** `1, 2, 4, 5, 6, 8, 9, 10, ...`
- __Tipi B: NTAG / Ultralight__ (`PN532_CARD_NTAG`): Përmban memorie më të vogël (p.sh. `144` bajt) në faqe `4-bajtëshe`. Biblioteka bashkon `4` faqe për të krijuar një Slot `16-bajtësh`.
  - **Rrezik:** **Mos** shkruani në Slotet `0, 1, 2 ose 3` (formatimi i sistemit).
  - **Slote të Sigurta:** Nisni nga Sloti `4` dhe lëvizni me hap `4` (`Slot 4, Slot 8, Slot 12, ...`) që të dhënat të mos mbivendosen.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initPN532(uint8_t address = PN532_I2C_ADDR)` | **Setup:** Inicializon kontrolluesin në adresën I²C `0x24`.<br />▪ Kthen `true` nëse ka sukses. |
| `int8_t scanPN532Tag()` | **Punëtori:** Kontrollon mjedisin fizik për një etiketë.<br />▪ Kthen `PN532_OK` kur gjendet, `PN532_NO_CARD` kur mungon. |
| `uint8_t getPN532TagType()` | **Lexo:** Kthen arkitekturën (`PN532_CARD_MIFARE_CLASSIC`, `PN532_CARD_NTAG` ose `PN532_CARD_UNKNOWN`). |
| `uint8_t getPN532UidLength()` | **Lexo:** Kthen gjatësinë në bajt të UID-së së etiketës (zakonisht `4` ose `7` bajt). |
| `void getPN532Uid(uint8_t* uidArray, uint8_t maxLen = 7U)` | **Lexo:** Kopjon numrin serial të etiketës në `uidArray` (rekomandohen të paktën `7` bajt). |
| `int8_t readPN532TagMemory(uint8_t slot, uint8_t* bufferArray)` | **Veprim:** Lexon saktësisht `16` bajt nga `slot` në `bufferArray` (duhet të jetë të paktën `16` bajt). |
| `int8_t writePN532TagMemory(uint8_t slot, const uint8_t* dataArray)` | **Veprim:** Shkruan saktësisht `16` bajt nga `dataArray` përgjithmonë në `slot` (të paktën `16` bajt). |
| `void setPN532MifareKey(const uint8_t* keyArray)` | **Konfig:** Vendos një çelës personal `6-bajtësh` MIFARE Classic (parazgjedhur: `0xFF` × 6). |

### 📝 Program Shembull

Ky program ju lejon të lexoni ose shkruani në një etiketë përmes menusë në Serial Monitor.

```c
#include <kcomp_pn532.h>

#define TARGET_SLOT 4 // Faqe e sigurt memorieje per perdoruesin

// Shkruhet ne EEPROM. DUHET te jete te pakten 16 bajt.
uint8_t globalData[16] = "Hello, K-Comp!!";
// Bufer per leximin e nje Sloti. DUHET te jete te pakten 16 bajt.
uint8_t dataBuffer[16];

void setup() {
  Serial.begin(115200);
  while (!Serial);

  if (!initPN532()) {
    Serial.println("PN532 Error: Check wiring or 5V power!");
    while (1);
  }
  Serial.println("\n--- MAIN MENU ---");
  Serial.println("[ r ] Read data from tag");
  Serial.println("[ w ] Write global data to tag");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    while (Serial.available() > 0) { Serial.read(); delay(2); } // Pastro buferin

    if (command == 'r' || command == 'R') {
      Serial.println("\n>> READ MODE: Place tag on sensor...");
      while (scanPN532Tag() != PN532_OK) { delay(100); }
      if (readPN532TagMemory(TARGET_SLOT, dataBuffer) == PN532_OK) {
        Serial.print(">> Data in Slot 4: [ ");
        for (int i = 0; i < 16; i++) Serial.print((char)dataBuffer[i]);
        Serial.println(" ]");
      } else {
        Serial.println(">> [!] Read Failed.");
      }
      delay(2000);
    }
    else if (command == 'w' || command == 'W') {
      Serial.println("\n>> WRITE MODE: Place tag on sensor...");
      while (scanPN532Tag() != PN532_OK) { delay(100); }
      if (writePN532TagMemory(TARGET_SLOT, globalData) == PN532_OK) {
        Serial.println(">> [SUCCESS] Data burned to tag.");
      } else {
        Serial.println(">> [!] Write Failed.");
      }
      delay(2000);
    }
  }
}
```

💡 **Provoje vetë:** Programin e plotë **PN532_ReadWriteTag** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __Dialekti i Gabuar (Çelësat DIP):__ Nëse kodi ndalet te `initPN532()`, **MCU** nuk e sheh fizikisht sensorin.
  - __Zgjidhja:__ Kontrolloni çelësat e vegjël në modul. Duhet të jenë në **I²C** (`1: ON`, `2: OFF`).
- __Trailer-at MIFARE & Mbivendosja NTAG:__ Mos shkruani kurrë në slotet MIFARE `0, 3, 7, 11, 15, ...` (fjalëkalime/UID) ose faqet NTAG `0–3`; në NTAG lëvizni gjithmonë me hap `4` (`4, 8, 12, ...`).
- __Skano Paraprakisht & Mbaje Palëvizur:__ Prisni gjithmonë `scanPN532Tag() == PN532_OK` para leximit ose shkrimit dhe mbajeni etiketën qetë mbi antenën e bakrit.

## Lab Tasks

1. **Inspektuesi i UID-së:** Skanoni një etiketë me `scanPN532Tag()` dhe printoni tipin (`getPN532TagType()`) si dhe UID-në hex (`getPN532UidLength()` / `getPN532Uid()`).
2. **Lexo & Shkruaj Slotin 4:** Ekzekutoni `PN532_ReadWriteTag` për të shkruar një tekst 16-karakterësh në Slotin `4` dhe verifikoni leximin pas rinisjes.
3. **Kontroll Aksesi me UID:** Krahasoni UID-në e skanuar me një vektor të autorizuar për të ndezur LED-in dhe për të lëshuar tonin e pranimit ose refuzimit.
