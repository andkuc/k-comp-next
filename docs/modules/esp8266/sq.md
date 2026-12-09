---
slug: esp8266
driverId: esp8266
componentId: esp8266
icon: "📶"
locale: sq
title: "Moduli WiFi ESP8266 (ESP-01)"
runningHeader: "K-Comp V2 – Moduli WiFi ESP8266 dhe kcomp_esp8266.h"
pitfallsHeading: "⚠️ Gabime të Zakonshme – Pse nuk përgjigjet ESP8266?"
electrical: "Furnizim 3.3V (kulme 250–300 mA), UART serial @ 9600 baud (DIP S1-7/S1-8: RX D7 / TX D6), WiFi 2.4 GHz"
flowDir: bi
flow:
  - "Ruteri WiFi & Interneti"
  - "Radio 2.4 GHz"
  - "ESP8266 (Firmware AT)"
  - "UART (9600 Baud)"
  - "MCU"
flowNote: "Komandat tekstuale AT kalojnë përmes UART për t'u lidhur me WiFi 2.4 GHz dhe për të shkëmbyer të dhëna TCP/HTTP/HTTPS."
hardwarePitfalls:
  - id: esp8266-hw-3v3-only
    severity: critical
    category: power
    text: "ESP8266 është rreptësisht çip 3.3V (5V në VCC e djeg) dhe tërheq impulse 250–300 mA gjatë transmetimit WiFi."
  - id: esp8266-hw-baud-115200
    severity: critical
    category: timing
    text: "Modulet e reja ESP-01 vijnë në 115200 baud, shumë shpejt për AVR SoftwareSerial RX; uleni përgjithmonë në 9600 baud."
  - id: esp8266-hw-24ghz-dip
    severity: warning
    category: wiring
    text: "Mbështet vetëm WiFi 2.4 GHz (jo 5 GHz). Në K-Comp V2, vendosni DIP S1-7 dhe S1-8 në ON (D7 = RX, D6 = TX)."
ideas:
  - "Faqe uebi Wi-Fi për temperaturën e klasës"
  - "Buton njoftimi IoT"
  - "Servo ose LED i kontrolluar nga shfletuesi"
---

## Hardware & Physics

### 📶 Çfarë është?

**ESP8266 (ESP-01)** është një __kopërocesor i vogël WiFi__ me kosto të ulët që lidh mikrokontrolluesin tuaj me një rrjet pa tel `2.4 GHz` dhe Internetin. Në vend që të shkruani vetë protokolle TCP/IP, **MCU** flet me ESP8266 përmes një linje të thjeshtë seriale për të marrë faqe web, API ose për të dërguar të dhëna në re.

### ⚡ Shpjegimi Elektrik

Moduli ESP-01 vjen nga fabrika me **Firmware me Komanda AT** (si një modem klasik).

- __Komandat AT:__ **MCU** dërgon komanda të shkurtra tekstuale si `AT+CWJAP` (lidhje WiFi) ose `AT+CIPSTART` (hapje socket TCP/SSL) përmes UART, ndërsa ESP8266 menaxhon brenda radion `2.4 GHz`, enkriptimin WiFi, DNS dhe TLS/SSL.
- __Furnizim Strikt `3.3V`:__ Ndryshe nga modulet `5V`, ESP8266 punon në `3.3V` dhe tërheq kulme të shkurtra rryme `250–300 mA` sa herë që transmeton.
- __`9600` Baud për AVR:__ Modulet e fabrikës nisin në `115200` baud, tepër shpejt për marrjen me UART softuerik në ATmega328P. Sapo të konfigurohet në `9600` baud, komunikimi bëhet plotësisht i qëndrueshëm.

### Fakte Kryesore Harduerike

- **Lidhja:** UART Serial — `RX` në `D7` (te ESP `TX`), `TX` në `D6` (te ESP `RX`).
- **Çelësat DIP (K-Comp V2):** `S1-7` & `S1-8` **ON** për të lidhur prizën e integruar ESP-01.
- **Tensioni & Radio:** Logjikë/furnizim `3.3V`, vetëm WiFi `2.4 GHz` (`802.11 b/g/n`).
- **Rrjedha e Sinjalit:** Ruteri WiFi & Interneti ⇄ Radio `2.4 GHz` ⇄ ESP8266 (Firmware AT) ⇄ UART (`9600` Baud) ⇄ **MCU**.

## Driver & API

### 📚 `kcomp_esp8266.h`

Analizimi manual i komandave AT me vargje dinamike e copëton shpejt RAM-in e vogël. Kjo bibliotekë përdor buferë me madhësi fikse (zero alokim në heap!) dhe i paketon lidhjen WiFi, sinkronizimin NTP dhe kërkesat HTTP/HTTPS në funksione të pastra C.

**Përdorimi:** `#include <kcomp_esp8266.h>`

### Referenca e Funksioneve

