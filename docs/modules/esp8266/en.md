---
slug: esp8266
driverId: esp8266
componentId: esp8266
icon: "📶"
locale: en
title: "ESP8266 (ESP-01) WiFi Module"
runningHeader: "K-Comp V2 – ESP8266 WiFi Module and kcomp_esp8266.h"
pitfallsHeading: "⚠️ Pitfalls & Troubleshooting - Why Won't My ESP8266 Answer?"
electrical: "3.3V power (250–300 mA TX peaks), UART Serial @ 9600 baud (DIP S1-7/S1-8: RX D7 / TX D6), 2.4 GHz WiFi"
flowDir: bi
flow:
  - "WiFi Router & Internet"
  - "2.4 GHz Radio"
  - "ESP8266 (AT Firmware)"
  - "UART (9600 Baud)"
  - "MCU"
flowNote: "Text-based AT commands travel over UART to connect to 2.4 GHz WiFi and exchange TCP/HTTP/HTTPS data."
hardwarePitfalls:
  - id: esp8266-hw-3v3-only
    severity: critical
    category: power
    text: "The ESP8266 is strictly a 3.3V chip (5V on VCC destroys it) and draws 250–300 mA bursts during WiFi transmission."
  - id: esp8266-hw-baud-115200
    severity: critical
    category: timing
    text: "Factory ESP-01 modules ship at 115200 baud, too fast for AVR SoftwareSerial RX; lower permanently to 9600 baud first."
  - id: esp8266-hw-24ghz-dip
    severity: warning
    category: wiring
    text: "Supports 2.4 GHz WiFi only (no 5 GHz). On K-Comp V2, switch DIP S1-7 and S1-8 ON to route D7 (RX) and D6 (TX)."
ideas:
  - "Wi-Fi classroom temperature web page"
  - "IoT notification button"
  - "Browser-controlled servo or LED"
---

## Hardware & Physics

### 📶 What is it?

The **ESP8266 (ESP-01)** is a tiny, low-cost __WiFi co-processor__ that connects your microcontroller to a `2.4 GHz` wireless network and the Internet. Instead of writing low-level TCP/IP networking code yourself, your **MCU** talks to the ESP8266 over a simple serial link and asks it to fetch web pages, call APIs, or send sensor readings to the cloud.

### ⚡ Electrical Explanation

The ESP-01 module comes pre-flashed with **AT Command Firmware** (like a classic modem).

- __AT Commands:__ Your **MCU** sends short text commands such as `AT+CWJAP` (join WiFi) or `AT+CIPSTART` (open TCP/SSL socket) over UART, and the ESP8266 handles all `2.4 GHz` radio, WiFi encryption, DNS lookup, and TLS/SSL handshakes internally.
- __Strict `3.3V` Power:__ Unlike `5V` logic modules, the ESP8266 runs at `3.3V` and draws short `250–300 mA` current spikes whenever its radio transmits.
- __`9600` Baud for AVR:__ Factory modules default to `115200` baud, which is too fast for software UART reception on an ATmega328P. Once reconfigured to `9600` baud, communication becomes rock-solid.

### Key Hardware Facts

- **Connection:** UART Serial — `RX` on `D7` (to ESP `TX`), `TX` on `D6` (to ESP `RX`).
- **DIP Switches (K-Comp V2):** `S1-7` & `S1-8` **ON** to connect the onboard ESP-01 socket.
- **Voltage & Radio:** `3.3V` logic/supply, `2.4 GHz` WiFi only (`802.11 b/g/n`).
- **Signal Flow:** WiFi Router & Internet ⇄ `2.4 GHz` Radio ⇄ ESP8266 (AT Firmware) ⇄ UART (`9600` Baud) ⇄ **MCU**.

## Driver & API

### 📚 `kcomp_esp8266.h`

Writing AT-command parsers by hand quickly fragments tiny microcontroller RAM if you use dynamic strings. This library uses fixed-size buffers (zero heap allocation!) and wraps WiFi login, NTP time sync, and HTTP/HTTPS requests into clean C functions.

