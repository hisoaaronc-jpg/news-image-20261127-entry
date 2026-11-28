#!/usr/bin/env python3
"""Render the front page for Friday 27 November 2026.

Draws a classic newspaper front page at 1024x1024 with PIL and saves it
as frontpage.png next to this file. Every story on the page was reported
on 27 November 2026 and cross-checked against at least two outlets
(Reuters, AP, CNN, BBC, WSJ and syndicated wires).

Run:  python3 make_frontpage.py
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "frontpage.png")

W = 1024
H = 1024
MARGIN = 38

PAPER = (247, 242, 230)
INK = (18, 16, 12)
FAINT = (92, 84, 70)
ACCENT = (163, 22, 33)
RULE = (18, 16, 12)
SKY = (24, 30, 46)
BURST = (232, 119, 34)
BURST_CORE = (250, 199, 102)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, font, leading, fill=INK):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, s, font, fill=INK):
    draw.text((cx - text_w(draw, s, font) / 2, y), s, font=font, fill=fill)


def fit_headline(draw, s, max_w, start, floor, max_lines=3):
    """Shrink a headline font until the wrapped text fits max_lines."""
    size = start
    while size > floor:
        f = F(SERIF_BOLD, size)
        lines = wrap(draw, s, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 2
    f = F(SERIF_BOLD, floor)
    return f, wrap(draw, s, f, max_w)


def kicker(draw, x, y, s, fill=ACCENT):
    draw.text((x, y), s, font=F(SANS_BOLD, 17), fill=fill)
    return y + 24


def panel(draw, x, y, w, kick, head, body, head_size=29, head_lines=3):
    """One news panel: kicker, headline, short body. Returns bottom y."""
    y = kicker(draw, x, y, kick)
    hf, lines = fit_headline(draw, head, w, head_size, 20, head_lines)
    step = int(hf.size * 1.12)
    y = draw_lines(draw, x, y, lines, hf, step)
    y += 5
    bf = F(SERIF, 18)
    blines = wrap(draw, body, bf, w)
    y = draw_lines(draw, x, y, blines, bf, 23, fill=(40, 36, 30))
    return y


def drone_art(draw, x, y, w, h):
    """A night-sky scene: a quadcopter drone and an explosion burst."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    # stars
    import random
    rng = random.Random(27)
    for _ in range(46):
        sx = x + rng.randint(6, w - 6)
        sy = y + rng.randint(6, int(h * 0.55))
        draw.point((sx, sy), fill=(210, 216, 235))
    # ground strip
    gy = y + h - 34
    draw.rectangle([x, gy, x + w, y + h], fill=(12, 14, 20))
    draw.line([x, gy, x + w, gy], fill=(120, 128, 150), width=2)
    # radar mast on the ground
    mx = x + 52
    draw.line([mx, gy, mx, gy - 58], fill=(168, 176, 196), width=4)
    draw.line([mx - 20, gy - 58, mx + 20, gy - 58], fill=(168, 176, 196), width=4)
    draw.arc([mx - 26, gy - 92, mx + 26, gy - 40], start=200, end=340,
             fill=(168, 176, 196), width=3)
    # explosion burst, low right
    import math
    bx, by = x + w - 92, gy - 26
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = 46 if i % 2 == 0 else 20
        pts.append((bx + r * math.cos(ang), by - abs(r * math.sin(ang)) * 0.9
                    if math.sin(ang) > 0 else by + r * math.sin(ang) * 0.4))
    draw.polygon(pts, fill=BURST)
    draw.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=BURST_CORE)
    # drone silhouette, upper middle
    dx, dy = x + int(w * 0.52), y + 52
    draw.line([dx - 58, dy - 16, dx + 58, dy + 16], fill=(226, 230, 240), width=5)
    draw.line([dx - 58, dy + 16, dx + 58, dy - 16], fill=(226, 230, 240), width=5)
    for cx, cy in ((dx - 58, dy - 16), (dx + 58, dy + 16),
                   (dx - 58, dy + 16), (dx + 58, dy - 16)):
        draw.ellipse([cx - 17, cy - 5, cx + 17, cy + 5], outline=(226, 230, 240), width=3)
    draw.rounded_rectangle([dx - 20, dy - 11, dx + 20, dy + 11], 6,
                           fill=(226, 230, 240))
    draw.ellipse([dx - 5, dy + 8, dx + 5, dy + 17], fill=ACCENT)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    left = MARGIN
    right = W - MARGIN
    width = right - left

    # --- top strip -----------------------------------------------------
    d.text((left, 24), "FRIDAY EDITION", font=F(SANS_BOLD, 16), fill=FAINT)
    tag = "ALL THE DAY'S NEWS IN ONE IMAGE"
    d.text((right - text_w(d, tag, F(SANS_BOLD, 16)), 24), tag,
           font=F(SANS_BOLD, 16), fill=FAINT)
    d.line([left, 52, right, 52], fill=RULE, width=3)

    # --- masthead ------------------------------------------------------
    centered(d, W / 2, 66, "THE WORLD TODAY", F(SERIF_BLACK, 90))
    d.line([left, 178, right, 178], fill=RULE, width=2)

    # --- date band -----------------------------------------------------
    d.rectangle([left, 190, right, 232], fill=INK)
    centered(d, W / 2, 198, "27 NOVEMBER 2026  ·  FRIDAY",
             F(SANS_BOLD, 27), fill=PAPER)
    d.line([left, 242, right, 242], fill=RULE, width=3)

    # --- lead story ----------------------------------------------------
    ly = 258
    art_w = 342
    art_x = right - art_w
    text_w_max = width - art_w - 26
    y = kicker(d, left, ly, "MIDDLE EAST — THE GULF")
    hf, lines = fit_headline(
        d, "Iran Denies Deadly Drone Strike on Kuwait", text_w_max, 47, 30, 3)
    y = draw_lines(d, left, y, lines, hf, int(hf.size * 1.1))
    y += 8
    dek = ("Two Italian technicians were killed when drones hit an "
           "air-defence station. Kuwait and Rome blame Tehran; Iran cries "
           "\"false flag\" — and oil prices climb.")
    y = draw_lines(d, left, y, wrap(d, dek, F(SERIF, 21), text_w_max),
                   F(SERIF, 21), 27, fill=(40, 36, 30))
    drone_art(d, art_x, ly, art_w, 184)
    cap = "KUWAIT — Drones struck an air-defence site; two Italians died."
    d.text((art_x, ly + 190), "\n".join(wrap(d, cap, F(SERIF_IT, 15), art_w)),
           font=F(SERIF_IT, 15), fill=FAINT)
    lead_bottom = max(y, ly + 228)
    d.line([left, lead_bottom + 6, right, lead_bottom + 6], fill=RULE, width=2)

    # --- two-column rows ----------------------------------------------
    col_gap = 30
    col_w = (width - col_gap) // 2
    col2_x = left + col_w + col_gap
    ry = lead_bottom + 20
    b1 = panel(d, left, ry, col_w, "EUROPE — BRUSSELS",
               "EU Summit Ends With No Deal on Budget or Ukraine Loan",
               "After 12 hours of talks, leaders left empty-handed. "
               "24 of 27 backed a \u20ac45bn loan for Kyiv; Macron set a "
               "31 December deadline.")
    b2 = panel(d, col2_x, ry, col_w, "UNITED STATES — THE STORM",
               "Nor'easter Batters East Coast; Macy's Parade Moved to Saturday",
               "A coastal storm knocked out power for over 250,000 people. "
               "For the first time in its history, the 100th Thanksgiving "
               "parade was postponed for weather.")
    row1_bottom = max(b1, b2)
    d.line([left + col_w + col_gap // 2, ry, left + col_w + col_gap // 2,
            row1_bottom], fill=(178, 168, 148), width=1)
    d.line([left, row1_bottom + 8, right, row1_bottom + 8], fill=RULE, width=1)

    ry2 = row1_bottom + 20
    b3 = panel(d, left, ry2, col_w, "CYBER — WASHINGTON",
               "Hackers Breach the U.S. Air Force's Cloud One Platform",
               "The intrusion into the service's flagship computing "
               "platform set off an investigation into how America's "
               "military networks are protected.")
    b4 = panel(d, col2_x, ry2, col_w, "AFRICA — KENYA",
               "Cult Leader Guilty Over 123 Starvation Deaths",
               "A Mombasa court convicted Paul Mackenzie of manslaughter: "
               "his followers fasted to death in Shakahola forest \"to meet "
               "Jesus\". He is already serving 200 years.")
    row2_bottom = max(b3, b4)
    d.line([left + col_w + col_gap // 2, ry2, left + col_w + col_gap // 2,
            row2_bottom], fill=(178, 168, 148), width=1)
    d.line([left, row2_bottom + 8, right, row2_bottom + 8], fill=RULE, width=2)

    # --- Black Friday band --------------------------------------------
    by = row2_bottom + 18
    d.text((left, by), "BLACK FRIDAY", font=F(SANS_BOLD, 19), fill=ACCENT)
    big = "$13 BILLION"
    d.text((left, by + 24), big, font=F(SERIF_BLACK, 48), fill=INK)
    bf_text = ("U.S. online sales top $13bn in a single day. Adobe, via "
               "Reuters: $9.7bn spent by early evening, up 12.8% on last year.")
    bx = left + text_w(d, big, F(SERIF_BLACK, 48)) + 24
    d.text((bx, by + 26), "\n".join(wrap(d, bf_text, F(SERIF, 19), right - bx)),
           font=F(SERIF, 19), fill=(40, 36, 30))
    band_bottom = by + 84
    d.line([left, band_bottom, right, band_bottom], fill=RULE, width=3)

    # --- ticker ---------------------------------------------------------
    ty = band_bottom + 10
    d.text((left, ty), "ALSO ON FRIDAY", font=F(SANS_BOLD, 15), fill=ACCENT)
    ticker = ("Canada's top court upholds Quebec's religious-symbols law  ·  "
              "New Zealand's coalition falls one seat short  ·  "
              "Spain heads into a Sunday election  ·  "
              "Oil posts its first weekly gain of November")
    tx = left + text_w(d, "ALSO ON FRIDAY  ", F(SANS_BOLD, 15)) + 8
    d.text((tx, ty - 1), "\n".join(wrap(d, ticker, F(SANS, 15), right - tx)),
           font=F(SANS, 15), fill=(40, 36, 30))

    # --- footer ----------------------------------------------------------
    foot = "Front page compiled from reports by Reuters, AP, CNN, BBC and the Wall Street Journal — 27 November 2026."
    centered(d, W / 2, H - 22, foot, F(SERIF_IT, 13), fill=FAINT)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
