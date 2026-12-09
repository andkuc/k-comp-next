---
slug: neo6m_gps
driverId: neo6m_gps
componentId: gy-neo6m
icon: "🛰️"
locale: sq
title: "Moduli GPS NEO-6M"
runningHeader: "K-Comp V2 – Moduli GPS NEO-6M dhe kcomp_neo6m_gps.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme & Zgjidhje"
electrical: "Furnizim 3.3V deri 5V, UART serial (9600 baud, NMEA 0183), antenë qeramike"
flowDir: in
flow:
  - "Satelitët"
  - "Antena Qeramike"
  - "Çipi GPS (NEO-6M)"
  - "Të dhëna Seriale (NMEA)"
  - "MCU"
flowNote: "Vulat kohore të satelitëve llogariten nga NEO-6M dhe transmetohen pandërprerë si fjali NMEA në 9600 baud."
hardwarePitfalls:
  - id: gps-hw-cold-start
    severity: warning
    category: physics
    text: "Nisja e ftohtë zgjat 1 deri në 5 minuta dhe kërkon pamje të lirë të qiellit (vendosni antenën qeramike pranë dritares ose jashtë)."
  - id: gps-hw-uart-crossover
    severity: warning
    category: wiring
    text: "Lidhni UART kryq: GPS TX me MCU RX (p.sh. D6) dhe GPS RX me MCU TX (p.sh. D7)."
ideas:
  - "Shpejtësimatës & matës distance për biçikletë"
  - "Busull për gjueti thesari / geocaching"
  - "Orë dixhitale me kohë satelitore"
---

## Hardware & Physics

### 🛰️ Çfarë është?

**Moduli GPS NEO-6M** është një marrës GPS që kap sinjale radio nga satelitët në orbitën e Tokës. Ai ju jep __Pozicionin__ e saktë (Gjerësi/Gjatësi gjeografike), __Lartësinë__, __Shpejtësinë__ dhe __Orën__.

### ⚡ Shpjegimi Elektrik

Moduli përmban një antenë të vogël qeramike dhe një marrës radio me ndjeshmëri të lartë.

- __Triangulimi:__ Dëgjon vulat kohore të dërguara nga satelitët. Duke llogaritur sa kohë u desh sinjalit të mbërrijë te antena (time of flight) nga të paktën 3 satelitë, ai llogarit pozicionin tuaj.
- __Komunikimi:__ Dërgon të dhëna te mikrokontrolluesi përmes **Komunikimit Serial**. Ai „flet“ një gjuhë të quajtur **NMEA**, të cilën biblioteka e përkthen në numra.

### Fakte Kryesore Harduerike

- **Pini RX:** MCU merr të dhëna p.sh. në Pinin Dixhital `D6` (lidhur me GPS `TX`).
- **Pini TX:** MCU dërgon komanda p.sh. në Pinin Dixhital `D7` (lidhur me GPS `RX`).
- **Baud-Rate:** `9600` (parazgjedhur).
- **Tensioni:** Funksionon nga `3.3V` deri `5V`.
- **Rrjedha e Sinjalit:** Satelitët ➔ Antena ➔ Çipi GPS ➔ Të dhëna Seriale ➔ **MCU**.

## Driver & API

### 📚 `kcomp_neo6m_gps.h`

Analizimi i tekstit të papërpunuar nga një pajisje GPS është i vështirë. Kjo bibliotekë merret me leximin, analizimin dhe matematikën.

**Përdorimi:** `#include <kcomp_neo6m_gps.h>`

### 📦 Struktura e të Dhënave

Ndryshe nga sensorët që japin një numër të vetëm (si `int`), GPS-i ju jep një `struct` (paketë variablash). Kur thirrni `getGPSData()`, merrni paketën `GPSData` me këto fusha:

