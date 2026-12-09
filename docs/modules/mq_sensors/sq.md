---
slug: mq_sensors
driverId: mq_sensors
componentId: mq2
componentIds:
  - mq2
  - mq3
  - mq7
  - mq135
icon: "💨"
locale: sq
title: "Sensorët e Gazit & Cilësisë së Ajrit (MQ-2, MQ-3, MQ-135)"
runningHeader: "K-Comp V2 – Sensorët e Gazit & Cilësisë së Ajrit MQ-2, MQ-3, MQ-135 dhe kcomp_mq_sensors.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "5V (~800 mW ngrohës për sensor), Pin Analog (p.sh. A3), deri në 4 kanale"
flowDir: in
flow:
  - "Ajri i Ndotur"
  - "Shtresa Kimike"
  - "Rënia e Rezistencës"
  - "ADC"
  - "MCU"
flowNote: "Shtresa e ngrohur e dioksidit të kallajit ul rezistencën kur janë të pranishme gazrat e synuar."
hardwarePitfalls:
  - id: mq-hw-heater-warmup
    severity: critical
    category: physics
    text: "Ngrohësi i brendshëm 5V arrin deri në 200 °C dhe kërkon të paktën 20 minuta për t'u stabilizuar."
  - id: mq-hw-power-draw
    severity: warning
    category: power
    text: "Çdo sensor MQ tërheq ~800 mW (~160 mA në 5V) për ngrohje; furnizoni mjaftueshëm kur përdorni disa sensorë."
  - id: mq-hw-fresh-air-zero
    severity: warning
    category: api
    text: "Kalibrimi në ajër të ndotur e vendos 'ajrin e keq' si 0% — kalibroni gjithmonë në ajër të pastër jashtë."
ideasByComponent:
  mq2:
    - "Demo e alarmit të rrjedhjes së gazit"
    - "Detektor tymi me sinjalizues & LED të kuq"
    - "Grafik me shtylla i nivelit të gazit në OLED"
  mq3:
    - "Testues i avujve të dezinfektuesit"
    - "Demo e mini-alkooltestit në OLED"
    - "Monitor i ajrosjes së laboratorit"
  mq7:
    - "Panel paralajmërues i cilësisë së ajrit"
    - "Monitor mjedisor me shumë sensorë"
    - "Alarm pragu me sinjalizues"
  mq135:
    - "Sinjal „Hap dritaren!“ në klasë"
    - "Semafor i cilësisë së ajrit në OLED"
    - "Detektor parfumi / deodoranti"
---

## Hardware & Physics

### 💨 Çfarë janë?

**Seria MQ** janë sensorë kimikë të krijuar për të zbuluar __lloje specifike gazrash__ dhe ndotjen e ajrit. Të gjithë ndajnë të njëjtin dizajn harduerik dhe janë grupuar në një bibliotekë të unifikuar (që mbështet deri në 4 sensorë njëkohësisht, duke përfshirë MQ-2, MQ-3, MQ-7 dhe MQ-135).

- __MQ-2 (Tym & Gazra të Djegshëm):__ Zbulon tym, butan dhe propan. Ndërtoni një alarm.
- __MQ-3 (Avull Alkooli):__ Zbulon etanolin dhe avujt e alkoolit. Ndërtoni një „alkooltestues“.
- __MQ-135 (Cilësia e Ajrit):__ Zbulon përbërje organike avulluese (VOC) dhe ajër të ndenjur. I përgjigjet pyetjes së thjeshtë: *„A është ajri i pastër, apo duhet të hapim një dritare?“*

### ⚡ Shpjegimi Elektrik

Brenda kapakut metalik të një sensori MQ ndodhet një element i vogël ngrohës dhe një shtresë kimike. Kur gazrat e synuar godasin shtresën e nxehtë, rezistenca elektrike e sensorit bie.

__Këta sensorë duhet të NGROHEN mirë për të punuar siç duhet.__ Kur i lidhni për herë të parë, leximet do të luhaten derisa ngrohësi të arrijë temperaturën e punës (deri në `200°C`).

### Fakte Kryesore Harduerike

