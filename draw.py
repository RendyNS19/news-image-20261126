#!/usr/bin/env python3
"""Draw the 1024x1024 newspaper front page for Thursday 26 November 2026.
Reads stories.json, writes entry.png. Deterministic: no clock, no randomness.
v2: flow-based vertical layout (no fixed overlaps), markets in 2 rows of 5."""
import json
from PIL import Image, ImageDraw, ImageFont

REPO = "/home/hatch/workspace/makefun/news-image-20261126-repo"
with open(f"{REPO}/stories.json", encoding="utf-8") as f:
    S = json.load(f)

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (176, 30, 36)
MUTED = (107, 101, 90)
GREEN = (26, 122, 58)
RULE = (60, 56, 48)
FAINT = (200, 193, 178)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 36  # margin
CW = W - 2 * MX  # content width

# ---- masthead ----
title = S["paper"].upper()
tf = font(SERIF_B, 62)
tw = d.textlength(title, font=tf)
d.text(((W - tw) / 2, 22), title, font=tf, fill=INK)
df = font(SANS, 17)
dateline = S["date"].upper() + "  ·  ONE DAY, ONE PAGE, THE WORLD'S NEWS"
dw = d.textlength(dateline, font=df)
d.text(((W - dw) / 2, 96), dateline, font=df, fill=MUTED)
d.line([(MX, 126), (W - MX, 126)], fill=RULE, width=3)
d.line([(MX, 132), (W - MX, 132)], fill=RULE, width=1)

y = 146
# ---- hero (full width, text only) ----
hero = S["hero"]
d.text((MX, y), hero["kicker"], font=font(SANS_B, 17), fill=RED)
y += 26
hf = font(SERIF_B, 46)
hlines = wrap(d, hero["headline"], hf, CW)
for ln in hlines:
    d.text((MX, y), ln, font=hf, fill=INK)
    y += 52
y += 2
bf = font(SANS, 18)
deck = ("The 100th Macy's Thanksgiving Day Parade moves to Saturday, Nov. 28, "
        "8:30 a.m. ET as a coastal storm brings high winds, heavy rain and "
        "flooding. Balloons deflated, to be reinflated; about 900,000 without "
        "power, 2,000+ flights delayed.")
for ln in wrap(d, deck, bf, CW):
    d.text((MX, y), ln, font=bf, fill=INK)
    y += 23
y += 4
d.text((MX, y), "Sources: " + hero["source"], font=font(SANS, 13), fill=MUTED)
y += 22
d.line([(MX, y), (W - MX, y)], fill=RULE, width=2)
y += 14

# ---- tiles 2x2 ----
tw_, th = 465, 126
gap = 22
ty0 = y
for i, t in enumerate(S["tiles"]):
    col, row = i % 2, i // 2
    x = MX + col * (tw_ + gap)
    ty = ty0 + row * (th + 14)
    d.text((x, ty), t["kicker"], font=font(SANS_B, 13), fill=RED)
    hlf = font(SERIF_B, 23)
    hl = wrap(d, t["headline"], hlf, tw_)
    yy = ty + 20
    for ln in hl[:2]:
        d.text((x, yy), ln, font=hlf, fill=INK)
        yy += 28
    bdf = font(SANS, 14)
    bl = wrap(d, t["body"], bdf, tw_)
    for ln in bl[:3]:
        d.text((x, yy), ln, font=bdf, fill=INK)
        yy += 19
d.line([(W // 2, ty0), (W // 2, ty0 + 2 * th + 14)], fill=FAINT, width=1)
d.line([(MX, ty0 + th + 7), (W - MX, ty0 + th + 7)], fill=FAINT, width=1)
y = ty0 + 2 * th + 14 + 8

# ---- wide tile ----
d.rectangle([MX, y, W - MX, y + 72], fill=(232, 226, 210))
d.text((MX + 14, y + 7), S["wide"]["kicker"], font=font(SANS_B, 13), fill=RED)
d.text((MX + 14, y + 26), S["wide"]["headline"], font=font(SERIF_B, 23), fill=INK)
d.text((MX + 14, y + 53), S["wide"]["body"], font=font(SANS, 14), fill=INK)
y += 72 + 8

# ---- IN BRIEF ----
d.text((MX, y), "IN BRIEF", font=font(SANS_B, 15), fill=INK)
d.line([(MX + 92, y + 8), (W - MX, y + 8)], fill=RULE, width=1)
y += 24
bf2 = font(SANS, 14)
bw = 465
for i, item in enumerate(S["briefs"]):
    col, row = i % 2, i // 2
    x = MX + col * (bw + gap)
    iy = y + row * 36
    lines = wrap(d, item, bf2, bw - 16)
    d.text((x, iy), "•", font=bf2, fill=RED)
    yy = iy
    for ln in lines[:2]:
        d.text((x + 16, yy), ln, font=bf2, fill=INK)
        yy += 18
y += 3 * 36 + 4

# ---- markets strip ----
d.line([(MX, y), (W - MX, y)], fill=RULE, width=2)
y += 8
mhf = font(SANS_B, 14)
d.text((MX, y), S["markets"]["header"], font=mhf, fill=INK)
note = S["markets"]["note"]
nf2 = font(SANS, 12)
d.text((W - MX - d.textlength(note, font=nf2), y + 1), note, font=nf2, fill=MUTED)
y += 20
nf = font(SANS_B, 12)
vf = font(SANS, 13)
pf = font(SANS_B, 13)


def market_row(yy, items):
    x = MX
    cell = CW / len(items)
    for name, val, pct in items:
        d.text((x, yy), name, font=nf, fill=INK)
        d.text((x, yy + 16), val, font=vf, fill=INK)
        col = GREEN if pct.startswith("+") else RED
        vw = d.textlength(val, font=vf)
        d.text((x + vw + 5, yy + 16), pct, font=pf, fill=col)
        x += cell


market_row(y, S["markets"]["row1"])
y += 34
market_row(y, S["markets"]["row2"])
y += 34

# ---- footer ----
d.line([(MX, y + 6), (W - MX, y + 6)], fill=RULE, width=1)
ff = font(SANS, 13)
ft = S["paper"] + "  ·  " + S["date"] + "  ·  " + S["footer"]
fw = d.textlength(ft, font=ff)
d.text(((W - fw) / 2, y + 12), ft, font=ff, fill=MUTED)

img.save(f"{REPO}/entry.png", optimize=True)
print("saved", f"{REPO}/entry.png")
