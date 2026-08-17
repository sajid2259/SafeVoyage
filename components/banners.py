"""Procedurally generated tourism-themed banner images.

Smart Tour BD is an offline desktop application, so instead of bundling or
downloading photographs (which would break offline use and raise licensing
questions), page banners and destination cards are painted at runtime with
Pillow: gradients plus simple geometric motifs (waves, hills, a bus, a
ticket). Results are cached to PNG files under generated/banners so repeat
launches are instant.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / 'assets'
CACHE_DIR = BASE_DIR / 'generated' / 'banners'
CACHE_DIR.mkdir(parents=True, exist_ok=True)
BANNER_VERSION = 5  # bump when scene art changes to invalidate cached PNGs

PHOTO_BACKGROUNDS = {
    'bus_page': ASSETS_DIR / 'backgrounds' / 'bus_interior.png',
}

PALETTES = {
    'ocean':   [(6, 78, 89), (14, 116, 144), (56, 189, 218)],
    'sunset':  [(124, 45, 18), (234, 88, 12), (250, 204, 21)],
    'forest':  [(20, 63, 45), (21, 128, 61), (132, 204, 92)],
    'dusk':    [(15, 23, 42), (51, 65, 85), (100, 116, 139)],
    'lagoon':  [(8, 51, 68), (8, 145, 178), (103, 232, 249)],
    'royal':   [(30, 41, 91), (67, 56, 178), (129, 140, 248)],
}
SUNSET_RGB = (249, 115, 22)


def _lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def _vertical_gradient(w, h, colors):
    img = Image.new('RGB', (w, h))
    draw = ImageDraw.Draw(img)
    n = len(colors)
    for y in range(h):
        t = y / max(h - 1, 1)
        seg = t * (n - 1)
        i = min(int(seg), n - 2)
        local_t = seg - i
        draw.line([(0, y), (w, y)], fill=_lerp(colors[i], colors[i + 1], local_t))
    return img


def _sun(draw, cx, cy, r, color):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def _waves(draw, w, h, base_y, amplitude, color, wavelength, phase=0):
    points = [(0, h)]
    for x in range(0, w + 6, 6):
        y = base_y + amplitude * math.sin((x / wavelength) * 2 * math.pi + phase)
        points.append((x, y))
    points.append((w, h))
    draw.polygon(points, fill=color)


def _mountains(draw, w, h, base_y, peak_h, color, count):
    step = w / count
    for i in range(count):
        cx = step * i + step / 2
        left = cx - step * 0.65
        right = cx + step * 0.65
        peak = base_y - peak_h * (0.7 + 0.3 * math.sin(i * 1.7))
        draw.polygon([(left, base_y), (cx, peak), (right, base_y)], fill=color)


def _bus(draw, x, y, scale, body_color, window_color='#DFF3FF'):
    w, h = 130 * scale, 58 * scale
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10 * scale, fill=body_color)
    win_y0 = y + 10 * scale
    win_y1 = y + 28 * scale
    for i in range(4):
        wx0 = x + (10 + i * 30) * scale
        draw.rounded_rectangle([wx0, win_y0, wx0 + 20 * scale, win_y1], radius=3 * scale, fill=window_color)
    draw.ellipse([x + 18 * scale, y + h - 12 * scale, x + 42 * scale, y + h + 12 * scale], fill='#1F2937')
    draw.ellipse([x + w - 42 * scale, y + h - 12 * scale, x + w - 18 * scale, y + h + 12 * scale], fill='#1F2937')


def _road(draw, w, y, thickness, color='#334155', dash_color='#FACC15'):
    draw.rectangle([0, y, w, y + thickness], fill=color)
    dash_w = 26
    gap = 18
    xx = 0
    midy = y + thickness / 2
    while xx < w:
        draw.rectangle([xx, midy - 2, xx + dash_w, midy + 2], fill=dash_color)
        xx += dash_w + gap


def _ticket(draw, x, y, w, h, color='#FFFFFF', accent='#F97316'):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=color)
    stub_x = x + w * 0.68
    # dashed perforation line instead of cut circles (keeps this composable
    # over any background colour without needing to sample it)
    yy = y + 8
    while yy < y + h - 8:
        draw.line([(stub_x, yy), (stub_x, yy + 6)], fill='#CBD5E1', width=2)
        yy += 12
    draw.rectangle([x + 16, y + 16, stub_x - 16, y + 16 + 8], fill=accent)
    for i in range(3):
        row_y = y + 34 + i * 12
        draw.rectangle([x + 16, row_y, stub_x - 16, row_y + 6], fill='#E2E8F0')
    _checkmark_badge(draw, (stub_x + x + w) / 2, y + h / 2, min(20, h * 0.16), ring=accent)


def _checkmark_badge(draw, cx, cy, r, ring='#16A34A', mark='white'):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ring)
    draw.line([(cx - r * 0.5, cy), (cx - r * 0.1, cy + r * 0.4), (cx + r * 0.55, cy - r * 0.4)],
              fill=mark, width=max(3, int(r * 0.18)), joint='curve')


def _suitcase(draw, x, y, scale, color='#F97316', strap='#7C2D12'):
    w, h = 90 * scale, 70 * scale
    draw.rounded_rectangle([x, y + 14 * scale, x + w, y + h], radius=8 * scale, fill=color)
    draw.rounded_rectangle([x + w * 0.32, y, x + w * 0.68, y + 20 * scale], radius=6 * scale, fill=strap)
    draw.rectangle([x, y + 34 * scale, x + w, y + 40 * scale], fill=strap)


def _overlay_scrim(img, opacity=90):
    """Darken the bottom portion slightly so any overlaid text stays readable."""
    w, h = img.size
    scrim = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(scrim)
    for y in range(h):
        t = y / max(h - 1, 1)
        a = int(opacity * max(0.0, (t - 0.35) / 0.65))
        draw.line([(0, y), (w, y)], fill=(6, 20, 24, a))
    return Image.alpha_composite(img.convert('RGBA'), scrim).convert('RGB')


def _full_page_scrim(img, top=120, bottom=180):
    """Even scrim across the page so cards and titles stay readable on busy scenes."""
    w, h = img.size
    scrim = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(scrim)
    for y in range(h):
        t = y / max(h - 1, 1)
        if t < 0.18:
            a = int(top * (1 - t / 0.18))
        elif t > 0.55:
            a = int(bottom * ((t - 0.55) / 0.45))
        else:
            a = int(35 + 25 * math.sin(t * math.pi))
        draw.line([(0, y), (w, y)], fill=(8, 15, 28, min(255, a)))
    return Image.alpha_composite(img.convert('RGBA'), scrim).convert('RGB')


def _font(size, bold=False):
    candidates = (
        ('arialbd.ttf', 'Arial Bold') if bold else ('arial.ttf', 'Arial'),
        ('segoeui.ttf', 'Segoe UI'),
        ('calibri.ttf', 'Calibri'),
    )
    for path, _ in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _draw_text_shadow(draw, xy, text, font, fill='white', shadow='#0F172A', offset=2):
    """Drop shadow for readable titles on colourful backgrounds."""
    x, y = xy
    draw.text((x + offset, y + offset), text, fill=shadow, font=font)
    draw.text((x, y), text, fill=fill, font=font)


def _draw_page_title(img, title, subtitle=None):
    """Render page title directly on the background image."""
    w, h = img.size
    overlay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    bar_h = int(h * 0.19)
    for y in range(bar_h):
        t = y / max(bar_h - 1, 1)
        a = int(195 - 70 * t)
        draw.line([(0, y), (w, y)], fill=(8, 15, 28, a))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(img)
    title_font = _font(max(28, int(h * 0.050)), bold=True)
    sub_font = _font(max(14, int(h * 0.023)))
    title_y = int(h * 0.042)
    _draw_text_shadow(draw, (32, title_y), title, title_font, fill='#FFFFFF', shadow='#020617', offset=3)
    if subtitle:
        _draw_text_shadow(draw, (32, title_y + int(h * 0.072)), subtitle, sub_font,
                          fill='#E2E8F0', shadow='#020617', offset=2)
    return img


def _horizontal_gradient(w, h, left, right):
    img = Image.new('RGB', (w, h))
    draw = ImageDraw.Draw(img)
    for x in range(w):
        t = x / max(w - 1, 1)
        draw.line([(x, 0), (x, h)], fill=_lerp(left, right, t))
    return img


def _bus_seat_row(draw, x, y, scale, facing='right', body='#334155', cushion='#475569',
                  occupied=False, sleeping=False):
    w, d = 72 * scale, 48 * scale
    back_h = 36 * scale
    draw.rounded_rectangle([x, y, x + w, y + d], radius=int(6 * scale), fill=cushion)
    if facing == 'right':
        draw.rounded_rectangle([x + w - 10 * scale, y - back_h, x + w, y + d], radius=int(5 * scale), fill=body)
        draw.ellipse([x + 8 * scale, y + 10 * scale, x + 22 * scale, y + 24 * scale], fill='#64748B')
    else:
        draw.rounded_rectangle([x, y - back_h, x + 10 * scale, y + d], radius=int(5 * scale), fill=body)
        draw.ellipse([x + w - 22 * scale, y + 10 * scale, x + w - 8 * scale, y + 24 * scale], fill='#64748B')
    if occupied:
        skin = (252, 211, 177)
        shirt = (14, 116, 144) if not sleeping else (100, 116, 139)
        if sleeping:
            draw.rounded_rectangle([x + 6 * scale, y + 8 * scale, x + w - 6 * scale, y + d - 4 * scale],
                                   radius=int(8 * scale), fill='#1E3A5F')
            draw.ellipse([x + 14 * scale, y + 2 * scale, x + 34 * scale, y + 22 * scale], fill=skin)
            draw.rounded_rectangle([x + 10 * scale, y + 16 * scale, x + w - 10 * scale, y + d - 6 * scale],
                                   radius=int(6 * scale), fill=shirt)
        else:
            draw.ellipse([x + w * 0.35, y - back_h * 0.55, x + w * 0.65, y - back_h * 0.15], fill=skin)
            draw.rounded_rectangle([x + w * 0.28, y - back_h * 0.1, x + w * 0.72, y + d * 0.55],
                                   radius=int(4 * scale), fill=shirt)


def _departure_board(draw, x, y, bw, bh):
    """LED-style departure board at a bus terminal."""
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=8, fill='#0F172A', outline='#334155', width=2)
    draw.rectangle([x + 8, y + 8, x + bw - 8, y + 28], fill='#1E293B')
    draw.text((x + 14, y + 10), 'DEPARTURES', fill='#FACC15', font=_font(max(11, int(bh * 0.14)), bold=True))
    rows = [('Dhaka', '06:30', 'ON TIME'), ('Chittagong', '08:00', 'BOARDING'), ('Sylhet', '09:15', 'ON TIME')]
    for i, (dest, time, status) in enumerate(rows):
        ry = y + 36 + i * 22
        draw.text((x + 14, ry), dest, fill='#E2E8F0', font=_font(max(10, int(bh * 0.12))))
        draw.text((x + bw * 0.55, ry), time, fill='#38BDF8', font=_font(max(10, int(bh * 0.12)), bold=True))
        sc = '#4ADE80' if status == 'ON TIME' else '#FB923C'
        draw.text((x + bw * 0.72, ry), status, fill=sc, font=_font(max(9, int(bh * 0.11)), bold=True))


def _terminal_canopy(draw, x, y, w, h):
    """Colourful bus-terminal canopy with support pillars."""
    draw.rectangle([x, y + int(h * 0.35), x + w, y + h], fill='#1E293B')
    for i in range(5):
        px = x + int(w * (0.08 + i * 0.21))
        draw.rectangle([px, y + int(h * 0.35), px + 8, y + h], fill='#475569')
    for i in range(6):
        sx = x + int(i * w / 5)
        shade = _lerp((14, 116, 144), (8, 145, 178), i / 5)
        draw.rectangle([sx, y, sx + int(w / 5) + 2, y + int(h * 0.38)], fill=shade)
    draw.rectangle([x, y + int(h * 0.35) - 4, x + w, y + int(h * 0.38)], fill='#FACC15')


def _coach_livery(draw, x, y, scale, body_color, stripe_color, label=''):
    """Detailed coach with livery stripe and destination sign."""
    w, h = 130 * scale, 58 * scale
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10 * scale, fill=body_color)
    draw.rectangle([x, y + h * 0.42, x + w, y + h * 0.52], fill=stripe_color)
    win_y0 = y + 10 * scale
    win_y1 = y + 28 * scale
    for i in range(4):
        wx0 = x + (10 + i * 30) * scale
        draw.rounded_rectangle([wx0, win_y0, wx0 + 20 * scale, win_y1], radius=3 * scale, fill='#E0F2FE')
    draw.rounded_rectangle([x + 4 * scale, y - 14 * scale, x + w - 4 * scale, y + 2 * scale],
                           radius=4 * scale, fill='#0F172A')
    if label:
        draw.text((x + 10 * scale, y - 12 * scale), label, fill='#FACC15',
                  font=_font(max(8, int(10 * scale)), bold=True))
    draw.ellipse([x + 18 * scale, y + h - 12 * scale, x + 42 * scale, y + h + 12 * scale], fill='#1F2937')
    draw.ellipse([x + w - 42 * scale, y + h - 12 * scale, x + w - 18 * scale, y + h + 12 * scale], fill='#1F2937')
    draw.ellipse([x + 18 * scale, y + h - 8 * scale, x + 38 * scale, y + h + 4 * scale], fill='#64748B')
    draw.ellipse([x + w - 38 * scale, y + h - 8 * scale, x + w - 18 * scale, y + h + 4 * scale], fill='#64748B')


def _sparkle(draw, cx, cy, r, color):
    """Small four-point sparkle for celebration accents."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    draw.line([(cx - r * 2, cy), (cx + r * 2, cy)], fill=color, width=max(2, int(r * 0.5)))
    draw.line([(cx, cy - r * 2), (cx, cy + r * 2)], fill=color, width=max(2, int(r * 0.5)))


