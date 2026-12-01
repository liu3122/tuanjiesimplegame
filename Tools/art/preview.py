# -*- coding: utf-8 -*-
"""把一批透明 PNG 拼成预览图：每个素材放在"半边蓝天、半边奶白"的底上，便于检查抠图边缘。
用法：python -I preview.py <输出.jpg> <列数> <单格宽> <图片|标签> ...
"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont

out = pathlib.Path(sys.argv[1])
cols, cw = int(sys.argv[2]), int(sys.argv[3])
items = [(pathlib.Path(a.rsplit("|", 1)[0]), a.rsplit("|", 1)[1]) for a in sys.argv[4:]]
font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)
PAD, LABEL = 10, 22
ch = cw + LABEL
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (cw + PAD) + PAD, rows * (ch + PAD) + PAD), (46, 50, 58))
d = ImageDraw.Draw(sheet)
for i, (p, label) in enumerate(items):
    r, c = divmod(i, cols)
    x, y = PAD + c * (cw + PAD), PAD + r * (ch + PAD)
    bg = Image.new("RGB", (cw, cw), (46, 201, 230))
    bg.paste((255, 249, 240), (cw // 2, 0, cw, cw))
    sheet.paste(bg, (x, y))
    im = Image.open(p).convert("RGBA")
    s = min((cw - 16) / im.width, (cw - 16) / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    sheet.paste(im, (x + (cw - im.width) // 2, y + (cw - im.height) // 2), im)
    d.text((x + 4, y + cw + 2), f"{label} {Image.open(p).size[0]}×{Image.open(p).size[1]}", fill=(255, 255, 255), font=font)
sheet.save(out, quality=90)
print("preview:", out, sheet.size)
