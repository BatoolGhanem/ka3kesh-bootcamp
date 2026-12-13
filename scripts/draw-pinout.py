"""Draws the Waveshare ESP32-C6-DEV-KIT-N8 / N16's two headers as SVGs, top and bottom view.

Pin data: Espressif's ESP32-C6-DevKitC-1 v1.2 header tables J1 and J3. Waveshare's board is
"compatible with the pinout of the ESP32-C6-DevKitC-1", and its own pinout image
(waveshare.com/wiki/ESP32-C6-DEV-KIT-N8) shows the same pins in the same order.
Board outline and part positions: Waveshare's dimension drawing on that wiki page (55.00 x 25.36 mm,
headers 22.86 mm apart, 2.54 mm pitch, last pin 12.00 mm from the USB end, holes 1.77 mm in).

The board is drawn to scale with one header pitch per row, so each pin's label sits on its pin.
Top view: antenna up, J1 on the left, J3 on the right, pin 1 at the antenna end.
The bottom view flips the board left-to-right.

Run from the repo root:  python3 scripts/draw-pinout.py
Writes public/images/pinout/esp32c6-top.svg and esp32c6-bottom.svg."""
import os
import sys
from html import escape

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else 'public/images/pinout'

CAT = {  # category -> (fill, text colour)
    'gnd':   ('#1f2328', '#ffffff'),
    'pwr':   ('#c62828', '#ffffff'),
    'free':  ('#1e40af', '#ffffff'),
    'board': ('#f08c00', '#ffffff'),
    'dbg':   ('#8d6e63', '#ffffff'),
    'nc':    ('#d0d5da', '#4b5158'),
}
TAG = {  # tag kind -> (fill, stroke, text)
    'use':  ('#fff1db', '#f08c00', '#8a4f00'),
    'adc':  ('#fde9a8', '#d9a400', '#6b5100'),
    'warn': ('#fde2e1', '#c62828', '#8e1b1b'),
}

def pin(name, cat, *tags):
    return (name, cat, list(tags))

def g(n, *tags):
    return pin(f'GPIO{n}', 'free', *tags)

def b(n, *tags):
    return pin(f'GPIO{n}', 'board', *tags)

GND = pin('GND', 'gnd')
NC = pin('NC', 'nc')
STRAP = ('warn', 'strapping')

# Pin 1 first, as in Espressif's tables
J1 = [pin('3V3', 'pwr'),
      pin('RST', 'dbg', ('use', 'EN: low = reset')),
      g(4, ('adc', 'ADC1_CH4'), STRAP),
      g(5, ('adc', 'ADC1_CH5'), STRAP),
      g(6, ('adc', 'ADC1_CH6')),
      g(7),
      g(0, ('adc', 'ADC1_CH0')),
      g(1, ('adc', 'ADC1_CH1')),
      b(8, ('use', 'RGB LED'), STRAP),
      g(10),
      g(11),
      g(2, ('adc', 'ADC1_CH2')),
      g(3, ('adc', 'ADC1_CH3')),
      pin('5V', 'pwr'),
      GND,
      NC]
J3 = [GND,
      b(16, ('use', 'U0TXD (Serial)')),
      b(17, ('use', 'U0RXD (Serial)')),
      g(15, STRAP),
      g(23),
      g(22),
      g(21),
      g(20),
      g(19),
      g(18),
      b(9, ('use', 'BOOT button'), STRAP),
      GND,
      b(13, ('use', 'USB D+')),
      b(12, ('use', 'USB D-')),
      GND,
      NC]

FONT = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, 'Liberation Mono', monospace"
ROW = 40                 # one header pitch
MM = ROW / 2.54          # sketch pixels per mm
BOARD_W, BOARD_H = 25.36, 55.00
PIN_X = (1.25, 24.11)    # J1, J3 column centres (22.86 mm apart), mm from the left edge (top view)
PIN_Y0 = BOARD_H - 12.00 - 15 * 2.54  # pin 1, mm from the top (antenna) edge
NAME_W = 76
CH = 7.3                 # approx char width at 11.5px mono
W = 1600
BX = (W - BOARD_W * MM) / 2   # board's left edge
BY = 180                      # board's top edge

out = []

def add(s):
    out.append(s)

def tag_w(label):
    return round(len(label) * CH + 16)

