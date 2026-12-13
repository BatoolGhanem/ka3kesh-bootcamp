// =====================================================================
// TEST 0 - ESP32 BOARD CHECK (no wiring needed)
// Checks: the laptop can upload, Serial Monitor works, the board runs.
// Board: ESP32S3 Dev Module | cable in the UART port | Serial Monitor 115200
// =====================================================================

const int LED_PIN = 48;   // on-board RGB LED (some boards use 38)

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("Hello from the ESP32-S3!");
  Serial.println("If you can read this, upload + Serial Monitor work.");
}

void loop() {
  static int n = 0;
  Serial.printf("Alive %d\n", n++);
  rgbLedWrite(LED_PIN, 0, 40, 0);   // green
  delay(500);
  rgbLedWrite(LED_PIN, 0, 0, 0);    // off
  delay(500);
}
