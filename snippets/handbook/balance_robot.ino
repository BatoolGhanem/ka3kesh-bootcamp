// =====================================================================
// ESP32 Balancing Robot - PID + stay-in-place (encoder) control
// Hardware: ESP32-S3 DevKitC-1, MPU6050, DRV8833, 2x N20 motors w/ encoder
// Control: USB cable -> web page (pid_dashboard.html) using Web Serial
// Arduino-ESP32 core 3.x (uses ledcAttach / ledcWrite(pin, duty))
// =====================================================================
//
// BOARD: ESP32-S3 DevKitC-1 (the one with 2x USB-C)
// Arduino IDE: Tools > Board > "ESP32S3 Dev Module"
// Plug the cable into the port marked "UART" (or "COM").
//
// PINOUT
// MPU6050   VCC -> 3V3   GND -> GND   SDA -> GPIO8   SCL -> GPIO9
// DRV8833   AIN1 -> GPIO4  AIN2 -> GPIO5    BIN1 -> GPIO6  BIN2 -> GPIO7
//           VM -> battery +   GND -> battery - AND ESP32 GND
// Encoders  Left: A -> GPIO15  B -> GPIO16    Right: A -> GPIO17  B -> GPIO18
//           VCC -> 3V3   GND -> GND
//
// HOW IT STAYS IN PLACE
// Inner loop (200 Hz): PID on the tilt angle -> keeps it upright
// Outer loop (50 Hz): wheel speed + position -> nudges the target angle
//   rolling forward -> target leans back a little -> robot stops
//   drifted away    -> target leans toward home   -> robot comes back
// =====================================================================

#include <Wire.h>

// ---------- pins ----------
const int AIN1 = 4, AIN2 = 5;       // left motor
const int BIN1 = 6, BIN2 = 7;       // right motor
const int ENC_L_A = 15, ENC_L_B = 16;
const int ENC_R_A = 17, ENC_R_B = 18;
const int SDA_PIN = 8, SCL_PIN = 9;
const int MPU = 0x68;

// ---------- angle PID (changed live from the web page) ----------
float Kp = 20.0;     // PWM per degree of tilt
float Ki = 0.0;      // PWM per (degree * second)
float Kd = 0.6;      // PWM per (degree / second)
float setpoint = 0;  // the "upright" angle
bool enabled = false;

// ---------- stay-in-place loop ----------
// Commands: kv 1.0 | kx 0.2 | mv 0   (also sliders on the web page)
float Kv = 1.0;      // speed gain: higher = stops rolling faster
float Kx = 0.2;      // position gain: higher = returns to its start spot harder
float moveSpeed = 0; // wanted speed in counts/s (0 = stay still, + forward, - back)
const float MAX_LEAN = 6.0;   // outer loop may shift the target by at most 6 deg
// Push the robot FORWARD by hand: "pos" must go UP. If it goes down -> ENC_DIR = -1
int ENC_DIR = 1;

// ---------- settings ----------
const int   MIN_PWM    = 150;    // N20 dead zone: below this the motor won't turn
const float FALL_ANGLE = 35;     // motors off past this tilt
const float ALPHA      = 0.98;   // complementary filter (trust gyro 98%)
const uint32_t LOOP_US = 5000;   // 200 Hz control loop
int   MOTOR_DIR = -1;
float ANGLE_DIR = 1;

// ---------- state ----------
volatile long encL = 0, encR = 0;
float angle = 0, gyroBias = 0, integ = 0;
float P = 0, I = 0, D = 0, out = 0;
bool fallen = true;
long posHome = 0;                // encoder position where balancing started
float pos = 0, speedF = 0;       // position (counts) and speed (counts/s)
float lean = 0;                  // target shift from the outer loop (deg)

void IRAM_ATTR isrL() { encL += digitalRead(ENC_L_B) ? 1 : -1; }
void IRAM_ATTR isrR() { encR += digitalRead(ENC_R_B) ? -1 : 1; }   // mirrored side

long wheelPos() { return ((encL + encR) / 2) * ENC_DIR; }
void resetHome() { posHome = wheelPos(); speedF = 0; lean = 0; }

// ---------- MPU6050 (no library needed) ----------
void mpuWrite(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(MPU); Wire.write(reg); Wire.write(val); Wire.endTransmission();
}

void readMPU(float &ay, float &az, float &gx) {
  Wire.beginTransmission(MPU); Wire.write(0x3B); Wire.endTransmission(false);
  Wire.requestFrom(MPU, 14);
  int16_t d[7];
  for (int i = 0; i < 7; i++) d[i] = (Wire.read() << 8) | Wire.read();
  ay = d[1];
  az = d[2];
  gx = d[4] / 65.5;      // deg/s
}

// ---------- motors ----------
void setMotor(int in1, int in2, int pwm) {
  pwm = constrain(pwm, -255, 255);
  if (pwm > 0)      { ledcWrite(in1, pwm); ledcWrite(in2, 0); }
  else if (pwm < 0) { ledcWrite(in1, 0);   ledcWrite(in2, -pwm); }
  else              { ledcWrite(in1, 0);   ledcWrite(in2, 0); }
}

void drive(float u) {
  int pwm = 0;
  if (fabs(u) > 0.5) pwm = (u > 0 ? 1 : -1) * (MIN_PWM + (int)fabs(u));
  pwm *= MOTOR_DIR;
  setMotor(AIN1, AIN2, pwm);
  setMotor(BIN1, BIN2, -pwm);   // right motor faces the other way
}

