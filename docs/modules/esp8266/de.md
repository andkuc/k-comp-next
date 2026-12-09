---
slug: esp8266
driverId: esp8266
componentId: esp8266
icon: "📶"
locale: de
title: "ESP8266 (ESP-01) WLAN-Modul"
runningHeader: "K-Comp V2 – ESP8266 WLAN-Modul und kcomp_esp8266.h"
pitfallsHeading: "⚠️ Typische Fehler – Warum antwortet mein ESP8266 nicht?"
electrical: "3,3V Versorgung (250–300 mA TX-Spitzen), UART seriell @ 9600 Baud (DIP S1-7/S1-8: RX D7 / TX D6), 2,4-GHz-WLAN"
flowDir: bi
flow:
  - "WLAN-Router & Internet"
  - "2,4-GHz-Funk"
  - "ESP8266 (AT-Firmware)"
  - "UART (9600 Baud)"
  - "MCU"
flowNote: "Textbasierte AT-Befehle über UART verbinden sich mit dem 2,4-GHz-WLAN und tauschen TCP/HTTP/HTTPS-Daten aus."
hardwarePitfalls:
  - id: esp8266-hw-3v3-only
    severity: critical
    category: power
    text: "Der ESP8266 ist strikt ein 3,3-V-Chip (5 V an VCC zerstört ihn) und zieht 250–300 mA Stromspitzen beim Senden."
  - id: esp8266-hw-baud-115200
    severity: critical
    category: timing
    text: "Werksneue ESP-01-Module laufen mit 115200 Baud — zu schnell für AVR-SoftwareSerial-RX; zuerst dauerhaft auf 9600 Baud umstellen."
  - id: esp8266-hw-24ghz-dip
    severity: warning
    category: wiring
    text: "Unterstützt nur 2,4-GHz-WLAN (kein 5 GHz). Auf K-Comp V2 müssen DIP S1-7 und S1-8 auf ON stehen (D7 = RX, D6 = TX)."
ideas:
  - "WLAN-Temperatur-Webseite fürs Labor"
  - "IoT-Benachrichtigungs-Taster"
  - "Browser-gesteuerter Servo oder LED"
---

## Hardware & Physics

### 📶 Was ist das?

Das **ESP8266 (ESP-01)** ist ein winziger, günstiger __WLAN-Koprozessor__, der deinen Mikrocontroller mit einem `2,4-GHz`-Funknetz und dem Internet verbindet. Statt TCP/IP selbst zu programmieren, spricht deine **MCU** über eine einfache serielle Schnittstelle mit dem ESP8266 und lässt ihn Webseiten abrufen, APIs anfragen oder Messwerte in die Cloud senden.

### ⚡ Elektrische Erklärung

Das ESP-01-Modul wird ab Werk mit **AT-Befehls-Firmware** (ähnlich einem klassischen Modem) ausgeliefert.

- __AT-Befehle:__ Deine **MCU** sendet kurze Textkommandos wie `AT+CWJAP` (WLAN verbinden) oder `AT+CIPSTART` (TCP/SSL-Verbindung öffnen) per UART, während der ESP8266 `2,4-GHz`-Funk, Verschlüsselung, DNS und TLS/SSL komplett intern abwickelt.
- __Strikt `3,3V` Versorgung:__ Im Gegensatz zu `5V`-Modulen arbeitet der ESP8266 mit `3,3V` und zieht beim Senden kurze Stromspitzen von `250–300 mA`.
- __`9600` Baud für AVR:__ Werksmodule nutzen standardmäßig `115200` Baud — zu schnell für den Software-UART-Empfang auf einem ATmega328P. Einmal auf `9600` Baud umgestellt, läuft die Verbindung absolut zuverlässig.

### Wichtige Hardware-Fakten

- **Anschluss:** UART seriell — `RX` an `D7` (zu ESP `TX`), `TX` an `D6` (zu ESP `RX`).
- **DIP-Schalter (K-Comp V2):** `S1-7` & `S1-8` auf **ON**, um den Onboard-ESP-01-Sockel zu verbinden.
- **Spannung & Funk:** `3,3V` Logik/Versorgung, ausschließlich `2,4-GHz`-WLAN (`802.11 b/g/n`).
- **Signalfluss:** WLAN-Router & Internet ⇄ `2,4-GHz`-Funk ⇄ ESP8266 (AT-Firmware) ⇄ UART (`9600` Baud) ⇄ **MCU**.

## Driver & API

### 📚 `kcomp_esp8266.h`

AT-Antworten von Hand mit dynamischen Strings zu parsen fragmentiert rasch den knappen RAM. Diese Bibliothek nutzt feste Puffer (komplett ohne Heap!) und verpackt WLAN-Login, NTP-Zeitabgleich sowie HTTP/HTTPS-Anfragen in übersichtliche C-Funktionen.

