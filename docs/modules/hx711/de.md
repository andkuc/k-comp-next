---
slug: hx711
driverId: hx711
componentId: hx711
icon: "⚖️"
locale: de
title: "Digitaler Gewichtssensor & Wägezelle (HX711)"
runningHeader: "K-Comp V2 – Digitaler Gewichtssensor & Wägezelle HX711 und kcomp_hx711.h"
pitfallsHeading: "⚠️ Typische Fehler & Fehlerbehebung"
electrical: "5V Versorgung, 2 digitale GPIO-Pins (DT/DOUT & SCK, z. B. D3 & D8)"
flowDir: in
flow:
  - "Objektgewicht"
  - "Alu-Biegebalken"
  - "Dehnungsmessstreifen"
  - "HX711 24-Bit-ADC"
  - "MCU"
flowNote: "Mikrovolt-Signale der Wheatstone-Brücke werden verstärkt (Gain 128) und als 24-Bit-Digitalwert ausgelesen."
hardwarePitfalls:
  - id: hx711-hw-z-mounting
    severity: critical
    category: physics
    text: "Den Aluminium-Balken mit Distanzhülsen in Z-Form (Pfeil nach unten) montieren, damit die dünnen Stege frei biegen können."
  - id: hx711-hw-cell-rating
    severity: warning
    category: physics
    text: "Eine 1-kg-Wägezelle biegt sich pro Gramm stärker als eine 5-kg-Zelle; Skalierungsfaktor immer anpassen oder mit Referenzgewicht kalibrieren."
ideas:
  - "Digitale Grammwaage am OLED"
  - "Smarter Trinkflaschen-Füllstandstracker"
  - "Paket- & Schultaschen-Waage"
---

## Hardware & Physics

### ⚖️ Was ist das?

Der **Digitale Gewichtssensor** kombiniert einen Aluminium-Wägezellenbalken mit dem **HX711** 24-Bit-Verstärkermodul. Er misst physikalische Kraft und wandelt sie in ein genaues Gewicht in Gramm (`g`) um.

### ⚡ Elektrische Erklärung

Ein Mikrocontroller kann Gewicht nicht direkt messen. Deshalb wandelt der Sensor mechanische Durchbiegung in drei Schritten in ein elektrisches Signal um:

- __Der Biegebalken:__ Der Aluminiumbalken hat in der Mitte eine Aussparung. Drückt ein Gewicht auf das freie Ende, biegen sich die dünnen Aluminiumstege mikroskopisch wie eine steife Feder.
- __Die Dehnungsmessstreifen:__ Vier Messstreifen sind unter der weißen Schutzschicht auf die Stege geklebt. Sie bilden eine *Wheatstone-Brücke*, die bei Dehnung des Metalls eine winzige Spannung erzeugt.
- **Der 24-Bit-Verstärker (HX711):** Da das Brückensignal viel zu klein für die MCU ist, verstärkt der HX711 es (Gain `128`) und wandelt es in eine 24-Bit-Digitalzahl um.

**So wird das Gewicht berechnet:** Zuerst liest der K-Comp die leere Waage, um den Nullpunkt zu speichern (*Tara-Offset*). Legst du ein Objekt auf die Platte, zieht die Bibliothek den Tara-Offset ab und teilt die Differenz durch den Skalierungsfaktor: `Gewicht (g) = (Rohwert − Tara-Offset) / Skalierungsfaktor`.

### Wichtige Hardware-Fakten

- **DT-Pin:** Angeschlossen an einen **Digital-Pin** (z. B. `D3`).
- **SCK-Pin:** Angeschlossen an einen **Digital-Pin** (z. B. `D8`).
- **Spannung:** Betrieb mit **5V**.
- **Signalfluss:** Objektgewicht ➔ Alu-Biegebalken ➔ Dehnungsmessstreifen ➔ HX711 24-Bit-ADC ➔ **MCU**.

## Driver & API

### 📚 `kcomp_hx711.h`

Diese Bibliothek übernimmt Kommunikation, Kalibrierung und Umrechnung der Messdaten.

**Verwendung:** `#include <kcomp_hx711.h>`

### Funktionsreferenz