| Emri i Funksionit | Përshkrimi & Parametrat |
| :--- | :--- |
| `bool setupESP8266BaudRate(uint8_t rxPin, uint8_t txPin)` | **Setup Njëherësh:** Ul një ESP-01 nga `115200` baud përgjithmonë në `9600` baud (`AT+UART_DEF`). Kthen `true` kur `9600` baud përgjigjet `OK`. |
| `bool initESP8266(uint8_t rxPin, uint8_t txPin, const char* ssid, const char* pass, uint32_t baudRate = 9600UL)` | **Setup:** Hap UART, aktivizon modalitetin Station dhe lidhet me WiFi `2.4 GHz`.<br />▪ `ssid` / `pass`: Emri dhe fjalëkalimi i rrjetit.<br />▪ Kthen `true` pas lidhjes. |
| `void setESP8266Debug(bool enable)` | **Konfig:** Aktivizon ose çaktivizon mesazhet `[ESP Send]` / `[ESP OK]` në `Serial` (parazgjedhur: `true`). |
| `bool syncESP8266Time(int8_t timezoneHours)` | **Përgatitje TLS:** Sinkronizon orën SNTP (`timezoneHours`, p.sh. `1` për CET) që certifikatat HTTPS të verifikohen. |
| `bool setESP8266SSLBufferSize(uint16_t size)` | **Përgatitje TLS:** Vendos buferin SSL (`4096`, `8192` ose `16384` bajt) përpara thirrjeve HTTPS. |
| `bool connectESP8266Server(const char* domain, uint16_t port)` | **Lidhje:** Hap një socket `TCP` — ose automatikisht `SSL` kur `port == 443`. |
| `bool printESP8266Line(const char* data)` | **Dërgo:** Transmeton një rresht teksti me `\r\n` përmes `AT+CIPSEND`. Kaloni `""` për rreshtin bosh pas kokave HTTP. |
| `int getESP8266Available()` | **Kontroll:** Kthen numrin e bajteve të palexuara që presin në buferin UART. |
| `int readESP8266()` | **Lexo:** Lexon një bajt hyrës (`0..255`), ose `-1` nëse është bosh. |
| `void printESP8266WifiStatus()` | **Status:** Kërkon `AT+CIFSR` dhe printon adresat IP dhe MAC në `Serial`. |
| `void stopESP8266()` | **Mbyll:** Mbyll lidhjen aktive TCP/SSL (`AT+CIPCLOSE`). |

### 📝 Program Shembull

Ky program lidhet me rrjetin tuaj WiFi, dërgon një kërkesë HTTP `GET` te `httpbin.org` dhe printon përgjigjen e serverit në Serial Monitor.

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
  syncESP8266Time(1);            // E nevojshme per HTTPS (porti 443)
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

💡 **Provoje vetë:** Ekzekuto fillimisht një herë **ESP8266_BaudRateSetup**, pastaj provo **ESP8266_HttpClient** nga dosja e shembujve K-Comp!

## Pitfalls

- __Gracka e `115200` Baud nga Fabrika:__ Modulet e reja ESP-01 flasin në `115200` baud, gjë që prish marrjen në UART softuerik AVR.
  - __Zgjidhja:__ Ekzekutoni **një herë** `ESP8266_BaudRateSetup` (`setupESP8266BaudRate(7, 6)`) për të ruajtur përgjithmonë `9600` baud në memorien flash të ESP8266.
- __Vetëm `2.4 GHz` & Çelësat DIP:__ ESP8266 nuk sheh rrjete `5 GHz`, dhe në K-Comp V2 çelësat DIP `S1-7` dhe `S1-8` duhet të jenë **ON**.
- __HTTPS Kërkon Orën & Buferin SSL:__ Nëse porti `443` dështon, sigurohuni që keni thirrur më parë `syncESP8266Time()` dhe `setESP8266SSLBufferSize(8192)`.
- __Buferi Marrës 64-Bajtësh:__ Gjatë leximit të përgjigjes nga serveri, boshatisni bajtet pandërprerë me `getESP8266Available()` / `readESP8266()` pa `delay()`, përndryshe karakteret humbasin.

## Lab Tasks

1. **Konfigurimi Njëherësh 9600 Baud:** Ekzekutoni `ESP8266_BaudRateSetup` dhe verifikoni mesazhin `SUCCESS: ESP8266 now responds at 9600 baud!`.
2. **Kërkesë HTTP:** Vendosni kredencialet `2.4 GHz` në `ESP8266_HttpClient`, kontrolloni IP-në me `printESP8266WifiStatus()` dhe lexoni përgjigjen JSON nga `httpbin.org`.
3. **Kalimi në HTTPS:** Ndryshoni `SERVER_PORT` në `443` dhe verifikoni TLS pas `syncESP8266Time()` dhe `setESP8266SSLBufferSize(8192)`.
