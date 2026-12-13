---
title: "Arduino IDE and the ESP32 Core"
short: "Arduino IDE"
order: 0
description: "Install the Arduino IDE and Espressif's ESP32 core, pick the ESP32-C6 board and its port, and flash a first sketch that blinks the on-board RGB LED."
---

# Arduino IDE and the ESP32 Core

Every session is programmed in the Arduino IDE. Do this at home before Day 1: the downloads are large, and the first compile takes a few minutes.

## 1. Install the Arduino IDE

Download **Arduino IDE 2** for your system from [arduino.cc/en/software](https://www.arduino.cc/en/software) and install it with the default options. On Windows, accept the driver prompts during the install.

## 2. Add the ESP32 core

The IDE knows nothing about the ESP32 until you install Espressif's core.

1. Open **File → Preferences** (on macOS, **Arduino IDE → Settings**).
2. In **Additional boards manager URLs**, paste:

   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```

3. Click **OK**, then open the **Boards Manager** (the second icon in the left sidebar).
4. Search for **esp32** and install **esp32 by Espressif Systems**, the latest 3.x version. It is several hundred megabytes; let it finish.

::: tip Not "Arduino ESP32 Boards"
The Boards Manager also lists *Arduino ESP32 Boards* by Arduino. That one is for Arduino's own Nano ESP32 and has no ESP32-C6. Install the one **by Espressif Systems**.
:::

## 3. Connect the board

Plug the board into your computer with a USB-C **data** cable. The red **PWR** LED lights up.

The board has one USB-C port but two chips behind it, joined by a small hub, so your computer sees **two** serial ports:

| Port | What it is | Use it for |
| --- | --- | --- |
| **CH343** (Windows: *USB-Enhanced-SERIAL CH343*; macOS: `/dev/cu.wchusbserial…`) | The USB-to-serial bridge on GPIO16/17 | Uploading and the Serial Monitor. **Pick this one.** |
| **USB JTAG/serial debug unit** (macOS: `/dev/cu.usbmodem…`) | The ESP32-C6's own USB on GPIO12/13 | Debugging; not needed in the bootcamp |

If no CH343 port appears, try another cable first: many USB-C cables only carry power. Then install the CH343 driver from the *Resources* section of [Waveshare's wiki](https://www.waveshare.com/wiki/ESP32-C6-DEV-KIT-N8) and plug the board in again.

## 4. Pick the board and port

1. **Tools → Board → esp32 → ESP32C6 Dev Module**. Typing `c6` in the board search finds it fast.
2. **Tools → Port →** the CH343 port from step 3.
3. Leave the other **Tools** settings at their defaults. *USB CDC On Boot* stays **Disabled**, so `Serial` goes to the CH343 port.

## 5. Flash a first sketch

Create a new sketch, replace its contents with this, and click **Upload** (the right-arrow button).

<<< @/snippets/setup/first-sketch.ino{cpp}

The first compile is slow; later ones are quicker. When the IDE prints *Hard resetting via RTS pin...*, the upload is done: the on-board LED cycles red, green, blue.

Open **Tools → Serial Monitor**, set the speed at the bottom right to **115200 baud**, and you should see `tick` twice a second. Press the board's **RESET** button to see the first line again.

That's the whole toolchain. Bring this laptop, the cable and the board to Day 1.

::: details Common problems
| Symptom | Cause and fix |
| --- | --- |
| No port appears | Charge-only cable, or no CH343 driver. Try another cable, then install the driver (step 3). |
| *Failed to connect to ESP32-C6* | The board didn't enter download mode. Hold **BOOT**, press and release **RESET**, release **BOOT**, then upload again. |
| *ESP32C6 Dev Module* is not in the list | The core isn't installed, or you installed *Arduino ESP32 Boards*. Redo step 2. |
| `'rgbLedWrite' was not declared in this scope` | An old ESP32 core. Update *esp32 by Espressif Systems* in the Boards Manager. |
| Upload works but the Serial Monitor is empty or garbled | Wrong port (pick the CH343 one) or wrong speed (115200). |
| A Windows username with non-English characters breaks the compile | Known Arduino issue with the sketch path; save sketches in a folder like `C:\arduino`. |
:::
