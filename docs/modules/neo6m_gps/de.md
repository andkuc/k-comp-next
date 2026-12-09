---
slug: neo6m_gps
driverId: neo6m_gps
componentId: gy-neo6m
icon: "🛰️"
locale: de
title: "NEO-6M GPS-Modul"
runningHeader: "K-Comp V2 – NEO-6M GPS-Modul und kcomp_neo6m_gps.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "3,3V bis 5V Versorgung, UART seriell (9600 Baud, NMEA 0183), Keramik-Patchantenne"
flowDir: in
flow:
  - "Satelliten"
  - "Keramikantenne"
  - "GPS-Chip (NEO-6M)"
  - "Serielle Daten (NMEA)"
  - "MCU"
flowNote: "Satelliten-Zeitstempel werden im NEO-6M ausgewertet und laufend als NMEA-Datensätze mit 9600 Baud übertragen."
hardwarePitfalls:
  - id: gps-hw-cold-start
    severity: warning
    category: physics
    text: "Ein Kaltstart dauert 1 bis 5 Minuten und benötigt freie Sicht zum Himmel (Keramikantenne ans Fenster oder ins Freie legen)."
  - id: gps-hw-uart-crossover
    severity: warning
    category: wiring
    text: "UART-Leitungen über Kreuz verbinden: GPS TX an MCU RX (z. B. D6) und GPS RX an MCU TX (z. B. D7)."
ideas:
  - "Fahrrad-Tacho & Streckenmesser"
  - "Schatzsuche- / Geocaching-Kompass"
  - "Hochpräzise Satelliten-Digitaluhr"
---

## Hardware & Physics

### 🛰️ Was ist das?

Das **NEO-6M GPS-Modul** ist ein GPS-Empfänger, der Funksignale von Satelliten in der Erdumlaufbahn empfängt. Es liefert dir exakte __Position__ (Breiten-/Längengrad), __Höhe__, __Geschwindigkeit__ und __Uhrzeit__.

### ⚡ Elektrische Erklärung

Das Modul enthält eine kleine Keramikantenne und einen hochempfindlichen Funkempfänger.

- __Triangulation:__ Es empfängt Zeitstempel von Satelliten. Aus der Signallaufzeit (Time of Flight) von mindestens 3 Satelliten berechnet der Chip deine Position.
- __Kommunikation:__ Die Daten werden per **serieller Schnittstelle (UART)** an den Mikrocontroller geschickt. Das Modul „spricht“ das Protokoll **NMEA**, das diese Bibliothek in Zahlen übersetzt.

### Wichtige Hardware-Fakten

- **RX-Pin:** Die MCU empfängt Daten z. B. an Digital-Pin `D6` (verbunden mit GPS `TX`).
- **TX-Pin:** Die MCU sendet Befehle z. B. an Digital-Pin `D7` (verbunden mit GPS `RX`).
- **Baudrate:** `9600` (Standard).
- **Spannung:** Betrieb an `3,3V` bis `5V`.
- **Signalfluss:** Satelliten ➔ Antenne ➔ GPS-Chip ➔ Serielle Daten ➔ **MCU**.

## Driver & API

### 📚 `kcomp_neo6m_gps.h`

Rohen NMEA-Text eines GPS-Empfängers von Hand zu parsen ist aufwendig. Diese Bibliothek übernimmt Auslesen, Parsing und Navigationsmathematik.

**Verwendung:** `#include <kcomp_neo6m_gps.h>`

### 📦 Die Datenstruktur

Anders als Sensoren, die nur eine einzelne Zahl liefern (wie `int`), gibt dir das GPS ein `struct` (ein Paket aus Variablen) zurück. Ein Aufruf von `getGPSData()` liefert ein `GPSData`-Paket mit diesen Feldern:

| Feld | Typ | Beschreibung |
| :--- | :--- | :--- |
| `valid` | `bool` | `true`, wenn das GPS einen „Fix“ (Satellitenempfang) hat. |
| `latitude` | `double` | Deine Nord/Süd-Position (z. B. `48.2082`). |
| `longitude` | `double` | Deine Ost/West-Position (z. B. `16.3738`). |
| `speedKmh` | `float` | Aktuelle Geschwindigkeit in `km/h`. |
| `altitude` | `float` | Aktuelle Höhe in `m`. |
| `year`, `month`, `day` | `uint16_t` / `uint8_t` | Aktuelles Datum (automatisch an die Zeitzone angepasst). |
| `hour`, `minute`, `second` | `uint8_t` | Aktuelle Uhrzeit (automatisch an die Zeitzone angepasst). |
| `satellites`, `hdop` | `uint8_t` / `float` | Anzahl sichtbarer Satelliten und horizontaler Genauigkeitsfaktor. |

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool initGPS(uint8_t rxPin, uint8_t txPin, uint32_t baudRate = 9600UL)` | **Setup:** Startet das Modul und prüft einen NMEA-Satz mit gültiger Prüfsumme (klappt auch drinnen!).<br />▪ `rxPin` / `txPin`: UART-Pins (meist `6` und `7`).<br />▪ `baudRate`: Geschwindigkeit (meist `9600`).<br />▪ Gibt bei Erfolg `true` zurück. |
| `bool updateGPS()` | **Der Arbeiter:** Liest eingehende Daten vom seriellen Port.<br />▪ **Wichtig:** Muss dauernd in `loop()` aufgerufen werden, damit die Daten aktuell bleiben. |
| `GPSData getGPSData()` | **Lesen:** Gibt die oben beschriebene `GPSData`-Struktur zurück. |
| `void setGPSTimezoneOffset(int8_t hours)` | **Konfig:** Setzt deinen Zeitzonenversatz (z. B. `1` für Mitteleuropa). *Nach* `initGPS()` aufrufen. |
| `void setGPSDST(bool enabled)` | **Konfig:** Auf `true` setzen, wenn Sommerzeit aktiv ist. |
| `void setGPSAutoTimezone(bool enable)` | **Konfig:** Aktiviert automatische Zeitzonenschätzung aus dem Längengrad. |
| `double getGPSDistanceMeters(double lat1, double lon1, double lat2, double lon2)` | **Mathe:** Berechnet die Distanz in Metern zwischen zwei Koordinaten (`lat1`/`lon1` und `lat2`/`lon2`). |
| `double getGPSCourseDeg(double lat1, double lon1, double lat2, double lon2)` | **Mathe:** Berechnet den Kurs in Grad (`0–360°`) von Punkt 1 zu Punkt 2. |
| `GPSCardinal getGPSCardinal(double courseDeg)` | **Mathe:** Wandelt einen Kurswinkel (`0–360`) in eine Himmelsrichtung um (z. B. `CARDINAL_N`, `CARDINAL_SW`). |

### 📝 Beispielprogramm

Dieses Programm zeigt deinen Standort im Seriellen Monitor an.

```c
#include <kcomp_neo6m_gps.h>

void setup() {
  Serial.begin(115200);
  if (!initGPS(6, 7, 9600)) { // 1. GPS an Pin 6 (RX) und 7 (TX) starten
                              // GPS RX kommt an Pin D7 am K-Comp
                              // GPS TX kommt an Pin D6 am K-Comp
    Serial.println("GPS Error: Check wiring!");
    while (1);
  }
  setGPSTimezoneOffset(1);    // 2. Zeitzone setzen (z. B. UTC+1 fuer Wien/Berlin)
  setGPSDST(false);           // Im Sommer auf true setzen
  Serial.println("Waiting for Satellite Fix (Go Outside!)...");
}

void loop() {
  // --- Schritt 1: GPS staendig "fuettern" ---
  // Wir wollen jede Sekunde ausgeben, duerfen aber nicht schlafen!
  // Wir warten 1000ms und rufen dabei dauernd updateGPS() auf.
  unsigned long start = millis();
  while (millis() - start < 1000) {
    updateGPS();
  }

  // --- Schritt 2: Daten lesen ---
  GPSData gps = getGPSData();
  if (gps.valid) {
    // Standort ausgeben
    Serial.print("Lat: "); Serial.print(gps.latitude, 6);
    Serial.print(" | Lon: "); Serial.println(gps.longitude, 6);
  } else {
    Serial.print("Searching... Satellites visible: ");
    Serial.println(gps.satellites);
  }
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **NEO6MGPS_ReadPositionAndTime** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- __Der „Kaltstart“ (Geduld!):__ Nach dem Einschalten kann das Modul `1` bis `5` Minuten brauchen, bis es seinen ersten „Fix“ erhält (`gps.valid == true`).
  - __Die Lösung:__ Geh ans Fenster oder ins Freie! GPS-Signale durchdringen Gebäude nur sehr schlecht.
- __Blockierender Code tötet GPS:__ Das GPS sendet pausenlos Daten mit `9600` Baud. Stoppt dein Code (z. B. durch `delay(2000)`), läuft der 64-Byte-Puffer in `~66 ms` über und Daten gehen verloren.
  - __Die Lösung:__ Nutze niemals `delay()` in `loop()`. Halte `updateGPS()` immer in einer `millis()`-Schleife am Laufen, wie im Beispiel gezeigt.
- __Zeitzone nach `initGPS()` setzen:__ `initGPS()` setzt Zeitzonenversatz und Sommerzeit auf `0`/`false` zurück — rufe `setGPSTimezoneOffset()` und `setGPSDST()` daher immer erst danach auf.

## Lab Tasks

1. **Indoor-NMEA & Outdoor-Fix:** Starte `NEO6MGPS_ReadPositionAndTime`, prüfe ob `initGPS()` drinnen klappt und hole dir am Fenster/im Freien einen Fix.
2. **Lokale Uhrzeit:** Konfiguriere `setGPSTimezoneOffset(1)` sowie `setGPSDST()` und gib Uhrzeit (`HH:MM:SS`) und Datum formatiert aus.
3. **Wegpunkt-Kompass:** Berechne Distanz und Himmelsrichtung zu einem eigenen Zielpunkt mit `getGPSDistanceMeters()`, `getGPSCourseDeg()` und `getGPSCardinal()`.
