#!/usr/bin/env python3
"""Today's News in One Image -- Sunday 6 December 2026.

Draws a one-page newspaper front page as a deterministic 1024x1024 PNG.
Pure standard library: a hand-drawn stroke font, simple flat illustrations,
2x supersampling for smooth edges, and a small PNG encoder. No network.
Stories were gathered from the morning's reporting on 6 December 2026 and
are baked in below, each with its source and date printed on the page.
"""
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

INK = (26, 24, 22)
PAPER = (247, 242, 231)
RED = (176, 42, 32)
NAVY = (29, 58, 95)
GOLD = (196, 141, 44)
GREY = (92, 88, 80)
SKY = (188, 214, 232)
CREAM = (255, 252, 244)


def put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x, y, w, h, c):
    x, y, w, h = int(x * SS), int(y * SS), int(w * SS), int(h * SS)
    row = bytes(c) * max(0, w)
    for yy in range(max(0, y), min(CH, y + h)):
        i = (yy * CW + max(0, x)) * 3
        px[i:i + len(row)] = row[:max(0, (min(CW, x + w) - max(0, x)) * 3)]


def disc(cx, cy, r, c):
    cx, cy, r = cx * SS, cy * SS, r * SS
    for yy in range(int(cy - r), int(cy + r) + 1):
        dx = (r * r - (yy - cy) ** 2) ** 0.5 if abs(yy - cy) <= r else 0
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            put(xx, yy, c)


def line(x1, y1, x2, y2, c, thick=2.0):
    steps = max(2, int(max(abs(x2 - x1), abs(y2 - y1)) * SS * 2))
    for i in range(steps + 1):
        t = i / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for xx in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                put(xx, yy, c)


def frame(x, y, w, h, c, thick=2.0):
    line(x, y, x + w, y, c, thick)
    line(x, y + h, x + w, y + h, c, thick)
    line(x, y, x, y + h, c, thick)
    line(x + w, y, x + w, y + h, c, thick)


# Stroke font on a 4-wide, 6-tall grid; each stroke is x,y digit pairs.
GLYPHS = {
    'A': ["062046", "1434"], 'B': ["0006", "0030413203", "0334453606"],
    'C': ["401001051646"], 'D': ["0006", "003042443606"],
    'E': ["40000646", "0333"], 'F': ["400006", "0333"],
    'G': ["4010010516464323"], 'H': ["0006", "4046", "0343"],
    'I': ["1030", "2026", "1636"], 'J': ["4046361605"],
    'K': ["0006", "4003", "1346"], 'L': ["000646"],
    'M': ["0600234046"], 'N': ["06004640"],
    'O': ["103041453616050110"], 'P': ["0006", "0030413303"],
    'Q': ["103041453616050110", "3346"], 'R': ["0006", "0030413303", "2346"],
    'S': ["4010011334453616"], 'T': ["0040", "2026"],
    'U': ["000516364540"], 'V': ["002640"], 'W': ["0016233640"],
    'X': ["0046", "4006"], 'Y': ["002340", "2326"], 'Z': ["00400646"],
    '0': ["103041453616050110", "0541"], '1': ["122026", "1636"],
    '2': ["01103041330646"], '3': ["0030413313", "33453606"],
    '4': ["300343", "3036"], '5': ["40000333443606"],
    '6': ["40100105163645433303"], '7': ["004026"],
    '8': ["13011030413313", "13051636454313"],
    '9': ["06364541301001031343"],
    '.': ["2626"], ',': ["2615"], ':': ["2222", "2525"],
    ';': ["2222", "2514"], "'": ["2021"], '"': ["1011", "3031"],
    '-': ["1333"], '/': ["0640"], '(': ["311102051636"],
    ')': ["133340453626"], '&': ["4112041636452446"],
    '$': ["4010011334453616", "2026"], '!': ["2024", "2626"],
    '?': ["01103041322324", "2626"], '+': ["2323", "1323", "3333"],
    '=': ["1242", "1444"], ' ': [],
}


def text_width(s, size):
    return len(s) * size * 0.78


