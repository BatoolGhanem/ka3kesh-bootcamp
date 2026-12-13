---
title: "Troubleshooting"
short: "Troubleshooting"
order: 3
description: "The common problems with the balancing robot, from a board that isn't detected to a robot that rolls away, and how to fix each."
---

# Troubleshooting

Each session's test prints what to fix when it fails. This page collects the problems that come up most.

| Problem | Cause and fix |
| --- | --- |
| **Board not detected** | A charge-only cable, or a missing CH343 or CP210x driver. See [Arduino IDE and the ESP32 core](./arduino). |
| **Serial shows random symbols** | Wrong speed: set the Serial Monitor to 115200. A few symbols right after a reset are normal. |
| **Board keeps restarting** | A voltage dip from the motors. Lower the speed, power VM from the battery only, join the grounds, charge the batteries. |
| **One wheel doesn't move** | Check its IN pins (GPIO4/5 or GPIO6/7), its OUT wires, and EEP to 3V3. |
| **Motors don't move at all in the robot code** | Press **START motors** (or send `en 1`), hold it upright, and tilt it a little. |
| **Dashboard won't connect** | Use Chrome or Edge, and close the Serial Monitor: only one program can use the port. |
| **MPU not found** | Check SDA = GPIO8, SCL = GPIO9, VCC = 3V3. Address 0x69 means AD0 is high: connect AD0 to GND. |

For balancing problems (wobbling, buzzing, rolling away), see the [tuning guide](/experiments/exp6-tuning#tuning-guide).
