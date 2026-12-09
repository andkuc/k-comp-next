---
slug: button_select
driverId: button_select
componentId: onboard_select
icon: "🔘"
locale: sq
title: "Butonat Select & Start"
runningHeader: "K-Comp V2 – Butonat dhe kcomp_button_select.h / kcomp_button_start.h"
pitfallsHeading: "⚠️ Gabim i Zakonshëm: „Dridhja“ (Bouncing)"
electrical: "Buton taktil Aktiv-HIGH me pull-down 10kΩ & rezistor seri 220Ω (D4, DIP S1-5 ON)"
flowDir: in
flow:
  - "5V"
  - "Çelësi"
  - "10kΩ Pull-down & 220Ω"
  - "MCU"
flowNote: "Rezistori i jashtëm pull-down 10 kΩ mban hyrjen në 0 V (LOW) në qetësi; shtypja lidh +5 V (HIGH)."
hardwarePitfalls:
  - id: button-select-hw-bounce
    severity: warning
    category: physics
    text: "Kur shtypet butoni, kontaktet dridhen — një shtypje e vetme mund të duket si 10 klikime pa debounce."
  - id: button-select-hw-pulldown
    severity: critical
    category: wiring
    text: "Rezistori i jashtëm pull-down 10 kΩ e mban hyrjen Aktiv-HIGH saktësisht në 0 V (LOW) kur lëshohet."
ideas:
  - "Zgjedhës modaliteti"
  - "Lojë reagimi"
  - "Ndalim emergjence"
---

## Hardware & Physics

### 🔘 Çfarë janë?

Butonat **SELECT (`S3_B`)** dhe **START (`S2_B`)** janë çelësa të thjeshtë taktilë. Ata janë __Hyrje Dixhitale__.

[(Shënim: Këta dy butona punojnë plotësisht njësoj. Këtu fokusohemi te **Butoni Select**, por gjithçka vlen edhe për **Butonin Start** – thjesht zëvendësoni fjalën 'select' me 'start' në kod!)]{.note-accent}

### ⚡ Shpjegimi Elektrik

Butonat duken të thjeshtë, por elektrikisht kanë nevojë për stabilizim. Në K-Comp janë lidhur si **`Active HIGH`** (me pull-down `10kΩ` dhe rezistor seri `220Ω`).

1. **Qetësi (i pashtypur):** Butoni është i hapur. **MCU** lexon **`0V` (`LOW`)**.
2. **I shtypur:** Çelësi mbyllet. **MCU** lexon **`5V` (`HIGH`)**.

### Fakte Kryesore Harduerike:

- **Lidhja Select:** Lidhur me **Pinin Dixhital `D4`** (kërkon **çelësin DIP `S1-5` = ON**).
- **Rrjedha e Sinjalit:** **5V ➔ Çelësi ➔ 10kΩ Pull-down & 220Ω ➔ MCU**

## Driver & API

### 📚 `kcomp_button_select.h` [(për butonin Start përdorni `kcomp_button_start.h`)]{.note-accent}

#### Metoda A: „Polling“ (Kontrolli i Thjeshtë)

Kjo është mënyra më e lehtë. Thjesht pyesni K-Comp: *'A është i shtypur butoni tani?'*

- **Më e mira për:** Kontrollin nëse butoni mbahet shtypur (si pedali i gazit).
- **Ana e dobët:** Mund të humbasë klikime të shpejta ose ta numërojë një shtypje shumë herë (bouncing).

#### Metoda B: „Event-Driven“ (Menaxheri i Avancuar)

Në vend që të kontrolloni vazhdimisht, thoni: __*'Ja një funksion. Ekzekutoje VETËM kur zbulon një klik.'*__

