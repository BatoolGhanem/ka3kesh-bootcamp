---
title: "Board Pinout"
short: "Board Pinout"
order: 1
description: "The header pinout of the ESP32 DevKit V1, and of the Waveshare ESP32-C6-DEV-KIT-N8 and Espressif ESP32-C6-DevKitC-1: what each board wires to its pins, which pins are free, and which to avoid."
---

# Board Pinout

The pinout below is the **ESP32 DevKit V1**. If you have one of the ESP32-C6 boards instead, open its box under [ESP32-C6 boards](#esp32-c6-boards). Check your board's pins before you wire anything. The **Pinout** button on every session page opens the same drawings, with a switch between the boards.

| Your board looks like | It is | Chip |
| --- | --- | --- |
| **Micro-USB**, 15 pins per side, *ESP-WROOM-32* module | [ESP32 DevKit V1 (30-pin)](#esp32-devkit-v1-30-pin) | ESP32 |
| Black, **one USB-C** port, *Waveshare* on the back | Waveshare ESP32-C6-DEV-KIT-N8 / N16, under [ESP32-C6 boards](#esp32-c6-boards) | ESP32-C6 |
| **Two USB-C** ports, *UART* and *USB* | Espressif ESP32-C6-DevKitC-1, under [ESP32-C6 boards](#esp32-c6-boards) | ESP32-C6 |

Each drawing has a top view (the board the right way up) and a bottom view, flipped left-to-right, for when you wire from underneath. Click a drawing to open it full size.

::: danger 3.3 V only, on every board
Every GPIO is 3.3 V. A 5 V signal on a pin, such as an encoder powered from 5 V, can damage the chip. Power the encoders and the IMU from **3V3**, or put a level shifter in between.
:::

## ESP32 DevKit V1 (30-pin)

The classic ESP32 on DOIT's DevKit V1 and its many clones. Two 15-pin rows with the antenna at the top. The silkscreen uses its own names; the drawing uses GPIO numbers:

| Silkscreen | GPIO |
| --- | --- |
| `VP`, `VN` | GPIO36, GPIO39 |
| `D34`, `D2`, ... | GPIO34, GPIO2, ... |
| `TX0`, `RX0` | GPIO1, GPIO3 |
| `TX2`, `RX2` | GPIO17, GPIO16 |

[![ESP32 DevKit V1 30-pin pinout, top view](/images/pinout/devkitv1-top.svg)](/images/pinout/devkitv1-top.svg){target="_blank"}

::: details Bottom view
[![ESP32 DevKit V1 30-pin pinout, bottom view](/images/pinout/devkitv1-bottom.svg)](/images/pinout/devkitv1-bottom.svg){target="_blank"}
:::

| Part | Pins | Note |
| --- | --- | --- |
| Blue LED | GPIO2 | A plain LED: `digitalWrite(2, HIGH)` turns it on. |
| BOOT button | GPIO0 | Not on the headers. Hold it during an upload if the IDE is stuck on *Connecting...*. |
| USB-serial bridge | GPIO1 (TX0), GPIO3 (RX0) | CP2102 or CH340, depending on the clone. `Serial` goes here. |
| EN button | EN | Not a GPIO. Low resets the chip. |
| VIN | | 5 V in (from USB, or a 5 V supply). |

::: warning Pins to avoid on the DevKit V1
- **Strapping pins GPIO0, 2, 5, 12, 15** are read at reset. GPIO12 is the worst: high at power-up and the board won't boot. Use these last.
- **GPIO34, 35, 36, 39 are inputs only**, with no internal pull-ups. Fine for encoders that have their own pull-ups; useless for the motor driver.
- **ADC2 pins** (GPIO0, 2, 4, 12–15, 25–27) can't read analog values while Wi-Fi is on. Use the ADC1 pins (GPIO32–36, 39) for the battery voltage.
:::

Good picks for the robot: **GPIO16–19, 21–23, 25–27, 32, 33** for the motor driver, and **GPIO34, 35, 36, 39** for the encoder inputs.

Source: there is no official drawing of this board and the clones differ slightly. Pin order from [mischianti.org's DevKit V1 pinout](https://mischianti.org/doit-esp32-dev-kit-v1-high-resolution-pinout-and-specs/), size from a measured board; the layout is approximate. Pin functions from Espressif's [ESP32 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf).

## ESP32-C6 boards

Two ESP32-C6 boards with the **same pinout**: the same pins in the same places, so wiring for one fits the other. Open the one you have.

:::: details Waveshare ESP32-C6-DEV-KIT-N8 / N16

The N8 and N16 differ only in flash size (8 or 16 MB). Two 16-pin headers, **J1** on the left and **J3** on the right with the antenna at the top; pin 1 of both is at the antenna end. A bare number on the silkscreen, like `4`, means GPIO4.

[![Waveshare ESP32-C6-DEV-KIT-N8 pinout, top view](/images/pinout/waveshare-c6-top.svg)](/images/pinout/waveshare-c6-top.svg){target="_blank"}

::: details Bottom view
[![Waveshare ESP32-C6-DEV-KIT-N8 pinout, bottom view](/images/pinout/waveshare-c6-bottom.svg)](/images/pinout/waveshare-c6-bottom.svg){target="_blank"}
:::

| Part | Pins | Note |
| --- | --- | --- |
| RGB LED | GPIO8 | A WS2812B addressable LED: drive it with `rgbLedWrite()`, not `digitalWrite()`. |
| BOOT button | GPIO9 | Pressed = low. |
| CH343 USB-serial bridge | GPIO16 (TX), GPIO17 (RX) | `Serial` goes here. |
| Native USB | GPIO12 (D-), GPIO13 (D+) | The chip's own USB, for debugging. |
| USB-C port | | One port for both: a hub on the board joins the CH343 and the native USB, so plugging in gives **two** serial ports. See [Arduino IDE and the ESP32 core](./arduino). |
| PWR LED | | Red, on whenever the board has power. |
| RESET button | RST (EN) | Not a GPIO. Low resets the chip. |

Source: Waveshare's [ESP32-C6-DEV-KIT-N8 wiki](https://www.waveshare.com/wiki/ESP32-C6-DEV-KIT-N8) (pinout, dimension drawing, schematic). Drawn to scale.

::::

:::: details Espressif ESP32-C6-DevKitC-1

Espressif's own board, the one the Waveshare board copies the pinout of. Same J1 and J3 headers, same pins.

[![ESP32-C6-DevKitC-1 pinout, top view](/images/pinout/devkitc1-top.svg)](/images/pinout/devkitc1-top.svg){target="_blank"}

::: details Bottom view
[![ESP32-C6-DevKitC-1 pinout, bottom view](/images/pinout/devkitc1-bottom.svg)](/images/pinout/devkitc1-bottom.svg){target="_blank"}
:::

| Part | Pins | Note |
| --- | --- | --- |
| RGB LED | GPIO8 | A WS2812-type addressable LED: `rgbLedWrite()`. |
| BOOT button | GPIO9 | Pressed = low. |
| UART port (left USB-C) | GPIO16 (TX), GPIO17 (RX) | The USB-to-UART bridge: `Serial` when you plug into this port. **Use this one.** |
| USB port (right USB-C) | GPIO12 (D-), GPIO13 (D+) | The chip's own USB, for debugging. |
| RESET button | RST (EN) | Not a GPIO. Low resets the chip. |

Source: Espressif's [ESP32-C6-DevKitC-1 user guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html) (header tables, dimension drawing). Drawn to scale.

::::

:::: details Pins to avoid on the C6 boards

::: warning Strapping pins: GPIO4, GPIO5, GPIO8, GPIO9, GPIO15
The chip reads these pins at reset to decide how to boot. A part that pulls one of them high or low at power-up (an encoder output, a driver input with a pull-down) can stop the board from booting or flashing. Use them last, and never for encoder inputs.
:::

Free on both C6 boards, nothing on the board connected to them:

| Pins | Note |
| --- | --- |
| GPIO18–GPIO23 | Six in a row on J3, pins 5–10. Good for the motor driver and the encoders. |
| GPIO0–GPIO3, GPIO6 | Also analog inputs (ADC1_CH0–CH3, CH6). Keep one free for a battery-voltage reading. |
| GPIO7, GPIO10, GPIO11 | Plain GPIOs on J1. |

Any of them can be a PWM output (LEDC), an interrupt input, or an I2C, SPI or UART pin: the ESP32-C6 routes every peripheral to any free pin, so you pick the pins in code.

::::

<small>All six drawings come from `python3 scripts/draw-pinout.py`.</small>

<!-- The robot's pin assignment (which pin goes to the driver, encoders and IMU) goes here once Ka3kesh's material fixes the wiring. -->