| Fusha | Tipi | Përshkrimi |
| :--- | :--- | :--- |
| `valid` | `bool` | `true` nëse GPS-i ka „fix“ (lidhje me satelitët). |
| `latitude` | `double` | Pozicioni juaj V/J (p.sh., `48.2082`). |
| `longitude` | `double` | Pozicioni juaj L/P (p.sh., `16.3738`). |
| `speedKmh` | `float` | Shpejtësia aktuale në `km/h`. |
| `altitude` | `float` | Lartësia aktuale në `m`. |
| `year`, `month`, `day` | `uint16_t` / `uint8_t` | Data aktuale (e përshtatur automatikisht me zonën kohore). |
| `hour`, `minute`, `second` | `uint8_t` | Ora aktuale (e përshtatur automatikisht me zonën kohore). |
| `satellites`, `hdop` | `uint8_t` / `float` | Numri i satelitëve të dukshëm dhe faktori i saktësisë horizontale. |

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool initGPS(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 9600UL)` | **Setup:** Nis modulin dhe verifikon një fjali NMEA me checksum të vlefshëm (funksionon edhe brenda!).<br />▪ `rxPin` / `txPin`: Pinet UART (zakonisht `6` dhe `7`).<br />▪ `baudRate`: Shpejtësia (zakonisht `9600`).<br />▪ Kthen `true` me sukses. |
| `bool updateGPS()` | **Punëtori:** Lexon të dhënat hyrëse nga porta seriale.<br />▪ **E rëndësishme:** Duhet thirrur vazhdimisht në `loop()` që të dhënat të mbeten të freskëta. |
| `GPSData getGPSData()` | **Lexo:** Kthen strukturën `GPSData` të përshkruar më sipër. |
| `void setGPSTimezoneOffset(int8_t hours)` | **Konfig:** Vendos zhvendosjen e zonës kohore (p.sh., `1` për Evropën Qendrore). Thirreni *pas* `initGPS()`. |
| `void setGPSDST(bool enabled)` | **Konfig:** Vendosni `true` nëse është aktivizuar ora verore. |
| `void setGPSAutoTimezone(bool enable)` | **Konfig:** Aktivizon vlerësimin automatik të zonës kohore nga gjatësia gjeografike. |
| `double getGPSDistanceMeters(double lat1, double lon1, double lat2, double lon2)` | **Matematikë:** Llogarit distancën në metra midis dy koordinatave (`lat1`/`lon1` dhe `lat2`/`lon2`). |
| `double getGPSCourseDeg(double lat1, double lon1, double lat2, double lon2)` | **Matematikë:** Llogarit këndin e drejtimit në gradë (`0–360°`) nga pika 1 te pika 2. |
| `GPSCardinal getGPSCardinal(double courseDeg)` | **Matematikë:** Kthen një kënd (`0–360`) në drejtim busulle (p.sh., `CARDINAL_N`, `CARDINAL_SW`). |

### 📝 Program Shembull

Ky program shfaq vendndodhjen tuaj.

```c
#include <kcomp_neo6m_gps.h>

void setup() {
  Serial.begin(115200);
  if (!initGPS(6, 7, 9600)) { // 1. Inicializo GPS ne Pinet 6 (RX) dhe 7 (TX)
                              // GPS RX lidhet me Pinin D7 te K-Comp
                              // GPS TX lidhet me Pinin D6 te K-Comp
    Serial.println("GPS Error: Check wiring!");
    while (1);
  }
  setGPSTimezoneOffset(1);    // 2. Konfiguro Zonen Kohore (p.sh. UTC+1)
  setGPSDST(false);           // Vendos true ne vere
  Serial.println("Waiting for Satellite Fix (Go Outside!)...");
}

void loop() {
  // --- Hapi 1: Mbaje GPS-in te "ushqyer" ---
  // Duam te printojme cdo 1 sekonde, por nuk mund te fleme!
  // Presim 1000ms duke thirrur vazhdimisht updateGPS().
  unsigned long start = millis();
  while (millis() - start < 1000) {
    updateGPS();
  }

  // --- Hapi 2: Lexo te dhenat ---
  GPSData gps = getGPSData();
  if (gps.valid) {
    // Printo pozicionin
    Serial.print("Lat: "); Serial.print(gps.latitude, 6);
    Serial.print(" | Lon: "); Serial.println(gps.longitude, 6);
  } else {
    Serial.print("Searching... Satellites visible: ");
    Serial.println(gps.satellites);
  }
}
```

💡 **Provoje vetë:** Programin e plotë **NEO6MGPS_ReadPositionAndTime** e gjen në dosjen e shembujve K-Comp!

## Pitfalls

- __„Nisja e Ftohtë“ (Durim!):__ Pas ndezjes moduli mund të kërkojë `1` deri në `5` minuta për të kapur fiksimin e parë (`gps.valid == true`).
  - __Zgjidhja:__ Afrohuni te një dritare ose dilni jashtë! Sinjalet GPS nuk depërtojnë mirë nëpër ndërtesa.
- __Kodi Bllokues e Ndalon GPS-in:__ GPS-i dërgon të dhëna pandërprerë në `9600` baud. Nëse kodi ndalon (p.sh., me `delay(2000)`), buferi 64-bajtësh mbushet për `~66 ms` dhe humbni të dhëna.
  - __Zgjidhja:__ Mos përdorni kurrë `delay()` në `loop()`. Thirrni vazhdimisht `updateGPS()` brenda një laku `millis()`, si në shembull.
- __Konfiguroni Zonën Kohore Pas `initGPS()`:__ `initGPS()` rivendos zonën kohore dhe DST në `0`/`false`, prandaj thirrni `setGPSTimezoneOffset()` dhe `setGPSDST()` gjithmonë më pas.

## Lab Tasks

1. **Testi NMEA Brenda & Fix Jashtë:** Ekzekutoni `NEO6MGPS_ReadPositionAndTime`, verifikoni që `initGPS()` kalon brenda, pastaj merrni fiksim pranë dritares ose jashtë.
2. **Ora Lokale:** Konfiguroni `setGPSTimezoneOffset(1)` dhe `setGPSDST()` dhe printoni orën lokale (`HH:MM:SS`) dhe datën.
3. **Busulla e Destinacionit:** Llogaritni distancën dhe drejtimin drejt një destinacioni me `getGPSDistanceMeters()`, `getGPSCourseDeg()` dhe `getGPSCardinal()`.
