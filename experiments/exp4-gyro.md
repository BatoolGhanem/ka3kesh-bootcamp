---
title: "Measuring the Tilt with the MPU6050"
short: "Gyroscope"
part: "Day 1"
description: "Wire the MPU6050 over I2C, check that it's mounted the right way, and turn its readings into a tilt angle."
---

# Measuring the Tilt with the MPU6050

The MPU6050 is a gyroscope and an accelerometer on one small board. It tells the ESP32 how far the robot leans and how fast it's tipping, and it spots a fall the instant it starts, before the robot tips over.

## Objectives

- Wire the MPU6050 to the ESP32's I2C pins.
- Read the accelerometer and the gyroscope, and turn them into a tilt angle.
- Mount the sensor so the angle goes **positive** when the robot tilts forward.

## Background

The ESP32 talks to the MPU6050 over **I2C**: two wires, SDA (data) and SCL (clock), and the sensor answers at address **0x68**. The sketches read its registers directly with the `Wire` library, no extra library needed:

| Register | Value | Meaning |
| --- | --- | --- |
| `0x6B` | `0x00` | Wake up |
| `0x1A` | `0x03` | Low-pass filter, about 44 Hz |
| `0x1B` | `0x08` | Gyro range ±500 °/s, so 65.5 counts per °/s |
| `0x1C` | `0x00` | Accelerometer range ±2 g, so 16384 counts per g |

Two sensors, two ways to the angle:

- The **accelerometer** feels gravity. Standing still, `atan2(ay, az)` gives the tilt, but it's noisy and jumps whenever the robot accelerates.
- The **gyroscope** measures how fast the robot rotates (°/s). Adding up rate × time gives the angle, smoothly, but it slowly drifts.

The robot code blends the two in a **complementary filter**: 98 % of the gyro's smooth step, and 2 % of the accelerometer, which pulls the drift back.

```cpp
angle = 0.98 * (angle + rate * dt) + 0.02 * accAngle;
```

## Activity

### Step 1: Wire and mount the MPU6050

[![Wiring of the MPU6050 to the ESP32-S3](/images/handbook/wiring-gyro.webp)](/images/handbook/wiring-gyro.webp){target="_blank"}

| Part pin | Goes to |
| --- | --- |
| VCC | + rail (3V3) |
| GND | − rail (GND) |
| SDA | GPIO8 |
| SCL | GPIO9 |

Mount the MPU **flat**, with the **X arrow** on its board pointing left–right, along the wheel axle. No battery needed for this test.

### Step 2: Run the gyro test

Upload, and open the Serial Monitor at 115200. When it asks, hold the robot upright and still, then slowly tilt the FRONT down about 20° and hold it there. It ends in a live view of the angle.

<<< @/snippets/handbook/test_3_gyro.ino{cpp} [test_3_gyro.ino]

::: tip Pass
*MPU found*, gravity about **1.00 g**, and *angle goes POSITIVE when tilting forward*.
:::

::: warning If not
- **Nothing at 0x68:** check SDA, SCL, 3V3 and GND. If the scan finds **0x69**, the AD0 pin is high: connect AD0 to GND.
- **The sensor is turned 90°:** rotate it so the X arrow runs along the axle.
- **The angle goes negative tilting forward:** that's fine, just remember it: set `ANGLE_DIR = -1` in the next sketches.
:::

Write down your `ANGLE_DIR` (1 or −1). Day 2's sketches need it.

## Task

Watch the live view's `gyro` column while the robot sits still. It isn't exactly zero: that offset is the gyro's **bias**. The robot code measures it at start-up by averaging 400 readings while the robot is still, and subtracts it. Why would the angle drift without that step?
