---
slug: joystick
driverId: joystick
componentId: onboard_joystick
icon: "🕹️"
locale: sq
title: "Joystick Analog 2-Boshtor (KY-023)"
runningHeader: "K-Comp V2 – Joystick dhe kcomp_joystick.h"
pitfallsHeading: "⚠️ Gabim i Zakonshëm: „Zona e Vdekur“ (Deadzone)"
electrical: "Dy potenciometra analogë në kënd 90° (X në A2, Y në A1, 0–5V, ADC 10-bit me qendër 512)"
flowDir: in
flow:
  - "Lëvizja e Levës"
  - "2x Potenciometra"
  - "Tension (0-5V)"
  - "ADC"
  - "MCU"
flowNote: "Dy potenciometra në kënd 90° e shndërrojnë lëvizjen e levës në tension analog 0–5 V që lexohet nga ADC 10-bitësh i MCU."
hardwarePitfalls:
  - id: joystick-hw-deadzone
    severity: tip
    category: physics
    text: "Sustat mekanike rrallë ndalen saktësisht në 512; zona e vdekur ±50 shmang lëvizjet e padëshiruara."
  - id: joystick-hw-axes-only
    severity: warning
    category: wiring
    text: "Në K-Comp V2 janë lidhur vetëm boshtet analoge X (A2) dhe Y (A1); përdorni START (D3) ose SELECT (D4) për klikime."
ideas:
  - "Telekomandë roboti"
  - "Drejtim servoje majtas/lart"
  - "Navigim në menunë OLED"
---

## Hardware & Physics

### 🕹️ Çfarë është?

**Joystick-u** (Modeli **KY-023**) është pajisja juaj kryesore hyrëse për lëvizje. Në K-Comp mund ta përdorni për të kontrolluar një karakter në lojë, për të drejtuar një robot ose për të naviguar në menu.

### ⚡ Shpjegimi Elektrik

Brenda joystick-ut ndodhen **dy potenciometra** (rezistorë të ndryshueshëm) në kënd `90°` me njëri-tjetrin.

- Njëri mat lëvizjen **Majtas/Djathtas** (boshti X).
- Tjetri mat lëvizjen **Lart/Poshtë** (boshti Y).
- Ndërsa lëvizni levën, rrëshqitësit e brendshëm ndryshojnë rezistencën dhe tensionin dalës midis `0V` dhe `5V`. **MCU** lexon këtë tension dhe e shndërron në numër.

### Fakte Kryesore Harduerike:

- **Lidhja (Boshti Y):** Lidhur me **Pinin Analog `A1`**.
- **Lidhja (Boshti X):** Lidhur me **Pinin Analog `A2`**.
- **Rrjedha e Sinjalit:** **Lëvizje ➔ Ndryshim Rezistence ➔ Ndryshim Tensioni (`0-5V`) ➔ ADC ➔ Numër Dixhital (MCU)**

### 📉 Si Punojnë Koordinatat: Sistemi i „Qendërzuar“

Hyrjet standarde analoge lexojnë nga `0` në `1023`. Megjithatë, **biblioteka K-Comp** bën automatikisht llogaritjen që **pozicioni qendror të jetë `0`**.

| Pozicioni i Levës | Vlera e Papërpunuar | Vlera e Bibliotekës K-Comp |
| :--- | :--- | :--- |
| Majtas / Poshtë | `0` | `-512` |
| Qendër | `~512` | `0` |
| Djathtas / Lart | `1023` | `+511` |

- **Numrat Negativë:** majtas ose poshtë.
- **Numrat Pozitivë:** djathtas ose lart.
- **Zero:** qendra (pozicioni i qetësisë).

## Driver & API

### 📚 `kcomp_joystick.h`