// ---------- commands ----------
// kp 20 | ki 5 | kd 0.6 | sp 1.5 | en 1 | en 0 | zero | kv 1 | kx 0.2 | mv 0
void handleCommand(String c) {
  c.trim();
  if (c.startsWith("kp ")) Kp = c.substring(3).toFloat();
  else if (c.startsWith("ki ")) { Ki = c.substring(3).toFloat(); integ = 0; }
  else if (c.startsWith("kd ")) Kd = c.substring(3).toFloat();
  else if (c.startsWith("sp ")) setpoint = c.substring(3).toFloat();
  else if (c.startsWith("en ")) { enabled = c.substring(3).toInt() == 1; integ = 0; resetHome(); }
  else if (c == "zero") setpoint = angle;
  else if (c.startsWith("kv ")) Kv = c.substring(3).toFloat();
  else if (c.startsWith("kx ")) Kx = c.substring(3).toFloat();
  else if (c.startsWith("mv ")) { moveSpeed = c.substring(3).toFloat(); if (moveSpeed == 0) resetHome(); }
  Serial.printf("K,%.2f,%.2f,%.3f,%.2f,%d,%.2f,%.2f,%.0f\n", Kp, Ki, Kd, setpoint, enabled, Kv, Kx, moveSpeed);
}

void readSerial() {
  static String buf;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n') { handleCommand(buf); buf = ""; }
    else if (buf.length() < 40) buf += ch;
  }
}

// ---------- setup ----------
void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  Wire.setClock(400000);

  mpuWrite(0x6B, 0x00);   // wake up
  mpuWrite(0x1A, 0x03);   // low-pass filter ~44 Hz
  mpuWrite(0x1B, 0x08);   // gyro +-500 deg/s
  mpuWrite(0x1C, 0x00);   // accel +-2 g

  for (int p : {AIN1, AIN2, BIN1, BIN2}) ledcAttach(p, 20000, 8);
  drive(0);

  pinMode(ENC_L_A, INPUT_PULLUP); pinMode(ENC_L_B, INPUT_PULLUP);
  pinMode(ENC_R_A, INPUT_PULLUP); pinMode(ENC_R_B, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(ENC_L_A), isrL, RISING);
  attachInterrupt(digitalPinToInterrupt(ENC_R_A), isrR, RISING);

  // gyro calibration: keep the robot STILL for 1 second
  float ay, az, gx, sum = 0;
  for (int i = 0; i < 400; i++) { readMPU(ay, az, gx); sum += gx; delay(2); }
  gyroBias = sum / 400;
  readMPU(ay, az, gx);
  angle = atan2(ay, az) * RAD_TO_DEG * ANGLE_DIR;
  resetHome();

  Serial.println("READY");
}

// ---------- main loop: 200 Hz ----------
void loop() {
  readSerial();

  static uint32_t last = micros();
  uint32_t now = micros();
  if (now - last < LOOP_US) return;
  float dt = (now - last) / 1e6;
  last = now;

  // 1) measure the tilt angle
  float ay, az, gx;
  readMPU(ay, az, gx);
  float rate     = (gx - gyroBias) * ANGLE_DIR;
  float accAngle = atan2(ay, az) * RAD_TO_DEG * ANGLE_DIR;
  angle = ALPHA * (angle + rate * dt) + (1 - ALPHA) * accAngle;

  // 2) OUTER LOOP every 20 ms: wheel speed + position -> lean
  static int oc = 0;
  static long lastPos = 0;
  if (++oc >= 4) {
    oc = 0;
    long p = wheelPos();
    float spd = (p - lastPos) / (4 * LOOP_US / 1e6);   // counts per second
    lastPos = p;
    speedF = 0.8 * speedF + 0.2 * spd;                 // smooth it
    if (moveSpeed != 0) posHome += moveSpeed * 0.02;   // moving: home travels with us
    pos = p - posHome;                                 // + = drifted forward
    float want = Kv * (speedF - moveSpeed) / 100.0 + Kx * pos / 100.0;
    lean = constrain(want, -MAX_LEAN, MAX_LEAN);
  }

  // 3) INNER LOOP: angle PID, target = setpoint - lean
  float target = setpoint - lean;
  float err = angle - target;            // + = falling forward
  if (fabs(angle - setpoint) > FALL_ANGLE) fallen = true;
  if (fallen && fabs(angle - setpoint) < 3) { fallen = false; resetHome(); integ = 0; }

  if (enabled && !fallen) {
    integ += err * dt;
    if (Ki > 0) integ = constrain(integ, -150 / Ki, 150 / Ki);
    P = Kp * err;
    I = Ki * integ;
    D = Kd * rate;
    out = constrain(P + I + D, -255, 255);
  } else {
    integ = 0; P = I = D = out = 0;
  }
  drive(out);

  // 4) send data (50 Hz). Last 3 values: pos, speed, lean
  static int n = 0;
  if (++n >= 4) {
    n = 0;
    Serial.printf("D,%.2f,%.2f,%.1f,%.1f,%.1f,%.1f,%ld,%ld,%d,%.0f,%.0f,%.2f\n",
                  angle, setpoint, P, I, D, out, encL, encR, (int)fallen,
                  pos, speedF, lean);
  }
}
