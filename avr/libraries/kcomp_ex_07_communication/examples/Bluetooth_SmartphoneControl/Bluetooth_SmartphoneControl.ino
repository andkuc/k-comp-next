/*
  Example: Bluetooth Smartphone Control (LED & Buzzer)
  Task:    Parses text commands over Bluetooth and reports START button clicks.
  Pins:    BT RX on D7, BT TX on D6 + onboard LED (D5), Buzzer (D9), START (D3)
  Monitor: Serial Monitor at 115200 baud + Bluetooth App (9600 or 38400 baud!)
*/

#include <SoftwareSerial.h>
#include <kcomp_led.h>
#include <kcomp_button_start.h>
#include <kcomp_buzzer.h>

#define BT_RX_PIN        7
#define BT_TX_PIN        6

// IMPORTANT: Most HC-05/HC-06 modules use 9600 baud, but some ship with 38400 baud!
// If your smartphone commands get no reaction, change BT_BAUD to 38400
// (and make sure your Bluetooth Terminal app sends CR+LF / LF at the end of each line).
#define BT_BAUD          9600

#define MAX_INPUT_LENGTH 64

SoftwareSerial BTSerial(BT_RX_PIN, BT_TX_PIN);

char inputBuffer[MAX_INPUT_LENGTH];
int inputIndex = 0;

void onButtonStartClick() {
  BTSerial.println("Start button clicked");
}

void processCommand(const char* cmd) {
  if (strcmp(cmd, "LED ON") == 0) {
    setLed(100);
    BTSerial.println("LED was switched on.");
  } else if (strcmp(cmd, "LED OFF") == 0) {
    setLedOff();
    BTSerial.println("LED was switched off.");
  } else if (strncmp(cmd, "BEEP", 4) == 0) {
    int freq = 0;
    int duration = 0;
    if (sscanf(cmd, "BEEP %d %d", &freq, &duration) == 2) {
      playBuzzerBeep(freq, duration);
      BTSerial.println("Beep command executed!");
    } else {
      BTSerial.println("Invalid beep command");
    }
  } else {
    BTSerial.print("Invalid command: ");
    BTSerial.println(cmd);
  }
}

void setup() {
  Serial.begin(115200);
  BTSerial.begin(BT_BAUD);

  initLed();
  initBuzzer();
  initButtonStart();
  attachButtonStartClick(onButtonStartClick);

  BTSerial.println("K-Comp is ready for your commands:");
  BTSerial.println("  - LED ON");
  BTSerial.println("  - LED OFF");
  BTSerial.println("  - BEEP [frequency Hz] [duration ms]");
}

void loop() {
  updateButtonStart();
  updateBuzzer();

  while (BTSerial.available()) {
    char c = BTSerial.read();

    if (c == '\r' || c == '\n') {
      if (inputIndex > 0) {
        inputBuffer[inputIndex] = '\0';
        processCommand(inputBuffer);
        inputIndex = 0;
      }
    } else if (isPrintable(c) && inputIndex < MAX_INPUT_LENGTH - 1) {
      inputBuffer[inputIndex++] = toupper(c);
    }
  }
}