**Verwendung:** `#include <kcomp_esp8266.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `bool setupESP8266BaudRate(uint8_t rxPin, uint8_t txPin)` | **Einmal-Setup:** Schaltet ein werksneues `115200`-Baud-ESP-01 dauerhaft auf `9600` Baud (`AT+UART_DEF`). Gibt `true` zurück, wenn `9600` Baud mit `OK` antwortet. |
| `bool initESP8266(uint8_t rxPin, uint8_t txPin, const char* ssid, const char* pass, uint32_t baudRate = 9600UL)` | **Setup:** Öffnet UART, aktiviert den Station-Modus und verbindet sich mit dem `2,4-GHz`-WLAN.<br />▪ `ssid` / `pass`: Netzwerkname und Passwort.<br />▪ Gibt `true` bei erfolgreicher Verbindung zurück. |
| `void setESP8266Debug(bool enable)` | **Konfig:** Schaltet `[ESP Send]` / `[ESP OK]`-Diagnosen am Seriellen Monitor ein oder aus (Standard: `true`). |
| `bool syncESP8266Time(int8_t timezoneHours)` | **TLS-Vorbereitung:** Synchronisiert die SNTP-Uhrzeit (`timezoneHours`, z. B. `1` für MEZ) für gültige HTTPS-Zertifikate. |
| `bool setESP8266SSLBufferSize(uint16_t size)` | **TLS-Vorbereitung:** Setzt den SSL-Empfangspuffer (`4096`, `8192` oder `16384` Bytes) vor HTTPS-Abrufen. |
| `bool connectESP8266Server(const char* domain, uint16_t port)` | **Verbinden:** Öffnet einen `TCP`-Socket — bzw. automatisch `SSL`, wenn `port == 443`. |
| `bool printESP8266Line(const char* data)` | **Senden:** Sendet eine Textzeile samt `\r\n` via `AT+CIPSEND`. `""` schließt HTTP-Header ab. |
| `int getESP8266Available()` | **Prüfen:** Gibt die Anzahl ungelesener Antwort-Bytes im UART-Puffer zurück. |
| `int readESP8266()` | **Lesen:** Liest ein empfangenes Byte (`0..255`), oder `-1` falls leer. |
| `void printESP8266WifiStatus()` | **Status:** Fragt `AT+CIFSR` ab und gibt IP- und MAC-Adresse auf `Serial` aus. |
| `void stopESP8266()` | **Schließen:** Trennt die aktive TCP/SSL-Verbindung (`AT+CIPCLOSE`). |

### 📝 Beispielprogramm

Dieses Programm verbindet sich mit deinem WLAN, sendet eine HTTP-`GET`-Anfrage an `httpbin.org` und gibt die Serverantwort im Seriellen Monitor aus.

```c
#include <kcomp_esp8266.h>

#define ESP8266_RX_PIN 7
#define ESP8266_TX_PIN 6

const char* WIFI_SSID = "your_ssid";
const char* WIFI_PASS = "your_password";

void setup() {
  Serial.begin(115200);
  delay(2000);

  if (!initESP8266(ESP8266_RX_PIN, ESP8266_TX_PIN, WIFI_SSID, WIFI_PASS)) {
    Serial.println("Error: WiFi failed! Check credentials & 9600 baud.");
    while (1) { delay(100); }
  }
  syncESP8266Time(1);            // Fuer HTTPS (Port 443) noetig
  setESP8266SSLBufferSize(8192);
  printESP8266WifiStatus();
}

void loop() {
  if (connectESP8266Server("httpbin.org", 80)) {
    printESP8266Line("GET /get HTTP/1.1");
    printESP8266Line("Host: httpbin.org");
    printESP8266Line("Connection: close");
    printESP8266Line("");

    unsigned long t = millis();
    while (millis() - t < 5000) {
      while (getESP8266Available()) {
        Serial.write(readESP8266());
        t = millis();
      }
    }
    stopESP8266();
  }
  delay(10000);
}
```

💡 **Probier es aus:** Führe zuerst einmal **ESP8266_BaudRateSetup** aus und teste dann **ESP8266_HttpClient** aus dem K-Comp-Beispiele-Ordner!

## Pitfalls

- __Die Werks-`115200`-Baud-Falle:__ Fabrikneue ESP-01-Module sprechen mit `115200` Baud, wodurch der AVR-Software-UART Zeichen verliert.
  - __Die Lösung:__ **Einmalig** `ESP8266_BaudRateSetup` (`setupESP8266BaudRate(7, 6)`) ausführen, um `9600` Baud dauerhaft im Flash des ESP8266 zu speichern.
- __Nur `2,4 GHz` & DIP-Schalter:__ Der ESP8266 sieht keine `5-GHz`-WLANs; auf K-Comp V2 müssen die DIP-Schalter `S1-7` und `S1-8` auf **ON** stehen.
- __HTTPS braucht Uhrzeit & SSL-Puffer:__ Schlägt Port `443` fehl, prüfe, ob zuvor `syncESP8266Time()` und `setESP8266SSLBufferSize(8192)` aufgerufen wurden.
- __64-Byte-Empfangspuffer:__ Beim Lesen einer Serverantwort ständig mit `getESP8266Available()` / `readESP8266()` ohne `delay()` auslesen, sonst gehen Zeichen verloren.

## Lab Tasks

1. **Einmalige 9600-Baud-Umstellung:** Starte `ESP8266_BaudRateSetup` und prüfe die Meldung `SUCCESS: ESP8266 now responds at 9600 baud!`.
2. **HTTP-Abruf:** Trage deine `2,4-GHz`-Zugangsdaten in `ESP8266_HttpClient` ein, prüfe deine IP per `printESP8266WifiStatus()` und lies die JSON-Antwort von `httpbin.org`.
3. **Wechsel auf HTTPS:** Ändere `SERVER_PORT` auf `443` und prüfe TLS nach `syncESP8266Time()` und `setESP8266SSLBufferSize(8192)`.