def draw_text(s, x, y, size, c=INK, thick=None, align='left'):
    """y is the top of the cap height; lowercase renders as small caps."""
    if thick is None:
        thick = max(1.4, size * 0.11)
    if align == 'center':
        x -= text_width(s, size) / 2
    elif align == 'right':
        x -= text_width(s, size)
    unit = size / 6.0
    cx = x
    for ch in s:
        scale = 0.74 if ch.islower() else 1.0
        strokes = GLYPHS.get(ch.upper(), [])
        base = y + size * (1 - scale)
        for stroke in strokes:
            pts = [(cx + int(stroke[i]) * unit * scale,
                    base + int(stroke[i + 1]) * unit * scale)
                   for i in range(0, len(stroke), 2)]
            if len(pts) == 1 or pts[0] == pts[-1] and len(pts) == 2:
                disc(pts[0][0], pts[0][1], thick * 0.75, c)
            for a, b in zip(pts, pts[1:]):
                line(a[0], a[1], b[0], b[1], c, thick)
        cx += size * 0.78
    return cx


def wrap(s, size, max_w):
    words, lines, cur = s.split(), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paragraph(s, x, y, size, max_w, c=INK, leading=1.45):
    for ln in wrap(s, size, max_w):
        draw_text(ln, x, y, size, c)
        y += size * leading
    return y


# ---------------- illustrations (flat scenes, one per story) ----------------

def scene_courthouse(x, y, w, h):
    rect(x, y, w, h, SKY)
    disc(x + w * 0.82, y + h * 0.2, 20, (244, 197, 84))
    rect(x, y + h * 0.78, w, h * 0.22, (120, 140, 96))
    bx, bw = x + w * 0.16, w * 0.68
    poly([(bx - 12, y + h * 0.34), (bx + bw / 2, y + h * 0.12),
          (bx + bw + 12, y + h * 0.34)], NAVY)
    rect(bx, y + h * 0.34, bw, 10, CREAM)
    for i in range(5):
        rect(bx + 14 + i * (bw - 28) / 4 - 6, y + h * 0.4, 12, h * 0.34, CREAM)
    rect(bx - 8, y + h * 0.74, bw + 16, 10, NAVY)
    line(x + w * 0.5, y + h * 0.12, x + w * 0.5, y + h * 0.02, INK, 3)
    rect(x + w * 0.5, y + h * 0.02, 34, 16, RED)
    frame(x, y, w, h, INK, 2)


def scene_tunnel(x, y, w, h):
    rect(x, y, w, h, (70, 76, 88))
    poly([(x, y + h), (x + w * 0.28, y + h * 0.3), (x + w * 0.72, y + h * 0.3),
          (x + w, y + h)], (44, 46, 52))
    # arch mouth (semicircle polygon, clipped to the panel)
    import math
    arch = [(x + w / 2 + w * 0.3 * math.cos(math.pi * i / 24),
             y + h * 0.92 - w * 0.3 * math.sin(math.pi * i / 24))
            for i in range(25)]
    poly(arch + [(x + w * 0.8, y + h * 0.92), (x + w * 0.2, y + h * 0.92)],
         (24, 22, 24))
    # flames
    for fx, fh, fc in [(0.42, 0.34, (232, 116, 36)), (0.52, 0.46, (244, 160, 44)),
                       (0.61, 0.3, (232, 84, 32))]:
        poly([(x + w * fx - 14, y + h * 0.92), (x + w * fx, y + h * (0.92 - fh)),
              (x + w * fx + 14, y + h * 0.92)], fc)
    rect(x, y + h * 0.92, w, h * 0.08, (30, 30, 34))
    line(x + w * 0.5, y + h * 0.96, x + w * 0.5, y + h, (240, 220, 140), 4)
    frame(x, y, w, h, INK, 2)