def rect(x, y, w, h, fill, stroke=None, r=0, dash=None, sw=1.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    if dash:
        s += f' stroke-dasharray="{dash}"'
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{s}/>')

def text(x, y, s, size=12, fill='#1f2328', anchor='middle', weight='600'):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" dominant-baseline="central">{escape(s)}</text>')

def at(xmm, ymm, mirror):
    """Board mm (from the top-left corner, top view) to SVG pixels."""
    x = BOARD_W - xmm if mirror else xmm
    return BX + x * MM, BY + ymm * MM

def board(view):
    """Waveshare's board from above (or below), black PCB as on the real one."""
    mirror = view == 'bottom'
    bw, bh = BOARD_W * MM, BOARD_H * MM
    add(f'<rect x="{BX:.1f}" y="{BY:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{1.0 * MM:.1f}" '
        f'fill="{"#16181b" if not mirror else "#24272c"}" stroke="#000000" stroke-width="2"'
        + (' stroke-dasharray="8 6"' if mirror else '') + '/>')
    # Mounting holes, 1.77 mm in from each edge
    for hx in (1.77, BOARD_W - 1.77):
        for hy in (1.77, BOARD_H - 1.77):
            x, y = at(hx, hy, mirror)
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.1 * MM:.1f}" fill="#d9a400"/>')
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.6 * MM:.1f}" fill="#ffffff"/>')
    # USB-C, centred on the bottom edge and sticking out past it: one port, two COM ports (hub)
    x, y = at(BOARD_W / 2, BOARD_H - 3.2, mirror)
    rect(x - 4.5 * MM, y, 9 * MM, 4.3 * MM, '#9aa4ae', '#6b7178', r=6)
    text(x, y + 4.3 * MM + 16, 'USB-C', 12, '#1f2328', weight='800')
    mx, my = at(BOARD_W / 2, 0.6, mirror)
    if mirror:
        lines = ['Seen from below,', 'flipped left-to-right:', 'J3 on the left,', 'J1 on the right.',
                 '', 'Pin 1 is still at', 'the antenna end.']
        for i, s_ in enumerate(lines):
            text(BX + bw / 2, BY + 13 * MM + i * 22, s_, 12.5, '#ffffff')
    else:
        # ESP32-C6-WROOM-1: 18 x 25.5 mm, antenna end at the top of the board
        rect(mx - 9 * MM, my, 18 * MM, 25.5 * MM, '#2b2f36', '#4b5158', r=3)
        rect(mx - 8 * MM, my + 6.3 * MM, 16 * MM, 18.6 * MM, '#c3c9cf', '#8d969e', r=3)
        text(mx, my + 3.1 * MM, 'antenna: keep clear', 11, '#c3c9cf')
        text(mx, my + 14 * MM, 'ESP32-C6', 15, '#1f2328', weight='800')
        text(mx, my + 14 * MM + 20, 'WROOM-1', 11.5, '#4b5158')
        # RGB LED (silkscreen "RGB IO8") and the power LED, either side of the USB-C
        x, y = at(4.2, 52.1, False)
        rect(x - 9, y - 9, 18, 18, '#f4f4f4', '#8d969e', r=3)
        for dx, col in ((-4, '#d93025'), (0, '#2e9d4b'), (4, '#1a73e8')):
            add(f'<circle cx="{x + dx:.1f}" cy="{y:.1f}" r="2.4" fill="{col}"/>')
        text(x, y - 20, 'RGB · GPIO8', 10, '#ffffff', weight='700')
        x, y = at(20.0, 52.4, False)
        rect(x - 6, y - 4, 12, 8, '#d93025', r=2)
        text(x + 2, y - 16, 'PWR', 10, '#ffffff', weight='700')
        # RESET (J1 side) and BOOT (J3 side), beyond the last header pins
        for xmm, lbl in ((2.6, 'RESET'), (BOARD_W - 2.6, 'BOOT · GPIO9')):
            x, y = at(xmm, BOARD_H - 7.4, False)
            rect(x - 14, y - 14, 28, 28, '#d8dde2', r=3)
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#1f2328"/>')
            text(x + (20 if xmm < BOARD_W / 2 else -20), y, lbl, 10.5, '#ffffff',
                 anchor='start' if xmm < BOARD_W / 2 else 'end', weight='700')
    # Header pins
    for col, (name, pins) in enumerate((('J1', J1), ('J3', J3))):
        for i in range(16):
            x, y = at(PIN_X[col], PIN_Y0 + i * 2.54, mirror)
            if i == 0:
                rect(x - 8, y - 8, 16, 16, '#d9a400')
            else:
                add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#d9a400"/>')
            text(x, y, str(i + 1), 8, '#2b2f36', weight='800')
        x, y = at(PIN_X[col], PIN_Y0, mirror)
        text(x, y - 34, name, 17, '#1f2328', weight='800')

