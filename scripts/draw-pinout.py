"""Draws the ESP32-C6-DevKitC-1's J1 and J3 headers as SVGs, top and bottom view.

Pin data: Espressif's ESP32-C6-DevKitC-1 v1.2 user guide, "Header Block" tables J1 and J3
(docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html).
Board outline and part positions: Espressif's dimension drawing, esp32-c6-devkitc-1-dimensions_v1.2.pdf
(25.40 x 51.80 mm, headers 22.86 mm apart, 2.54 mm pitch, last pin 12.125 mm from the USB end,
module antenna 6.35 mm past the top edge). The style follows encs4110's scripts/draw-pinout.py.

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
BOARD_W, BOARD_H = 25.40, 51.80
PIN_X = (1.27, 24.13)    # J1, J3 column centres, mm from the left edge (top view)
PIN_Y0 = BOARD_H - 12.125 - 15 * 2.54  # pin 1, mm from the top (antenna) edge
NAME_W = 76
CH = 7.3                 # approx char width at 11.5px mono
W = 1600
BX = (W - BOARD_W * MM) / 2   # board's left edge
BY = 260                      # board's top edge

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
    mirror = view == 'bottom'
    dash = '8 6' if mirror else None
    # Module: 18 mm wide, centred, antenna 6.35 mm past the top edge; WROOM-1 is 25.5 mm long
    mx, my = at(BOARD_W / 2, -6.35, False)
    if not mirror:
        rect(mx - 9 * MM, my, 18 * MM, 25.5 * MM, '#c3c9cf', '#8d969e', r=4)
        rect(mx - 9 * MM, my, 18 * MM, 7.5 * MM, '#e3e7ea', '#8d969e', r=4)
        text(mx, my + 3.75 * MM, 'antenna: keep clear', 11, '#4b5158')
    else:
        rect(mx - 9 * MM, my, 18 * MM, 6.35 * MM, '#e3e7ea', '#8d969e', r=4)
        text(mx, my + 3.2 * MM, 'antenna', 11, '#4b5158')
    # The board itself (drawn after the antenna so the bottom view covers the module)
    x0, y0 = BX, BY
    add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{BOARD_W * MM:.1f}" height="{BOARD_H * MM:.1f}" rx="8" '
        f'fill="{"#1d4ed8" if not mirror else "#2563eb"}" stroke="#1e3a8a" stroke-width="2"'
        + (f' stroke-dasharray="{dash}"' if dash else '') + ' fill-opacity="0.92"/>')
    if not mirror:
        rect(mx - 9 * MM, y0, 18 * MM, (25.5 - 6.35) * MM, '#c3c9cf', '#8d969e', r=3)
        text(mx, y0 + 9 * MM, 'ESP32-C6', 15, '#1f2328', weight='800')
        text(mx, y0 + 9 * MM + 20, 'WROOM-1', 11.5, '#4b5158')
        # RGB LED (silkscreen "RGB@IO8"), RESET and BOOT buttons, from the dimension drawing
        x, y = at(6.5, 33.7, False)
        rect(x - 10, y - 10, 20, 20, '#f4f4f4', '#8d969e', r=3)
        for dx, col in ((-4, '#d93025'), (0, '#2e9d4b'), (4, '#1a73e8')):
            add(f'<circle cx="{x + dx:.1f}" cy="{y:.1f}" r="2.6" fill="{col}"/>')
        text(x + 16, y - 7, 'RGB LED', 10.5, '#ffffff', anchor='start', weight='700')
        text(x + 16, y + 8, 'GPIO8', 10, '#dbe6fe', anchor='start')
        for xmm, lbl, sub in ((7.7, 'RESET', ''), (17.8, 'BOOT', 'GPIO9')):
            x, y = at(xmm, 39.1, False)
            rect(x - 16, y - 12, 32, 24, '#d8dde2', r=3)
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="#f4f4f4" stroke="#8d969e"/>')
            text(x, y - 22, lbl, 10.5, '#ffffff', weight='700')
            if sub:
                text(x, y + 22, sub, 10, '#dbe6fe')
    else:
        lines = ['Seen from below,', 'flipped left-to-right:', 'J3 on the left,', 'J1 on the right.',
                 '', 'Pin 1 is still at', 'the antenna end.']
        for i, s_ in enumerate(lines):
            text(BX + BOARD_W * MM / 2, BY + 13 * MM + i * 22, s_, 12.5, '#ffffff')
    # Two USB-C ports at the bottom edge: UART bridge on the left, native USB on the right (top view)
    for xa, xb, lbl in ((1.0, 10.1, 'UART'), (15.4, 24.4, 'USB')):
        xl, y = at(xa, 45.0, mirror)
        xr, _ = at(xb, 45.0, mirror)
        left = min(xl, xr)
        rect(left, y, abs(xr - xl), 7.4 * MM, '#9aa4ae', '#6b7178', r=6)
        text(left + abs(xr - xl) / 2, y + 3.7 * MM, f'{lbl} (USB-C)', 11, '#1f2328', weight='800')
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
    'GPIO12 and GPIO13 are the native USB port; GPIO16 and GPIO17 go to the UART port. Leave them free.',
]

def draw(view):
    out.clear()
    legend_y = BY + BOARD_H * MM + 110
    H = int(legend_y + 140 + len(NOTES) * 30 + 50)
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    text(60, 62, 'ESP32-C6-DevKitC-1', 34, '#1f2328', anchor='start', weight='800')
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
    text(60, H - 30, 'Source: Espressif ESP32-C6-DevKitC-1 v1.2 user guide (header tables) and dimension drawing. Board drawn to scale.', 12, '#6b7178', anchor='start', weight='500')
    add('</svg>')
    return '\n'.join(out)

os.makedirs(OUT_DIR, exist_ok=True)
for view in VIEWS:
    path = f'{OUT_DIR}/esp32c6-{view}.svg'
    open(path, 'w').write(draw(view))
    print('wrote', path)