def _confetti(draw, w, h, count=18):
    """Scattered confetti for booking confirmation scenes."""
    colors = ['#FACC15', '#F97316', '#4ADE80', '#38BDF8', '#A78BFA', '#FB7185']
    for i in range(count):
        cx = int(w * (0.05 + (i * 0.053) % 0.90))
        cy = int(h * (0.04 + (i * 0.07) % 0.28))
        c = colors[i % len(colors)]
        if i % 3 == 0:
            draw.rectangle([cx, cy, cx + 8, cy + 5], fill=c)
        elif i % 3 == 1:
            draw.ellipse([cx, cy, cx + 7, cy + 7], fill=c)
        else:
            draw.polygon([(cx, cy), (cx + 6, cy + 3), (cx + 3, cy + 8)], fill=c)


def _mangrove_silhouette(draw, x, y, w, h):
    """Sundarbans-style mangrove roots along a riverbank."""
    for i in range(5):
        rx = x + int(w * (0.1 + i * 0.18))
        draw.rectangle([rx, y + h * 0.3, rx + 6, y + h], fill='#14532D')
        for j in range(3):
            root_x = rx + (j - 1) * 10
            draw.line([(rx, y + h * 0.6), (root_x, y + h)], fill='#166534', width=3)
        crown = int(h * 0.22)
        draw.ellipse([rx - crown, y, rx + crown, y + crown * 2], fill=_lerp((22, 101, 52), (74, 222, 128), i / 4))


