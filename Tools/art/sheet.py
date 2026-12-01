# -*- coding: utf-8 -*-
"""把 generated-images 里的图拼成带标签的总览图（等比缩放，不裁切）。用法：
python -I sheet.py <输出路径> <列数> <单格宽> <文件路径|标签> ...
"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont

out = pathlib.Path(sys.argv[1])
cols = int(sys.argv[2])
cell_w = int(sys.argv[3])
items = []
for a in sys.argv[4:]:
    p, label = a.rsplit("|", 1)
    items.append((pathlib.Path(p), label))

LABEL_H = 44
PAD = 12
font = None
for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
    if pathlib.Path(fp).exists():
        font = ImageFont.truetype(fp, 26)
        break
if font is None:
    font = ImageFont.load_default()

cell_h = round(cell_w * 2816 / 1584) + LABEL_H
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (cell_w + PAD) + PAD, rows * (cell_h + PAD) + PAD), (40, 44, 52))
d = ImageDraw.Draw(sheet)
for i, (p, label) in enumerate(items):
    r, c = divmod(i, cols)
    x = PAD + c * (cell_w + PAD)
    y = PAD + r * (cell_h + PAD)
    im = Image.open(p).convert("RGB")
    h = round(cell_w * im.height / im.width)
    im = im.resize((cell_w, h), Image.LANCZOS)
    sheet.paste(im, (x, y))
    d.text((x + 6, y + h + 6), label, fill=(255, 255, 255), font=font)
sheet.save(out, quality=88)
print("sheet:", out, sheet.size)
