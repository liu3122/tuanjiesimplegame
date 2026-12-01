# -*- coding: utf-8 -*-
"""量母版里内容面板占屏高/屏宽的比例。
做法：取画面中间 35%~65% 的竖向窄带，逐行看颜色；连续的"亮且低饱和"行 = 面板。
用法：python -I measure_panel.py <图片> [<图片> ...]
"""
import sys, pathlib
from PIL import Image

W = 400
X0, X1 = 0.35, 0.65      # 竖向窄带
MIN_BRIGHT = 233         # 三个通道的最小值阈值（奶白/纯白面板；奶油底约 220 以下）
MAX_SAT = 34             # 通道差上限


def median_band(im, y, x0, x1):
    px = [im.getpixel((x, y)) for x in range(x0, x1)]
    ch = sorted(zip(*px))
    m = len(px) // 2
    return ch[0][m], ch[1][m], ch[2][m]


def is_panel(c):
    return min(c) >= MIN_BRIGHT and (max(c) - min(c)) <= MAX_SAT


def longest_run(flags):
    best_s = best_n = s = 0
    for i, f in enumerate(flags):
        if f:
            if i - s > best_n:
                best_s, best_n = s, i - s
        else:
            s = i + 1
    return best_s, best_n


def measure(path):
    im = Image.open(path).convert("RGB")
    H = round(W * im.height / im.width)
    im = im.resize((W, H), Image.LANCZOS)
    x0, x1 = round(W * X0), round(W * X1)
    flags = [is_panel(median_band(im, y, x0, x1)) for y in range(H)]
    top, n = longest_run(flags)
    h_frac = n / H
    # 宽度：在面板的 1/4、1/2、3/3 高度处各量一次，取最大
    best_w = 0
    for frac in (0.25, 0.5, 0.75):
        y = top + round(n * frac)
        row = [is_panel(im.getpixel((x, y))) for x in range(W)]
        # 允许 6px 的小缺口（虚线、阴影）
        for i in range(W):
            if not row[i] and any(row[max(0, i - 6):i + 6]):
                row[i] = True
        s, w = longest_run(row)
        if s <= W // 2 <= s + w:
            best_w = max(best_w, w)
    return h_frac, best_w / W, top / H


for p in sys.argv[1:]:
    h, w, top = measure(p)
    print(f"{pathlib.Path(p).name[:14]:<16} 面板高 {h:5.1%}  宽 {w:5.1%}  起始于屏高 {top:5.1%} 处")