| Funktion | Beschreibung & Parameter |
| :--- | :--- |
| `void initHX711(uint8_t doutPin, uint8_t sckPin)` | **Setup:** Konfiguriert `DT` und `SCK`, führt einen Chip-Reset aus und wählt Kanal A (Gain `128`). |
| `bool isHX711Ready()` | **Bereitschaft prüfen:** Gibt `true` zurück, sobald der HX711 eine neue Messung fertig hat (`DT` ist LOW). |
| `int32_t getHX711Raw(uint8_t samples = 1U)` | **Rohwert lesen:** Liest und mittelt `samples` (Standard `1`) vor Tara und Skalierung. |
| `void tareHX711(uint8_t samples = 10U)` | **Waage nullen:** Misst die leere Platte über `samples` Messungen (Standard `10`) und speichert den Nullpunkt. |
| `void setHX711Scale(float scaleFactor)` | **Kalibrierung setzen:** Legt den Divisionsfaktor fest, der Rohschritte in Gramm umrechnet:<br />▪ `HX711_SCALE_1KG`, `HX711_SCALE_5KG`, `HX711_SCALE_10KG`, `HX711_SCALE_20KG` |
| `void calibrateHX711(float knownWeightGrams, uint8_t samples = 10U)` | **Auto-Kalibrierung:** Berechnet den Skalierungsfaktor automatisch anhand eines bekannten Referenzgewichts in Gramm auf einer tarierten Waage. |
| `float getHX711Weight_g(uint8_t samples = 1U)` | **Gewicht messen:** Mittelt `samples` Messungen (Standard `1`) und gibt das Nettogewicht in Gramm zurück. |

### 📝 Beispielprogramm

Dieses Programm initialisiert eine 1-kg-Wägezelle an den Pins `D3` und `D8`, nullt die Waage beim Start und gibt das Gewicht in Gramm im Seriellen Monitor aus.

```c
#include <kcomp_hx711.h> // 1. Bibliothek einbinden

#define HX711_DT_PIN  3
#define HX711_SCK_PIN 8

void setup() {
  Serial.begin(115200);

  // 2. Sensor-Hardware an den Digital-Pins D3 und D8 starten
  initHX711(HX711_DT_PIN, HX711_SCK_PIN);

  // 3. Kalibrierung fuer die 1kg-Waegezelle setzen
  setHX711Scale(HX711_SCALE_1KG);

  // 4. Waage nullen (Waagschale beim Start leer lassen!)
  tareHX711(10);
  Serial.println("Scale Ready!");
}

void loop() {
  // 5. Gewicht in Gramm messen (Mittelwert aus 5 Messungen)
  float weight_g = getHX711Weight_g(5);

  // 6. Ergebnis im Seriellen Monitor ausgeben
  Serial.print(weight_g, 1); Serial.println(" g");

  // 7. 250ms vor der naechsten Messung warten
  delay(250);
}
```

💡 **Probier es aus:** Das vollständige Beispielprogramm **HX711_DigitalScale** findest du im K-Comp-Beispiele-Ordner!

## Pitfalls

- **Falsche Gewichtswerte:** Eine `1 kg`-Wägezelle biegt sich pro Gramm stärker durch als eine `5 kg`-Wägezelle (und der Treiber startet standardmäßig mit `HX711_SCALE_5KG`).
  **Die Lösung:** Wähle in `setHX711Scale()` die passende Konstante oder kalibriere deinen Balken mit `calibrateHX711(...)` und einem bekannten Referenzgewicht.
- **Blockierende Mehrfachmessungen:** Bei `10 Hz` Standardrate dauert jede Messung `~100 ms` (`getHX711Weight_g(5)` blockiert `~500 ms`).
  **Die Lösung:** Für flüssige Programme erst `if (isHX711Ready())` prüfen und dann `getHX711Weight_g(1)` aufrufen.
- **Mechanische Z-Montage (Ungenauigkeit außerhalb der Mitte):** Misst die Waage nur genau in der Mitte richtig, prüfe Schrauben und Distanzhülsen.
  **Die Lösung:**
  ```text
           [======= Obere Waagschale =======]
                        ||  ||      <-- 2x M4 Schrauben + Distanzen
           +--------------------------+
  Kabel==|  O   O   ( () )   o   o  |  (Pfeil zeigt NACH UNTEN)
           +--------------------------+
            ||  ||                  <-- 2x M4 Schrauben + Distanzen
  [========= Untere Grundplatte =====]
  ```

## Lab Tasks

1. **Digitale Küchenwaage:** Starte `HX711_DigitalScale` an `D3`/`D8`, tariere die leere Platte und prüfe die Anzeige mit Münzen oder einem Gegenstand bekannten Gewichts.
2. **Zwei-Punkt-Kalibrierung:** Ergänze Serielle Befehle (`'t'` für Tara, `'c'` für `calibrateHX711(100.0f)`), um die Waage ohne Neuflashen exakt einzumessen.
3. **Nicht-blockierendes Auslesen:** Ersetze `getHX711Weight_g(5)` + `delay(250)` durch `if (isHX711Ready())` und `getHX711Weight_g(1)`, während gleichzeitig eine LED blinkt.
