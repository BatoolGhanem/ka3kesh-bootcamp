---
title: "Motors and the Motor Driver"
short: "Motors and Driver"
part: "Day 1"
description: "Wire the two N20 motors through the DRV8833 driver, and check that each wheel spins, and spins the right way."
---

# Motors and the Motor Driver

The ESP32's pins can't power a motor. A motor driver sits between them: the ESP32 sets the direction and speed with small 3.3 V signals, and the driver switches the battery current through the motors.

## Objectives

- Wire the DRV8833 between the ESP32, the battery and both motors.
- Set a motor's direction and speed with two PWM pins.
- Check that each wheel spins the right way, and fix it when it doesn't.

## Background

### The N20 motor

A small, light DC motor with metal gears inside. The gears trade some speed for torque, the pushing power the robot needs to hold itself up. It reverses quickly, which is how the robot catches itself before it falls.

### The DRV8833 driver

The driver is the translator between the ESP32 and the motors. Driving a motor straight from a GPIO pin would burn the board.

| Driver pin | Connects to | Job |
| --- | --- | --- |
| **VM** | Battery + (7.4 V) | Powers both motors |
| **AIN1, AIN2, BIN1, BIN2** | GPIO4–7 | 3.3 V signals from the ESP32 that set speed and direction |
| **EEP** (or SLP) | 3V3 | Wakes the driver up |
| **AOUT1/2, BOUT1/2** | The motors' M1 and M2 | The switched battery current |

Each motor has two input pins. One gets a PWM signal and the other stays at 0: which one decides the direction, and the PWM duty cycle (0–255) decides the speed. The code sets up both pins with `ledcAttach(pin, 20000, 8)`: 20 kHz PWM, above what you can hear, with 8 bits of resolution.

```cpp
if (pwm > 0)      { ledcWrite(in1, pwm); ledcWrite(in2, 0); }     // forward
else if (pwm < 0) { ledcWrite(in1, 0);   ledcWrite(in2, -pwm); }  // backward
else              { ledcWrite(in1, 0);   ledcWrite(in2, 0); }     // stop
```

The two motors face opposite ways on the robot, so the right motor gets `-pwm`: the same number then turns both wheels forward.

## Activity

Put a piece of tape on one side of the robot and write **FRONT** on it. "Forward" from now on means the wheel turns so the robot rolls toward the tape.

### Step 1: Wire the motors and the driver

[![Wiring of both N20 motors, the DRV8833 and the battery to the ESP32-S3](/images/handbook/wiring-motors.webp)](/images/handbook/wiring-motors.webp){target="_blank"}

| Part pin | Goes to |
| --- | --- |
| AIN1 / AIN2 | GPIO4 / GPIO5 |
| BIN1 / BIN2 | GPIO6 / GPIO7 |
| AOUT1 / AOUT2 | Left motor M1 / M2 |
| BOUT1 / BOUT2 | Right motor M1 / M2 |
| VM / GND | Battery + / Battery − |
| GND (logic side) | − rail, to the ESP32's GND |
| EEP / SLP | + rail (3V3) |

1. Wire it as shown. **No battery yet.**
2. Ask a mentor to check the wiring, then connect the battery.
3. Lift the robot so the wheels are in the air.

### Step 2: Run the motor test

Upload the test, open the Serial Monitor at 115200, and watch each step. Press **Enter** in the Serial Monitor to run it again.

::: code-group

<<< @/snippets/handbook/test_1_motors.ino{cpp} [test_1_motors.ino]

<<< @/snippets/handbook/left_motor_only.ino{cpp} [Left motor only]

<<< @/snippets/handbook/right_motor_only.ino{cpp} [Right motor only]

:::

The *Left motor only* and *Right motor only* sketches test one motor at a time: forward 2 s, stop, backward 2 s, repeat.

::: tip Pass
Left wheel forward, then backward; right wheel forward, then backward; then both wheels roll the robot forward.
:::

::: warning If not
- **The wrong wheel moved in step 1:** swap the AOUT and BOUT connections.
- **A wheel spins the wrong way:** swap that motor's two wires (M1 and M2).
- **A wheel doesn't move:** check the battery on VM, the common GND, EEP to 3V3, and the AIN/BIN wires.
- **The board keeps restarting:** a voltage dip from the motors. Keep the speed at 150, power VM from the battery only, and join the grounds.
:::

## Task

Add a step 6 to the test: both wheels in opposite directions, so the robot spins on the spot. Then find the lowest `TEST_PWM` at which each wheel still turns. That is the motors' dead zone, and you'll meet it again as `MIN_PWM` in the robot code.
