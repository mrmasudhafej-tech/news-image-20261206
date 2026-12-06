# News image for Sunday 6 December 2026: a program that draws one image
# (1024x1024 PNG) summing up the day's world news, using only the Python
# standard library. The headlines and facts below were researched from
# reports dated 6 December 2026 (AP, AFP, Reuters and market data) and are
# hardcoded, so the program is deterministic and needs no network at run
# time. Text is rendered with a small bitmap font defined in this file;
# the PNG is encoded by hand with zlib, so both runs write identical bytes.
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 24, 31)
NAVY = (22, 50, 79)
RED = (179, 38, 30)
TEAL = (31, 122, 109)
GOLD = (201, 162, 39)
SKY = (127, 179, 213)
SEA = (46, 95, 122)
GREY = (105, 112, 122)
WHITE = (255, 255, 255)
CREAM = (253, 250, 240)

# 5x7 bitmap glyphs: seven rows of five bits ('#' = ink).
FONT = {
    'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'B': ('11110', '10001', '10001', '11110', '10001', '10001', '11110'),
    'C': ('01110', '10001', '10000', '10000', '10000', '10001', '01110'),
    'D': ('11100', '10010', '10001', '10001', '10001', '10010', '11100'),
    'E': ('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
    'F': ('11111', '10000', '10000', '11110', '10000', '10000', '10000'),
    'G': ('01110', '10001', '10000', '10111', '10001', '10001', '01111'),
    'H': ('10001', '10001', '10001', '11111', '10001', '10001', '10001'),
    'I': ('01110', '00100', '00100', '00100', '00100', '00100', '01110'),
    'J': ('00111', '00010', '00010', '00010', '00010', '10010', '01100'),
    'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
    'L': ('10000', '10000', '10000', '10000', '10000', '10000', '11111'),
    'M': ('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
    'N': ('10001', '11001', '10101', '10011', '10001', '10001', '10001'),
    'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    'P': ('11110', '10001', '10001', '11110', '10000', '10000', '10000'),
    'Q': ('01110', '10001', '10001', '10001', '10101', '10010', '01101'),
    'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'),
    'S': ('01111', '10000', '10000', '01110', '00001', '00001', '11110'),
    'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'),
    'U': ('10001', '10001', '10001', '10001', '10001', '10001', '01110'),
    'V': ('10001', '10001', '10001', '10001', '10001', '01010', '00100'),
    'W': ('10001', '10001', '10001', '10101', '10101', '10101', '01010'),
    'X': ('10001', '10001', '01010', '00100', '01010', '10001', '10001'),
    'Y': ('10001', '10001', '01010', '00100', '00100', '00100', '00100'),
    'Z': ('11111', '00001', '00010', '00100', '01000', '10000', '11111'),
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00110', '01000', '10000', '11111'),
    '3': ('11110', '00001', '00001', '01110', '00001', '00001', '11110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': ('01110', '10000', '10000', '11110', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00001', '01110'),
    ' ': ('00000', '00000', '00000', '00000', '00000', '00000', '00000'),
    '.': ('00000', '00000', '00000', '00000', '00000', '01100', '01100'),
    ',': ('00000', '00000', '00000', '00000', '01100', '00100', '01000'),
    ':': ('00000', '01100', '01100', '00000', '01100', '01100', '00000'),
    ';': ('00000', '01100', '01100', '00000', '01100', '00100', '01000'),
    "'": ('00100', '00100', '01000', '00000', '00000', '00000', '00000'),
    '-': ('00000', '00000', '00000', '11111', '00000', '00000', '00000'),
    '/': ('00001', '00010', '00010', '00100', '01000', '01000', '10000'),
    '(': ('00010', '00100', '01000', '01000', '01000', '00100', '00010'),
    ')': ('01000', '00100', '00010', '00010', '00010', '00100', '01000'),
    '%': ('11001', '11010', '00010', '00100', '01000', '01011', '10011'),
    '!': ('00100', '00100', '00100', '00100', '00100', '00000', '00100'),
    '?': ('01110', '10001', '00001', '00110', '00100', '00000', '00100'),
    '$': ('00100', '01111', '10100', '01110', '00101', '11110', '00100'),
    '&': ('01100', '10010', '10100', '01000', '10101', '10010', '01101'),
    '+': ('00000', '00100', '00100', '11111', '00100', '00100', '00000'),
    '=': ('00000', '00000', '11111', '00000', '11111', '00000', '00000'),
    '"': ('01010', '01010', '00000', '00000', '00000', '00000', '00000'),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + (xx - max(0, x)) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        self.fill(x, y, w, 2, c)
        self.fill(x, y + h - 2, w, 2, c)
        self.fill(x, y, 2, h, c)
        self.fill(x + w - 2, y, 2, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx - dy
        x, y = x0, y0
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled and d <= r * r:
                    self.set(xx, yy, c)
                elif not filled and abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # Scanline fill of a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(xs[j], xs[j + 1] + 1):
                    self.set(x, y, c)

    def text_width(self, text, scale):
        return sum((6 if ch != ' ' else 6) * scale for ch in text) - scale

    def draw_text(self, x, y, text, scale, c):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == '1':
                        self.fill(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def wrap(self, text, scale, max_w):
        words = text.upper().split(' ')
        lines, cur = [], ''
        for word in words:
            trial = (cur + ' ' + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, text, scale, c, max_w, leading):
        lines = self.wrap(text, scale, max_w)
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * leading, line, scale, c)
        return y + len(lines) * leading


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


def draw_scene_strait(cv, x, y, w, h):
    # Sky, sun, sea, a jet silhouette and a tanker with smoke.
    cv.fill(x, y, w, h, SKY)
    cv.fill(x, y + int(h * 0.62), w, h - int(h * 0.62), SEA)
    cv.line(x, y + int(h * 0.62), x + w, y + int(h * 0.62), WHITE, 2)
    cv.circle(x + w - 70, y + 52, 30, GOLD)
    # Jet: simple delta silhouette flying right.
    jx, jy = x + 60, y + 70
    cv.poly([(jx, jy + 18), (jx + 150, jy + 18), (jx + 196, jy + 30),
             (jx + 150, jy + 40), (jx + 110, jy + 34), (jx + 96, jy + 52),
             (jx + 76, jy + 34), (jx + 30, jy + 40), (jx + 52, jy + 24)], INK)
    cv.poly([(jx + 118, jy + 14), (jx + 128, jy - 12), (jx + 138, jy + 14)], INK)
    # Tanker hull and bridge, with smoke puffs.
    tx, ty = x + 40, y + int(h * 0.70)
    cv.poly([(tx, ty), (tx + w - 90, ty), (tx + w - 120, ty + 42),
             (tx + 22, ty + 42)], (90, 32, 28))
    cv.fill(tx + w - 190, ty - 34, 44, 34, WHITE)
    cv.fill(tx + w - 190, ty - 34, 44, 6, RED)
    cv.circle(tx + w - 250, ty - 52, 16, (220, 220, 220))
    cv.circle(tx + w - 225, ty - 66, 20, (225, 225, 225))
    cv.circle(tx + w - 195, ty - 82, 15, (232, 232, 232))
    # Flame marks on the waterline.
    for fx in (tx + 60, tx + 170, tx + 280):
        cv.poly([(fx, ty - 6), (fx + 14, ty - 30), (fx + 28, ty - 6)], (230, 120, 20))
        cv.poly([(fx + 8, ty - 6), (fx + 14, ty - 18), (fx + 20, ty - 6)], GOLD)


def draw_scene_scales(cv, x, y, w, h):
    cv.fill(x, y, w, h, (232, 226, 208))
    cx, cy = x + w // 2, y + 26
    cv.fill(cx - 3, y + 18, 6, 78, INK)
    cv.line(cx - 62, y + 34, cx + 62, y + 34, INK, 3)
    cv.line(cx - 62, y + 34, cx - 84, y + 78, INK, 2)
    cv.line(cx - 62, y + 34, cx - 40, y + 78, INK, 2)
    cv.line(cx + 62, y + 34, cx + 40, y + 78, INK, 2)
    cv.line(cx + 62, y + 34, cx + 84, y + 78, INK, 2)
    cv.poly([(cx - 88, y + 76), (cx - 36, y + 76), (cx - 62, y + 62)], GOLD)
    cv.poly([(cx + 36, y + 76), (cx + 88, y + 76), (cx + 62, y + 62)], GOLD)
    cv.fill(cx - 34, y + 96, 68, 8, INK)


def draw_scene_fire(cv, x, y, w, h):
    cv.fill(x, y, w, h, (40, 36, 34))
    # Tunnel arch.
    cv.poly([(x + 20, y + h - 12), (x + 20, y + 52), (x + w // 2, y + 14),
             (x + w - 20, y + 52), (x + w - 20, y + h - 12)], (70, 66, 62))
    cv.poly([(x + 44, y + h - 12), (x + 44, y + 62), (x + w // 2, y + 34),
             (x + w - 44, y + 62), (x + w - 44, y + h - 12)], (16, 14, 12))
    # Flames inside the arch.
    fx, fy = x + w // 2 - 34, y + h - 34
    cv.poly([(fx, fy), (fx + 34, fy - 52), (fx + 68, fy)], (230, 120, 20))
    cv.poly([(fx + 16, fy), (fx + 34, fy - 30), (fx + 52, fy)], GOLD)
    cv.fill(x, y + h - 10, w, 10, (90, 88, 84))


def draw_scene_mountains(cv, x, y, w, h):
    cv.fill(x, y, w, h, (214, 226, 232))
    cv.poly([(x, y + h), (x + 70, y + 34), (x + 150, y + h)], (96, 110, 122))
    cv.poly([(x + 90, y + h), (x + 190, y + 20), (x + 290, y + h)], (70, 86, 100))
    cv.poly([(x + 190, y + 20), (x + 206, y + 44), (x + 174, y + 44)], WHITE)
    cv.fill(x + 18, y + h - 30, w - 36, 8, (60, 58, 52))
    # Warning triangle.
    tx, ty = x + w // 2, y + 22
    cv.poly([(tx, ty), (tx + 26, ty + 44), (tx - 26, ty + 44)], GOLD)
    cv.fill(tx - 3, ty + 12, 6, 18, INK)
    cv.fill(tx - 3, ty + 34, 6, 6, INK)


def main():
    cv = Canvas(W, H, PAPER)
    # Masthead.
    cv.fill(0, 0, W, 118, NAVY)
    cv.fill(0, 112, W, 6, RED)
    cv.draw_text(28, 26, 'WORLD NEWS', 6, WHITE)
    cv.draw_text(28, 76, 'SUNDAY 6 DECEMBER 2026', 3, GOLD)
    cv.draw_text(700, 76, 'SIX STORIES, ONE DAY', 2, WHITE)

    # Lead story: left text, right scene.
    cv.fill(24, 140, 976, 356, CREAM)
    cv.rect(24, 140, 976, 356, INK)
    cv.draw_text(44, 158, 'THE GULF  /  STRAIT OF HORMUZ', 2, RED)
    cv.para(44, 190, 'F-16 DOWN OVER HORMUZ; FIVE TANKERS ABLAZE', 4, INK, 568, 44)
    cv.para(44, 292, 'A fighter jet went down over the strait and its pilot was rescued, as Iran reported explosions and fires aboard five oil tankers. A Saudi-led coalition said it downed a missile bound for Riyadh.', 2, INK, 568, 26)
    cv.draw_text(44, 452, 'SOURCES: AP / AFP  -  6 DEC 2026', 2, GREY)
    draw_scene_strait(cv, 636, 156, 348, 324)

    # Three cards.
    cards = [
        (24, 'UNITED STATES', 'FIRST FIRING SQUAD EXECUTION SINCE WWII',
         'Nidal Hasan, convicted of killing 13 at Fort Hood, was executed in Texas.',
         'AFP / AP', draw_scene_scales),
        (352, 'CHINA', '26 KILLED IN TUNNEL FIRE',
         'A blaze in an expressway tunnel in eastern China killed 26 people.',
         'AP', draw_scene_fire),
        (680, 'PAKISTAN', 'GUNMEN ATTACK GOLD MINE CAMP',
         'Eight hostages died in an attack on a mining camp; officials said all the gunmen were killed.',
         'AP', draw_scene_mountains),
    ]
    for (cx, kicker, head, body, src, scene) in cards:
        cv.fill(cx, 516, 320, 284, CREAM)
        cv.rect(cx, 516, 320, 284, INK)
        scene(cv, cx + 12, 528, 296, 96)
        cv.draw_text(cx + 14, 632, kicker, 2, RED)
        y = cv.para(cx + 14, 652, head, 2, INK, 292, 21)
        cv.para(cx + 14, y + 4, body, 2, INK, 292, 19)
        cv.draw_text(cx + 14, 780, src + '  -  6 DEC 2026', 2, GREY)

    # Bottom strip: two wide stories.
    cv.fill(24, 816, 480, 176, CREAM)
    cv.rect(24, 816, 480, 176, INK)
    cv.draw_text(44, 830, 'THE GAMBIA  /  ELECTION', 2, RED)
    y = cv.para(44, 852, 'GAMBIA AWAITS VOTE RESULTS', 3, INK, 440, 30)
    cv.para(44, y + 4, 'Gambians awaited results as Adama Barrow sought a third term.', 2, INK, 440, 20)
    cv.draw_text(44, 968, 'SOURCE: AP  -  6 DEC 2026', 2, GREY)

    cv.fill(520, 816, 480, 176, CREAM)
    cv.rect(520, 816, 480, 176, INK)
    cv.draw_text(540, 830, 'MARKETS  /  CRYPTO', 2, RED)
    cv.para(540, 852, 'BITCOIN BELOW $42,000', 3, INK, 440, 30)
    cv.draw_text(540, 888, 'FIRST TIME IN THREE YEARS', 2, INK)
    # Falling bars chart.
    bars = [34, 31, 28, 24, 20, 14, 9]
    bx = 560
    for i, bh in enumerate(bars):
        cv.fill(bx + i * 52, 944 - bh, 34, bh, TEAL if i < 5 else RED)
    cv.draw_text(540, 968, 'SOURCE: MARKET DATA  -  6 DEC 2026', 2, GREY)

    cv.draw_text(24, 992, '', 1, INK)
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'entry.png'), 'wb') as f:
        f.write(png_bytes(cv))


if __name__ == '__main__':
    main()
