---
title: "Arduino IDE and the ESP32 Core"
short: "Arduino IDE"
order: 0
description: "Install the Arduino IDE and Espressif's ESP32 core, pick your board and its port, and flash a first sketch that blinks the on-board LED."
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
The Boards Manager also lists *Arduino ESP32 Boards* by Arduino. That one is only for Arduino's own boards, such as the Nano ESP32. Install the one **by Espressif Systems**.
:::

## 3. Connect the board

Plug the board in with a **data** cable: many USB cables only carry power. What shows up depends on the board ([which one is mine?](./pinout)):

| Board | Plug into | The port to pick |
| --- | --- | --- |
| **ESP32-S3-DevKitC-1** (the kit) | The USB-C port marked **UART** (on the left with the antenna up). | The one port that appears: *USB-Enhanced-SERIAL CH343* or *CP210x* on Windows, `/dev/cu.wchusbserial…` or `/dev/cu.usbserial…` on macOS. |
| **Waveshare ESP32-C6-DEV-KIT** | Its one USB-C port. A hub on the board makes **two** serial ports appear. | The **CH343** one (Windows: *USB-Enhanced-SERIAL CH343*; macOS: `/dev/cu.wchusbserial…`). The other, *USB JTAG/serial debug unit*, is for debugging. |
| **ESP32-C6-DevKitC-1** | The USB-C port marked **UART** (on the left with the antenna up). | The one port that appears (macOS: `/dev/cu.usbserial…` or similar). |
| **ESP32 DevKit V1** | Its micro-USB port. | The one port that appears: *Silicon Labs CP210x* or *USB-SERIAL CH340*, depending on the clone. |

If no port appears, try another cable first. Still nothing? Read the name on the small chip next to the USB port, install its driver, and plug the board in again:

- **CH343, CH340 or CH9102** (WCH chips): the driver is linked in the *Resources* section of [Waveshare's wiki](https://www.waveshare.com/wiki/ESP32-C6-DEV-KIT-N8).
- **CP2102 or CP2102N** (Silicon Labs): the [CP210x driver](https://www.silabs.com/developer-tools/usb-to-uart-bridge-vcp-drivers).

## 4. Pick the board and port

1. **Tools → Board → esp32 →**
   - **ESP32S3 Dev Module** for the kit's ESP32-S3-DevKitC-1 (type `s3` in the board search),
   - **ESP32C6 Dev Module** for either C6 board (type `c6` in the board search),
   - **ESP32 Dev Module** for the DevKit V1.
2. **Tools → Port →** the port from step 3.
3. Leave the other **Tools** settings at their defaults. *USB CDC On Boot* stays **Disabled**, so `Serial` goes to the UART port. (If you plug the S3 into its **USB** port instead, set *USB CDC On Boot* to **Enabled**.)

## 5. Flash a first sketch

Create a new sketch, replace its contents with the one for your board, and click **Upload** (the right-arrow button).

::: code-group

<<< @/snippets/handbook/test_0_esp32.ino{cpp} [ESP32-S3 (kit)]

<<< @/snippets/setup/first-sketch-c6.ino{cpp} [ESP32-C6 boards]

<<< @/snippets/setup/first-sketch-v1.ino{cpp} [DevKit V1]

:::

The first compile is slow; later ones are quicker. When the IDE prints *Hard resetting via RTS pin...*, the upload is done: the S3's LED blinks green; the C6 boards' LED cycles red, green, blue; the DevKit V1's blue LED blinks.

Open **Tools → Serial Monitor**, set the speed at the bottom right to **115200 baud**, and you should see `Alive 0, 1, 2…` on the S3, or `tick` once per cycle on the other boards. Press the board's **RESET** (or **EN**) button to see the first line again.

That's the whole toolchain. Bring this laptop, the cable and the board to Day 1.

::: details Common problems
| Symptom | Cause and fix |
| --- | --- |
| No port appears | Charge-only cable, or no CH343 driver. Try another cable, then install the driver (step 3). |
| Stuck on *Connecting...*, then *Failed to connect* | The board didn't enter download mode. Hold **BOOT** while the IDE says *Connecting...*, release it when the upload starts. Common on DevKit V1 clones. |
| The S3's LED stays dark | Your board is a v1.1: its LED is on GPIO38. Change `LED_PIN` to 38. |
| *ESP32C6 Dev Module* is not in the list | The core isn't installed, or you installed *Arduino ESP32 Boards*. Redo step 2. |
| *A fatal error occurred: This chip is ESP32-S3, not ESP32-C6* (or the reverse) | The board picked in step 4 doesn't match your board. |
| `'rgbLedWrite' was not declared in this scope` | An old ESP32 core. Update *esp32 by Espressif Systems* in the Boards Manager. |
| Upload works but the Serial Monitor is empty or garbled | Wrong port (on the Waveshare board, pick the CH343 one) or wrong speed (115200). |
| A Windows username with non-English characters breaks the compile | Known Arduino issue with the sketch path; save sketches in a folder like `C:\arduino`. |
:::
