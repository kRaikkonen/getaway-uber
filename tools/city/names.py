# Every real name in one plain lettering: names.png (one channel, 2048 wide) and where each lies. Order: streets, shops, buildings.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = 'C:/Windows/Fonts/arialbd.ttf'; W = 2048; ROW = 28
def atlas(words, out):
    f = ImageFont.truetype(FONT, 21); im = Image.new('L', (W, 8192)); d = ImageDraw.Draw(im); x = y = 0; rect = []
    for w in words:
        w = w.strip(); b = d.textbbox((0, 0), w, font=f); n = min(b[2] - b[0] + 14, W)
        if x + n > W: x = 0; y += ROW
        if y + ROW > 8192: rect.append(None); continue
        d.text((x + 7 - b[0], y + ROW / 2), w, font=f, fill=255, anchor='lm'); rect.append((x, y, x + n, y + ROW)); x += n
    H = 512
    while H < y + ROW: H += 256
    im.crop((0, 0, W, H)).save(out, optimize=True); return [None if r is None else (r[0] / W, r[1] / H, r[2] / W, r[3] / H) for r in rect], (W, H)