- **Më e mira për:** Navigim në menu, gjuajtje ose ndërrues.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initButtonSelect()` | **Setup:** Konfiguron Pinin `D4`. Thirrni një herë në **`setup()`**. |
| `bool isButtonSelectPressed()` | **Metoda Polling:** Kthen `true` nëse butoni mbahet shtypur, përndryshe `false`. |
| `void updateButtonSelect()` | **Menaxheri:** Kontrollon harduerin, filtron zhurmën (`25ms`) dhe aktivizon ngjarjet. **Duhet thirrur vazhdimisht në `loop()` (çdo `<= 20ms`) për Metodën B.** |
| `void attachButtonSelectClick(ButtonCallback callback)` | **Event Setup:** Regjistron `callback` për Klik të Vetëm. |
| `void attachButtonSelectDoubleClick(ButtonCallback callback)` | **Event Setup:** Regjistron `callback` për Klik të Dyfishtë (dritare `200ms`). |
| `void attachButtonSelectLongPressed(ButtonCallback callback)` | **Event Setup:** Regjistron `callback` kur butoni mbahet shtypur (`>= 600ms`). |
| `void attachButtonSelectLongReleased(ButtonCallback callback)` | **Event Setup:** Regjistron `callback` kur lëshohet shtypja e gjatë. |

### 🚀 Udhëzues Implementimi: Përdorimi i Ngjarjeve

Metoda B (Ngjarjet) kërkon 3 hapa. Pastaj kodi juaj reagon pa u bllokuar.

- __Hapi 1 (Përcakto Veprimin):__ Krijoni një funksion `void` me kodin që doni të ekzekutohet.
  ```c
  void myJumpAction() { Serial.println("JUMP!"); }
  ```
- __Hapi 2 (Lidh Veprimin):__ Në `setup()`, tregojini menaxherit funksionin tuaj.
  ```c
  void setup() {
    initButtonSelect();
    // Lidh funksionin "myJumpAction" me ngjarjen Click
    attachButtonSelectClick(myJumpAction);
  }
  ```
- __Hapi 3 (Mbaj Menaxherin Aktiv):__ Në `loop()`, mbajeni menaxherin aktiv. __Sigurohuni që `updateButtonSelect()` të thirret të paktën çdo `20ms` (pa `delay()` të gjata).__
  ```c
  void loop() { updateButtonSelect(); }
  ```

### 📝 Program Shembull

Ky program tregon qasjen me ngjarje për klikime të vetme.

```c
#include <kcomp_button_select.h>

// --- Hapi 1: Percakto Funksionet e Veprimit ---
void onSingleClick() { Serial.println("Action: Single Click!"); }

void setup() {
  Serial.begin(115200);
  initButtonSelect(); // Inicializo Harduerin (DIP S1-5 ne ON!)

  // --- Hapi 2: Lidh Funksionet me Ngjarjet ---
  // Shenim: Shkruani emrin e funksionit PA kllapa "()"!
  attachButtonSelectClick(onSingleClick);

  Serial.println("System Ready. Click the button!");
}

void loop() {
  // --- Hapi 3: Ekzekuto Menaxherin ---
  // Duhet ta thirrni shpesh (te pakten cdo 20ms)!
  updateButtonSelect();

  // Mund te kryeni pune tjeter ketu dhe butoni prape reagon.
  delay(10);
}
```

💡 **Provoje vetë:** Shembujt e plotë **ButtonSelect_Polling**, **ButtonSelect_EventCallbacks**, **ButtonStart_Polling** dhe **ButtonStart_EventCallbacks** gjenden në dosjen e shembujve K-Comp!

## Pitfalls

Kur shtypet butoni, kontaktet dridhen. Një shtypje mund t'i duket **MCU**-së si 10 klikime.

- **Metoda A (Polling)** sheh gjithë zhurmën — **Metoda B (Events)** e filtron („Debouncing“, `25ms`).
- **Çelësi DIP `S1-5` & `delay()`:** Sigurohuni që DIP `S1-5` është ON, shmangni `delay()` mbi `20ms` në `loop()` dhe shkruani emrat callback *pa* `()`.

## Lab Tasks

1. **Konsola e Gjesteve:** Lidhni Click, DoubleClick, LongPressed dhe LongReleased për SELECT dhe testoni secilën në Serial.
2. **Zgjedhësi i Menusë:** Kaloni artikujt `0..3` me klik, kthehuni pas me klik të dyfishtë dhe konfirmoni me shtypje të gjatë pa `delay()`.
3. **Kontroll me Dy Butona:** Kombinoni `kcomp_button_select.h` (D4, DIP `S1-5`) dhe `kcomp_button_start.h` (D3, DIP `S1-4`) në një cikël jobllokues.
