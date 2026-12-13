---
title: "Reading the Wheel Encoders"
short: "Encoders"
part: "Day 1"
description: "Wire the N20 motors' encoders, count their pulses with interrupts, and check that each counts up when its wheel turns forward."
---

# Reading the Wheel Encoders

Each N20 motor carries a small encoder that sends pulses as the shaft turns. Counting them tells the robot how far and how fast each wheel has moved, which it later uses to stop itself from rolling away while it balances.

## Objectives

- Power the encoders from 3V3 and wire their two outputs to the ESP32.
- Count pulses with an interrupt, and tell the direction from the second output.
- Check that each encoder counts **up** when its wheel turns forward.

## Background

An encoder has two outputs, **A** (C1) and **B** (C2), that pulse as the wheel turns, a quarter of a cycle apart. The order they change in gives the direction.

The sketch runs a short function, an **interrupt**, every time A rises. At that moment it reads B: high means one direction, low the other, and the count goes up or down by one.

```cpp
void IRAM_ATTR isrL() { encL += digitalRead(ENC_L_B) ? 1 : -1; }
void IRAM_ATTR isrR() { encR += digitalRead(ENC_R_B) ? -1 : 1; }   // mirrored side
```

The right motor faces the other way, so its rule is flipped: forward counts up on both sides. The counters are `volatile`, because the interrupt changes them behind the main loop's back.

::: warning 3V3, never 5 V
The encoders are powered from 3V3 so that their output pulses match the ESP32's 3.3 V logic. On 5 V they would send 5 V into the GPIO pins.
:::

## Activity

### Step 1: Wire the encoders

[![Wiring of both encoders to the ESP32-S3](/images/handbook/wiring-encoders.webp)](/images/handbook/wiring-encoders.webp){target="_blank"}

| Part pin | Goes to |
| --- | --- |
| Left C1 (A) / C2 (B) | GPIO15 / GPIO16 |
| Right C1 (A) / C2 (B) | GPIO17 / GPIO18 |
| Encoder 3V3 | + rail (3V3), never 5 V |
| Encoder GND | − rail (GND) |

1. Keep the motor wiring from [the last session](./exp2-motor-driver); the diagram hides it.
2. Add the four encoder signal wires and the encoder power.

### Step 2: Run the encoder test

Wheels in the air, battery connected. Upload, and open the Serial Monitor at 115200.

- **Part A** spins each wheel forward for one second and judges its count.
- **Part B** turns the motors off: turn the wheels by hand and watch the numbers. Send `r` to reset them to zero.

<<< @/snippets/handbook/test_2_encoders.ino{cpp} [test_2_encoders.ino]

::: tip Pass
Both encoders say **OK**. Turning a wheel forward by hand makes its number go up.
:::

::: warning If not
- **Almost no counts:** check that encoder's A wire, 3V3 and GND.
- **It counts down going forward:** swap that encoder's A and B wires.
:::

## Task

In Part B, turn one wheel exactly one full turn forward and write down the count: that's the **counts per wheel turn**. Measure your wheel's diameter, and work out how many millimetres the robot travels per count.