def scene_mine(x, y, w, h):
    rect(x, y, w, h, (226, 205, 168))
    poly([(x, y + h * 0.75), (x + w * 0.34, y + h * 0.18),
          (x + w * 0.62, y + h * 0.75)], (150, 108, 72))
    poly([(x + w * 0.4, y + h * 0.75), (x + w * 0.72, y + h * 0.28),
          (x + w, y + h * 0.75)], (176, 132, 88))
    disc(x + w * 0.14, y + h * 0.18, 16, (244, 197, 84))
    rect(x, y + h * 0.75, w, h * 0.25, (196, 164, 116))
    # mine entrance + rails
    rect(x + w * 0.42, y + h * 0.52, w * 0.2, h * 0.24, (40, 32, 26))
    rect(x + w * 0.4, y + h * 0.48, w * 0.24, 8, (96, 64, 40))
    line(x + w * 0.47, y + h * 0.76, x + w * 0.36, y + h, INK, 3)
    line(x + w * 0.57, y + h * 0.76, x + w * 0.68, y + h, INK, 3)
    for i in range(4):
        t = i / 3
        line(x + w * (0.45 - 0.08 * t), y + h * (0.8 + 0.18 * t),
             x + w * (0.59 + 0.08 * t), y + h * (0.8 + 0.18 * t), (96, 64, 40), 3)
    frame(x, y, w, h, INK, 2)


def scene_f1(x, y, w, h):
    rect(x, y, w, h, SKY)
    rect(x, y + h * 0.68, w, h * 0.32, (52, 52, 58))
    for i in range(6):
        rect(x + 12 + i * w / 6, y + h * 0.83, w / 12, 5, CREAM)
    # chequered flag strip
    for r in range(2):
        for i in range(10):
            if (i + r) % 2 == 0:
                rect(x + i * w / 10, y + r * 11, w / 10, 11, INK)
            else:
                rect(x + i * w / 10, y + r * 11, w / 10, 11, CREAM)
    # car
    cy = y + h * 0.62
    poly([(x + w * 0.12, cy), (x + w * 0.4, cy - h * 0.1),
          (x + w * 0.52, cy - h * 0.2), (x + w * 0.66, cy - h * 0.2),
          (x + w * 0.78, cy - h * 0.06), (x + w * 0.9, cy)], RED)
    rect(x + w * 0.08, cy - h * 0.24, 10, h * 0.2, NAVY)          # rear wing
    rect(x + w * 0.84, cy + 2, w * 0.13, 8, NAVY)                 # front wing
    disc(x + w * 0.58, cy - h * 0.22, 11, GOLD)                   # helmet
    for wx in (0.26, 0.76):
        disc(x + w * wx, cy + 8, 19, INK)
        disc(x + w * wx, cy + 8, 8, (170, 170, 175))
    frame(x, y, w, h, INK, 2)


def scene_rocket(x, y, w, h):
    rect(x, y, w, h, (24, 34, 64))
    for sx, sy in [(0.12, 0.16), (0.3, 0.08), (0.66, 0.14), (0.86, 0.3),
                   (0.2, 0.42), (0.9, 0.08), (0.76, 0.5)]:
        disc(x + w * sx, y + h * sy, 3, CREAM)
    cx = x + w * 0.5
    poly([(cx - 20, y + h * 0.72), (cx, y + h * 0.12), (cx + 20, y + h * 0.72)],
          CREAM)
    disc(cx, y + h * 0.42, 9, NAVY)
    poly([(cx - 20, y + h * 0.6), (cx - 44, y + h * 0.82), (cx - 18, y + h * 0.8)],
          RED)
    poly([(cx + 20, y + h * 0.6), (cx + 44, y + h * 0.82), (cx + 18, y + h * 0.8)],
          RED)
    poly([(cx - 13, y + h * 0.74), (cx, y + h * 0.98), (cx + 13, y + h * 0.74)],
          (244, 160, 44))
    # little satellites either side
    for sx, sy in [(0.16, 0.3), (0.84, 0.22)]:
        rect(x + w * sx - 8, y + h * sy - 6, 16, 12, GOLD)
        rect(x + w * sx - 30, y + h * sy - 4, 18, 8, SKY)
        rect(x + w * sx + 12, y + h * sy - 4, 18, 8, SKY)
    frame(x, y, w, h, INK, 2)