def _river_boat(draw, x, y, scale, hull='#92400E', sail='#FEF3C7'):
    """Traditional Bangladesh river boat."""
    s = scale
    draw.polygon([(x, y + 20 * s), (x + 60 * s, y + 20 * s), (x + 50 * s, y + 35 * s),
                  (x + 10 * s, y + 35 * s)], fill=hull)
    draw.line([(x + 30 * s, y + 5 * s), (x + 30 * s, y + 20 * s)], fill='#78350F', width=int(3 * s))
    draw.polygon([(x + 30 * s, y), (x + 55 * s, y + 18 * s), (x + 30 * s, y + 18 * s)], fill=sail)


def _sun_rays(draw, cx, cy, r, color):
    """Soft sunrise rays through a coach window."""
    for i in range(8):
        angle = i * math.pi / 4
        ex = cx + r * 2.2 * math.cos(angle)
        ey = cy + r * 2.2 * math.sin(angle)
        draw.line([(cx, cy), (ex, ey)], fill=color, width=max(2, int(r * 0.15)))


def _bus_interior_scene(draw, w, h):
    """Coach interior with aisle, seats, sleeping passengers, and a road journey view."""
    ceiling = int(h * 0.08)
    floor_y = int(h * 0.88)
    draw.rectangle([0, 0, w, ceiling], fill='#1E293B')
    for i in range(10):
        lx = int(w * (0.02 + i * 0.10))
        glow = _lerp((253, 224, 71), (251, 191, 36), i % 3 / 2)
        draw.rectangle([lx, ceiling - 4, lx + 18, ceiling + 8], fill=glow)

    window_top = int(h * 0.12)
    window_bot = int(h * 0.44)
    for side, x0, x1 in (('left', 0, int(w * 0.24)), ('right', int(w * 0.76), w)):
        draw.rectangle([x0, window_top, x1, window_bot], fill='#38BDF8')
        sky_top = _lerp((254, 240, 138), (251, 191, 36), 0.4)
        sky_bot = _lerp((249, 115, 22), (14, 165, 233), 0.6)
        win_w = x1 - x0
        for wy in range(window_top + 6, int(h * 0.28)):
            t = (wy - window_top) / max(int(h * 0.16), 1)
            draw.line([(x0 + 6, wy), (x1 - 6, wy)], fill=_lerp(sky_top, sky_bot, t))
        _sun(draw, x0 + int(win_w * 0.72), window_top + int(h * 0.04), int(h * 0.035), (254, 240, 138))
        _sun_rays(draw, x0 + int(win_w * 0.72), window_top + int(h * 0.04), int(h * 0.03),
                  (254, 243, 199))
        win_left = x0 + 6
        base_y = int(h * 0.27)
        for i in range(5):
            cx = win_left + (win_w - 12) * (0.08 + i * 0.18)
            left = cx - (win_w - 12) * 0.09
            right = cx + (win_w - 12) * 0.09
            peak = base_y - int(h * 0.08) * (0.7 + 0.3 * math.sin(i * 1.3))
            shade = _lerp((21, 128, 61), (74, 222, 128), i / 4)
            draw.polygon([(left, base_y), (cx, peak), (right, base_y)], fill=shade)
        road_y = int(h * 0.31)
        draw.rectangle([x0 + 6, road_y, x1 - 6, road_y + int(h * 0.05)], fill='#334155')
        dash_x = x0 + 10
        while dash_x < x1 - 10:
            draw.rectangle([dash_x, road_y + int(h * 0.02), dash_x + 16, road_y + int(h * 0.028)], fill='#FACC15')
            dash_x += 22
        coach_colors = [('#F97316', '#FACC15'), ('#0EA5E9', '#38BDF8')]
        cc, sc = coach_colors[0 if side == 'left' else 1]
        _coach_livery(draw, x0 + int((x1 - x0) * 0.06), int(h * 0.20), 0.40, cc, sc,
                      'DHAKA' if side == 'left' else 'SYLHET')
        draw.rectangle([x0, window_bot, x1, window_bot + 6], fill='#64748B')
        draw.line([(x0 + win_w // 2, window_top), (x0 + win_w // 2, window_bot)], fill='#475569', width=2)
        draw.line([(x0 + 4, window_top + 4), (x0 + 4, window_bot)], fill='#94A3B8', width=1)
        draw.line([(x1 - 4, window_top + 4), (x1 - 4, window_bot)], fill='#94A3B8', width=1)

    wall_color = '#374151'
    draw.rectangle([0, window_bot, w, floor_y], fill=wall_color)
    aisle_x0, aisle_x1 = int(w * 0.40), int(w * 0.60)
    for ay in range(window_bot, floor_y, 4):
        shade = '#E2E8F0' if (ay // 4) % 2 == 0 else '#CBD5E1'
        draw.line([(aisle_x0, ay), (aisle_x1, ay)], fill=shade)

    scale = max(w, h) / 900
    seat_states = [(True, False), (False, True), (True, True), (False, False)]
    for row, (left_occ, left_sleep) in enumerate(seat_states):
        row_y = int(window_bot + 20 + row * 56 * scale)
        _bus_seat_row(draw, int(w * 0.06), row_y, scale * 0.82, 'right', occupied=left_occ, sleeping=left_sleep)
        _bus_seat_row(draw, int(w * 0.22), row_y, scale * 0.82, 'right', occupied=not left_occ, sleeping=False)
        _bus_seat_row(draw, int(w * 0.64), row_y, scale * 0.82, 'left', occupied=left_sleep, sleeping=left_sleep)
        _bus_seat_row(draw, int(w * 0.80), row_y, scale * 0.82, 'left', occupied=left_occ, sleeping=False)

    rack_y = int(window_bot + 8)
    draw.rectangle([int(w * 0.05), rack_y, int(w * 0.36), rack_y + 12], fill='#475569')
    draw.rectangle([int(w * 0.64), rack_y, int(w * 0.95), rack_y + 12], fill='#475569')
    _suitcase(draw, int(w * 0.08), rack_y - 18 * scale, scale * 0.35, '#0EA5E9')
    _suitcase(draw, int(w * 0.20), rack_y - 16 * scale, scale * 0.30, '#16A34A')
    _suitcase(draw, int(w * 0.68), rack_y - 16 * scale, scale * 0.32, '#F97316')
    _suitcase(draw, int(w * 0.82), rack_y - 18 * scale, scale * 0.28, '#A855F7')

    draw.rectangle([0, floor_y, w, h], fill='#1F2937')
    _road(draw, w, floor_y + int(h * 0.035), int(h * 0.055))

    term_w = int(w * 0.40)
    terminal_x = int(w * 0.30)
    _terminal_canopy(draw, terminal_x, int(h * 0.66), term_w, int(h * 0.18))
    draw.rounded_rectangle([terminal_x + 12, int(h * 0.74), terminal_x + term_w - 12, int(h * 0.84)],
                           radius=10, fill='#0F766E', outline='#14B8A6', width=2)
    draw.text((terminal_x + 24, int(h * 0.755)), 'BUS TERMINAL', fill='white',
              font=_font(max(14, int(h * 0.025)), bold=True))
    draw.text((terminal_x + 24, int(h * 0.795)), 'Select your coach & schedule', fill='#99F6E4',
              font=_font(max(11, int(h * 0.018))))
    _departure_board(draw, int(w * 0.03), int(h * 0.68), int(w * 0.26), int(h * 0.16))
    _coach_livery(draw, int(w * 0.70), int(h * 0.64), 0.58, '#F97316', '#FACC15', 'CHITTAGONG')
    _coach_livery(draw, int(w * 0.78), int(h * 0.72), 0.42, '#0EA5E9', '#38BDF8', 'COX BAZAR')


def _handshake(draw, cx, cy, scale):
    skin = (252, 211, 177)
    sleeve = (15, 118, 110)
    s = scale
    draw.rounded_rectangle([cx - 90 * s, cy - 20 * s, cx - 20 * s, cy + 40 * s], radius=int(10 * s), fill=sleeve)
    draw.rounded_rectangle([cx + 20 * s, cy - 20 * s, cx + 90 * s, cy + 40 * s], radius=int(10 * s), fill='#4338CA')
    draw.ellipse([cx - 35 * s, cy - 10 * s, cx + 10 * s, cy + 25 * s], fill=skin)
    draw.ellipse([cx - 10 * s, cy - 10 * s, cx + 35 * s, cy + 25 * s], fill=skin)


def _pen_on_paper(draw, x, y, scale):
    s = scale
    draw.rectangle([x, y, x + 120 * s, y + 90 * s], fill='#FFFBEB')
    draw.rectangle([x + 8 * s, y + 12 * s, x + 100 * s, y + 20 * s], fill='#E2E8F0')
    draw.rectangle([x + 8 * s, y + 28 * s, x + 85 * s, y + 36 * s], fill='#E2E8F0')
    draw.polygon([(x + 95 * s, y + 70 * s), (x + 110 * s, y + 20 * s), (x + 118 * s, y + 72 * s)], fill='#1E293B')


def _qr_pattern(draw, x, y, size, color='#1E293B'):
    """Simple QR-code-style grid for ticket visuals."""
    cell = max(2, size // 8)
    for row in range(8):
        for col in range(8):
            if (row + col) % 3 == 0 or (row * col) % 5 == 0:
                draw.rectangle([x + col * cell, y + row * cell,
                                  x + (col + 1) * cell - 1, y + (row + 1) * cell - 1], fill=color)
    draw.rectangle([x, y, x + cell * 3, y + cell * 3], outline=color, width=2)
    draw.rectangle([x + cell, y + cell, x + cell * 2, y + cell * 2], fill=color)


def _person_figure(draw, x, y, scale, shirt='#4338CA', skin=(252, 211, 177)):
    s = scale
    draw.ellipse([x - 14 * s, y - 28 * s, x + 14 * s, y], fill=skin)
    draw.rounded_rectangle([x - 22 * s, y, x + 22 * s, y + 50 * s], radius=int(8 * s), fill=shirt)
    draw.line([(x - 22 * s, y + 18 * s), (x - 38 * s, y + 42 * s)], fill=skin, width=int(6 * s))
    draw.line([(x + 22 * s, y + 18 * s), (x + 38 * s, y + 42 * s)], fill=skin, width=int(6 * s))


def _confirmation_ribbon(draw, w, h):
    """Green success ribbon across the top-right."""
    pts = [(int(w * 0.55), 0), (w, 0), (w, int(h * 0.14)), (int(w * 0.62), int(h * 0.14))]
    draw.polygon(pts, fill='#16A34A')
    font = _font(max(14, int(h * 0.026)), bold=True)
    draw.text((int(w * 0.63), int(h * 0.03)), 'BOOKING CONFIRMED', fill='white', font=font)


def _bookings_confirmation_scene(draw, w, h):
    """Travel agent desk with ticket handover, confirmation stamp, and handshake."""
    for y in range(int(h * 0.58)):
        t = y / max(int(h * 0.58), 1)
        draw.line([(0, y), (w, y)], fill=_lerp((6, 78, 59), (52, 211, 153), t * 0.6 + 0.2))

    _confetti(draw, w, h, count=22)

    desk_y = int(h * 0.58)
    draw.rectangle([0, desk_y, w, h], fill='#78350F')
    draw.rectangle([0, desk_y, w, desk_y + 18], fill='#92400E')
    for i in range(0, w, 10):
        shade = 100 + (i % 20)
        draw.line([(i, desk_y + 20), (i, h)], fill=(shade + 40, int(shade * 0.55), int(shade * 0.2)), width=2)

    _confirmation_ribbon(draw, w, h)

    ticket_w, ticket_h = min(400, int(w * 0.42)), int(h * 0.38)
    tx, ty = int(w * 0.48), int(h * 0.12)
    draw.rounded_rectangle([tx - 6, ty - 6, tx + ticket_w + 6, ty + ticket_h + 6],
                           radius=16, fill='#FACC15')
    _ticket(draw, tx, ty, ticket_w, ticket_h, color='#FFFFFF', accent='#16A34A')
    stamp_font = _font(max(20, int(h * 0.032)), bold=True)
    sx0 = tx + ticket_w * 0.08
    sy0 = ty + ticket_h * 0.50
    draw.rectangle([sx0 - 4, sy0 - 4, sx0 + ticket_w * 0.52, sy0 + ticket_h * 0.24],
                   outline='#16A34A', width=5)
    draw.text((sx0 + 6, sy0 + 2), 'CONFIRMED', fill='#16A34A', font=stamp_font)
    qr_size = int(min(ticket_w, ticket_h) * 0.24)
    _qr_pattern(draw, int(tx + ticket_w * 0.70), int(ty + ticket_h * 0.60), qr_size)
    draw.rectangle([int(tx + ticket_w * 0.08), int(ty + ticket_h * 0.18),
                    int(tx + ticket_w * 0.55), int(ty + ticket_h * 0.28)], fill='#16A34A')
    draw.text((int(tx + ticket_w * 0.10), int(ty + ticket_h * 0.19)), 'SAFE VOYAGE TICKET',
              fill='white', font=_font(max(10, int(h * 0.016)), bold=True))

    scale = max(w, h) / 900
    _person_figure(draw, int(w * 0.08), int(h * 0.28), scale * 1.05, shirt='#0F766E')
    _person_figure(draw, int(w * 0.20), int(h * 0.28), scale * 1.05, shirt='#4338CA')
    _handshake(draw, int(w * 0.16), int(h * 0.42), scale * 1.2)

    _pen_on_paper(draw, int(w * 0.04), int(h * 0.18), scale * 0.95)
    _checkmark_badge(draw, int(w * 0.90), int(h * 0.22), int(h * 0.10), ring='#16A34A')
    _checkmark_badge(draw, int(w * 0.80), int(h * 0.36), int(h * 0.065), ring='#FACC15')
    _sparkle(draw, int(w * 0.92), int(h * 0.12), 6, '#FACC15')
    _sparkle(draw, int(w * 0.86), int(h * 0.08), 4, '#4ADE80')

    agent_font = _font(max(13, int(h * 0.022)), bold=True)
    body_font = _font(max(12, int(h * 0.019)))
    draw.text((int(w * 0.05), int(h * 0.46)), 'Travel Agent', fill='#F8FAFC', font=agent_font)
    draw.text((int(w * 0.05), int(h * 0.50)), 'Your ticket is ready!', fill='#BBF7D0', font=body_font)

    env_x, env_y = int(w * 0.03), int(h * 0.64)
    draw.rounded_rectangle([env_x - 4, env_y - 4, env_x + 108, env_y + 64], radius=8, fill='#FEF3C7')
    draw.polygon([(env_x, env_y + 30), (env_x + 50, env_y), (env_x + 100, env_y + 30)], fill='#FDE68A')
    draw.polygon([(env_x, env_y + 30), (env_x + 50, env_y + 55), (env_x + 100, env_y + 30)], fill='#FCD34D')
    draw.text((env_x + 8, env_y + 66), 'E-Ticket Sent', fill='#F8FAFC', font=body_font)


def _bangladesh_outline(draw, w, h, color='#065F46'):
    """Stylised Bangladesh map silhouette."""
    cx, cy = int(w * 0.5), int(h * 0.38)
    pts = []
    for t in range(80):
        angle = t / 79 * math.pi * 2
        rx = w * (0.11 + 0.025 * math.sin(angle * 3))
        ry = h * (0.17 + 0.04 * math.cos(angle * 2))
        pts.append((cx + rx * math.cos(angle), cy + ry * math.sin(angle)))
    draw.polygon(pts, fill=color, outline='#047857')


def _landmark_pin(draw, x, y, r, color, label):
    draw.ellipse([x - r, y - r * 1.4, x + r, y + r * 0.2], fill=color)
    draw.polygon([(x - r * 0.55, y + r * 0.1), (x, y + r * 1.5), (x + r * 0.55, y + r * 0.1)], fill=color)
    draw.ellipse([x - r * 0.35, y - r, x + r * 0.35, y - r * 0.2], fill='white')
    draw.text((x - r * 0.8, y + r * 1.55), label, fill='white', font=_font(max(10, int(r * 0.55)), bold=True))


def _tea_garden_terrace(draw, x, y, w, h):
    """Srimangal-style tea garden terraces."""
    for i in range(4):
        ty = y + i * (h // 4)
        shade = _lerp((22, 101, 52), (74, 222, 128), i / 3)
        draw.rectangle([x, ty, x + w, ty + h // 4 - 2], fill=shade)


def _traveler_group(draw, x, y, scale):
    """Small group of travelers with backpacks on a road."""
    colors = ['#0EA5E9', '#F97316', '#16A34A']
    for i, c in enumerate(colors):
        px = x + i * 28 * scale
        _person_figure(draw, px, y, scale * 0.7, shirt=c)
        draw.rounded_rectangle([px - 8 * scale, y + 8 * scale, px + 8 * scale, y + 28 * scale],
                               radius=int(4 * scale), fill='#78350F')


def _create_booking_explore_scene(draw, w, h):
    """Bangladesh tourism collage - map, landmarks, road, buses, and travelers."""
    for y in range(int(h * 0.55)):
        t = y / max(int(h * 0.55), 1)
        draw.line([(0, y), (w, y)], fill=_lerp((30, 41, 91), (251, 146, 60), t * 0.7))

    _sun(draw, int(w * 0.86), int(h * 0.09), int(h * 0.10), (254, 240, 138))
    _sun(draw, int(w * 0.90), int(h * 0.11), int(h * 0.06), (253, 186, 116))
    _mountains(draw, w, h, int(h * 0.48), int(h * 0.22), (22, 101, 52), 5)
    _mountains(draw, w, h, int(h * 0.54), int(h * 0.16), (34, 120, 70), 6)
    _waves(draw, w, h, int(h * 0.58), 10, (56, 189, 248), 95, phase=0.5)
    _waves(draw, w, h, int(h * 0.62), 7, (14, 165, 233), 80, phase=1.2)
    _tea_garden_terrace(draw, int(w * 0.02), int(h * 0.36), int(w * 0.16), int(h * 0.14))
    _mangrove_silhouette(draw, int(w * 0.78), int(h * 0.34), int(w * 0.18), int(h * 0.14))
    _river_boat(draw, int(w * 0.72), int(h * 0.50), max(w, h) / 900)

    _bangladesh_outline(draw, w, h, color='#047857')
    landmarks = [
        (0.24, 0.18, '#0EA5E9', "Cox's Bazar"),
        (0.56, 0.14, '#16A34A', 'Sylhet'),
        (0.74, 0.38, '#F97316', 'Sundarbans'),
        (0.34, 0.42, '#A855F7', 'Sajek'),
        (0.46, 0.28, '#EF4444', 'Dhaka'),
        (0.66, 0.26, '#FACC15', 'Bandarban'),
        (0.18, 0.32, '#38BDF8', 'Kuakata'),
    ]
    pin_r = int(h * 0.034)
    for lx, ly, color, label in landmarks:
        _landmark_pin(draw, int(w * lx), int(h * ly), pin_r, color, label)

    route_points = [(int(w * 0.18), int(h * 0.32)), (int(w * 0.34), int(h * 0.42)),
                    (int(w * 0.46), int(h * 0.28)), (int(w * 0.56), int(h * 0.14)),
                    (int(w * 0.66), int(h * 0.26)), (int(w * 0.74), int(h * 0.38))]
    for i in range(len(route_points) - 1):
        draw.line([route_points[i], route_points[i + 1]], fill='#FDE68A', width=int(h * 0.008))

    road_y = int(h * 0.70)
    _road(draw, w, road_y, int(h * 0.09))
    path_points = [(int(w * 0.04), h), (int(w * 0.16), road_y + 20), (int(w * 0.38), road_y + 6),
                   (int(w * 0.56), road_y + 18), (int(w * 0.74), road_y + 8), (int(w * 0.94), road_y + 14)]
    draw.line(path_points, fill='#FDE68A', width=int(h * 0.016))

    scale = max(w, h) / 900
    _suitcase(draw, int(w * 0.03), int(h * 0.54), scale * 0.90, '#F97316')
    _suitcase(draw, int(w * 0.78), int(h * 0.50), scale * 1.0, '#0EA5E9')
    _suitcase(draw, int(w * 0.86), int(h * 0.56), scale * 0.75, '#16A34A')
    _coach_livery(draw, int(w * 0.34), int(h * 0.56), 0.68, '#F97316', '#FACC15', 'DHAKA')
    _coach_livery(draw, int(w * 0.52), int(h * 0.60), 0.48, '#0EA5E9', '#38BDF8', 'SYLHET')
    _traveler_group(draw, int(w * 0.10), int(h * 0.60), scale)

    map_x, map_y = int(w * 0.03), int(h * 0.58)
    map_w, map_h = int(w * 0.20), int(h * 0.18)
    draw.rounded_rectangle([map_x, map_y, map_x + map_w, map_y + map_h], radius=12,
                           fill='#FFFBEB', outline='#F97316', width=3)
    draw.text((map_x + 10, map_y + 8), 'Explore Bangladesh', fill='#334155',
              font=_font(max(11, int(h * 0.017)), bold=True))
    for i in range(5):
        yy = map_y + 26 + i * 13
        draw.line([(map_x + 12, yy), (map_x + map_w - 12, yy)], fill='#CBD5E1', width=2)
    draw.line([(map_x + 22, map_y + 34), (map_x + map_w - 22, map_y + map_h - 18)],
              fill='#F97316', width=4)
    draw.ellipse([map_x + map_w - 36, map_y + map_h - 30, map_x + map_w - 18, map_y + map_h - 12],
                 fill='#EF4444', outline='white', width=2)

    beach_x = int(w * 0.80)
    draw.rectangle([beach_x, int(h * 0.56), w - 4, int(h * 0.66)], fill='#FDE68A')
    for bx in range(beach_x, w - 4, 7):
        draw.arc([bx, int(h * 0.58), bx + 14, int(h * 0.66)], 180, 360, fill=(56, 189, 248))
    draw.rectangle([beach_x, int(h * 0.56), w - 4, int(h * 0.59)], fill=(56, 189, 248))


def _fit_cover(img, w, h):
    """Scale and crop an image to completely fill a target area (no letterboxing)."""
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    resample = getattr(Image, 'Resampling', Image).LANCZOS
    resized = img.resize((nw, nh), resample)
    left = max(0, (nw - w) // 2)
    top = max(0, (nh - h) // 2)
    return resized.crop((left, top, left + w, top + h))


def _build_from_photo(name, w, h):
    """Build a full-screen background from a bundled photograph."""
    path = PHOTO_BACKGROUNDS.get(name)
    if not path or not path.exists():
        return None
    img = Image.open(path).convert('RGB')
    img = _fit_cover(img, w, h)
    if name == 'bus_page':
        img = _full_page_scrim(img, top=150, bottom=240)
    return img


def is_photo_background(name):
    path = PHOTO_BACKGROUNDS.get(name)
    return bool(path and path.exists())


def render_immersive_background(name, w, h, title=None, subtitle=None):
    """Return a PIL image sized for the viewport, using photos when available."""
    w, h = max(w, 1), max(h, 1)
    if is_photo_background(name):
        img = _build_from_photo(name, w, h)
        if img and title:
            img = _draw_page_title(img, title, subtitle)
        if img:
            return img
    path = get_banner(name, w, h, title=title, subtitle=subtitle)
    return Image.open(path).copy()


def _cache_path(name, w, h):
    return CACHE_DIR / f'v{BANNER_VERSION}_{name}_{w}x{h}.png'


def _build(name, w, h):
    if name == 'login_hero':
        img = _vertical_gradient(w, h, PALETTES['ocean'])
        d = ImageDraw.Draw(img)
        _sun(d, int(w * 0.82), int(h * 0.22), int(h * 0.16), (250, 204, 21))
        _mountains(d, w, h, int(h * 0.66), int(h * 0.34), (12, 74, 82), 4)
        _mountains(d, w, h, int(h * 0.74), int(h * 0.26), (8, 92, 98), 5)
        _waves(d, w, h, int(h * 0.86), 10, (56, 189, 218), 140, phase=0.3)
        _waves(d, w, h, int(h * 0.92), 8, (14, 116, 144), 100, phase=1.1)
        _road(d, w, int(h * 0.995) - 6, 0)
        img = _overlay_scrim(img, 110)

    elif name in ('admin_hero', 'customer_hero'):
        palette = PALETTES['sunset'] if name == 'admin_hero' else PALETTES['lagoon']
        img = _vertical_gradient(w, h, palette)
        d = ImageDraw.Draw(img)
        _sun(d, int(w * 0.12), int(h * 0.28), int(h * 0.20), (255, 237, 160))
        _mountains(d, w, h, int(h * 0.72), int(h * 0.30), _lerp(palette[0], (0, 0, 0), 0.25), 5)
        wave_color = _lerp(palette[2], (255, 255, 255), 0.35)
        _waves(d, w, h, int(h * 0.88), 9, wave_color, 160, phase=0.6)
        img = _overlay_scrim(img, 70)

    elif name == 'bus_page':
        img = _build_from_photo(name, w, h)
        if img is None:
            img = _vertical_gradient(w, h, [(15, 23, 42), (30, 64, 175), (14, 116, 144),
                                            (56, 189, 248), (186, 230, 253)])
            d = ImageDraw.Draw(img)
            _bus_interior_scene(d, w, h)
            img = _full_page_scrim(img, top=140, bottom=230)

    elif name == 'bookings_page':
        img = _vertical_gradient(w, h, [(4, 47, 46), (6, 95, 70), (16, 185, 129),
                                        (110, 231, 183), (209, 250, 229)])
        d = ImageDraw.Draw(img)
        _bookings_confirmation_scene(d, w, h)
        img = _full_page_scrim(img, top=140, bottom=220)

    elif name == 'create_booking_page':
        img = _vertical_gradient(w, h, [(49, 46, 129), (109, 40, 217), (14, 116, 144),
                                        (56, 189, 248), (251, 146, 60), (254, 215, 170)])
        d = ImageDraw.Draw(img)
        _create_booking_explore_scene(d, w, h)
        img = _full_page_scrim(img, top=140, bottom=230)

    elif name == 'bus_hero':
        img = _vertical_gradient(w, h, PALETTES['dusk'])
        d = ImageDraw.Draw(img)
        for i in range(3):
            _sun(d, int(w * (0.15 + i * 0.35)), int(h * 0.22), 3, (250, 204, 21))
        _road(d, w, int(h * 0.72), int(h * 0.14))
        _bus(d, int(w * 0.5 - 130), int(h * 0.40), min(w, h) / 260 + 1.0, '#F97316')
        _bus(d, int(w * 0.08), int(h * 0.5), 0.75, '#0EA5E9')
        img = _overlay_scrim(img, 60)

    elif name == 'bookings_hero':
        img = _vertical_gradient(w, h, PALETTES['forest'])
        d = ImageDraw.Draw(img)
        _ticket(d, int(w * 0.58), int(h * 0.22), min(320, int(w * 0.36)), int(h * 0.58))
        _checkmark_badge(d, int(w * 0.20), int(h * 0.5), int(h * 0.22))
        img = _overlay_scrim(img, 55)

    elif name == 'create_booking_hero':
        img = _vertical_gradient(w, h, PALETTES['royal'])
        d = ImageDraw.Draw(img)
        _road(d, w, int(h * 0.78), int(h * 0.10))
        for i, sc in enumerate((0.55, 0.85, 1.0)):
            _suitcase(d, int(w * (0.15 + i * 0.28)), int(h * 0.42), sc)
        _sun(d, int(w * 0.90), int(h * 0.2), int(h * 0.14), (250, 204, 21))
        img = _overlay_scrim(img, 55)

    elif name == 'destination_beach':
        img = _vertical_gradient(w, h, PALETTES['lagoon'])
        d = ImageDraw.Draw(img)
        _sun(d, int(w * 0.78), int(h * 0.28), int(h * 0.22), (255, 237, 160))
        _waves(d, w, h, int(h * 0.72), 8, (255, 255, 255), 90, phase=0.2)
        _waves(d, w, h, int(h * 0.84), 10, (8, 145, 178), 120, phase=1.4)

    elif name == 'destination_hills':
        img = _vertical_gradient(w, h, PALETTES['forest'])
        d = ImageDraw.Draw(img)
        _sun(d, int(w * 0.20), int(h * 0.22), int(h * 0.16), (255, 237, 160))
        _mountains(d, w, h, int(h * 0.80), int(h * 0.42), (12, 74, 42), 4)
        _mountains(d, w, h, int(h * 0.90), int(h * 0.30), (30, 100, 60), 5)

    elif name == 'destination_river':
        img = _vertical_gradient(w, h, PALETTES['ocean'])
        d = ImageDraw.Draw(img)
        _mountains(d, w, h, int(h * 0.55), int(h * 0.22), (10, 60, 68), 6)
        _waves(d, w, h, int(h * 0.72), 7, (56, 189, 218), 80, phase=0.4)
        _waves(d, w, h, int(h * 0.86), 9, (14, 116, 144), 110, phase=1.6)

    elif name == 'destination_heritage':
        img = _vertical_gradient(w, h, PALETTES['sunset'])
        d = ImageDraw.Draw(img)
        _sun(d, int(w * 0.85), int(h * 0.2), int(h * 0.14), (255, 237, 160))
        base = int(h * 0.85)
        d.rectangle([w * 0.30, base - h * 0.42, w * 0.70, base], fill=(120, 53, 15))
        d.polygon([(w * 0.27, base - h * 0.42), (w * 0.5, base - h * 0.60), (w * 0.73, base - h * 0.42)],
                  fill=(146, 64, 14))
        for i in range(3):
            cx = w * (0.38 + i * 0.12)
            d.rectangle([cx, base - h * 0.30, cx + w * 0.05, base], fill=(194, 65, 12))

    elif name == 'destinations_hero':
        img = _vertical_gradient(w, h, PALETTES['ocean'])
        d = ImageDraw.Draw(img)
        _sun(d, int(w * 0.88), int(h * 0.20), int(h * 0.15), (255, 237, 160))
        _mountains(d, w, h, int(h * 0.62), int(h * 0.24), (10, 60, 68), 3)
        base = int(h * 0.62)
        d.rectangle([w * 0.06, base - h * 0.16, w * 0.155, base], fill=(120, 53, 15))
        d.polygon([(w * 0.045, base - h * 0.16), (w * 0.108, base - h * 0.24), (w * 0.171, base - h * 0.16)],
                  fill=(146, 64, 14))
        _waves(d, w, h, int(h * 0.82), 8, (56, 189, 218), 130, phase=0.3)
        _waves(d, w, h, int(h * 0.90), 7, (14, 116, 144), 95, phase=1.2)
        img = _overlay_scrim(img, 90)

    elif name == 'packages_hero':
        img = _vertical_gradient(w, h, PALETTES['forest'])
        d = ImageDraw.Draw(img)
        _mountains(d, w, h, int(h * 0.78), int(h * 0.30), (14, 74, 45), 4)
        _road(d, w, int(h * 0.80), int(h * 0.10))
        cx, top = int(w * 0.5), int(h * 0.16)
        pin_r = int(h * 0.16)
        d.polygon([(cx - pin_r, top), (cx + pin_r, top), (cx, top + pin_r * 2.1)], fill=SUNSET_RGB)
        d.ellipse([cx - pin_r, top - pin_r * 0.9, cx + pin_r, top + pin_r * 0.9], fill=SUNSET_RGB)
        d.ellipse([cx - pin_r * 0.4, top - pin_r * 0.3, cx + pin_r * 0.4, top + pin_r * 0.5], fill='white')
        img = _overlay_scrim(img, 70)

    elif name == 'shield_hero':
        img = _vertical_gradient(w, h, PALETTES['royal'])
        d = ImageDraw.Draw(img)
        cx, cy = int(w * 0.5), int(h * 0.52)
        r = int(h * 0.34)
        d.polygon([
            (cx - r, cy - r * 0.75), (cx, cy - r), (cx + r, cy - r * 0.75),
            (cx + r, cy + r * 0.15), (cx, cy + r), (cx - r, cy + r * 0.15),
        ], fill='white')
        m = r * 0.65
        d.rectangle([cx - m * 0.18, cy - m * 0.55, cx + m * 0.18, cy + m * 0.55], fill=(67, 56, 178))
        d.rectangle([cx - m * 0.55, cy - m * 0.18, cx + m * 0.55, cy + m * 0.18], fill=(67, 56, 178))
        img = _overlay_scrim(img, 55)

    elif name == 'medical_hero':
        img = _vertical_gradient(w, h, [(127, 29, 29), (220, 38, 38), (252, 165, 165)])
        d = ImageDraw.Draw(img)
        r = int(h * 0.28)
        cx, cy = int(w * 0.5), int(h * 0.5)
        d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=int(r * 0.25), fill='white')
        bar = int(r * 0.32)
        d.rectangle([cx - bar / 2, cy - r * 0.6, cx + bar / 2, cy + r * 0.6], fill=(220, 38, 38))
        d.rectangle([cx - r * 0.6, cy - bar / 2, cx + r * 0.6, cy + bar / 2], fill=(220, 38, 38))
        img = _overlay_scrim(img, 40)

    else:
        img = _vertical_gradient(w, h, PALETTES['ocean'])

    return img


DESTINATION_THEME = {
    "Cox's Bazar": 'destination_beach',
    "Saint Martin's Island": 'destination_beach',
    'Kuakata': 'destination_beach',
    'Sundarbans': 'destination_river',
    'Tanguar Haor': 'destination_river',
    'Ratargul': 'destination_river',
    'Sylhet': 'destination_hills',
    'Srimangal': 'destination_hills',
    'Sajek Valley': 'destination_hills',
    'Bandarban': 'destination_hills',
    'Rangamati': 'destination_hills',
    'Jaflong': 'destination_hills',
    'Sonargaon': 'destination_heritage',
    'Paharpur': 'destination_heritage',
}


def get_banner(name: str, w: int, h: int, title=None, subtitle=None) -> str:
    """Return a filesystem path to a (cached) banner PNG of the given size."""
    cache_key = name
    if title:
        cache_key = f'{name}_titled'
    path = _cache_path(cache_key, w, h)
    if not path.exists():
        img = _build(name, w, h)
        if title:
            img = _draw_page_title(img, title, subtitle)
        img.save(path, 'PNG')
    return str(path)


def get_destination_banner(destination_name: str, w: int, h: int) -> str:
    theme = DESTINATION_THEME.get(destination_name, 'destination_hills')
    return get_banner(theme, w, h)