- **Lidhja:** Pin Analog (p.sh. `A3`; deri në 4 kanale analoge të pavarura).
- **Tensioni:** `5V` (konsumon fuqi të konsiderueshme `~800mW` për ngrohje)
- **Rrjedha e Sinjalit:** Ajri i Ndotur ➔ Shtresa Kimike ➔ Rënia e Rezistencës ➔ ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_mq_sensors.h`

Kjo bibliotekë kryen matematikën e nevojshme për të lexuar këta sensorë dhe i kthen të dhënat në një __Pikëzim Intensiteti universal 0 deri 100%__.

**Përdorimi:** `#include <kcomp_mq_sensors.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initMQSensor(uint8_t pin, uint8_t sensorType)` | **Setup:** Përgatit pinin dhe ngarkon matematikën për sensorin (deri në 4 kanale).<br />▪ `pin`: Pini analog ku është lidhur sensori (p.sh. `A3`).<br />▪ `sensorType`: Përdorni `MQ_SENSOR_MQ2`, `MQ_SENSOR_MQ3`, `MQ_SENSOR_MQ7` ose `MQ_SENSOR_MQ135`. |
| `void setMQSensorRatio(uint8_t pin, float customRatio)` | **Rregullim Opsional:** Ndryshon sa lehtë reagon sensori (thirreni para kalibrimit).<br />▪ `pin`: Pini analog ku është lidhur sensori (p.sh. `A3`).<br />▪ `customRatio`: Një numër i ulët (p.sh. `2.0`) do të thotë ndjeshmëri e lartë; një numër i lartë (p.sh. `10.0`) ndjeshmëri e ulët (kufizuar `>= 1.01`). |
| `void calibrateMQSensor(uint8_t pin)` | **Kalibrimi:** Mesataron 50 lexime (`~500ms`) për të përcaktuar bazën `0%`.<br />⚠️ *Duhet të kryhet në ajër të pastër e të freskët!*<br />▪ `pin`: Pini analog ku është lidhur sensori (p.sh. `A3`). |
| `uint8_t getMQSensorScore(uint8_t pin)` | **Lexo të Dhënat:** Kthen një përqindje nga `0%` (plotësisht i pastër) në `100%` (shumë i ngopur). |
| `uint8_t getMQSensorStatus(uint8_t pin)` | **Statusi:** Kthen një kategori të thjeshtë ideale për LED-e paralajmëruese:<br />▪ `MQ_STATUS_CLEAN` (`0–32%`)<br />▪ `MQ_STATUS_MODERATE` (`33–65%`)<br />▪ `MQ_STATUS_HIGH` (`66–100%`) |

### 📝 Program Shembull

Ky program universal inicializon sensorin, pret shtypjen e butonit për ta kalibruar në ajër të freskët dhe printon pikëzimin 0-100% në Serial Monitor.

```c
#include <kcomp_mq_sensors.h>
#include <kcomp_button_start.h>

// Zgjidhni llojin e sensorit ketu: MQ_SENSOR_MQ2, MQ_SENSOR_MQ3 ose MQ_SENSOR_MQ135
const uint8_t ACTIVE_SENSOR = MQ_SENSOR_MQ135;
#define MQ_PIN A3

void onStartClicked() {
    Serial.println("\n[!] CALIBRATION STARTED...");
    calibrateMQSensor(MQ_PIN);
    Serial.println("    Baseline Reset to 0% (Fresh Air).");
}

void setup() {
    Serial.begin(115200);
    initMQSensor(MQ_PIN, ACTIVE_SENSOR);
    initButtonStart();

    // Opsionale: Bejeni sensorin me te ndjeshem
    // setMQSensorRatio(MQ_PIN, 2.5);

    // Nis procesin e kalibrimit kur klikohet butoni START
    attachButtonStartClick(onStartClicked);
    Serial.println("Press the START button in FRESH AIR to calibrate!");
}

void loop() {
    updateButtonStart();

    // Printo cdo sekonde
    static unsigned long lastPrint = 0;
    if (millis() - lastPrint > 1000) {
        lastPrint = millis();

        uint8_t score = getMQSensorScore(MQ_PIN);
        uint8_t status = getMQSensorStatus(MQ_PIN);

        Serial.print("Intensity Score: ");
        Serial.print(score);
        Serial.print("%  |  Status: ");

        if (status == MQ_STATUS_CLEAN) Serial.println("CLEAN");
        if (status == MQ_STATUS_MODERATE) Serial.println("MODERATE");
        if (status == MQ_STATUS_HIGH) Serial.println("HIGH WARNING");
    }
}
```

💡 **Provoje vetë:** Programin e plotë **MQSensor_GasLevelMonitor** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- **„Numrat luhaten pa rregull!“**
  - **Shkaku:** Ngrohësi ka nevojë për kohë për t'u stabilizuar.
  - **Zgjidhja:** Lëreni sensorin të ndezur për të paktën **20 minuta** para se t'u besoni të dhënave.
- **„Thotë që ajri është perfekt (0%) edhe kur qartazi nuk është!“**
  - **Shkaku:** Ndoshta sensori u kalibrua në ajër të ndotur, duke e bërë „ajrin e keq“ pikën e re „zero“.
  - **Zgjidhja:** Nxirreni pllakën jashtë dhe kalibroni sensorin në ajër të freskët (kujtoni se `calibrateMQSensor()` ndalon për `~500ms` për të mesataruar 50 lexime).
- **Fuqia e Ngrohësit & Diapazoni 10-bitësh i ADC**
  - Çdo ngrohës MQ konsumon `~800mW` në `5V`, ndaj shmangni përdorimin e disa sensorëve MQ në një portë të dobët USB. Gjithashtu matematika e brendshme supozon ADC 10-bitësh (`0..1023`).

## Lab Tasks

1. **Baza e Ajrit të Freskët:** Lëreni sensorin MQ të ngrohet, shtypni START në ajër të pastër për `calibrateMQSensor(MQ_PIN)` dhe konfirmoni që `score` qetësohet pranë `0%`.
2. **Tregues Semafor:** Lidhni `MQ_STATUS_CLEAN`, `MQ_STATUS_MODERATE` dhe `MQ_STATUS_HIGH` me daljet e statusit jeshile, verdhë dhe kuqe.
3. **Rregullim i Ndjeshmërisë:** Thirrni `setMQSensorRatio(MQ_PIN, 2.5f)` para kalibrimit dhe krahasoni sa shpejt rritet pikëzimi pranë një burimi të sigurt arome (p.sh. avull dezinfektuesi).