def labels(view):
    mirror = view == 'bottom'
    for col, pins in enumerate((J1, J3)):
        for i, p in enumerate(pins):
            x, y = at(PIN_X[col], PIN_Y0 + i * 2.54, mirror)
            left = x < W / 2
            d = -1 if left else 1
            edge = BX if left else BX + BOARD_W * MM
            nx = edge + d * (18 + NAME_W / 2)
            add(f'<line x1="{x + d * 9:.1f}" y1="{y:.1f}" x2="{nx - d * NAME_W / 2:.1f}" y2="{y:.1f}" stroke="#8d969e" stroke-width="1.5"/>')
            name, cat, tags = p
            fill, fg = CAT[cat]
            rect(nx - NAME_W / 2, y - 12, NAME_W, 24, fill, r=12)
            text(nx, y, name, 13, fg, weight='700')
            tx = nx + d * (NAME_W / 2 + 8)
            for kind, lbl in tags:
                w = tag_w(lbl)
                tf, ts, tfg = TAG[kind]
                lx = tx - w if d < 0 else tx
                rect(lx, y - 10, w, 20, tf, ts, r=4)
                text(lx + w / 2, y, lbl, 11.5, tfg)
                tx += d * (w + 6)

VIEWS = {'top': 'top view (component side)', 'bottom': 'bottom view (solder side)'}
NOTES = [
    'Every GPIO is 3.3 V only: never connect a 5 V signal (encoder, sensor, driver output) straight to a pin.',
    'Any free GPIO can be a PWM output (LEDC), I2C, SPI or UART pin: the GPIO matrix routes them.',
    'Strapping pins (GPIO4, 5, 8, 9, 15) are read at reset: keep parts that pull them high or low off them.',
    'GPIO12/13 (native USB) and GPIO16/17 (CH343 serial) both reach the one USB-C port through a hub. Leave them free.',
]

def draw(view):
    out.clear()
    legend_y = BY + BOARD_H * MM + 110
    H = int(legend_y + 140 + len(NOTES) * 30 + 50)
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    text(60, 62, 'ESP32-C6-DEV-KIT-N8 / N16', 34, '#1f2328', anchor='start', weight='800')
    text(60, 98, f'Headers J1 and J3, {VIEWS[view]}', 16, '#4b5158', anchor='start')
    text(W - 60, 62, 'KA3KESH', 22, '#1e40af', anchor='end', weight='800')
    text(W - 60, 92, 'ka3kesh.birzeit.me/setup/pinout', 13, '#4b5158', anchor='end')
    board(view)
    labels(view)

    add(f'<rect x="0" y="{legend_y - 40:.1f}" width="{W}" height="{H - legend_y + 40:.1f}" fill="#f3f5f7"/>')
    items = [('gnd', 'Ground'), ('pwr', 'Power'), ('free', 'Free GPIO'),
             ('board', 'GPIO wired on the board'), ('dbg', 'Reset'), ('nc', 'Not connected')]
    for i, (cat, lbl) in enumerate(items):
        x, y = 60 + (i // 3) * 360, legend_y + (i % 3) * 38
        rect(x, y - 11, 46, 22, CAT[cat][0], r=11)
        text(x + 62, y, lbl, 15, '#1f2328', anchor='start')
    tagitems = [('use', 'BOOT button', 'What the board wires to it'), ('adc', 'ADC1_CH0', 'Analog input'),
                ('warn', 'strapping', 'Read at reset: take care')]
    for i, (kind, sample, lbl) in enumerate(tagitems):
        x, y = 820, legend_y + i * 38
        fill, stroke, fg = TAG[kind]
        w = tag_w(sample)
        rect(x, y - 10, w, 20, fill, stroke, r=4)
        text(x + w / 2, y, sample, 11.5, fg)
        text(x + w + 14, y, lbl, 15, '#1f2328', anchor='start')
    for i, s in enumerate(NOTES):
        text(60, legend_y + 130 + i * 30, s, 14, '#1f2328', anchor='start')
    text(60, H - 30, 'Source: Espressif ESP32-C6-DevKitC-1 header tables (same pinout); Waveshare ESP32-C6-DEV-KIT-N8 wiki pinout and dimension drawing. To scale.', 12, '#6b7178', anchor='start', weight='500')
    add('</svg>')
    return '\n'.join(out)

os.makedirs(OUT_DIR, exist_ok=True)
for view in VIEWS:
    path = f'{OUT_DIR}/esp32c6-{view}.svg'
    open(path, 'w').write(draw(view))
    print('wrote', path)