# ---------------- stories: reported Sunday 6 December 2026 ----------------
LEAD = dict(
    kicker="UNITED STATES - LEAD STORY",
    head="Fort Hood shooter Nidal Hasan executed by firing squad",
    body=("He killed 13 people at Fort Hood in 2009. He was pronounced "
          "dead at 1:17 p.m. Saturday after the Supreme Court rejected "
          "his final appeal."),
    source="Source: CNN - 6 December 2026",
    scene=scene_courthouse,
)
CARDS = [
    dict(kicker="CHINA",
         head="Tunnel fire in Fujian kills 26 people",
         body=("A heavy truck caught fire in the Jikeng tunnel on the "
               "Shenyang-Haikou expressway late on Friday; 26 died."),
         source="Source: Xinhua - 6 December 2026",
         scene=scene_tunnel),
    dict(kicker="PAKISTAN",
         head="Eight hostages die in mine attack",
         body=("Pakistan said all attackers were killed after eight "
               "hostages, including an Australian, died at a Balochistan "
               "copper mine."),
         source="Source: Reuters - 6 December 2026",
         scene=scene_mine),
    dict(kicker="FORMULA 1 - ABU DHABI",
         head="Hadjar takes maiden F1 pole position",
         body=("Isack Hadjar claimed his first Formula 1 pole at the Abu "
               "Dhabi Grand Prix, the season finale at Yas Marina."),
         source="Source: Formula 1 - 6 December 2026",
         scene=scene_f1),
    dict(kicker="SPACE - CALIFORNIA",
         head="SpaceX launch slips to Monday",
         body=("SpaceX moved its Falcon 9 launch from Vandenberg to "
               "Monday. It carries 32 Eutelsat satellites to low orbit."),
         source="Source: Desert Sun - 6 December 2026",
         scene=scene_rocket),
]


def card(x, y, w, h, story):
    rect(x, y, w, h, CREAM)
    frame(x, y, w, h, INK, 2)
    rect(x, y, w, 6, RED)
    story['scene'](x + 16, y + 18, 150, 104)
    tx = x + 182
    draw_text(story['kicker'], tx, y + 20, 15, RED)
    hy = y + 44
    for ln in wrap(story['head'], 22, w - 198):
        draw_text(ln, tx, hy, 22, INK)
        hy += 29
    by = paragraph(story['body'], x + 16, y + 126, 16, w - 32, INK, 1.42)
    draw_text(story['source'], x + 16, y + h - 28, 14.5, NAVY)


def render():
    rect(0, 0, W, H, PAPER)
    frame(14, 14, W - 28, H - 28, INK, 3)
    # masthead
    draw_text("THE SUNDAY PAGE", W / 2, 34, 62, NAVY, align='center')
    line(40, 112, W - 40, 112, INK, 4)
    line(40, 120, W - 40, 120, RED, 2)
    draw_text("Sunday 6 December 2026 - world news in one image",
              W / 2, 130, 21, INK, align='center')
    line(40, 164, W - 40, 164, INK, 2)
    # lead story
    lx, ly, lw, lh = 40, 180, W - 80, 300
    rect(lx, ly, lw, lh, CREAM)
    frame(lx, ly, lw, lh, INK, 2.5)
    rect(lx, ly, lw, 8, RED)
    draw_text(LEAD['kicker'], lx + 22, ly + 22, 18, RED)
    hy = ly + 50
    for ln in wrap(LEAD['head'], 37, lw - 44):
        draw_text(ln, lx + 22, hy, 37, INK)
        hy += 47
    paragraph(LEAD['body'], lx + 22, hy + 8, 18, 545, INK, 1.45)
    draw_text(LEAD['source'], lx + 22, ly + lh - 30, 17, NAVY)
    LEAD['scene'](lx + 592, hy + 8, 330, ly + lh - hy - 30)
    # 2 x 2 grid of smaller stories
    gw, gh, gap = (W - 80 - 16) / 2, 244, 16
    for i, story in enumerate(CARDS):
        cx = 40 + (i % 2) * (gw + gap)
        cy = 492 + (i // 2) * (gh + gap)
        card(cx, cy, gw, gh, story)
    # downsample 2x with a box filter
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            o = (y * W + x) * 3
            for ch in range(3):
                s = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * CW + x * SS) * 3 + ch
                    for dx in range(SS):
                        s += px[base + dx * 3]
                out[o + ch] = s // (SS * SS)
    return bytes(out)


def write_png(path, rgb):
    raw = b''.join(b'\x00' + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(kind, data):
        c = struct.pack('>I', len(data)) + kind + data
        return c + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get('OUTPUT_PATH') or os.environ.get('OUTPUT') \
        or '/output/entry.png'
    n = write_png(out, render())
    print(f'wrote {out} ({n} bytes, {W}x{H})')


if __name__ == '__main__':
    main()
