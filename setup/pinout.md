---
title: "Board Pinout"
short: "Board Pinout"
order: 0
description: "The ESP32-C6-DevKitC-1's J1 and J3 headers from above and below, what the board already wires to its pins, which pins are free, and which to avoid."
---

# Board Pinout

The bootcamp uses Espressif's **ESP32-C6-DevKitC-1**. Check this page before you wire anything: where each pin is on the board's two headers, what the board already connects to its pins, and which pins are safe for the motors, encoders and gyro. The full details are in Espressif's [ESP32-C6-DevKitC-1 user guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html) and the [ESP32-C6 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf).

## The headers

The board has two 16-pin headers, one along each long edge. With the antenna at the top and the two USB-C ports at the bottom, **J1** is on the left and **J3** on the right. Pin 1 of both headers is at the antenna end. The pin names are also printed next to the pins on the board: a bare number like `4` means GPIO4.

### Top view (component side)

Use this when you look at the board the normal way up, the module and buttons facing you.

[![ESP32-C6-DevKitC-1 J1 and J3 header pinout, top view](/images/pinout/esp32c6-top.svg)](/images/pinout/esp32c6-top.svg){target="_blank"}

### Bottom view (solder side)

Use this when you wire from underneath, for example with female jumper wires on the pins below the board. The board is flipped left-to-right: J3 is now on the left, J1 on the right.

[![ESP32-C6-DevKitC-1 J1 and J3 header pinout, bottom view](/images/pinout/esp32c6-bottom.svg)](/images/pinout/esp32c6-bottom.svg){target="_blank"}

<small>Click a drawing to open it full size, or download the [top view](/images/pinout/esp32c6-top.svg){target="_self" download=""} and [bottom view](/images/pinout/esp32c6-bottom.svg){target="_self" download=""}. Drawn from Espressif's header tables and dimension drawing (board v1.2) by `python3 scripts/draw-pinout.py`.</small>

## Wired on the board

These pins already connect to something on the board. Use them for that part, or read the note before reusing them.

| Part | Pins | Note |
| --- | --- | --- |
| RGB LED | GPIO8 | An addressable LED (WS2812 type), not a plain LED: drive it with `rgbLedWrite()`, not `digitalWrite()`. |
| BOOT button | GPIO9 | Pressed = low. Hold it while you press RESET to force download mode. |
| UART port (USB-C, left) | GPIO16 (TX), GPIO17 (RX) | The USB-to-UART bridge: `Serial` when you plug into this port. |
| USB port (USB-C, right) | GPIO12 (D-), GPIO13 (D+) | The chip's own USB: flashing, `Serial` over USB CDC, and JTAG debugging. |
| RESET button | RST (EN) | Not a GPIO. Low resets the chip. |

## Pins to avoid

::: warning Strapping pins: GPIO4, GPIO5, GPIO8, GPIO9, GPIO15
The chip reads these pins at reset to decide how to boot. A part that pulls one of them high or low at power-up (an encoder output, a driver input with a pull-down) can stop the board from booting or flashing. Use them last, and never for encoder inputs.
:::

::: danger 3.3 V only
Every GPIO is 3.3 V. A 5 V signal on a pin, such as an encoder powered from 5 V, can damage the chip. Power the encoders and the IMU from **3V3**, or put a level shifter in between.
:::

## Free for your circuits

Nothing on the board connects to these, so they're the safest picks:

| Pins | Note |
| --- | --- |
| GPIO18–GPIO23 | Six in a row on J3, pins 5–10. Good for the motor driver and the encoders. |
| GPIO0–GPIO3, GPIO6 | Also ADC inputs: ADC1_CH0–CH3 and CH6. Keep one free for a battery-voltage reading. |
| GPIO7, GPIO10, GPIO11 | Plain GPIOs on J1. |

Any of them can be a PWM output (the LEDC peripheral), an interrupt input, or an I2C, SPI or UART pin: the ESP32-C6's GPIO matrix routes every peripheral to any free pin, so you pick the pins in code.

<!-- The robot's pin assignment (which pin goes to the driver, encoders and IMU) goes here once Ka3kesh's material fixes the wiring. -->