**Usage:** `#include <kcomp_esp8266.h>`

### Function Reference

| Function Name | Description & Parameters |
| :--- | :--- |
| `bool setupESP8266BaudRate(uint8_t rxPin, uint8_t txPin)` | **One-Time Setup:** Negotiates a factory `115200`-baud ESP-01 down to `9600` baud permanently (`AT+UART_DEF`). Returns `true` when `9600` baud responds `OK`. |
| `bool initESP8266(uint8_t rxPin, uint8_t txPin, const char* ssid, const char* pass, uint32_t baudRate = 9600UL)` | **Setup:** Opens UART, sets Station mode, and joins your `2.4 GHz` WiFi.<br />▪ `ssid` / `pass`: Network name and password.<br />▪ Returns `true` once connected. |
| `void setESP8266Debug(bool enable)` | **Config:** Enables or disables `[ESP Send]` / `[ESP OK]` diagnostics on USB `Serial` (default: `true`). |
| `bool syncESP8266Time(int8_t timezoneHours)` | **TLS Prep:** Syncs SNTP clock (`timezoneHours`, e.g. `1` for CET) so HTTPS certificates validate. |
| `bool setESP8266SSLBufferSize(uint16_t size)` | **TLS Prep:** Sets the SSL receive buffer (`4096`, `8192`, or `16384` bytes) before HTTPS calls. |
| `bool connectESP8266Server(const char* domain, uint16_t port)` | **Connect:** Opens a `TCP` socket — or `SSL` automatically when `port == 443`. |
| `bool printESP8266Line(const char* data)` | **Send:** Transmits a text line plus `\r\n` via `AT+CIPSEND`. Pass `""` for the blank HTTP header terminator. |
| `int getESP8266Available()` | **Check:** Returns the number of unread response bytes waiting in the UART buffer. |
| `int readESP8266()` | **Read:** Reads one incoming byte (`0..255`), or `-1` if empty. |
| `void printESP8266WifiStatus()` | **Status:** Queries `AT+CIFSR` and prints the module's IP and MAC addresses to `Serial`. |
| `void stopESP8266()` | **Close:** Closes the active TCP/SSL connection (`AT+CIPCLOSE`). |

### 📝 Sample Program

This program joins your WiFi network, performs an HTTP `GET` request to `httpbin.org`, and prints the server's reply to the Serial Monitor.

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
  syncESP8266Time(1);            // Required for HTTPS (port 443)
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

💡 **Try it out:** Run **ESP8266_BaudRateSetup** once first, then try **ESP8266_HttpClient** from the K-Comp examples folder!

## Pitfalls

- __Factory `115200` Baud Trap:__ Brand-new ESP-01 modules talk at `115200` baud, which scrambles AVR software UART reception.
  - __The Fix:__ Flash and run `ESP8266_BaudRateSetup` (`setupESP8266BaudRate(7, 6)`) **once** to save `9600` baud permanently into the ESP8266's flash memory.
- __`2.4 GHz` Only & DIP Switches:__ The ESP8266 cannot see `5 GHz` WiFi networks, and on K-Comp V2 DIP switches `S1-7` and `S1-8` must be **ON**.
- __HTTPS Needs Time & SSL Buffer:__ If port `443` fails to connect, make sure you called `syncESP8266Time()` and `setESP8266SSLBufferSize(8192)` first.
- __64-Byte RX Buffer:__ While reading a server reply, drain bytes continuously with `getESP8266Available()` / `readESP8266()` without `delay()`, or characters will be dropped.

## Lab Tasks

1. **One-Time 9600-Baud Setup:** Run `ESP8266_BaudRateSetup` and verify the `SUCCESS: ESP8266 now responds at 9600 baud!` message.
2. **HTTP Request:** Configure your `2.4 GHz` credentials in `ESP8266_HttpClient`, inspect your assigned IP from `printESP8266WifiStatus()`, and read the `httpbin.org` JSON reply.
3. **Switch to HTTPS:** Change `SERVER_PORT` to `443` and verify TLS works after `syncESP8266Time()` and `setESP8266SSLBufferSize(8192)`.
