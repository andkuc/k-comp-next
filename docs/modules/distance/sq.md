---
slug: distance
driverId: distance
componentId: onboard_distance
icon: "📏"
locale: sq
title: "Sensori i Distancës (HC-SR04)"
runningHeader: "K-Comp V2 – Sensori i Distancës dhe kcomp_distance.h"
pitfallsHeading: "⚠️ Gabim i Zakonshëm: „Jehonat Fantazmë“ (Ghost Echoes)"
electrical: "Transmetues-marrës ultrasonik 5V Time-of-Flight (TRIG D11, ECHO D10, timeout 25 ms, rrezja 2–400 cm)"
flowDir: bi
flow:
  - "Objekti i Synuar"
  - "Vala Ultrasonike (40 kHz)"
  - "HC-SR04 (Trig / Echo)"
  - "MCU"
flowNote: "MCU dërgon një puls trigger 10 µs në D11 dhe mat kohëzgjatjen HIGH të jehonës në D10 (343 m/s vajtje-ardhje)."
hardwarePitfalls:
  - id: distance-hw-ghost-echo
    severity: warning
    category: physics
    text: "Tingulli mbetet në dhomë — prisni gjithmonë të paktën 50–60 ms midis matjeve që jehonat e vjetra të shuhen."
  - id: distance-hw-soft-angled
    severity: tip
    category: physics
    text: "Materialet e buta thithin ultratingullin dhe sipërfaqet e pjerrëta e pasqyrojnë jehonën larg marrësit."
ideas:
  - "Ndihmëse parkimi"
  - "Nivel uji në rezervuar"
  - "Robot që shmang pengesat"
---

## Hardware & Physics

### 📏 Çfarë është?

**Sensori Ultrasonik** (modeli **HC-SR04**) lëshon një puls tingulli tepër të lartë për veshin e njeriut (ultratingull) dhe dëgjon jehonën që kthehet.

### ⚡ Shpjegimi Elektrik

Sensori ka dy pjesë kryesore që duken si sy:

- **Transmetuesi (`Trig`):** Vepron si altoparlant dhe dërgon një shpërthim të shkurtër ultratingulli.
- **Marrësi (`Echo`):** Regjistron tingullin që kthehet mbrapsht.
- **Si matet distanca:** K-Comp mat **Kohën e Fluturimit (Time of Flight)** — sa kohë i duhet tingullit të shkojë te objekti dhe të kthehet. Meqë shpejtësia e zërit në ajër është rreth `343 m/s`, llogarisim: **Distanca = (Koha × Shpejtësia e Zërit) / 2**.

### Fakte Kryesore Harduerike:

- **Pini Trigger:** Lidhur me **Pinin Dixhital `D11`**.
- **Pini Echo:** Lidhur me **Pinin Dixhital `D10`**.
- **Rrezja:** Punon më së miri midis **`2 cm`** dhe **`400 cm`** (`20 mm` deri në `4000 mm`).
- **Rrjedha e Sinjalit:** **MCU ➔ Sensori dërgon tingull ➔ Tingulli godet objektin ➔ Jehona kthehet ➔ Sensori sinjalizon MCU**

## Driver & API

### 📚 `kcomp_distance.h`

Menaxhimi manual i kohës në mikrosekonda është i vështirë, prandaj përdorim bibliotekën që bën llogaritjet për ne.

**Përdorimi:** `#include <kcomp_distance.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `void initDistanceSensor()` | **Setup:** Konfiguron pinin Trigger (`D11`) si Dalje dhe pinin Echo (`D10`) si Hyrje. Thirret një herë në **`setup()`**. |
| `int16_t getDistanceMM()` | **Matja:** Dërgon një puls `10 µs`, pret deri në `25 ms` për jehonën dhe llogarit distancën.<br />▪ **Kthen:** Distancën deri te objekti në milimetra (`mm`), ose `-1` nëse nuk ka jehonë në kohë. |

### 📝 Program Shembull

Ky program mat distancën dhe e shfaq në Serial Monitor në milimetra.

```c
#include <kcomp_distance.h> // 1. Perfshi biblioteken

void setup() {
  Serial.begin(115200);
  initDistanceSensor();   // 2. Inicializo harduerin e sensorit
  Serial.println("Sensor Ready!");
}

void loop() {
  // 3. Merr distancen ne milimetra (-1 jashte rrezes)
  int16_t distMM = getDistanceMM();

  // 4. Shfaq rezultatin
  if (distMM >= 0) {
    Serial.print("Object is ");
    Serial.print(distMM);
    Serial.println(" mm away.");
  } else {
    Serial.println("Out of range (no echo).");
  }

  // 5. Prit pak (e rendesishme qe valet zanore te shuhen!)
  delay(500);
}
```

💡 **Provoje vetë:** Shembullin e plotë **Distance_MeasureMM** e gjeni në dosjen e shembujve K-Comp!

## Pitfalls

Sensorët ultrasonikë nuk janë perfektë.

- **Objekte të Buta:** Pëlhura ose sfungjeri mund ta thithin tingullin duke mos kthyer jehonë (`-1`).
- **Sipërfaqe të Pjerrëta:** Nëse objekti është në kënd të pjerrët, tingulli mund të pasqyrohet *larg* sensorit në vend që të kthehet.
- **Pauzat:** Tingulli është i ngadaltë! Nëse matni 1000 herë në sekondë, jehonat e vjetra ngatërrojnë matjen e re. Prisni gjithmonë të paktën `50–60 ms` midis matjeve.
- **Timeout (`-1`) & Bllokimi:** `getDistanceMM()` pret deri në `25 ms` dhe kthen `-1` kur nuk ka objekt në rreze — kontrolloni gjithmonë `distMM >= 0`!

## Lab Tasks

1. **Kalibrimi me Vizore:** Vendosni një fletore të sheshtë në `100 mm`, `250 mm` dhe `500 mm` dhe krahasoni `getDistanceMM()` me një vizore të vërtetë.
2. **Sensor Parkimi:** Kombinoni `kcomp_distance.h` me `kcomp_buzzer.h` që sinjalet të shpejtohen kur objekti afrohet nën `300 mm` (duke injoruar `-1`).
3. **Testi i Materialeve:** Krahasoni leximet ndaj kartonit, një libri të pjerrët (`45°`) dhe një xhakete për të vëzhguar thithjen dhe devijimin.