Kjo bibliotekë përpunon të dhënat e papërpunuara për ju dhe llogarit automatikisht **Drejtimin** (p.sh., `JOYSTICK_UP_LEFT`) dhe **Intensitetin** (`0–100%`). **Përdorimi:** `#include <kcomp_joystick.h>`.

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initJoystick()` | **Setup:** Inicializon joystick-un (pinet `A1` dhe `A2` si hyrje). Thirret një herë në **`setup()`**. |
| `uint16_t getJoystickXRaw()` | **ADC i Papërpunuar:** Kthen leximin 10-bitësh të boshtit X (`0` deri `1023`). |
| `int16_t getJoystickXValue()` | **Boshti X:** Pozicioni horizontal i qendërzuar (`-512` majtas deri `+511` djathtas). |
| `uint16_t getJoystickYRaw()` | **ADC i Papërpunuar:** Kthen leximin 10-bitësh të boshtit Y (`0` deri `1023`). |
| `int16_t getJoystickYValue()` | **Boshti Y:** Pozicioni vertikal i qendërzuar (`-512` poshtë deri `+511` lart). |
| `JoystickDirection getJoystickDirection()` | **Drejtimi:** Kthen vetëm vlerën enum `JoystickDirection` (me zonë të vdekur `±50`). |
| `JoystickState getJoystickState()` | **Gjithçka-në-Një:** Lexon X dhe Y një herë dhe kthen strukturën `JoystickState` me `.direction` dhe `.intensity` (`0..100%`). |

### 🧭 Drejtimet e Joystick-ut (Gjendjet)

Kur lexoni `state.direction`, ai ka gjithmonë **një** nga këto 9 vlera:

`JOYSTICK_CENTER`, `JOYSTICK_UP`, `JOYSTICK_DOWN`, `JOYSTICK_LEFT`, `JOYSTICK_RIGHT`, `JOYSTICK_UP_LEFT`, `JOYSTICK_UP_RIGHT`, `JOYSTICK_DOWN_LEFT`, `JOYSTICK_DOWN_RIGHT`.

```c
if (state.direction == JOYSTICK_UP_RIGHT) {
  // Leviz karakterin diagonalisht
}
```

### 📝 Program Shembull

Ky program shfaq drejtimin dhe intensitetin në Serial Monitor.

```c
#include <kcomp_joystick.h>

void setup() {
  Serial.begin(115200);
  initJoystick(); // Inicializo harduerin
  Serial.println("Joystick Ready!");
}

void loop() {
  // Merr gjendjen e llogaritur (Drejtimi + Intensiteti)
  JoystickState state = getJoystickState();

  // Shfaq Intensitetin (0% deri 100%)
  Serial.print("Speed: ");
  Serial.print(state.intensity);
  Serial.print("%");

  // Kontrollo drejtime specifike
  if (state.direction == JOYSTICK_UP) {
    Serial.println(" -> Moving UP");
  } else if (state.direction == JOYSTICK_CENTER) {
    Serial.println(" -> Stopped");
  } else {
    Serial.println();
  }

  delay(200);
}
```

💡 **Provoje vetë:** Shembullin e plotë **Joystick_DirectionAndIntensity** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

Joystick-ët mekanikë nuk janë kurrë perfektë; kur i lëshoni, mund të mos ndalen saktësisht në `0` (mund të jenë `2` ose `-5`).

- **Zona e Vdekur e Integruar (`±50`):** `getJoystickDirection()` dhe `getJoystickState()` injorojnë automatikisht çdo lëvizje më të vogël se `50`, ndërsa `getJoystickXValue()` / `getJoystickYValue()` kthejnë vlerën e pafiltruar.
- **Një Lexim me `getJoystickState()`:** Preferoni `getJoystickState()` kur ju duhen drejtimi dhe intensiteti së bashku që të vijnë nga i njëjti lexim ADC.
- **Pauzë për Menutë:** Leximi i drejtpërdrejtë në një `loop()` të shpejtë lëviz kursorin qindra herë në sekondë — shtoni një pauzë me `millis()` për lëvizje hap pas hapi.

## Lab Tasks

1. **Busulla 8-Kahëshe:** Shfaqni të gjitha 9 emrat e `JoystickDirection` dhe `.intensity` qartë në Serial (`115200` baud).
2. **Dimmer Proporcional:** Kontrolloni ndriçimin e LED-it të kuq (`setLed()`) proporcionalisht me `getJoystickState().intensity`.
3. **Shënjestër në OLED:** Hartoni `getJoystickXValue()` dhe `getJoystickYValue()` në `(0..127, 0..63)` për të lëvizur një pikë në ekranin OLED.
