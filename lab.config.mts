// Everything about this bootcamp in one place. Edit this file, then write pages in experiments/ and setup/:
// the sidebar, the Overview, the home page, link previews, the favicon and app icons all
// follow from it. Built from ECE-Birzeit/lab-template; see README.md.
import type { DefaultTheme } from 'vitepress'

type Link = DefaultTheme.SidebarItem

export default {
  code: 'Ka3kesh',
  name: 'ESP32 Balance Bot Bootcamp',

  host: 'ka3kesh.birzeit.me',
  repo: 'mabushelbaia/ka3kesh-bootcamp',

  platform: 'ESP32 · Arduino · Self-balancing robot',

  // Deep blue on white, a lighter blue that reads on the dark theme
  accent: { light: '#1e40af', dark: '#60a5fa' },

  pinout: { boards: [{ key: 'devkitv1', label: 'DevKit V1' }, { key: 'waveshare-c6', label: 'Waveshare C6' }, { key: 'devkitc1', label: 'DevKitC-1 (C6)' }], width: 1600 } as null | { boards: { key: string; label: string }[]; width: number },

  manual: null as string | null,

  analytics: 'G-K834Q72PP9',

  tagline: 'Two days, one robot: wire an ESP32 to motors, encoders and a gyro, then close the loop with PID until it stands on two wheels.',
  topics: 'Day 1: ESP32, motors and driver, encoders, gyro. Day 2: PID and balancing.',

  // Sessions that aren't written yet, listed (dimmed, without a link) in the Overview
  planned: [] as { n: number; title: string; topics: string }[],

  downloads: [
    { text: 'Arduino IDE', link: 'https://www.arduino.cc/en/software' },
    { text: 'ESP32 Arduino core', link: 'https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html' },
  ] as Link[],

  docs: [
    { text: 'Waveshare ESP32-C6-DEV-KIT-N8 wiki', link: 'https://www.waveshare.com/wiki/ESP32-C6-DEV-KIT-N8' },
    { text: 'ESP32-C6-DevKitC-1 user guide', link: 'https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html' },
    { text: 'ESP32-C6 datasheet (PDF)', link: 'https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf' },
    { text: 'ESP32 datasheet (PDF)', link: 'https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf' },
  ] as Link[],
}
