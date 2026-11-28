#!/usr/bin/env python3
"""Draw the "Your Melody" image for the Melody in Frame bounty.

Melody (verified, do not change): E5(0.5) A4(1) A4(0.5) G4(1)
G5(0.5) D5(1) A4(0.5) G4(1).  Melody No = 314.

Output: entry.png, 1024x1024, well under 1 MiB.
Run:  python3 generate_melody.py [output_path]
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- data
MELODY = [
    ("E5", 0.5),
    ("A4", 1.0),
    ("A4", 0.5),
    ("G4", 1.0),
    ("G5", 0.5),
    ("D5", 1.0),
    ("A4", 0.5),
    ("G4", 1.0),
]
MELODY_NO = 314

# Treble staff, bottom line E4 = step 0. Each step (line or space) = 1.
# Lines: E4 G4 B4 D5 F5 -> steps 0, 2, 4, 6, 8.
PITCH_STEP = {"E4": 0, "F4": 1, "G4": 2, "A4": 3, "B4": 4,
              "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9}

# ---------------------------------------------------------------- style
W, H = 1024, 1024
BG = (255, 255, 255)
INK = (26, 26, 46)          # near-black navy
NAVY = (27, 38, 88)         # badge / title navy
GOLD = (176, 141, 44)       # dark gold accent
GREY = (90, 96, 110)        # secondary text
LIGHT_GREY = (200, 205, 214)
STAFF = (60, 64, 80)

FONT_DIR = "/usr/share/fonts/truetype"
SANS = os.path.join(FONT_DIR, "dejavu/DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "dejavu/DejaVuSans-Bold.ttf")
MUSIC = os.path.join(FONT_DIR, "noto/NotoMusic-Regular.ttf")


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def text_center(draw, cx, y, text, fnt, fill):
    """Draw text centred on cx, top edge at y. Returns its width."""
    bbox = draw.textbbox((0, 0), text, font=fnt)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2 - bbox[0], y), text, font=fnt, fill=fill)
    return w


def draw_note_head(draw, cx, cy):
    """Filled, slightly tilted oval note head centred on (cx, cy)."""
    tmp = Image.new("RGBA", (64, 48), (0, 0, 0, 0))
    t = ImageDraw.Draw(tmp)
    t.ellipse([6, 8, 58, 40], fill=INK + (255,))
    tmp = tmp.rotate(-18, resample=Image.BICUBIC, center=(32, 24))
    draw._image.paste(tmp, (int(cx - 32), int(cy - 24)), tmp)


def draw_flag(draw, sx, tip_y, stem_down):
    """Single eighth-note flag at the stem tip (sx, tip_y)."""
    if stem_down:
        # flag hangs below the stem tip, curving right then up
        pts = [(sx, tip_y), (sx + 30, tip_y + 6), (sx + 30, tip_y + 30),
               (sx + 24, tip_y + 34), (sx + 12, tip_y + 22),
               (sx + 5, tip_y + 8)]
    else:
        # flag rises from the stem tip, curving right then down
        pts = [(sx, tip_y), (sx + 30, tip_y - 6), (sx + 30, tip_y - 30),
               (sx + 24, tip_y - 34), (sx + 12, tip_y - 22),
               (sx + 5, tip_y - 8)]
    draw.polygon(pts, fill=INK)


def draw_note(draw, cx, cy, is_eighth, name):
    """One note: filled head + stem; eighth notes (0.5 beat) get a flag.

    Notes above the middle line (B4, step 4) get a downward stem,
    notes on/below it get an upward stem -- standard notation.
    """
    step = PITCH_STEP[name]
    stem_down = step > 4
    stem_len = 68
    draw_note_head(draw, cx, cy)
    if stem_down:
        sx = cx - 15  # stem on the left side of the head
        draw.line([(sx, cy - 4), (sx, cy + stem_len)], fill=INK, width=5)
        if is_eighth:
            draw_flag(draw, sx, cy + stem_len, True)
    else:
        sx = cx + 15  # stem on the right side of the head
        draw.line([(sx, cy + 4), (sx, cy - stem_len)], fill=INK, width=5)
        if is_eighth:
            draw_flag(draw, sx, cy - stem_len, False)


def draw_mini_note(draw, cx, cy, flagged):
    """Small legend icon: head + stem, optionally flagged."""
    tmp = Image.new("RGBA", (44, 34), (0, 0, 0, 0))
    t = ImageDraw.Draw(tmp)
    t.ellipse([4, 6, 40, 28], fill=INK + (255,))
    tmp = tmp.rotate(-18, resample=Image.BICUBIC, center=(22, 17))
    draw._image.paste(tmp, (int(cx - 22), int(cy - 17)), tmp)
    sx = cx + 11
    draw.line([(sx, cy), (sx, cy - 34)], fill=INK, width=4)
    if flagged:
        draw_flag(draw, sx, cy - 34, False)


# ---------------------------------------------------------------- build
def build(path):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Thin framed border.
    draw.rounded_rectangle([18, 18, W - 18, H - 18], radius=26,
                           outline=NAVY, width=4)

    # ---- header
    f_title = font(SANS_BOLD, 78)
    f_sub = font(SANS_BOLD, 34)
    text_center(draw, W // 2, 52, "Your Melody", f_title, NAVY)
    text_center(draw, W // 2, 148, "S Y M P H O N Y   P r e l u d e",
                f_sub, GOLD)

    # ---- Melody No badge (big, high contrast)
    draw.rounded_rectangle([302, 208, 722, 282], radius=18,
                           fill=NAVY, outline=GOLD, width=4)
    f_badge = font(SANS_BOLD, 46)
    text_center(draw, W // 2, 222, "Melody No 314", f_badge, (255, 255, 255))

    # ---- staff geometry
    # Top staff line (F5, step 8) at y=410; one step = 18 px.
    top_line_y = 410
    step_px = 18

    def y_for_step(step):
        return top_line_y + (8 - step) * step_px

    staff_left, staff_right = 70, 954
    for line_step in (8, 6, 4, 2, 0):
        y = y_for_step(line_step)
        draw.line([(staff_left, y), (staff_right, y)], fill=STAFF, width=3)

    # Treble clef (Noto Music) at the left of the staff.
    f_clef = font(MUSIC, 175)
    draw.text((82, 322), "\U0001D11E", font=f_clef, fill=INK)

    # Sequence numbers above the staff.
    f_idx = font(SANS_BOLD, 22)
    note_xs = [205 + i * 96 for i in range(8)]
    for i, x in enumerate(note_xs, start=1):
        text_center(draw, x, 330, str(i), f_idx, GREY)

    # ---- the eight notes
    for (name, beats), x in zip(MELODY, note_xs):
        cy = y_for_step(PITCH_STEP[name])
        draw_note(draw, x, cy, beats == 0.5, name)

    # ---- labels under each note: name + duration
    f_name = font(SANS_BOLD, 36)
    f_beat = font(SANS, 22)
    for (name, beats), x in zip(MELODY, note_xs):
        text_center(draw, x, 592, name, f_name, INK)
        beat_text = "\u00bd beat" if beats == 0.5 else "1 beat"
        text_center(draw, x, 640, beat_text, f_beat, GREY)

    # ---- divider + full sequence line
    draw.line([(120, 706), (W - 120, 706)], fill=LIGHT_GREY, width=2)
    f_seq = font(SANS_BOLD, 30)
    seq = "  \u00b7  ".join(name for name, _ in MELODY)
    text_center(draw, W // 2, 730, seq, f_seq, NAVY)

    # ---- rhythm legend (quarter vs eighth)
    f_leg = font(SANS, 27)
    draw_mini_note(draw, 215, 845, flagged=False)
    draw.text((245, 818), "1 beat  =  quarter note", font=f_leg, fill=GREY)
    draw_mini_note(draw, 585, 845, flagged=True)
    draw.text((615, 818), "\u00bd beat  =  eighth note", font=f_leg, fill=GREY)

    # ---- footer
    f_foot = font(SANS, 25)
    text_center(draw, W // 2, 905,
                "SYMPHONY Prelude  \u00b7  Prelude Pass #314  \u00b7  Eight notes, one melody",
                f_foot, GREY)

    img.save(path, "PNG", optimize=True)
    size = os.path.getsize(path)
    print(f"wrote {path}: {img.size[0]}x{img.size[1]} px, {size} bytes")
    assert size <= 1_048_576, "entry.png exceeds 1 MiB"
    assert img.size[0] <= 1024 and img.size[1] <= 1024
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    build(out)
